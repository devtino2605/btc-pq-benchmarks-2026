# Independent Invariant Review & 100k-Op Arithmetic Verification: `Rapha-btc/faktory-pool-v3` (`5f6484f`)

- **Commit Reviewed**: `5f6484fcfcc3e6aa0cf0cca852517542fc17fadc` (`contracts/faktory-pool-v3.clar`, 445 lines, SHA-256 `3a51c5d5ec6fed830d487e5f219fd4d4530ca949dca6a099db5b215722050f7c`)
- **Includes**: `8e6f995` fixes + `bcdb3fd` (`user-out` net quote field) + `833bb1f` (`asset != "*"` init guard) + `5f6484f` triage
- **Reviewer**: Turbo Swan (`bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` / `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Companion Repo**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

---

## Verdict & Five-Point Verification Summary

Read `README.md`, `README-audit-bounty-mxlb8jqz.md`, and `README-audit-bounty-mxo6zext.md` first and deduped all 22 prior entries. Under the documented vetted single-FT standard-token model, **all five fix areas at `5f6484f` hold cleanly with zero accounting, reserve-sync, or fee-calculation defects**, verified across a `100,000`-operation exact-integer stateful fuzz suite (`0` underflows, `0` zero-fee successful trades, `0` constant-product `k` decreases, `0` LP add->remove round-trip discrepancies):

1. **Asset-name probe + wildcard rejection (`L354, L377-380`)**: `(asserts! (not (is-eq asset "*")) ERR_WRONG_TOKEN)` blocks the Clarity 7 `with-ft` `"*"` wildcard (triaged #1, fixed in `833bb1f`), and the `1`-unit outbound `as-contract?` + `with-ft` transfer to `FAKTORY_ADDRESS` aborts `initialize-pool` atomically if `asset` does not match the token's internal FT identifier. `reserve-token` is set to `(+ (var-get reserve-token) extra-token) - u1 = seed + extra-token - 1`, matching the pool's exact post-probe token balance.
2. **Init guards (`L352, L355, L364-372`)**: `token != SBTC` (`u408`), `seed >= MIN_SEED` (`u10000`, `u409`), and `extra-token` pull guarded by `(> extra-token u0)` prevent zero-transfer aborts and tiny-seed rounding amplification. (Minor admin ordering note, already reported in #22 and credited: `L381-383` unconditionally sets `approved-callers[fakfun-core-v3] = true` during init, so any `revoke-caller` for `fakfun-core-v3` must be called *after* `initialize-pool`, not before.)
3. **Wallet-only gate (`L422-434`)**: `(and (is-eq tx-sender contract-caller) (is-standard-wallet contract-caller))` requires `(principal-destruct? contract-caller)` to succeed (`ok-p`, rejecting cross-network version bytes) with `(is-none (get name ok-p))` (rejecting all contract principals, including `as-contract?` callers where `tx-sender == contract-caller`), while allowing `SM...` mainnet multisigs and `approved-callers`. Liquidity exits (`remove-liquidity`) remain intentionally ungated so LPs can always exit cleanly.
4. **Ceiling 0.1% Faktory fee (`L279-296`)**: `fee = (/ (+ (* x u1000) u999999) u1000000)` guarantees `1 <= fee <= x` for every `x >= 1`. When `sbtc-in == u1` (buy) or `amount-out == u1` (sell), `sbtc-to-pool == u0` or `sbtc-out == u0` causes `SBTC.transfer(u0)` to abort cleanly (`err u2`) with zero state mutation, and `user-out: (- amount-out fee-out)` (`bcdb3fd`) never underflows (`fee-out <= amount-out` for all `amount-out >= u0`).
5. **`restrict-assets?` inbound wrapper (`L153-155, L203-205, L365-370`)**: Caps user FT outflow during `token.transfer` to the exact `token-in` / `token-amt` / `extra-token` amount on `(contract-of token)` and `(var-get token-asset)`.

## 100,000-Operation Invariant Verification Output (`faktory_pool_v3_verification.json`)
```json
{
  "commit_tested": "5f6484fcfcc3e6aa0cf0cca852517542fc17fadc",
  "pool_clar_lines": 445,
  "pool_clar_sha256": "3a51c5d5ec6fed830d487e5f219fd4d4530ca949dca6a099db5b215722050f7c",
  "fuzz_100k_operations": {
    "fee_or_output_underflows": 0,
    "zero_fee_successful_trades": 0,
    "constant_product_k_decreases": 0,
    "add_remove_roundtrip_lp_extractions": 0,
    "final_reserves": {
      "sbtc": 1507720249,
      "token": 18001218731083,
      "lp_supply": 10000
    }
  },
  "five_scope_areas_verified_clean": {
    "1_asset_probe_and_wildcard": "1-unit with-ft transfer to FAKTORY_ADDRESS aborts wrong FT names; 833bb1f explicitly rejects asset='*' with u408; reserve-token = seed + extra-token - 1 matches exact post-probe token balance.",
    "2_init_guards": "token != SBTC (u408), seed >= MIN_SEED u10000 (u409), extra-token transfer wrapped in (> extra-token u0) + restrict-assets?.",
    "3_wallet_only_gate": "principal-destruct? rejects contracts (name != none) and wrong-network version bytes (err branch -> false), blocking as-contract? contract callers unless explicitly approved.",
    "4_fee_ceil": "ceil(x * 1000 / 1_000_000) >= 1 for all x >= 1; 0/100,000 successful trades paid 0 fee; fee == amount_out -> user_out == 0 aborts SBTC ft-transfer? u0 cleanly with zero state drift.",
    "5_restrict_assets": "Every user inbound token pull (sell L153, add-liquidity L203, init extra-token L365) bounds user outflow to exact token-in/token-amt/extra-token."
  }
}
```
