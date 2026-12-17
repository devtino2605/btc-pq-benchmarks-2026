# Constructive Code Review & State-Machine Verification: CCIP-028 Round 3 (`citycoins/ccip028` PR #11 @ `89699907`)

- **Commit Reviewed**: `8969990790fa334e0be7964205afc0736eb8e6f120d6febd08cf8cd4d961a61e` (`pr-11` HEAD)
- **In-Scope SHA-256 Digests**:
  - `contracts/extensions/ccd015-redemption-book-mia-stx.clar`: `8522dd046b0e5d29f302883c4bf88624b691c5297a44931538b20e3a61824f97`
  - `contracts/rungs/mia-rung.clar`: `64338689c32839ec58f34c4f30c36957e3c606207913781aee6dae7ac7b53f9b`
  - `contracts/extensions/ccd016-swap-vault-mia-v2.clar`: `163493a1197efd7adaa363491042380182580378a2c8011f95af4f55a328f547`
  - `contracts/proposals/ccip028-activate-mia-fair-redemption.clar`: `342c714667c91cb87a85e8d7f582a753c4c78ed553bd29bbd22cf921d01f6392`
- **Reviewer**: Turbo Swan (`bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` / `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Companion Repo**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

---

## Constructive Findings (Deduped vs README-audit-bounty-mxjgk5iw.md, README-audit-bounty-mxo4ye11.md, and Prior Round-3 Entries)

### Finding 1 (Low — Scope Items 4 & 6): `reduce-offer` Omits `paused` Guard (Mutating Seated Book Asks & Sort Order While Paused) + Unconditional Duplicate `change-offer` Fold on Unpaused Partial Rung Withdrawal

1. **Pause-state asymmetry (`ccd015` L309, L365, L429, L452-467)**:
   - `place-offer` (`L309`) and `change-offer` (`L365`) enforce `(asserts! (not (var-get paused)) ERR_PAUSED)` (`u15007`) so live book prices and sort positions remain frozen while paused. `cancel-offer` (`L429`) omits `ERR_PAUSED` so sellers can exit whole offers without repricing.
   - New Round-3 `reduce-offer` (`L452-467`) also omits `(asserts! (not (var-get paused)) ERR_PAUSED)`, even though `reduce-offer` updates a seated offer's ask (`ustx: new-ask-ustx`) and re-sorts `offer-book` (`fold insert-step`). If the DAO pauses the book and runs `update-par` (`par_scaled: 190,000 -> 200,000`), regular sellers (`change-offer`) and `mia-rung.push` both revert `u15007`, yet a partial `mia-rung.withdraw` (`L494 -> pull-to-held-mia L806 -> reduce-offer`) reprices the seated remainder (`20,000 MIA @ 37,050,000 uSTX -> 15,000 MIA @ 29,250,000 uSTX` on `mia-rung-250-v1`) and re-orders `offer-book` while paused (with `L535 (is-ok (push))` ignoring `u15007`).
2. **Redundant second 50-entry `fold insert-step` + duplicate event on unpaused partial `withdraw` (`mia-rung.clar` L494-498 & L535)**:
   - On every unpaused partial withdrawal that pulls from the book (`take > have`, `rest-ask > u0`), `pull-to-held-mia` (`L806`) calls `MARKET.reduce-offer(gap-needed, rest-ask)` (folding `insert-step` over `offer-book` at `rest-ask`), `L498` sets `held-mia = u0`, and `L535` unconditionally executes `(is-ok (push))`. Because `(market-size) == rest > u0`, `push` (`L444`) calls `push-to-market(u0)` -> `MARKET.change-offer(none, rest-ask)`, running a **second identical 50-entry `fold insert-step`** (which also re-queues the rung behind any same-price tie a second time) and emitting a duplicate `change-offer` print event.
   - **Recommended Patch**: In `mia-rung.clar` L535, only invoke `(push)` when `held-mia > u0` (`(and (>= (+ (var-get held-mia) (market-size)) MIN_MARKET) (> (var-get held-mia) u0) (is-ok (push)))`), since `reduce-offer` already repriced the seated remainder to `(ask-for rest)`. Align or document `ERR_PAUSED` semantics on `reduce-offer` if book repricing should stay frozen during pause.

### Finding 2 (Low / Informational — Scope Item 7): `get-info` & `cross-book` Telemetry Omit `dev-total` / `dev-held` + `u1` (`1 uMIA`) Terminal Boundary in `pay-devs`

- **Missing Read-Only Visibility (`ccd015` L109-110, L548-555, L656-668)**: During the first `20,000,000 MIA` (`20,000,000,000,000 uMIA`) acquired by `cross-book`, `total-spent-ustx` increases while `total-burned-mia` stays `u0`. Neither `get-info` (`L656-668`) nor any read-only function exposes `dev-total` or `dev-held`, and `cross-book`'s print payload (`L548-555`) omits `to-dev` and `burned`, preventing read-only callers and `deploy/check.mjs` from checking remaining dev-cap headroom (`DEV_MIA_TOTAL - dev-total`) or reconciling `total-spent-ustx` against `total-burned-mia + dev-total`.
- **Exact Conservation & `1 uMIA` Terminal Boundary (`L473-477`)**: Verified across `50,000` randomized cross + `pay-devs` transitions that `rapha + friedger + dev_held + total_burned == total_acquired` and `dev_total <= 20,000,000,000,000` hold strictly. At the exact `1 uMIA` terminal boundary (`pay-devs` at `dev_total = 19,999,999,999,999`, followed by a cross filling `>= 1 uMIA` -> `to_dev = u1`, `dev_total = 20T`, `dev_held = u1`), `half = (/ u1 u2) = u0` causes `(asserts! (> half u0) ERR_DEV_LOCKED)` (`L477`) to revert on the final `1 uMIA`. Checking `(> held u0)` and guarding `(if (> half u0) ...)` lets `pay-devs` drain cleanly down to `u0`, while adding `dev-total` and `dev-held` to `get-info` restores complete read-only accounting.

---

## Invariant Verification Output (`ccip028_r3_verification.json`)
```json
{
  "commit_tested": "8969990790fa334e0be7964205afc0736eb8e6f120d6febd08cf8cd4d961a61e",
  "file_sha256": {
    "ccd015": "8522dd046b0e5d29f302883c4bf88624b691c5297a44931538b20e3a61824f97",
    "mia_rung": "64338689c32839ec58f34c4f30c36957e3c606207913781aee6dae7ac7b53f9b",
    "ccd016": "163493a1197efd7adaa363491042380182580378a2c8011f95af4f55a328f547",
    "proposal": "342c714667c91cb87a85e8d7f582a753c4c78ed553bd29bbd22cf921d01f6392"
  },
  "finding_1_reduce_offer_pause_and_double_fold": {
    "initial_rung_mia": 20000000000,
    "initial_ask_at_par_190000": 37050000,
    "paused_withdraw_mia": 5000000000,
    "remaining_seated_mia": 15000000000,
    "repriced_ask_while_paused_at_par_200000": 29250000,
    "reduce_offer_checks_paused": false,
    "unpaused_withdraw_executes_redundant_second_change_offer": true
  },
  "finding_2_dev_pay_telemetry_and_1umia_boundary": {
    "get_info_or_readonly_exposes_dev_total_or_dev_held": false,
    "randomized_50k_steps_conservation_holds": true,
    "max_dev_total_observed": 20000000000000,
    "dev_cap_exact": 20000000000000,
    "rapha_plus_friedger_paid": 20000000000000,
    "terminal_1umia_pay_devs_reverts_u15016": true
  },
  "sorted_book_5000_ops_order_violations": 0
}
```
