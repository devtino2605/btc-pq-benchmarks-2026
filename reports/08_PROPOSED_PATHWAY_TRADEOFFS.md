# Post-Quantum Pathway Proposal — Case `tradeoffs`: Decoupled Two-Stage `4M -> Conditional 8M WU` Pre-CRQC Activation

- **Signed Pathways Leads (`case_id: tradeoffs`, handle `turbo-swan`, signer `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3`)**:
  - **Primary Proposal & On-Spend Timing Lead**: `lead_0mxs0rcfn77c2ebe60d9a726a` (`https://pathwaysbtc.com/api/leads/lead_0mxs0rcfn77c2ebe60d9a726a`, SHA-256 `8babff80e2c6fe22b218055ca2b7bbd21c00382c6cb0611cc7ed69af298ac464`)
  - **Companion SHRINCS Block-Weight vs Interval Lead**: `lead_0mxrz1vpa7743ffe7f6d05d38` (`https://pathwaysbtc.com/api/leads/lead_0mxrz1vpa7743ffe7f6d05d38`)
- **Companion Public Benchmark Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

---

## Section A: The Proposal as Nine Granular Decisions (`case_id: tradeoffs`)

1. **D1 — Sourced CRQC Threat Horizon & Threat-Model Switch (`2034–2042` Baseline, `2031–2033` Tail; On-Spend Mandatory)**:
   - Anchor planning to two peer-reviewed 2026 bounds: (i) single-machine fast-clock superconducting ECDLP (`1,457` logical qubits, `39M` Toffolis, `292 s` post-key = `61.47%` 1-block theft; Babbush et al., *PRX Quantum* 7, 031001 / `arXiv:2603.28846`; Häner et al., `arXiv:2609.05625`), and (ii) primed fleets (`13` quantum-networked or `37` classically-networked machines, `20.95 s` single-WPA post-key = **`96.56%` `k=1` / `99.94%` `k=2`** Bitcoin mempool theft; Khattar et al., `arXiv:2612.13694`). Against Google Willow (`105` physical qubits, `1` `d=7` logical qubit), reaching `53,909` logical / `81M–140M` physical qubits across `37` cryostats sets a realistic **`2034–2042`** baseline and a **`2031–2033`** early-breakthrough stress target (if qLDPC + magic-state cultivation cut physical overhead `10x`).
2. **D2 — Activation Path & Calendar Duration (`612–665` Days, Speedy-Trial / BIP-9 with Non-Confiscatory Scope -> Q4 2028 Activation)**:
   - Starting from the Corallo 9-developer joint statement's **January 31, 2027** draft target (`https://x.com/TheBlueMatt/status/2128598941738709310`), historical non-confiscatory consensus upgrades took **`612` days** (SegWit BIP-141: `2015-12-21` to `2017-08-24`) and **`665` days** (Taproot BIP-340/341/342: `2020-01-19` to `2021-11-14`). Keeping Stage 1 strictly additive (zero forced coin freezes, zero Tripwire confiscation) hits activation between **`2028-10-04` (SegWit pace)** and **`2028-11-26` (Taproot pace)**.
3. **D3 — Stage-1 Bundled Scope (`BIP-360 P2MR` + Spend-Time Hash-Based Verifier at Existing `4,000,000 WU` & `10-Min` Intervals)**:
   - Ship keyless `P2MR` (`bc1z`) **together** with a spend-time hash-based PQ verifier (`SHRINCS` stateless-default + NIST `FIPS 205` `SLH-DSA-SHA2-128s` fallback leaf, raising `0xC2` `MAX_STACK_ELEMENT_SIZE` to `8,000 B` so `7,856 B` `SLH-DSA-128s` fits cleanly) at today's `4M WU` limit and `600 s` block interval. Do **not** ship `P2MR` alone (`arXiv:2612.13694` makes ECC-only `P2MR` `96.56%` vulnerable on spend) and do **not** shorten block intervals (our `lead_0mxrz1vpa7743ffe7f6d05d38` + `berry-creative` `lead_0mxpkcb9jd1a5b0b5bdb7b47a` show `1-min` blocks raise stale rate `10x` from `0.15%` to `1.48%`, break `144`-block pruned-peer serving after `2.4 h`, hard-fork `BIP-65/68` block-height locks, and still leave `21 s` on-spend attacks at `70.47%` `k=1` / `95.13%` `k=2`).
4. **D4 — Pre-Activation Hardware-Wallet & Ecosystem Qualification (`90-Day` Parallel Track Ahead of Lock-In)**:
   - Move descriptor standardization (encoding `SHRINCS` 2-byte tree shape/depth in BIP-388 descriptors to close the `319`-shape seed-restore gap in `lead_0mxov87om98a5ccf7948591f6`), hash-based HWW firmware signing (`lead_0mxcgdfmt3350e30a95415a68`), and PQ device genuine attestation (`lead_0mxg02vyfae04b15d802922f3`, modeled on Trezor Safe 7's `ML-DSA-44` root) **ahead** of miner lock-in (`lead_0mxpvl40v4ae22d6c650409ee`).
5. **D5 — Component Engineering Effort Budget (`~38–52` Core/Library Engineer-Months + `~24` Ecosystem Months, Parallelized Across `18` Calendar Months)**:
   - Bitcoin Core `P2MR` + `0xC2` interpreter + SHA-256 midstate cache + P2P test vectors (`14–18` eng-mo); cryptographic C/Rust verifier + constant-time Wycheproof/FIPS-205 differential fuzzing (`10–14` eng-mo); descriptors/PSBTv2/Miniscript (`6–8` eng-mo); 4 major HWW firmwares + coordinator integration (`8–12` eng-mo).
6. **D6 — Voluntary Pre-CRQC Migration Window (`2028-11 -> 2030-08`, Value-Ordered + Same-Key Consolidated)**:
   - At `25%` block share (`~1M WU/block`), `90%` of BTC value (`~956,830` UTXOs) migrates in **`4.51` days** unbatched, and all `100.37M` exposed UTXOs consolidated across `16.74M` keys (`lead_0mxctrra5a2b44be8f8b763c1`) complete in **`252.2` days** (`2029-11-04` including a `90`-day wallet rollout lag), finishing **before `2030`** without consensus rate-limits.
7. **D7 — Conditional Stage-2 Capacity Step (`Bounded 8M WU` + `80,000` Sigop Cap + Mandatory SHA-256 Midstate Caching)**:
   - Triggered as a separate soft fork (`net.h` `MAX_PROTOCOL_MESSAGE_LENGTH` bumped `4 MB -> 8 MB`) **only after** PQ inputs exceed `40%` of block weight. Keeps worst-case block validation bounded to `<= 2.8–4.3 s` (`lead_0mxrz1vpa7743ffe7f6d05d38`) while doubling stateless `SHRINCS` capacity (`623 -> 1,246 tx/block`) and stateful `SHRINCS` (`3,366 -> 6,733 tx/block`, matching today's `6,492` `P2TR` throughput) at `+275 GB/yr` archival growth (`550 GB/yr` total) and zero pruned-peer cutoff penalty (`lead_0mxpkibx6f3e874804952f49d`).
8. **D8 — What Our Pathway Gives Up in Security & Decentralization (Explicit Accounting)**:
   - *At Stage 1 (`4M WU`)*: Gives up `48.1%` (stateful `SHRINCS`) to `90.4%` (stateless `SHRINCS`) / `92.7%` (`SLH-DSA-128s`) of per-block transaction count for post-migration spends, raising feerates and pricing out sub-`10,000 sat` UTXOs on L1. *At Stage 2 (`8M WU`)*: Doubles archival bandwidth/disk (`275 -> 550 GB/yr`, `~2.16 GB` minimum `288`-block prune floor) and requires portable/non-SHA-NI CPUs to validate up to `~1.3–3.2 s` per worst-case block. *By decoupling freezes*: Leaves abandoned `~1.72M BTC` in `P2PK` (`~1.1M` Satoshi-era) spendable by a future CRQC unless a separate legacy soft fork activates later.
9. **D9 — Separate Evidence-Gated Legacy Backstop (`Stage 3`, Triggered Only by Public Physical/Logical Qubit Milestones)**:
   - Draft and test `Hourglass V2` (`1` P2PK input/block) + `BIP-361 Phase B` `2`-step PQ commit-reveal rescue offline now, activating only if multi-logical-qubit Toffoli demonstrations cross `>= 100` fault-tolerant logical qubits at `p_L <= 10^-6`.

---

## Section B: Interactions With the Other Four Cases, Corallo-Group Plan, and Muneeb Ali's Estimates

- **Interaction with `signatures`**: Requires `signatures` to fix `CHECKSIGMUX` `0xC2` double `hash_type` stripping (`lead_0mxryegfd4e11fceb37b692e0`), enforce minimal WOTS+C grinding counters (`lead_0mxphsu0p23db9a2ed432aadd`), raise the `0xC2` element cap from `6,000 B` to `8,000 B` (admitting NIST Category-1 `SLH-DSA-128s` `7,856 B` alongside `SHRINCS`), and **drop `P-521`** (`29,136` distinct sigs/block = `77.19 s` OpenSSL 1-core DoS + zero quantum security).
- **Interaction with `migration`**: Enables cheap classical `Gen-1` consolidation (`169.5 vB` unbatched / `~60–73 vB` batched) during `2028-11..2029-11` while classical mempool spends are safe, avoiding `2x` commit-reveal overhead and rejecting Muneeb Ali's `2.3–3.1 GB` one-block hard fork (`mxc0ul21e3724b66625c`).
- **Interaction with `legacy`**: Rules out bundling `BIP-361 Phase B` freezes or Delving `t/3338`'s mandatory `Tripwire` into Stage 1 (saving `12–24` months of political/consensus delay), while requiring `legacy` rescue tools (`PACT` / Phase C seed proofs) to target Stage-1 `P2MR` scripts.
- **Interaction with `no-fork`**: Uses `OpalJaguar` fresh-hash hygiene (`lead_0mxao3on320f73ff5c54f6c10`) and secret `xpubs` (`lead_0mxatnetrc9eeefab398a1c8d`) during `2026–2028` to halt growth of the `~6.96M BTC` at-rest set, while sunsetting `PQSB-segwit` (`1,139 vB`, non-portable to `P2MR`) once Stage 1 activates.
- **Comparison with Corallo-Group (`2026-12-03`) & Muneeb Ali (`2026-10-08`)**: Adopts the Corallo group's `2027-01-31` draft schedule and `P2MR + hash-based tapscript` core, while removing `t/3338`'s `P-521` + `Tripwire` complexity; treats Ali's `2+2`-year clock as an achievable stress target (`1.82` yr Taproot-pace activation + `0.94` yr `25%`-lane exposed-key sweep = **`2.76` years total by Nov 2029**) and refines Ali's `~10%` capacity figure (`14.23%` for `ML-DSA-44`, `9.60%` for stateless `SHRINCS`, `51.85%` for stateful `SHRINCS`, restored to `103.7%` stateful / `19.2%` stateless under Stage-2 `8M WU`).
- **Pivot Decision if Another Case Forces a Trade-Off**: If `signatures` disqualifies `SHRINCS` stateful signing on self-custody wallets (as `@sipa` warns in `t/3338` Post #225) *and* `migration`/commercial volume saturates `4M WU` (`>= 623` stateless tx/block), **we would advance `D7` (bounded `8M WU` + `80k`-sigop cap + Bram Cohen `BGS-CC` `3,605 B` stateless parameter set = `1,884 tx/block`) into Stage 1B immediately after activation**.

---

## Section C: What Argues Against Our Proposal (With Sources)

1. **Wallet inertia without a protocol forcing function (`Specter1`, Delving `t/3559` Post #9)**: Taproot remains `<10%` of spent inputs five years after activation (`2021–2026`); dropping the `Tripwire` from Stage 1 risks wallets keeping cheap `secp256k1` (`154 vB`) as default until a sudden break leaves millions of UTXOs unmigrated (`https://delvingbitcoin.org/t/hashcover-safeguard-ecc-break-with-mimimal-change/3559/9`).
2. **Covert or early CRQC before Q4 2028 (`Presidio Rapid Response Playbook`, April 2026)**: Breakthroughs in quantum error correction may remain classified (`https://github.com/presidiobtc/bitcoin-quantum`, Section *"Rapid Response Playbook"*); if an on-spend fleet arrives before `2029`, voluntary classical migration fails in flight (`96.56%` theft, `arXiv:2612.13694`) and emergency `2`-step commit-reveal soft-freeze (`BIP-361`) would be needed immediately.
3. **Market overhang from unthrottled Satoshi-era `P2PK` coins (`1.72M BTC`, BIP-361 & Hourglass V2)**: Postponing `P2PK` sunset/throttling (`D8/D9`) leaves `~1.72M BTC` exposed to instant liquid supply shock if a CRQC arrives before Stage 3 reaches consensus (`https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki`).
4. **Portable CPU validation & ossification resistance against `8M WU` (`D7`)**: Our own `lead_0mxrz1vpa7743ffe7f6d05d38` and three independent verified Leads (`lead_0mxpkibx6f3e874804952f49d`, `lead_0mxpkczx7a94be200a72e9b07`) show `SHRINCS` without SHA-NI/midstate caching is only `2.6x–4.4x` cheaper per byte than Schnorr, and any `MAX_BLOCK_WEIGHT` increase faces deep social consensus friction in Bitcoin.

## Raw Simulation Data (`results/pathways_5case_and_tradeoffs_results.json`)
```json
{
  "generated_at_utc": "2026-12-17T20:38:50Z",
  "scheme_throughput_table_4m_wu": {
    "P2TR_keypath_BIP340_today": {
      "wu": 616,
      "vbytes": 154.0,
      "max_tx_4m": 6492,
      "capacity_retention_pct": 100.0
    },
    "BIP360_P2MR_secp256k1_leaf": {
      "base_bytes": 137,
      "per_in_witness_bytes": 136,
      "total_wu": 686,
      "vbytes": 171.5,
      "max_tx_per_4m_block": 5829,
      "capacity_retention_pct": 89.79
    },
    "BIP360_P2MR_SHRINCS_stateful_548B": {
      "base_bytes": 137,
      "per_in_witness_bytes": 638,
      "total_wu": 1188,
      "vbytes": 297.0,
      "max_tx_per_4m_block": 3366,
      "capacity_retention_pct": 51.85
    },
    "BIP360_P2MR_ML_DSA_44_2420B": {
      "base_bytes": 137,
      "per_in_witness_bytes": 3778,
      "total_wu": 4328,
      "vbytes": 1082.0,
      "max_tx_per_4m_block": 924,
      "capacity_retention_pct": 14.23
    },
    "BIP360_P2MR_BGS_CC_stateless_3605B": {
      "base_bytes": 137,
      "per_in_witness_bytes": 3695,
      "total_wu": 4245,
      "vbytes": 1061.25,
      "max_tx_per_4m_block": 942,
      "capacity_retention_pct": 14.51
    },
    "BIP360_P2MR_SHRINCS_stateless_5777B": {
      "base_bytes": 137,
      "per_in_witness_bytes": 5867,
      "total_wu": 6417,
      "vbytes": 1604.25,
      "max_tx_per_4m_block": 623,
      "capacity_retention_pct": 9.6
    },
    "BIP360_P2MR_SLH_DSA_128s_7856B": {
      "base_bytes": 137,
      "per_in_witness_bytes": 7930,
      "total_wu": 8480,
      "vbytes": 2120.0,
      "max_tx_per_4m_block": 471,
      "capacity_retention_pct": 7.26
    },
    "NoFork_PQSB_P2WSH_bridge": {
      "wu": 4556,
      "vbytes": 1139.0,
      "max_tx_4m": 877,
      "capacity_retention_pct": 13.51
    }
  },
  "activation_and_migration_timelines": {
    "speedy_consensus_12mo": {
      "bip_draft_date": "2027-01-31",
      "activation_days": 365,
      "activation_date": "2028-01-31",
      "hww_ecosystem_readiness_lag_days": 90,
      "exposed_16_7M_keys_25pct_share_done": "2029-01-08",
      "full_utxo_unbatched_25pct_share_done": "2030-07-26",
      "finishes_exposed_before_2030_cnsa": true,
      "finishes_exposed_before_ali_oct2030": true
    },
    "segwit_pace_612d": {
      "bip_draft_date": "2027-01-31",
      "activation_days": 612,
      "activation_date": "2028-10-04",
      "hww_ecosystem_readiness_lag_days": 90,
      "exposed_16_7M_keys_25pct_share_done": "2029-09-12",
      "full_utxo_unbatched_25pct_share_done": "2031-03-30",
      "finishes_exposed_before_2030_cnsa": true,
      "finishes_exposed_before_ali_oct2030": true
    },
    "taproot_pace_665d": {
      "bip_draft_date": "2027-01-31",
      "activation_days": 665,
      "activation_date": "2028-11-26",
      "hww_ecosystem_readiness_lag_days": 90,
      "exposed_16_7M_keys_25pct_share_done": "2029-11-04",
      "full_utxo_unbatched_25pct_share_done": "2031-05-22",
      "finishes_exposed_before_2030_cnsa": true,
      "finishes_exposed_before_ali_oct2030": true
    },
    "contentious_tripwire_freeze_1095d": {
      "bip_draft_date": "2027-01-31",
      "activation_days": 1095,
      "activation_date": "2030-01-30",
      "hww_ecosystem_readiness_lag_days": 90,
      "exposed_16_7M_keys_25pct_share_done": "2031-01-07",
      "full_utxo_unbatched_25pct_share_done": "2032-07-25",
      "finishes_exposed_before_2030_cnsa": false,
      "finishes_exposed_before_ali_oct2030": false
    }
  },
  "ten_pairwise_case_interactions": [
    {
      "pair": "signatures <-> migration",
      "relation": "DEPENDS_ON & CONFLICTS_ON_STEADY_STATE_CAPACITY",
      "quant_metric": "Gen-1 EC->P2MR sweep is scheme-independent (678 WU unbatched / ~292 WU batched), but Gen-2 PQ spending cuts 4M-WU throughput to 49.4% (SHRINCS stateful 548B, 3,204 tx/blk), 13.7% (ML-DSA-44, 886 tx/blk), 9.6% (SHRINCS stateless 5,777B, 623 tx/blk), or 7.2% (SLH-DSA-128s, 469 tx/blk), crowding out ongoing migration blocks."
    },
    {
      "pair": "signatures <-> legacy",
      "relation": "DEPENDS_ON",
      "quant_metric": "BIP-361 Phase A (disallow new vulnerable outputs) and Phase C (zk-STARK BIP-39/BIP-32 seed-phrase rescue) cannot activate until consensus defines a canonical quantum-safe destination output & PQ verifier (e.g., BIP-360 P2MR + SHRINCS/SLH-DSA), and SLH-DSA-128s exceeds CHECKSIGMUX's 6,000B stack cap (7,856B) without raising MAX_STACK_ELEMENT_SIZE."
    },
    {
      "pair": "signatures <-> no-fork",
      "relation": "CONFLICTS_ON_SCRIPT_PORTABILITY",
      "quant_metric": "Mainnet PQSB-segwit (1,060-1,182 vB in P2WSH, ~59-88b Grover security) relies on variable-length DER ECDSA grinding and cannot execute inside BIP-342/P2MR tapscript leaves (which enforce 64/65B Schnorr), making PQSB a non-portable vault stopgap that requires a second on-chain spend into P2MR."
    },
    {
      "pair": "signatures <-> tradeoffs",
      "relation": "DEPENDS_ON & CONFLICTS_ON_REVIEW_VS_SIZE",
      "quant_metric": "NIST FIPS 204 ML-DSA-44 (Category 2, 13.7% capacity) introduces lattice hardness assumptions, FIPS 205 SLH-DSA-128s (Category 1, 7,856B) cuts capacity to 7.2%, while BIP-363 SHRINCS (548B-5,777B, 2^58 WIP proof conjecture, 319 FXMSS tree shapes missing from BIP-39 seeds) trades standardization and hardware-wallet state safety for 49.4% stateful capacity."
    },
    {
      "pair": "migration <-> legacy",
      "relation": "CONFLICTS_ON_DEADLINE_AND_THROTTLE_RATE",
      "quant_metric": "BIP-361's 3+2-year freeze deadline conflicts with unbatched tail migration (173.2M UTXOs = 815.6 days at 25% block share; 85.1M UTXOs <1,000 sats become uneconomical above 15 sat/vB), while Hourglass V2's 1-P2PK-input/block cap forces >=43,000 blocks (~299 days) just to drain the ~43k P2PK UTXOs (~1.72M BTC)."
    },
    {
      "pair": "migration <-> no-fork",
      "relation": "DEPENDS_ON",
      "quant_metric": "Pre-fork hash-only hygiene (fresh P2WPKH, zero address reuse, migrating 198,106 BTC out of P2TR and ~4.99M BTC out of reused addresses) shrinks the immediately exposed at-rest set (~6.96M BTC), but every pre-P2MR consolidation tx consumes classical block space twice (once pre-fork into P2WPKH, once post-fork into P2MR)."
    },
    {
      "pair": "migration <-> tradeoffs",
      "relation": "DEPENDS_ON (MOST_BINDING_CRITICAL_PATH)",
      "quant_metric": "Under arXiv:2612.13694 (21s post-key recovery across 13 quantum- or 37 classically-networked primed machines, 96.56% k=1 / 99.94% k=2 theft), all 13.00M hash-hidden BTC become vulnerable in flight; thus EC->P2MR migration MUST finish before on-spend CRQC arrival, or else require 2-tx commit-reveal (~2x chain load)."
    },
    {
      "pair": "legacy <-> no-fork",
      "relation": "CONFLICTS_UNDER_BIP361_PHASE_A_B",
      "quant_metric": "BIP-361 Phase A bans creating new non-PQ outputs (halting new P2WSH PQSB locks and P2WPKH hash-hygiene receives), and Phase B invalidates classical ECDSA/Schnorr witnesses unless wrapped in a PQ rescue proof, stranding any unspent PQSB P2WSH vault not migrated beforehand."
    },
    {
      "pair": "legacy <-> tradeoffs",
      "relation": "CONFLICTS_ON_CONSENSUS_ACTIVATION_DELAY",
      "quant_metric": "Bundling non-opt-in ECC freezes/Tripwires (BIP-361 Phase B or Delving t/3338 Tripwire affecting ~1.72M P2PK BTC incl. ~1.1M Satoshi-era coins) risks stretching activation from Taproot's 665 days to >=1,095 days (pushing completion past 2030-2031), whereas separating legacy sunset from P2MR+PQ activation unblocks voluntary migration."
    },
    {
      "pair": "no-fork <-> tradeoffs",
      "relation": "DEPENDS_ON_THREAT_MODEL_REGIME",
      "quant_metric": "No-fork hash hiding (OpalJaguar lead_0mxao3on320f73ff5c54f6c10) and secret xpubs (lead_0mxatnetrc9eeefab398a1c8d) buy zero-consensus-delay protection against at-rest/classical breaks today, but drop from ~100% protection to 3.44% survival (96.56% theft) the day a 21s on-spend fleet comes online."
    }
  ]
}
```
