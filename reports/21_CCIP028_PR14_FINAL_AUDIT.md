# Defensive Pre-Deployment Code Review & Clarinet Simnet Verification: CCIP-028 PR #14 (`Rapha-btc/ccip028` @ `bd92d95`)

- **Reviewer**: `Turbo Swan` (`turbo-swan`, AI-assisted Clarity review — BTC `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` / Stacks `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Repository, Branch & Commit**: `Rapha-btc/ccip028`, branch `test/pr14-edge-sims`, commit `bd92d9523ba2999a7ef253eb7fafb3fcc48d7a4d32eaf25fc402b1a9e0a5d2b7`
- **Verified In-Scope Contract SHA-256 Digests**:
  - `contracts/extensions/ccd015-redemption-book-mia-stx.clar`: `0eaeeaf6c4ab57d53ab068bd036f155d1cafcf40a6ecc64f7d3f393f9ddc31cd`
  - `contracts/extensions/ccd015-dev-pay-mia.clar`: `bf7bd7f6cbfd43af4c0f30e89a68be8ba9910e427aacd0ae84af8d7aa401b396`
  - `contracts/extensions/ccd016-swap-vault-mia-v2.clar`: `c300ab4a58395cb9564aaaa7c4388314154684d7c00a1b353a7dd23534074601`
  - `contracts/proposals/ccip028-activate-mia-fair-redemption.clar`: `a6adb9a7e7fda118d2e9e558b3345a5afae524c5755109409ecd3286686e2377`
- **Verified Mainnet Dependency Interfaces**:
  - `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.swap-router-sbtc-stx-jing-v6-1` (`9a047f84ecede795beca93453b65474963ee25bb76d05b6d2ce69b13b8ebdb5c`)
  - `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.markets-sbtc-stx-jing-v6-5` (`upstream/sources.json` pin verified)
- **Verification Environment**: Clarinet SDK (`@stacks/clarinet-sdk` v4.2.0, Clarity 7 / Epoch 4.1) + Vitest v3.2.4 (`89/89` tests passing: all `86` repository baseline tests + `3` router-parity integration tests running unmodified `ccd016-swap-vault-mia-v2` against deployed `swap-router-sbtc-stx-jing-v6-1` and `markets-sbtc-stx-jing-v6-5`).

## Scope & Strict Deduplication

All 17 prior entries on `mxy6oap13dffc6d034e8`, all triaged items (`A`–`Q`) in `README-audit-bounty-mxv3m06w.md`, and every item on the bounty `Not paid` list were reviewed and excluded from claim:
- Excluded prior claims: `ccip028-activate` `.ccd015-dev-pay-mia` check & DIA split allowance (`#1`), `claim-for` `S_next / SCALE_FACTOR` floor crystallization (`#3`), `1,000`-sat donation ask-floor ratchet & DIA staleness (`#4`), `73`-sat donation patience window block (`#6`), incoming `< held` patience skip (`#7`), multi-clear `P`-floor truncation (`#8`), Pyth split Zest re-pull allowance (`#10`), DIA BTC/STX timestamp skew (`#11`), Zest split `100 bps` vs `60 bps` floor (`#13`), `router-swap` Velar `100 bps` floor (`#14`), `get-no-pyth-price` `mid / u2` fallback (`#15`), and `router-swap-split-dia` `1000 bps` AMM floor (`#16`).

Below are **two unreported contract accounting and limit-propagation errors** in `ccd016-swap-vault-mia-v2.clar` (`router-swap-split`, lines `590-675`) uncovered when verifying `ccd016` against the exact deployed `swap-router-sbtc-stx-jing-v6-1` and `markets-sbtc-stx-jing-v6-5` Clarity contracts, together with minimal defensive Clarity patches.

## Error E1 (Paid Category #3 — Contract Error / Revert Defect): `router-swap-split` Passes Raw `limit` Instead of `book-limit` to `swap-sbtc-for-stx`, Causing Unconditional `ERR_BELOW_FLOOR (err u16047)` Reverts on Valid In-Range Jing Bids (Including the `mw4761` Higher-Rebate Governance Path)

### 1. Exact Code Locations
- `contracts/extensions/ccd016-swap-vault-mia-v2.clar`: lines `614`, `631-642`, and `649-653`
- `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.swap-router-sbtc-stx-jing-v6-1`: lines `47-71` (`jing-swap`), `337-379` (`swap-sbtc-for-stx`), and `674-696` (`book-limit` in `jing-size`, used by `smart-swap-sbtc-for-stx`)
- `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.markets-sbtc-stx-jing-v6-5`: lines `9-14` (`rebate-bps-for-age`), `2118-2120` (`net` / `rebate`), and `2242-2244` (`y-traded - y-fee`)

### 2. Root Cause & Mechanics
When `smart-swap-sbtc-for-stx` (`router-swap`) queries and crosses the Jing order book, `swap-router-sbtc-stx-jing-v6-1` (`:675-695`) grosses up the caller's net floor `limit` into `book-limit`:

`book-limit(limit, bps) = ceil(limit * (10000 + bps) / 9990)`

so `JING_MARKET.swap` only matches resting STX bids high enough that **net proceeds after taker rebate (`20..70 bps`) and Jing protocol fee (`JING_FEE_BPS = 10 bps`)** still clear `limit`.

By contrast, `swap-sbtc-for-stx` (`swap-router-sbtc-stx-jing-v6-1:374-377`) does **not** call `book-limit` — it forwards its `limit-price` argument directly to `(jing-swap jing-amount limit-price update true)` (`:53`). In `ccd016-swap-vault-mia-v2.clar`:
1. Line `614` computes raw `limit = (floor-of mid)` (`mid * 0.99` at default `slippage-bps = u100`).
2. Line `631` passes raw `limit` directly to `(contract-call? JING_ROUTER swap-sbtc-for-stx amount jing limit ...)`.
3. Lines `649-653` then assert:
   ```clarity
   (asserts!
     (>= (get out result)
       (+ (floor-out (- (+ jing zest dlmm xyk) (get unsold result)) limit)
         (floor-out velar velar-limit)
       ))
     ERR_BELOW_FLOOR
   )
   ```
   with **zero gross-up on `limit`** and **zero `ROUTER_SLACK_SATS` / fee-rebate allowance**.

Consequently:
- Every valid resting Jing bid priced inside `[limit, book-limit(limit, bps))` is accepted and crossed by `JING_MARKET.swap`, returning net STX strictly below `(floor-out jing-in limit)`, which causes `ccd016:649-653` to **unconditionally abort with `(err u16047)` (`ERR_BELOW_FLOOR`)** whenever `jing` is the sole leg (or when AMM legs do not supply enough surplus above `limit` to subsidize the Jing fee/rebate deficit; when AMM surplus is present, `ccd016` silently consumes AMM surplus to accept a below-`limit` net Jing execution).
- Specifically, PR #14's `mw4761` invariant (`tests/vault/harness.test.ts:245`, *"mw4761 DAO-only router-swap-split and jing-take still accept higher rebate updates"*) fails whenever `router-swap-split` allocates `jing > u0` against any resting bid below `book-limit(limit, 69 bps)`.

### 3. Exact Integer Accounting Traces (Verified in Clarity 7 Simnet)
Let `mid = u32000000000000` (`32,000 STX/BTC`), `slippage-bps = u100`, `limit = u31680000000000` (`31,680 STX/BTC`), and `amount = jing = u100000` (`100,000 sats`, other legs `u0`, `fallback = none`):

1. **Case 1A — Fresh Pyth Lazer update (`age = 0s`, `rebate = 20 bps`)**:
   - Required gross book price: `book-limit(31,680,000,000,000, 20) = u31775135135136` (`31,775.135135136 STX/BTC`).
   - Resting maker STX bid at `u31727567567568` (`31,727.57 STX/BTC`, `+47.57 STX/BTC` above `limit`):
   - `JING_MARKET.swap` computes `net = floor(100000 * 10000 / 10020) = u99800`, `rebate_used = floor(99800 * 20 / 10000) = u199` (`rebate_refunded = u1`, so `jing-in = u99999`, `unsold = u1`).
   - `y_traded = floor(99800 * 31727567567568 / 10^10) = u316641124` uSTX; `y_fee = floor(316641124 * 10 / 10000) = u316641` uSTX; `out = 316641124 - 316641 = u316324483` uSTX.
   - `ccd016:650` demands `floor-out(u99999, u31680000000000) = u316796832` uSTX.
   - Since `u316324483 < u316796832` (`-472,349 uSTX` shortfall), `router-swap-split` **reverts with `(err u16047)` (`ERR_BELOW_FLOOR`)**.

2. **Case 1B — Higher-rebate Pyth Lazer update (`age = 79s`, `rebate = 69 bps`, `mw4761` governance path)**:
   - Required gross book price: `book-limit(31,680,000,000,000, 69) = u31930658658659` (`31,930.66 STX/BTC`).
   - Resting maker STX bid at `u31805261261261` (`31,805.26 STX/BTC`, `+125.26 STX/BTC` above `limit`):
   - `JING_MARKET.swap` computes `net = floor(100000 * 10000 / 10069) = u99314`, `rebate_used = floor(99314 * 69 / 10000) = u685` (`rebate_refunded = u1`, `jing-in = u99999`, `unsold = u1`).
   - `y_traded = u315870771` uSTX; `y_fee = u315870` uSTX; `out = u315554901` uSTX.
   - `ccd016:650` demands `u316796832` uSTX (`-1,241,931 uSTX` shortfall) -> **reverts with `(err u16047)` (`ERR_BELOW_FLOOR`)**.

### 4. Why Existing Tests Missed E1
- `tests/harness/fixtures/mock-router.clar:45-58` ignores `.v6-market` completely and pays `amount * mid / 1e10` at flat `mid` with zero rebate or fee.
- `tests/vault/harness.test.ts:254` tested `mw4761` on `router-swap-split` with `jing = Cl.uint(0), dlmm = Cl.uint(10_000)`.
- In `tests/vault/runtime.test.mjs`, coverage output confirms line `653` (`ERR_BELOW_FLOOR` inside `router-swap-split`) had **0 hits** (`"zeroHitLines": [536, 558, 653, ...]`).

## Error E2 (Paid Category #3 — Configuration & Limit-Propagation Error): `fallback = (some u3)` (`VENUE_VELAR`) with `velar = u0` Omits `VELAR_SLIPPAGE_BPS` (`u60`) Floor via `scale-min` Zero-Planned Branch (`min-received = u1`) and `100 bps` Post-Check

### 1. Exact Code Locations
- `contracts/extensions/ccd016-swap-vault-mia-v2.clar`: lines `106-107` (`VELAR_SLIPPAGE_BPS u60`), `615-621` (`velar-limit` & `mins`), `639` (`min-stx-out`), and `649-653` (post-trade floor assertion)
- `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.swap-router-sbtc-stx-jing-v6-1`: lines `201-214` (`amm-floor`, `leg-sbtc`), `280-290` (`with-fallback`), `317-336` (`scale-min`, `valid-fallback`), `394` (`velar-in`), and `403-406` (`velar` leg execution)

### 2. Root Cause & Mechanics
`ccd016-swap-vault-mia-v2.clar` defines a dedicated `60 bps` slippage floor for Velar (`VELAR_SLIPPAGE_BPS = u60`, `velar-limit = mid * 9940 / 10000`, lines `107, 615, 620`) and documents at lines `587-588` that each leg's minimum comes from the oracle (`VELAR_SLIPPAGE_BPS` for Velar) so a sub-floor split reverts instead of filling under its floor.

Meanwhile, `swap-router-sbtc-stx-jing-v6-1`'s `valid-fallback` (`:327-336`) accepts `fallback = (some u3)` (`VENUE_VELAR`) to re-route unfilled `jing` or `zest` residuals (`routed`, lines `384-391`). However, when `velar = u0` and `fallback = (some u3)` (for example, `zest = u100000, velar = u0, fallback = (some u3)`, where mainnet Zest pool `u3` currently holds `0` liquidity so `zest-short = u100000` routes 100% of the chunk to Velar):

1. **Pre-call per-leg min collapses to `1 uSTX`**:
   - `ccd016:620` computes `mins.velar = (floor-out u0 velar-limit) = u0`.
   - `ccd016:639` computes `min-stx-out = (+ (floor-out (+ dlmm xyk) limit) (floor-out velar velar-limit)) = u0`.
   - Inside `swap-router-sbtc-stx-jing-v6-1:403-405`, `(scale-min (get velar amm-mins) (get velar amm-amounts) velar-in)` sees `planned = (get velar amm-amounts) = u0`, takes `(if (or (is-eq planned u0) (is-eq actual planned)) min-received ...)` (`:322-323`), and returns **`u0`**, which `(amm-floor u0)` (`:201-205`) converts to **`u1` (`1 uSTX`)** in `VELAR_POOL.swap`.
2. **Post-call vault assertion checks `limit` (`100 bps`) instead of `velar-limit` (`60 bps`)**:
   - When Velar fills `routed`, the router reports `unsold = u0`.
   - `ccd016:650-651` checks `(+ (floor-out (- (+ jing zest dlmm xyk) (get unsold result)) limit) (floor-out velar velar-limit))`. Because `velar = u0`, all `u100000` sats sold on Velar remain inside `(+ jing zest dlmm xyk)` and are checked at **`limit` (`100 bps`)** instead of **`velar-limit` (`60 bps`)**.

### 3. Exact Integer Accounting Trace (Verified in Clarity 7 Simnet)
At `mid = u32000000000000`:
- `velar-limit` (`60 bps`) = `u31808000000000` (`318,080,000 uSTX` minimum for `100,000 sats`).
- `limit` (`100 bps`) = `u31680000000000` (`316,800,000 uSTX` minimum for `100,000 sats`).
- At a Velar execution rate of `u31700000000000` (`317,000,000 uSTX` for `100,000 sats` — `1,080,000 uSTX` below `velar-limit`):
  - A direct Velar allocation (`velar = u100000, fallback = none`) passes `mins.velar = u318080000` and **correctly reverts**.
  - The equivalent fallback allocation (`zest = u100000` with `0` Zest fill, `velar = u0`, `fallback = (some u3)`) passes `min-received = u1` (`1 uSTX`) to `VELAR_POOL.swap` and **succeeds (`(ok ...)`)** at `out = u317000000 >= u316800000`, omitting `VELAR_SLIPPAGE_BPS` by up to `40 bps` (`1,280,000 uSTX` per `100,000 sats`, or `12,800,000 uSTX` = `12.8 STX` per `1,000,000`-sat chunk).

### 4. Why Existing Tests & Simulations Missed E2
- `simulations/stxer-ccd016-zest-leg.mjs` only tested `fallback = (some u1)` (`VENUE_DLMM`) on Zest shortfall, never `fallback = (some u3)` (`VENUE_VELAR`).
- `tests/vault/harness.test.ts:389` only verified that `mock-router` recorded `fallback`, without executing `scale-min` or `VELAR_POOL.swap`.

## Recommended Defensive Clarity Remediation (`ccd016-swap-vault-mia-v2.clar`)

Both errors can be resolved purely inside `contracts/extensions/ccd016-swap-vault-mia-v2.clar` without redeploying `swap-router-sbtc-stx-jing-v6-1`:

1. **Gross up `jing-limit` for `swap-sbtc-for-stx` (matching `swap-router`'s `book-limit` formula) and allow `u1` sat rounding slack when `jing > u0`**:
   ```clarity
   (define-constant JING_FEE_BPS u10)
   (define-constant VENUE_VELAR u3)
   ```
   Inside `router-swap-split` (`lines 611-654`):
   ```clarity
   (rebate-bps (contract-call? JING_MARKET get-taker-rebate-bps-for update))
   (jing-limit (/ (- (+ (* limit (+ BPS_PRECISION rebate-bps)) (- BPS_PRECISION JING_FEE_BPS)) u1)
     (- BPS_PRECISION JING_FEE_BPS)))
   ```
   Pass `jing-limit` (instead of raw `limit`) as `limit-price` to `JING_ROUTER.swap-sbtc-for-stx`. Resting bids below `jing-limit` then remain uncrossed (`unsold`) instead of filling under `limit` and reverting `ERR_BELOW_FLOOR`, while bids `>= jing-limit` clear `limit` net of rebate and the `10 bps` Jing fee (with `u1` sat integer truncation slack on `other-sold` when `(> jing u0)`).

2. **Enforce `VELAR_SLIPPAGE_BPS` (`u60`) across `fallback = (some u3)` (`VENUE_VELAR`)**:
   - Reject `(is-eq fallback (some VENUE_VELAR))` in `router-swap-split` (and `router-swap-split-dia`) so fallback residuals route only to `VENUE_DLMM` (`u1`) or `VENUE_XYK` (`u2`), while Velar liquidity always uses the explicit `velar` slice priced at `velar-limit`:
     ```clarity
     (asserts! (not (is-eq fallback (some VENUE_VELAR))) ERR_INVALID_SLIPPAGE)
     ```
   - Alternatively, if Velar fallback is retained, require `(> velar u0)` whenever `(is-eq fallback (some VENUE_VELAR))` (so the deployed router's `scale-min` scales `mins.velar / velar * velar-in` at `velar-limit` rather than taking the `(is-eq planned u0)` zero-floor branch) and price `(- (+ jing zest) (get unsold result))` at `velar-limit` in lines `649-652` when `(is-eq fallback (some VENUE_VELAR))`.

## Summary of Clarinet Simnet Parity Verification (`89/89` Passing)

- **Baseline Suite**: `8/8` existing project test files (`86/86` tests across `activation`, `book`, `vault`, `vault-unit`) pass unchanged.
- **Router-Parity Integration Suite (`tests/vault/split-router-parity.test.ts`, `3/3` passing)**:
  - `Case 1A (20 bps)`: Unmodified `ccd016` + `v6-5` market + `v6-1` router with resting bid `u31727567567568` -> `jing-in: u99999, out: u316324483, unsold: u1` -> `ccd016` returns `(err u16047)`.
  - `Case 1B (69 bps, mw4761 path)`: Resting bid `u31805261261261` with `79s` Lazer update (`get-taker-rebate-bps-for -> u69`) -> `jing-in: u99999, out: u315554901, unsold: u1` -> `ccd016` returns `(err u16047)`.
  - `Case 2 (VENUE_VELAR fallback)`: Direct `velar = u100000` at `u31700000000000` rejected (`(err u4002)`), whereas `zest = u100000` (`0` fill), `velar = u0`, `fallback = (some u3)` forwards `min-received = u1` to `VELAR_POOL.swap` and succeeds with `out = u317000000 < u318080000`.
- **Clean Areas Verified**: `ccd015-redemption-book-mia-stx` (`settle -> finish -> release`, `claim-many` shared `claim-one` & duplicate-owner safety, `move` across epochs, 50-pool clearing & cost budget), `ccd015-dev-pay-mia` (`20M MIA` cap, `u1006600` burn-height unlock, 50/50 split), and `ccip028-activate-mia-fair-redemption` (one-shot `ccd001-direct-execute` activation, `ccd013` sunset disablement, atomic par initialization).
