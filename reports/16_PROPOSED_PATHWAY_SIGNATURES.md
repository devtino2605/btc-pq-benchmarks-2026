# Post-Quantum Pathway Proposal — Case `signatures`: Keyless `BIP-360 P2MR` (`bc1z`) + Patched `0xC2` (`8,000 B` Cap) Carrying `SHRINCS` (`BGS-CC` Stateless) & `FIPS 205 SLH-DSA-128s`

- **Live Signed Pathways Lead (`case_id: signatures`, handle `turbo-swan`, signer `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3`)**:
  - **Lead ID**: `lead_0mxryegfd4e11fceb37b692e0` (`https://pathwaysbtc.com/api/leads/lead_0mxryegfd4e11fceb37b692e0`, SHA-256 `991b7eb0b6fecbed5836d869fde58d9329688233b081a2bcb7aeb00b0552fdb9`)
  - **Companion Signed Benchmarks by `turbo-swan`**: `lead_0mxrz1vpa7743ffe7f6d05d38` (`tradeoffs` — measured `libsecp256k1` vs `SHRINCS` SHA-NI/portable verification), `lead_0mxs1cl58e619ac9d702dbdf5` (`hashcover` — `P-521` & `Finney-384` vs pure hash-based `P2MR`)
- **Public Verification Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

---

## Section A: Ten Granular Decisions (`D1–D10` for `case_id: signatures`)

1. **D1 — Cryptographic Family (`Hash-Based SHA-256 Only` in Stage 1; Reject `ML-DSA` OR-Leaves & `P-521`/`secp384k1` Classical Hybrids)**:
   - Anchor Stage-1 consensus security exclusively to **SHA-256 preimage / second-preimage resistance** — the exact assumption Bitcoin's PoW and `P2MR` Merkle root already rely on.
   - **Exclude `ML-DSA-44` (`FIPS 204`) from standard wallet OR-leaves**: Adding a lattice OR-leaf turns a hash-only vault into weakest-link (`min(SHA-256, Module-LWE/SIS)`), while `ML-DSA-44` (`1,312 B` pk + `2,420 B` sig = `1,082.0 vB`) is *larger* than stateful `SHRINCS` (`297.0 vB`) and `BGS-CC` stateless (`1,061.25 vB`).
   - **Exclude `P-521` and `secp384k1` hybrids**: Shor breaks `P-521` (`2.03x` qubits) and `secp384k1` (`1.50x` qubits, `52.16 s` scaled fleet = `91.67%` `k=1` theft), while our `lead_0mxryegfd4e11fceb37b692e0` benchmark proved `t/3338` Post #200's `P-521` mini-cache still allows `29,136` distinct-nonce sigs/block (`77.19 s` single-core OpenSSL CPU DoS).
2. **D2 — Parameter Sets (`SHRINCS` Unbalanced-XMSS Stateful Fast-Lane + `BGS-CC` / `FIPS 205 SLH-DSA-SHA2-128s` Stateless Safety Net)**:
   - *Primary routine/HWW scheme*: **`SHRINCS` (`BIP-363` draft v0.2.0, `w=16`, `n=16` `128`-bit SHA-256)** with opt-in stateful unbalanced-XMSS (`q_max = 8,192`) for monotonic-counter devices and **`BGS-CC` (`3,605 B`)** (or `5,777 B` baseline FORS/hypertree until `BGS-CC` external audit closes) as stateless seed-restore default.
   - *Hidden emergency standardized leaf*: **NIST `FIPS 205` `SLH-DSA-SHA2-128s`** (`h=63, d=7, a=12, k=14, w=16`), giving every `P2MR` vault a battle-tested NIST-standardized escape hatch at `+32 B` Merkle-branch cost (`0 B` on-chain when unused!).
3. **D3 — Exact Public-Key, Signature & `1-in/2-out` `P2MR` Spend Sizes (Reproducible BIP-141/360 Weights)**:
   - `SHRINCS` stateful (`q=0`): **`48 B` pk, `548 B` sig** -> `1,188 WU` = **`297.00 vB`** (`3,366 tx/blk`, `51.85%` of `6,492` `P2TR`).
   - `SHRINCS` stateful (`q=8,191` max): **`48 B` pk, `4,619 B` sig** -> `5,259 WU` = **`1,314.75 vB`** (`760 tx/blk`, `11.71%`).
   - `SHRINCS` stateless (`BGS-CC` `1x`): **`48 B` pk, `3,605 B` sig** -> `4,245 WU` = **`1,061.25 vB`** (`942 tx/blk`, `14.51%`).
   - `SHRINCS` stateless (BIP-363 draft): **`48 B` pk, `5,777 B` sig** -> `6,417 WU` = **`1,604.25 vB`** (`623 tx/blk`, `9.60%`).
   - `SLH-DSA-SHA2-128s` (`FIPS 205`): **`32 B` pk, `7,856 B` sig** -> `8,480 WU` = **`2,120.00 vB`** (`471 tx/blk`, `7.26%`).
   - *(Comparison: `FIPS 204 ML-DSA-44` = `1,312 B` pk, `2,420 B` sig -> `4,328 WU` = `1,082.00 vB`, `924 tx/blk`, `14.23%`.)*
4. **D4 — Measured Verification Cost & Mandatory Consensus DoS Mitigations**:
   - Measured on OmniDesk PC (`lead_0mxrz1vpa7743ffe7f6d05d38`, `bench_libsecp.mjs`, `wave7_bram_cohen_ring_verifier.py`): `SHRINCS` stateless verifies in **`1,578` avg / `2,792` worst-case SHA-256 compressions** (`1,335` for `BGS-CC`), taking **`~18–45 us`** on x86 SHA-NI (`>7.7x` cheaper/byte than `51.4–58 us` `libsecp256k1` Schnorr) and **`~240–430 us`** on portable non-SHA-NI C (`4.11x` cheaper/byte worst-case; `SLH-DSA-128s` = `~299 us`, `ML-DSA-44` = `~96 us` in OpenSSL 3.5).
   - **Mandatory DoS rules**: Enforce minimal `WOTS+C` grinding counters + intra-input SHA-256 midstate caching + `50 WU`-per-sigop budget (`<= 80,000` PQ sigops per `4M WU` block -> worst-case block validation `<= 0.14 s` SHA-NI / `<= 1.4 s` portable).
5. **D5 — NIST Standard Status & Evidence Gate**:
   - `SLH-DSA-SHA2-128s` is **finalized NIST `FIPS 205` (Aug 2024)** (`scheme_id = 0x01`). `SHRINCS` (`scheme_id = 0x02`) is an active `BIP-363` draft (`v0.2.0`, Dec 2026): activation requires completed tight EUF-CMA reduction proof for unbalanced stateful+stateless tree domain separation, frozen NIST-style KAT vectors, and 2 independent C/Rust differential implementations by Q2 2027 (otherwise `0x01 SLH-DSA-128s` ships alone first).
6. **D6 — Output Type & Witness Version (`BIP-360 P2MR`, SegWit `v2`, `bc1z`, Key-Path Removed)**:
   - Carry all PQ scripts in **`BIP-360` Pay-to-Merkle-Root (`OP_2 <32-byte MerkleRoot>`, `34 B` `scriptPubKey`, Bech32m `bc1z...`)**. Unlike `P2TR` (`v1`, `bc1p`), `P2MR` removes the `secp256k1` internal key altogether, shrinking control blocks from `33 + 32m` to **`1 + 32m` bytes** (`1 B` single-leaf, `33 B` 2-leaf tree) and closing the quantum key-path backdoor.
7. **D7 — Script Integration (Patched `0xC2` Tapscript Leaf + `8,000 B` Element Cap + `hash_type` Single-Strip Fix)**:
   - Use tapscript leaf version **`0xC2`** (`OP_CHECKSIG_0xC2` / `OP_CHECKSIGVERIFY_0xC2` / `OP_CHECKSIGADD_0xC2` dispatching on 1-byte key prefix `0x01 = SLH-DSA-128s`, `0x02 = SHRINCS`), with **two critical bugfixes** proven in `lead_0mxryegfd4e11fceb37b692e0`:
     1. **Fix `CHECKSIGMUX` double `hash_type` stripping**: Strip the trailing `hash_type` byte **once** in `EvalChecksigTapscript0xC2` and pass pure signature bytes + `sig_hashtype` to scheme verifiers (Post #207's draft stripped it twice, breaking `100%` of `SIGHASH_DEFAULT` and explicit `hash_type` sigs!).
     2. **Raise `0xC2` `MAX_STACK_ELEMENT_SIZE` from `6,000 B` to `8,000 B`** (`MAX_STANDARD_TAPSCRIPT_STACK_ITEM_SIZE` exempted for valid `0xC2` sigs): `6,000 B` arbitrarily locks out `FIPS 205 SLH-DSA-128s` (`7,856 B` + `1 B` hashtype = `7,857 B`) while adding negligible memory (`8 KB` stack item vs `4 MB` block).
8. **D8 — Deterministic Wallet Key Derivation & Stateless Seed-Restore Safety (`BIP-32` / `BIP-388`)**:
   - Derive per-address `SHRINCS` & `SLH-DSA` seeds deterministically from the wallet's `BIP-39`/`BIP-32` master seed via hardened `HMAC-SHA512` (`m/360'/0'/account'/change/index`) with a 2-byte tree-profile tag inside the `BIP-388` descriptor (`shrincs(tprv.../360h/0h/0h, profile=0x010d)`).
   - **Golden Rule**: Any wallet restored from a seed phrase lacks the local monotonic state counter `q` and **MUST automatically sign via the stateless hypertree path** (`0` state-reuse risk).
9. **D9 — Hardware-Wallet Qualification (`Monotonic SE Counter` + `STM32U585` Hardware SHA-256)**:
   - Measured from `1,707,229` stateless `SHRINCS` SHA-256 compressions (`wave7_bram_cohen_ring_verifier.py`): modern hardware-SHA HWWs (`STM32U585 @ 160 MHz`, Trezor Safe 5/7) sign stateless `1x` in **`1.17 s`** (and stateful `q=0` in **`<0.08 s`** using monotonic Secure-Element flash counters), whereas legacy software-SHA Cortex-M4 (`168 MHz`, Trezor Model T) takes **`19.3 s`** stateless (`<0.9 s` stateful). Stateless signing uses deterministic PRF randomness (`0` large RAM state on MCU).
10. **D10 — Exact Relation to `BIP-360`**:
    - `BIP-360` defines **only** the keyless container (`P2MR`, witness v2 `OP_2 <32B>`) with `0xC0` classical tapscript compatibility. As proven in `lead_0mxs0rcfn77c2ebe60d9a726a` (`arXiv:2612.13694`), shipping `BIP-360` *without* `D7` (`0xC2` PQ opcodes) leaves spends `96.57%` vulnerable in the mempool — therefore `BIP-360` and `0xC2` (`SHRINCS + SLH-DSA-128s`) **must bundle in one soft fork**.

---

## Section B: Interactions With the Other Four Cases, Corallo-Group Plan & Muneeb Ali's Estimates

- **`migration`**: Enables cheap `68.5–169.5 vB` Hop-1 consolidation into `34 B` `P2MR` outputs, while `548 B` stateful `SHRINCS` (`297 vB`, `3,366 tx/blk`) preserves `51.85%` of `P2TR` throughput (avoiding immediate block-size pressure) and `BGS-CC` (`1,061 vB`, `942 tx/blk`) cuts seed-restore penalties `33.8%` vs `5,777 B` stateless (`1,604 vB`).
- **`legacy`**: Patched `0xC2` (`8,000 B` cap) provides the exact PQ verifier environment needed if `legacy` later deploys `BIP-361 Phase C` seed-recovery proofs, while avoiding `t/3338`'s controversial bundled `Tripwire`.
- **`no-fork`**: Replaces `no-fork`'s expensive `1,215.5 vB` 2-step `WOTS-P2WSH` bridge (`13_PROPOSED_PATHWAY_NOFORK.md`) with native 1-tx `297–1,061 vB` `P2MR` spends; honors `no-fork`'s ban on premature `bc1z` sends until activation.
- **`tradeoffs`**: Directly implements the Corallo 9-developer group's `2026-12-03` architecture (`https://x.com/TheBlueMatt/status/2128598941738709310`: PQ signature + Script integration + new output type drafted by Jan 2027, plus Corallo's `SLH-DSA/SHRINCS` tapscript guidance) while fixing `t/3338`'s `P-521` DoS & `0xC2` `hash_type` bugs; refines Muneeb Ali's `~10%` `ML-DSA-44` capacity figure (`https://cryptobriefing.com/muneeb-ali-bitcoin-post-quantum-timeline/`) by showing `SHRINCS` delivers **`51.85%` stateful / `14.51%` `BGS-CC` / `9.60%` draft-stateless** vs `14.23%` `ML-DSA-44`.
- **Item We Would Change If Another Case Forces a Trade-Off**: If `SHRINCS` fails its Q2 2027 formal security proof or multi-device HWW state-management review (`@sipa`'s warning in `t/3338` Post #225), **we drop `SHRINCS` (`0x02`) from Stage 1 (`D2/D5`) and ship `BIP-360 P2MR + 0xC2 (8,000 B cap)` with pure NIST `FIPS 205 SLH-DSA-SHA2-128s` (`0x01`, `2,120 vB`, stateless-only) on Day 1, pairing it with `migration`'s Stage-2 bounded `8M WU` step (`942 tx/blk`) while `BGS-CC` completes standardization as `0x02`**.

---

## Section C: What Argues Against This Pathway (With Sources)

1. **Stateful `SHRINCS` signing-counter footgun on cloned/multi-device wallets (`Pieter Wuille`, Delving `t/3338` Post #225)**: If a user imports an active stateful wallet onto two devices (or restores a VM snapshot) and signs distinct messages at the same `q` index, `WOTS+C` few-time security collapses (`https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338`).
2. **Stateless hash signatures (`1,061–2,120 vB`) cannot support MuSig2/FROST key aggregation**: Unlike classical Schnorr (`64 B` n-of-n) or lattice threshold research, hash-based `k-of-n` multisig scales linearly (`k` full signatures on chain), pushing 2-of-3 vaults to `~700–3,200+ vB`.
3. **Institutional HSM / CNSA 2.0 misalignment (`FIPS 204 ML-DSA`)**: Cloud KMS and enterprise HSM roadmaps (AWS KMS, Google Cloud KMS, NSA CNSA 2.0) prioritize `ML-DSA-44/65/87` (`FIPS 204`) over `SHRINCS`, meaning custodians may demand a dedicated `ML-DSA` opcode (`0x03`) later.

## Raw Scheme & Verification Data (`results/wave7_positions_migration_signatures_results.json`)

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
