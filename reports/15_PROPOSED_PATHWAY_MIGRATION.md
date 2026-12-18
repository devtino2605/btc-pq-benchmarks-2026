# Post-Quantum Pathway Proposal — Case `migration`: Two-Epoch Exposure-Ordered Key-Consolidated Sweep Into `BIP-360 P2MR`

- **Live Signed Pathways Lead (`case_id: migration`, handle `turbo-swan`, signer `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3`)**:
  - **Lead ID**: `lead_0mxs2mypd2a7ad643662d15a1` (`https://pathwaysbtc.com/api/leads/lead_0mxs2mypd2a7ad643662d15a1`, SHA-256 `ea864c0424bd027503ed890692a652c7ef1192bb9179d4499d186972c2a385c2`)
  - **Companion Signed Capacity & On-Spend Leads**: `lead_0mxrz1vpa7743ffe7f6d05d38` (`tradeoffs` — SHRINCS blocks vs intervals), `lead_0mxs0rcfn77c2ebe60d9a726a` (`tradeoffs` — `arXiv:2612.13694` on-spend timing), `lead_0mxs1cl58e619ac9d702dbdf5` (`hashcover` — crowding-out & dust cutoffs)
- **Public Verification Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

---

## Core Thesis: Hop-1 Migration Is Cheap (Classical EC); Hop-2 Post-Migration Living Is the Bill

A common error in secondary migration commentary is pricing the migration sweep using `2,420–7,856 B` post-quantum signatures. In reality, **Hop 1 (moving legacy outputs into `BIP-360 P2MR` `OP_2 <32B>`, `43 B = 172 WU` output)** spends the *existing* `secp256k1` locking script (`68.5–169.5 vB/input`), whereas **Hop 2 (future spends *out* of `P2MR`)** pays the PQ witness weight (`297.0 vB` stateful `SHRINCS`, `1,061.25 vB` `BGS-CC`, `1,082.0 vB` `ML-DSA-44`, `1,604.25 vB` stateless `SHRINCS`, `2,120.0 vB` `SLH-DSA-128s`). Consequently, pre-CRQC migration is **coordination-bound, not block-space-bound**, and consolidating same-key UTXOs during Hop 1 slashes the Hop-2 post-quantum bill **`6.0x`**.

---

## Section A: Nine Granular Decisions (`D1–D9` for `case_id: migration`)

1. **D1 — Target Output Cohorts & Who Must Move First (Four Dated Tiers, Dec 2026 UTXO Census `blk 975,019–979,166`)**:
   - **Tier 1 (Immediate Priority — Exposed High-Value & Custodians)**: `952,109` outputs holding **`90.0%` of BTC supply (`17.96M BTC`)**, including `~365,600` key-exposed outputs (`~6.21M BTC` in active `P2PK`, `P2TR` key-path, and reused custodial cold wallets).
   - **Tier 2 (`98.0%` Value Sweep)**: `7,108,293` outputs (`19.56M BTC`; `5,267,653` outputs `>= 0.01 BTC` at `97.75%`).
   - **Tier 3 (Full Exposed-Key Set — Mandatory Pre-CRQC Target)**: **`100,367,587` key-exposed outputs across `16,738,135` distinct public keys (`7,163,412 BTC`)** — grouped 1-tx-per-key (`6.00` inputs/tx average) into `16,738,135` `P2MR` outputs.
   - **Tier 4 (Unexposed Hash-Hidden Tail — Opportunistic / Post-Tier-3)**: Remaining `~65.0M` unexposed single-use `P2PKH`/`P2WPKH`/`P2WSH` outputs (`~12.80M BTC` in top cohorts + `158.3M` sub-`0.01 BTC` tail holding `~399,200 BTC`), which are safe at rest (`160/256`-bit hash) and only need `P2MR` before an *on-spend* `20.95 s` CRQC (`arXiv:2612.13694`) arrives.
2. **D2 — Exact `vbytes` Per Spend (Hop-1 Classical Sweep vs Hop-2 Post-Quantum `P2MR` Spend)**:
   - **Hop-1 Classical Sweep into `P2MR` (`OP_2 <32B>`)**:
     - Value-weighted `1-in/1-out`: **`169.50 vB` (`678.1 WU`)**; `10-in/1-out` mixed batch: **`121.38 vB/input` (`485.5 WU/in`)**; `10-in/1-out` native `P2WPKH`: **`73.35 vB/input` (`293.4 WU/in`)**; `100-in/1-out` custodian `P2WPKH` sweep: **`68.53 vB/input` (`274.1 WU/in`)**.
   - **Hop-2 `1-in/2-out` Depth-1 `P2MR` Spend Under Candidate PQ Schemes (`0xC2` leaf)**:
     - `SHRINCS` stateful (`q=0`, `548 B` sig / `48 B` pk): **`297.00 vB` (`1,188 WU`)** -> `3,366 tx/blk` (`51.85%` of `6,492` `P2TR`).
     - Bram Cohen `8x` Ring (`2,561 B` / `48 B`): **`800.25 vB` (`3,201 WU`)** -> `1,249 tx/blk` (`19.24%`).
     - `BGS-CC` stateless (`3,605 B` / `48 B`): **`1,061.25 vB` (`4,245 WU`)** -> `942 tx/blk` (`14.51%`).
     - `FIPS 204 ML-DSA-44` (`2,420 B` / `1,312 B`): **`1,082.00 vB` (`4,328 WU`)** -> `924 tx/blk` (`14.23%`).
     - `SHRINCS` stateless (`5,777 B` / `48 B`): **`1,604.25 vB` (`6,417 WU`)** -> `623 tx/blk` (`9.60%`).
     - `FIPS 205 SLH-DSA-SHA2-128s` (`7,856 B` / `32 B`): **`2,120.00 vB` (`8,480 WU`)** -> `471 tx/blk` (`7.26%`).
3. **D3 — Exact Blocks & Days Needed at Today's `4,000,000 WU` Capacity (`100%`, `25%`, `10%` Block Share)**:
   - **Tier 1 (`90%` value, `952,109` UTXOs)**: `161.4` blks (`1.12 d` @ `100%`, **`4.48 d` @ `25%`**, `11.21 d` @ `10%`) unbatched; **`115.6` blks (`0.80 d` @ `100%`, `3.21 d` @ `25%`)** `10:1` batched.
   - **Tier 2 (`98%` value, `7,108,293` UTXOs)**: `1,205.3` blks (`8.37 d` @ `100%`, **`33.48 d` @ `25%`**) unbatched; **`863.0` blks (`5.99 d` @ `100%`, `23.97 d` @ `25%`)** `10:1` batched.
   - **Tier 3 (All `100.37M` exposed outputs consolidated by key into `16.74M` txs = `37.91 GWU` / `9.477 GvB`)**: **`9,476.6` full blocks = `65.81 d` @ `100%`, `263.24 d` (`8.6 mo`) @ `25%`, or `658.1 d` (`1.80 yr`) @ `10%` block share** — completing comfortably inside Ali's `2`-year migration phase at just a `10–25%` background lane!
   - **Full `165.4M` UTXO set**: `23,735` blks (`164.8 d` @ `100%`, `659.3 d` @ `25%`) `1:1`, or `12,843` blks (`89.2 d` @ `100%`, `356.8 d` @ `25%`) `10:1` batched.
4. **D4 — Mandatory Same-Key Consolidation Rule (6x Hop-2 Capacity Multiplier)**:
   - Wallets MUST sweep all UTXOs sharing a reused public key in **one multi-input Hop-1 transaction** into a single `P2MR` output (with Chaumian CoinJoin / PayJoin option where privacy requires splitting). Skipping `6:1` consolidation bloats future Hop-2 stateless `SHRINCS` spends from `16.74M * 1,604.25 vB = 26.85 GvB` (`186 d` full blocks) to `100.37M * 1,604.25 vB = 161.0 GvB` (`1,118 d` full blocks!).
5. **D5 — Aggregate Fee Impact & Economic Dust Stranding Policy**:
   - Sweeping all `100.37M` exposed UTXOs (`9.477 GvB` key-consolidated) costs **`473.83 BTC` @ `5 sat/vB`**, **`2,369.15 BTC` @ `25 sat/vB`**, or **`4,738.30 BTC` @ `50 sat/vB`**.
   - **Uneconomical Dust Tail**: A `68 vB` `P2WPKH` / `148 vB` `P2PKH` input is uneconomical below `340 / 740 sats` @ `5 sat/vB`, **`1,700 / 3,700 sats` @ `25 sat/vB`**, and **`3,400 / 7,400 sats` @ `50 sat/vB`**. Rather than pretending `~80M+` sub-`1,000 sat` UTXOs will pay L1 fees, wallets leave sub-cutoff dust for `<2 sat/vB` weekend mempool troughs or future UTREEXO/ZK batch accumulator rescue.
6. **D6 — Ordering & Custodial SLA (`Exposure-Density Priority`: `Risk_Class x BTC_Value / Input_vBytes`)**:
   - Order: (1) Active `P2PK` & `P2TR` key-path `>= 1 BTC` (ETFs, exchanges, treasuries via `100:1` weekend batches, Days `1–30`); (2) High-value reused `P2PKH`/`P2WPKH`/`P2SH` `>= 0.01 BTC` (Days `31–120`); (3) Retail reused & active hash-hidden wallets via auto-change-to-`P2MR` (Months `4–18`).
7. **D7 — Soft-Fork Miner Coordination (Rejecting Ali's One-Block `3.71 GB` Hard Fork; Off-Peak Mempool Lanes)**:
   - Reject Muneeb Ali's Dec 4–5 one-block `3.711 GB` (`10.17 GWU`) hard-fork proposal (`32.95%` `BIP-152` `shorttxid` collision, `633.1 s` validation = `65.19%` chain-split risk, saving only `8.5–12.6` days vs normal blocks in `lead_0mxs2mypd2a7ad643662d15a1`). Instead, coordinate non-consensus wallet fee- ceilings (`2–5 sat/vB` background RBF-enabled consolidation bids) so miners naturally pack unused weekend/off-peak `4M WU` block weight without crowding urgent payments.
8. **D8 — Conditional Stage-2 Capacity Measure (`Bounded 8,000,000 WU` + `80,000` Sigop Cap + SHA-256 Midstate Cache)**:
   - **Zero capacity change is needed for Hop-1 migration** (`4M WU` finishes Tier 3 in `8.6` months @ `25%`). However, once Hop-2 post-quantum inputs exceed **`40%` of rolling 2,016-block weight** (`>= 250` stateless `SHRINCS` tx/blk crowding commercial traffic, `lead_0mxs1cl58e619ac9d702dbdf5`), activate a separate bounded **`8M WU` soft/P2P upgrade** (`net.h` `4 MB -> 8 MB`), restoring stateful `SHRINCS` to `6,733 tx/blk` (`103.7%` of today's `P2TR`) and `BGS-CC` stateless to `1,884 tx/blk` (`29.0%`) while keeping worst-case validation `<= 2.8–4.3 s` (`lead_0mxrz1vpa7743ffe7f6d05d38`).
9. **D9 — Post-Window `BIP-361 Phase A` Send-Deprecation Backstop (`Activation + 24 Months`)**:
   - After `24` months of voluntary `P2MR` availability (matching Ali's `2`-year migration clock), deprecate *new* sends to legacy EC address types (`BIP-361 Phase A`) if QEC milestones warrant, preventing backsliding into cheap `154 vB` `secp256k1` spends.

---

## Section B: Interactions With the Other Four Cases, Corallo-Group Plan & Muneeb Ali's Estimates

- **`signatures`**: Requires `P2MR` (`OP_2 <32B>`) and `SHRINCS` + `BGS-CC` (`3,605 B`) / `SLH-DSA-128s` (`7,856 B`); rules out `ML-DSA-44` (`1,082 vB`) or stateless-only `SLH-DSA-128s` (`2,120 vB`, `471 tx/blk`) running indefinitely at `4M WU` without triggering `D8` (`8M WU`).
- **`legacy`**: Offloads `44,875` dormant `P2PK` UTXOs (`1.71M BTC`) to `legacy`'s `6`-block epoch throttle (`14_PROPOSED_PATHWAY_LEGACY.md`), keeping Hop-1 focused on active owners; requires `BIP-361 Phase C` ZK rescue for unmigrated Class I tail.
- **`no-fork`**: Leverages `no-fork` `100:1` consolidation (`68.53 vB/in`) *today* (`2026–2028`) so custodians pre-batch `100.37M` UTXOs down to `<17M` before `P2MR` even activates!
- **`tradeoffs`**: Matches the Corallo 9-developer group's Jan 2027 draft -> Q4 2028 Taproot-pace activation (`https://x.com/TheBlueMatt/status/2128598941738709310`), completes Tier-3 exposed-key migration in **`8.6` months @ `25%` (`2029-08`)** — beating Muneeb Ali's `2+2`-year (`4`-year) Token2049 deadline (`https://cryptobriefing.com/muneeb-ali-bitcoin-post-quantum-timeline/`) by `>14` months — and refines Ali's `~10%` capacity estimate (`100%` during Hop-1 EC sweeps; `51.85%` stateful `SHRINCS`, `14.51%` `BGS-CC`, `14.23%` `ML-DSA-44`, `9.60%` stateless `SHRINCS` in Hop-2).
- **Item We Would Change If Another Case Forces a Trade-Off**: If `tradeoffs` rejects `D8` (`8M WU` block-weight doubling) permanently due to archival-node ossification, **we would amend `D2/D8` to require `BGS-CC` (`3,605 B`, `942 tx/blk`) or stateful `SHRINCS` (`297 vB`) + L2 Lightning/Ark payment factories for sub-`100,000 sat` transfers, since `4M WU` stateless `SHRINCS` (`623 tx/blk`) prices out retail L1 spends**.

---

## Section C: What Argues Against This Pathway (With Sources)

1. **Privacy destruction from `D4` same-key/custodial batching (`BIP-360` / CoinJoin literature)**: Consolidating UTXOs under `2–5 sat/vB` windows links ownership clusters on-chain unless paired with PayJoin/CoinJoin (`https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki`).
2. **Free-rider wallet inertia without an immediate fee discount or sunset (`Delving t/3559` Post #9)**: Post-migration `P2MR + SHRINCS` spends cost `1.93x–10.4x` more vbytes than `154 vB` `P2TR`, creating a perverse economic incentive to delay migrating until the last moment (`https://delvingbitcoin.org/t/hashcover-safeguard-ecc-break-with-mimimal-change/3559/9`).
3. **Sudden pre-2029 on-spend CRQC breaks Hop-1 classical sweeps (`arXiv:2612.13694`)**: Our whole cheap-Hop-1 thesis depends on migrating *before* a `20.95 s` primed quantum fleet exists; once live in the mempool, classical Hop-1 sweeps suffer `96.57%` (`k=1`) theft (`https://arxiv.org/abs/2612.13694`).

## Raw Simulation Data (`results/wave7_positions_migration_signatures_results.json`)

```json
{
  "generated_at_utc": "2026-12-18T01:47:41.154239+00:00",
  "hop2_p2mr_scheme_throughput_4m_wu": {
    "SHRINCS_stateful_q0_548B": {
      "sig_bytes": 548,
      "pk_bytes": 48,
      "merkle_depth": 1,
      "wu": 1188,
      "vbytes": 297.0,
      "max_tx_per_4m_block": 3366,
      "pct_of_p2tr_6492_tx": 51.85,
      "raw_sig_ratio_vs_64B_schnorr_pct": 11.68
    },
    "Cohen_Ring_8x_2561B": {
      "sig_bytes": 2561,
      "pk_bytes": 48,
      "merkle_depth": 1,
      "wu": 3201,
      "vbytes": 800.25,
      "max_tx_per_4m_block": 1249,
      "pct_of_p2tr_6492_tx": 19.24,
      "raw_sig_ratio_vs_64B_schnorr_pct": 2.5
    },
    "ML_DSA_44_FIPS204_2420B": {
      "sig_bytes": 2420,
      "pk_bytes": 1312,
      "merkle_depth": 1,
      "wu": 4328,
      "vbytes": 1082.0,
      "max_tx_per_4m_block": 924,
      "pct_of_p2tr_6492_tx": 14.23,
      "raw_sig_ratio_vs_64B_schnorr_pct": 2.64
    },
    "BGS_CC_stateless_3605B": {
      "sig_bytes": 3605,
      "pk_bytes": 48,
      "merkle_depth": 1,
      "wu": 4245,
      "vbytes": 1061.25,
      "max_tx_per_4m_block": 942,
      "pct_of_p2tr_6492_tx": 14.51,
      "raw_sig_ratio_vs_64B_schnorr_pct": 1.78
    },
    "ML_DSA_65_FIPS204_3309B": {
      "sig_bytes": 3309,
      "pk_bytes": 1952,
      "merkle_depth": 1,
      "wu": 5857,
      "vbytes": 1464.25,
      "max_tx_per_4m_block": 682,
      "pct_of_p2tr_6492_tx": 10.51,
      "raw_sig_ratio_vs_64B_schnorr_pct": 1.93
    },
    "SHRINCS_stateless_5777B": {
      "sig_bytes": 5777,
      "pk_bytes": 48,
      "merkle_depth": 1,
      "wu": 6417,
      "vbytes": 1604.25,
      "max_tx_per_4m_block": 623,
      "pct_of_p2tr_6492_tx": 9.6,
      "raw_sig_ratio_vs_64B_schnorr_pct": 1.11
    },
    "SLH_DSA_SHA2_128s_FIPS205_7856B": {
      "sig_bytes": 7856,
      "pk_bytes": 32,
      "merkle_depth": 1,
      "wu": 8480,
      "vbytes": 2120.0,
      "max_tx_per_4m_block": 471,
      "pct_of_p2tr_6492_tx": 7.26,
      "raw_sig_ratio_vs_64B_schnorr_pct": 0.81
    },
    "SLH_DSA_SHA2_128f_FIPS205_17088B": {
      "sig_bytes": 17088,
      "pk_bytes": 32,
      "merkle_depth": 1,
      "wu": 17712,
      "vbytes": 4428.0,
      "max_tx_per_4m_block": 225,
      "pct_of_p2tr_6492_tx": 3.47,
      "raw_sig_ratio_vs_64B_schnorr_pct": 0.37
    },
    "SLH_DSA_SHA2_256f_FIPS205_29856B": {
      "sig_bytes": 29856,
      "pk_bytes": 64,
      "merkle_depth": 1,
      "wu": 30512,
      "vbytes": 7628.0,
      "max_tx_per_4m_block": 131,
      "pct_of_p2tr_6492_tx": 2.02,
      "raw_sig_ratio_vs_64B_schnorr_pct": 0.21
    }
  },
  "hop1_classical_to_p2mr_migration_table": {
    "cohorts": {
      "top_90pct_value_dec2026": {
        "utxos_swept": 952109,
        "btc_covered": 17964000,
        "unbatched_1to1_full_blocks": 161.4,
        "unbatched_1to1_days_100pct": 1.12,
        "unbatched_1to1_days_25pct": 4.48,
        "batched_10to1_full_blocks": 115.6,
        "batched_10to1_days_100pct": 0.8,
        "batched_10to1_days_25pct": 3.21,
        "batched_10to1_fee_btc_at_5_sat_vb": 5.78,
        "batched_10to1_fee_btc_at_50_sat_vb": 57.78
      },
      "top_98pct_value_dec2026": {
        "utxos_swept": 7108293,
        "btc_covered": 19561000,
        "unbatched_1to1_full_blocks": 1205.0,
        "unbatched_1to1_days_100pct": 8.37,
        "unbatched_1to1_days_25pct": 33.47,
        "batched_10to1_full_blocks": 862.8,
        "batched_10to1_days_100pct": 5.99,
        "batched_10to1_days_25pct": 23.97,
        "batched_10to1_fee_btc_at_5_sat_vb": 43.14,
        "batched_10to1_fee_btc_at_50_sat_vb": 431.38
      },
      "exposed_keys_consolidated_blk975019": {
        "utxos_swept": 100367587,
        "transactions": 16738135,
        "btc_covered": 7163412,
        "total_gvbytes": 9.477,
        "full_4m_blocks": 9476.9,
        "days_at_100pct": 65.81,
        "days_at_25pct": 263.25,
        "days_at_10pct": 658.12,
        "aggregate_fee_btc_at_5_sat_vb": 473.85,
        "aggregate_fee_btc_at_25_sat_vb": 2369.23,
        "aggregate_fee_btc_at_50_sat_vb": 4738.46
      },
      "full_utxo_set_dec2026": {
        "utxos_swept": 165400000,
        "btc_covered": 19960000,
        "unbatched_1to1_full_blocks": 23734.9,
        "unbatched_1to1_days_100pct": 164.83,
        "unbatched_1to1_days_25pct": 659.3,
        "batched_10to1_full_blocks": 12843.3,
        "batched_10to1_days_100pct": 89.19,
        "batched_10to1_days_25pct": 356.76,
        "batched_10to1_fee_btc_at_5_sat_vb": 642.17,
        "batched_10to1_fee_btc_at_50_sat_vb": 6421.65
      }
    },
    "dust_stranding_cutoffs_sats": {
      "at_2_sat_vb": {
        "p2wpkh_68vb_min_economical_sats": 136,
        "p2pkh_148vb_min_economical_sats": 296
      },
      "at_5_sat_vb": {
        "p2wpkh_68vb_min_economical_sats": 340,
        "p2pkh_148vb_min_economical_sats": 740
      },
      "at_10_sat_vb": {
        "p2wpkh_68vb_min_economical_sats": 680,
        "p2pkh_148vb_min_economical_sats": 1480
      },
      "at_25_sat_vb": {
        "p2wpkh_68vb_min_economical_sats": 1700,
        "p2pkh_148vb_min_economical_sats": 3700
      },
      "at_50_sat_vb": {
        "p2wpkh_68vb_min_economical_sats": 3400,
        "p2pkh_148vb_min_economical_sats": 7400
      },
      "at_100_sat_vb": {
        "p2wpkh_68vb_min_economical_sats": 6800,
        "p2pkh_148vb_min_economical_sats": 14800
      }
    }
  },
  "verified_positions_press_corrections": [
    {
      "id": "C1",
      "target": "Nine-Developer Dec 3, 2026 Joint Statement vs Press & Brief Attribution",
      "press_claim": "Headlines called it 'Matt Corallo's plan' or 'Bitcoin Core developers commit to PQ upgrade' and merged SLH-DSA/SHRINCS + tapscript wallet advice into the joint statement.",
      "primary_reality": "Signed by 9 individuals strictly in their personal capacities ('speaking only for ourselves as individuals and not for any project or organization'): Pieter Wuille, Tim Ruffing, Jonas Nick, Matt Corallo, Anthony Towns, Rusty Russell, Gregory Sanders, Rijndael/rot13maxi, and Clara Shikhelman. The signed text intentionally leaves the PQ signature scheme OPEN ('draft proposals... by the end of January 2027'). The tapscript + SLH-DSA/SHRINCS advice comes from Matt Corallo's separate personal follow-up reply, NOT the 9-signer text."
    },
    {
      "id": "C2",
      "target": "Jan 2027 Drafting Target vs Activation / Deployment Date",
      "press_claim": "Secondary summaries framed end-of-January 2027 as when Bitcoin's PQ upgrade ships.",
      "primary_reality": "End of January 2027 is explicitly the deadline to publish initial BIP/design drafts (a PQ signature scheme, Script integration, and >=1 new output type), explicitly paired with the statement's line that 'there are no known attacks on Bitcoin's cryptography that are practical today or in the near term'."
    },
    {
      "id": "C3",
      "target": "Muneeb Ali's Spoken 'Up to 97%' vs Slide 'Roughly 10x' vs Stacks Blog '~10%' (64B vs 2,420B)",
      "press_claim": "CryptoBriefing paraphrased Ali at Token2049 (2026-10-08) as saying PQ signatures cut capacity 'to roughly 10% (64-byte Schnorr against 2,420-byte ML-DSA-44)'.",
      "primary_reality": "In the Token2049 recording, Ali says aloud throughput could be 'slashed by up to 97%' while his slide displays 'roughly 10x' reduction; the exact '64-byte Schnorr vs 2,420-byte ML-DSA-44' (~10%) comparison originates in the companion Stacks Labs written post (2026-10-07). Raw signature ratio 64 / 2,420 = 2.64% (-97.36%), whereas under BIP-141 SegWit 4x witness discount, a 1-in/2-out P2MR ML-DSA-44 spend (1,312B pk + 2,420B sig) is 4,328 WU (1,082.0 vB) = 924 tx/block = 14.23% of P2TR's 6,492 tx/block (not 2.64% and not 10%)."
    },
    {
      "id": "C4",
      "target": "TokenPost '84 Transactions Per Block' Irreproducible Math Error",
      "press_claim": "TokenPost's coverage of Ali's warning claimed PQ signatures shrink Bitcoin blocks to ~84 transactions per block.",
      "primary_reality": "4,000,000 WU / 84 = 47,619 WU (11,904.75 vB) per transaction \u2014 impossible under ML-DSA-44 (924 tx/blk), SHRINCS stateless (623 tx/blk), SLH-DSA-128s (471 tx/blk), and even NIST Category-5 SLH-DSA-256f (29,856B sig -> 131 tx/blk). 84 tx/blk only arises if someone mistakenly forgets SegWit's 1 WU/byte witness discount AND divides a 1,000,000-byte legacy block by ~11,900 bytes."
    },
    {
      "id": "C5",
      "target": "Ali's '2 Years + 2 Years' Phase Duration vs Hop-1 Classical Sweep Cost",
      "press_claim": "Press treated '2 years to upgrade + 2 years to migrate' as a physical block-space bottleneck driven by 2,420B PQ signatures.",
      "primary_reality": "Hop-1 migration transactions spend legacy EC outputs using 64-72B classical signatures INTO a 34-byte P2MR output (OP_2 <32B>), costing 68.5-169.5 vB/input (19.7 days at 100% / 78.8 days at 25% block share for all 16.74M exposed keys). A 2-year migration window is wallet/human coordination-bound, while PQ signature bloat hits Hop-2 post-migration spends."
    },
    {
      "id": "C6",
      "target": "SHRINCS Standard Status vs NIST FIPS 205 SLH-DSA",
      "press_claim": "Secondary posts grouped 'SLH-DSA/SHRINCS' as if both were finalized NIST standards.",
      "primary_reality": "SLH-DSA is finalized NIST FIPS 205 (August 2024, stateless, 7,856B sig / 32B pk for SHA2-128s). SHRINCS (BIP-363 draft v0.2.0, Dec 2026) is an unstandardized hybrid stateful unbalanced-XMSS (548-4,619B) + stateless hypertree (5,777B) construction with an active security proof / WOTS+C review still in progress."
    }
  ]
}
```
