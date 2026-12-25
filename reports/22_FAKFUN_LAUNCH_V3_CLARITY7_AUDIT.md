# fak.fun Token Launch v3 (Clarity 7) Security Audit Report

- **Auditor**: `Turbo Swan` (`SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2` / `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3`)
- **Bounty**: `my2hram9103ca3a1cdbd` (`11,000 sats` sBTC)
- **Target Repository**: `https://github.com/Rapha-btc/faktory-pool-v3`
- **Audited Commit**: `bc2ed4e3ceaa931cde13cc36b3982cddf102040f` (`contracts/launch/*` + `contracts/faktory-pool-v3.clar`)
- **Verification Harness**: Clarinet SDK (`@stacks/clarinet-sdk`, Clarity 7 Simnet) via Vitest (`3/3 tests passed`)
- **Standalone Reproducing Test File**: [`reports/22_launch_v3_turboswan_audit.test.ts`](https://github.com/devtino2605/btc-pq-benchmarks-2026/blob/main/reports/22_launch_v3_turboswan_audit.test.ts)

---

## Executive Summary

All 8 contracts in `Rapha-btc/faktory-pool-v3` (`fakfun-core-v3`, `faktory-dex-trait-v3`, `tkn-faktory-v3`, `tkn-pre-faktory-v3`, `tkn-faktory-dex-v3`, `tkn-bonus-faktory-v3`, `tkn-faktory-pool-v3`, and `faktory-pool-v3`) were audited against prior triage documents (`README-audit-bounty-mxlb8jqz.md`, `README-audit-bounty-mxo6zext.md`) and tested end-to-end on Clarity 7 Simnet (canonical 20-seat pre-launch distribution -> bonding-curve trading -> graduation -> XY=K pool swaps & LP lifecycle -> direct pool initialization).

We report **3 novel, reproduced findings** (with **0 overlap** against prior bounties or existing submissions), each paired with an executed Clarity 7 Simnet reproduction test and patch verification test:

1. **`[F-1]` MEDIUM — `tkn-faktory-dex-v3.sell` & `fakfun-core-v3.place-order` (`0x01`) Return and Print Gross Pre-Fee `stx-out` Instead of Net `stx-to-receiver`, Breaking Router Parity and Reverting Composing Contracts with `sbtc-token` `(err u1)`**
2. **`[F-2]` LOW-MEDIUM — Asymmetric Missing Positivity Guard in `remove-liquidity` (`tkn-faktory-pool-v3` & `faktory-pool-v3`) Permanently Burns User LP Shares for `u0` Output (`u0` sBTC Post-Sell on Launch Pools, and `u0` Tokens Immediately at Genesis After `initialize-pool-direct` with `extra-token = u0`)**
3. **`[F-3]` LOW — Launch Graduation & Admin State Defects: Hardcoded `'SPV9K21...fakfun-core-v3` Approval in `tkn-faktory-pool-v3.initialize-pool` Breaks Non-`SPV9K21` `fakfun-core-v3.execute` (`err u403`), Dead Mutable `faktory` Role State Machine in `tkn-faktory-dex-v3`, and Stale `"faktory-dex-trait-v2"` Graduation Event Tag**

---

## Detailed Findings, Proofs & Proposed Fixes

### `[F-1]` MEDIUM: `tkn-faktory-dex-v3.sell` & `fakfun-core-v3.place-order` (`0x01`) Return and Emit Pre-Fee Gross `stx-out` Instead of Net Seller Proceeds (`stx-to-receiver`)

#### Location
- `contracts/launch/tkn-faktory-dex-v3.clar:192-213`
- `contracts/launch/fakfun-core-v3.clar:758-773`

#### Root Cause
In `tkn-faktory-dex-v3.sell`:
- Line 175 computes `stx-out` (gross sBTC before the `2%` fee / `3-sat` minimum fee floor), `fee` (`max(3, stx-out * 2 / 100)`), and `stx-to-receiver = (- stx-out fee)`.
- Line 203 transfers only `stx-to-receiver` to `receiver` (`tx-sender`), while lines 204-205 send `fee` to `pre` (`40%`) and `DEV` (`60%`).
- However, line 213 returns `(ok stx-out)` — the **gross pre-fee** value rather than `stx-to-receiver`!

Downstream in `fakfun-core-v3.place-order` (`OP_SWAP_B_TO_A = 0x01`, lines 759-772):
```clarity
(let ((ubtc-out (try! (contract-call? dex sell y-token amount))))
  (print {
    type: "sell",
    ...
    amount-in: amount,
    amount-out: ubtc-out,
    ...
  })
  (ok ubtc-out)
)
```
`place-order` both prints `amount-out: ubtc-out` (with **no `fee` field** in the core event) and returns `(ok ubtc-out)` to callers.

This directly violates router parity across the exact same `fakfun-core-v3` contract and pool suite:
- `tkn-faktory-pool-v3.sell` (`L156, L186`) computes `sbtc-out = (get user-out q)` (`amount-out - fee`), prints `amount-out: sbtc-out`, and returns `(ok sbtc-out)` (**net**).
- `fakfun-core-v3.execute` (`OP_SWAP_B_TO_A`, `L315-327, L395-400`) returns `(ok dy)` where `dy` is **net** sBTC received by the seller, and `get-quote` (`0x01`) returns `user-out` (**net**).

#### Concrete Impact
1. **Composing Vault / Router / Aggregator Revert (`err u1`)**: Any wrapper contract, vault, or aggregator calling `(let ((out (try! (contract-call? .fakfun-core-v3 place-order ... (some 0x01))))) (try! (contract-call? 'SM3VDXK3WZZSA84XXFKAFAF15NNZX32CTSG82JFQ4.sbtc-token transfer out ...)))` attempts to forward `2%` (or up to `3 sats`) more sBTC than the seller received. If the seller/router does not hold idle sBTC to subsidize the phantom delta, `sbtc-token.transfer` aborts the entire transaction with `(err u1)` (or silently drains the contract's own sBTC reserve).
2. **Up to `400%` Proceed Overstatement on Small Sells**: Because `MIN_FEE_SATS = u3`, selling tokens worth `stx-out = u4` transfers only `1 sat` (`stx-to-receiver = u1`) to the user while `place-order` prints `amount-out: u4` and returns `(ok u4)` (`4x` actual proceeds), corrupting indexer accounting and slippage assertions.

#### Proposed Fix
Return `(ok stx-to-receiver)` from `tkn-faktory-dex-v3.sell` so `dex.sell` and `fakfun-core-v3.place-order` match `pool.sell` and `fakfun-core-v3.execute`:
```diff
--- a/contracts/launch/tkn-faktory-dex-v3.clar
+++ b/contracts/launch/tkn-faktory-dex-v3.clar
@@ -210,7 +210,7 @@
           ft-balance: new-ft,
           open: true
         })
-        (ok stx-out))))
+        (ok stx-to-receiver))))
```

---

### `[F-2]` LOW-MEDIUM: Missing Positivity Check in `remove-liquidity` (`tkn-faktory-pool-v3` & `faktory-pool-v3`) Permanently Burns LP Shares for `u0` sBTC or `u0` Tokens

#### Location
- `contracts/launch/tkn-faktory-pool-v3.clar:231-272`
- `contracts/faktory-pool-v3.clar:228-269` (`initialize-pool-direct` interaction at `L388-391`)

#### Root Cause
In both pool contracts, `add-liquidity` (`L209` / `L206`) uses `get-liquidity-quote-ceil` and explicitly guards against zeroed legs:
```clarity
(asserts! (and (> sbtc u0) (> token-amt u0)) ERR_ZERO_DEPOSIT)
```
By contrast, `remove-liquidity` uses `get-liquidity-quote-floor`:
```clarity
sbtc: (/ (* lp (var-get reserve-sbtc)) supply)
token: (/ (* lp (var-get reserve-token)) supply)
```
and **omits** any `(> sbtc u0)` or `(> token-amt u0)` assertion, instead burning `lp` unconditionally via `(try! (ft-burn? lp-sbtc-token lp sender))` and skipping zeroed transfers via `(if (> sbtc u0) ... true)` and `(if (> token-amt u0) ... true)`.

#### Concrete Impact (Two Reproducible Paths)
1. **Launch Pool (`tkn-faktory-pool-v3`) Post-Sell `u0`-sBTC LP Burn (`Test F-2a`)**: At graduation, `~20,600,000` LP units are minted and locked permanently at `SAINT`. Whenever net token sells into the graduated pool push `reserve-sbtc < lp-supply` (which happens naturally whenever token price dips below graduation parity), any small or batched LP withdrawal (`lp < lp-supply / reserve-sbtc`) invoked with `min-sbtc = u0` (or through `fakfun-core-v3.execute` opcode `0x03` with `limit-a = u0`) **permanently burns the user's LP shares while paying `u0` sBTC**, donating 100% of their sBTC backing to `SAINT`'s dead shares.
2. **Generic Pool (`faktory-pool-v3`) Immediate Genesis `u0`-Token LP Burn (`Test F-2b`)**: In `faktory-pool-v3.initialize-pool-direct` (`L388-391`), the `mxlb8jqz` fix sends a `1-unit` asset probe to `fee-to` and sets:
   ```clarity
   (var-set reserve-token (- (+ (var-get reserve-token) extra-token) u1))
   ```
   Whenever an admin opens a direct pool with `extra-token = u0` (e.g., `seed = u10000, extra-token = u0`), the pool starts **at genesis (before a single trade occurs)** with `lp-supply = u10000` and `reserve-token = u9999` (`reserve-token < lp-supply`). Any LP who adds liquidity and withdraws `lp = u1` with `min-token = u0` immediately burns `1 LP` and receives **`u0` tokens** (`floor(1 * 10009 / 10010) = 0`)!

#### Proposed Fix
Enforce the symmetric `ERR_ZERO_DEPOSIT` guard in `remove-liquidity` on both `tkn-faktory-pool-v3.clar` and `faktory-pool-v3.clar`:
```diff
--- a/contracts/launch/tkn-faktory-pool-v3.clar
+++ b/contracts/launch/tkn-faktory-pool-v3.clar
@@ -241,6 +241,7 @@
     (try! (check-token token))
     (asserts! (>= sbtc min-sbtc) ERR_TOO_MUCH_SLIPPAGE)
     (asserts! (>= token-amt min-token) ERR_TOO_MUCH_SLIPPAGE)
+    (asserts! (and (> sbtc u0) (> token-amt u0)) ERR_ZERO_DEPOSIT)
     (try! (ft-burn? lp-sbtc-token lp sender))
```
(Apply the identical 1-line assertion at `contracts/faktory-pool-v3.clar:243`.)

---

### `[F-3]` LOW: Hardcoded `'SPV9K21...fakfun-core-v3` Approval in `tkn-faktory-pool-v3.initialize-pool`, Dead Mutable `faktory` State Machine in `tkn-faktory-dex-v3`, and Stale `"faktory-dex-trait-v2"` Print Tag

#### Location
- `contracts/launch/tkn-faktory-pool-v3.clar:386-388`
- `contracts/launch/tkn-faktory-dex-v3.clar:30-31, 261, 306-331`

#### Root Cause & Impact
1. **Inconsistent Hardcoded Core Principal Breaks Non-`SPV9K21` Graduation Routing (`err u403`)**: Across the launch suite, sibling contracts reference the core router via relative `.fakfun-core-v3` (`tkn-faktory-v3.clar:108-109` calls `(contract-call? .fakfun-core-v3 register-dex ...)` and `register-pool`; `tkn-bonus-faktory-v3.clar:56,70,84` checks `(is-eq contract-caller .fakfun-core-v3)`). However, `tkn-faktory-pool-v3.initialize-pool` (`L386-388`) hardcodes:
   ```clarity
   (map-set approved-callers
     'SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.fakfun-core-v3 true
   )
   ```
   Consequently, on any non-`SPV9K21` deployment (Simnet, Testnet, devnet, or future core deployer rotation), graduation succeeds via `.fakfun-core-v3.place-order`, yet every subsequent post-graduation swap or LP call through `.fakfun-core-v3.execute` immediately fails with `ERR_UNAUTHORIZED` (`(err u403)`) unless an admin manually calls `approve-caller`.
2. **Dead 2-Step `faktory` Role State Machine in `tkn-faktory-dex-v3`**: Lines `30-31` and `306-331` expose `faktory`, `next-faktory`, `propose-faktory`, `confirm-faktory`, and `get-fee-addresses.faktory`, yet `(var-get faktory)` is **never referenced anywhere** in `buy`, `sell`, `init-dex`, or graduation (curve fees route exclusively to `(var-get pre)` and `(var-get dev)`). Rotating `faktory` succeeds on-chain and updates `get-fee-addresses`, misleading operators into believing fee routing was rotated while `0` sats and `0` tokens ever reach the new principal (`Test F-3a`).
3. **Stale Trait Version Tag on Graduation Event**: `tkn-faktory-dex-v3.clar:261` prints `type: "faktory-dex-trait-v2"` during graduation even though the contract implements the breaking Clarity 7 `faktory-dex-trait-v3` interface (`5-arg` `buy` / `3-arg` `sell`).

#### Proposed Fix
- In `tkn-faktory-pool-v3.clar:387`, replace `'SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.fakfun-core-v3` with `.fakfun-core-v3` to match `tkn-faktory-v3` and `tkn-bonus-faktory-v3`.
- In `tkn-faktory-dex-v3.clar`, remove the unused `faktory` / `next-faktory` vars and `propose-faktory` / `confirm-faktory` functions (or omit `faktory` from `get-fee-addresses`), and update line `261` to `type: "faktory-dex-trait-v3"`.

---

## Executed Clarity 7 Simnet Test Output (`npx vitest run`)

```text
 ✓ tests/launch-v3-turboswan-audit.test.ts (3 tests) 2389ms
   ✓ fak.fun Launch v3 Novel Findings Reproduction & Fix Verification (Clarity 7) (3)
     ✓ F-1: reproduces curve sell & fakfun-core-v3.place-order gross-vs-net amount-out overstatement and composing-router err u1 revert, then verifies fix 1375ms
     ✓ F-2a & F-3: reproduces dead dex faktory role, hardcoded SPV9K21 core approval blocking non-SPV9K21 execute (err u403), and graduated remove-liquidity zero-sBTC LP burn, then verifies fixes 604ms
     ✓ F-2b: reproduces generic faktory-pool-v3 initialize-pool-direct (extra-token=u0) genesis zero-token remove-liquidity LP burn and verifies fix 400ms

 Test Files  1 passed (1)
      Tests  3 passed (3)
```
