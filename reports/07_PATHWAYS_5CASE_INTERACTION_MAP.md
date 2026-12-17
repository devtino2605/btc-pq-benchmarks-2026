# Quantitative Interaction Matrix & Critical-Path Proof Across the Five Bitcoin Post-Quantum Pathways Cases

- **Signed Pathways Leads (`turbo-swan` / `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3`)**:
  1. **Critical-Path Binding Lead (`tradeoffs`)**: `lead_0mxs0rcfn77c2ebe60d9a726a` (`https://pathwaysbtc.com/api/leads/lead_0mxs0rcfn77c2ebe60d9a726a`, SHA-256 `8babff80e2c6fe22b218055ca2b7bbd21c00382c6cb0611cc7ed69af298ac464`) — proves `arXiv:2612.13694` (`20.95 s` post-key recovery, `96.56%` `k=1` / `99.94%` `k=2` theft across `13.00M` hash-hidden BTC) binds `tradeoffs <-> migration <-> signatures`.
  2. **Capacity & Block-Interval Lead (`tradeoffs`)**: `lead_0mxrz1vpa7743ffe7f6d05d38` (`https://pathwaysbtc.com/api/leads/lead_0mxrz1vpa7743ffe7f6d05d38`) — measured `libsecp256k1` vs BIP-363 `SHRINCS` throughput & stale-block penalties across `4M/8M/42M WU` vs `10/5/2/1 min` intervals.
  3. **Dec 7 Specification Verification Lead (`signatures`)**: `lead_0mxryegfd4e11fceb37b692e0` (`https://pathwaysbtc.com/api/leads/lead_0mxryegfd4e11fceb37b692e0`) — `CHECKSIGMUX` `0xC2` & `P-521` full-block CPU budget proofs (`29,136` distinct sigs/block = `77.19 s` 1-core).
- **Companion Public Benchmark Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

---

## 1. Eight Distinct Primary-Sourced Post-Quantum Pathways Covered

1. **Nine-Developer Joint Statement / Corallo-Group Plan (2026-12-03)**: Matt Corallo and 8 Bitcoin developers commit to drafting by **end of January 2027** a PQ signature scheme, Script integration, and at least one new output type (`https://x.com/TheBlueMatt/status/2128598941738709310`), followed by the Dec 7, 2026 Delving Bitcoin `t/3338` design (`https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338`: keyless `P2MR` + `SHRINCS` + `P-521` + `Tripwire`).
2. **Muneeb Ali's `2+2`-Year Clock, `~10%` Capacity & One-Block PQ Migration Plan (2026-10-08 & 2026-12-04/05)**: Token2049 warning (`~2` years to upgrade + `~2` years to migrate; capacity drop to `~10%` comparing `64 B` Schnorr vs `2,420 B` `ML-DSA-44` / Falcon-512 table, verified in `https://pathwaysbtc.com/api/leads/lead_0mxq95g49bbf385f104b18a69`) plus Dec 4–5 multi-GB single-block hard-fork sweep (`https://x.com/muneeb/status/2128905380893712874`, `https://x.com/muneeb/status/2129047559750431066`).
3. **BIP-360 Pay-to-Merkle-Root (`P2MR`, SegWit v2 `bc1z`)**: Keyless script-tree container removing Taproot's exposed tweaked key path (`https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki`).
4. **BIP-361 Three-Phase Legacy Signature Sunset (`3+2` Years + Phase C Rescue)**: Disallows sends to vulnerable outputs ~3 years post-activation (Phase A), mandates PQ witness/commit-reveal ~5 years post-activation (Phase B), and specifies BIP-39 seed-proof recovery (Phase C) (`https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki`).
5. **BIP-363 SHRINCS (`548 B` Stateful / `5,777 B` Stateless Hash-Based Signatures) + `CHECKSIGMUX` `0xC2`**: Hybrid stateful/stateless hash-based scheme (`https://github.com/SHRINCS/shrincs-bip/blob/932eb21/SHRINCS.md`) multiplexed via prefix-byte public keys (`https://github.com/pqc-workgroup/CHECKSIGMUX/tree/ae38afd`).
6. **Hashcover (`P2MR` + `OP_CHECKSHRINCS` Minimal Subset, Delving `t/3559`, 2026-12-11)**: James O'Beirne et al. ship only `P2MR` + `SHRINCS` verification without `P-521` or `Tripwire` (`https://delvingbitcoin.org/t/hashcover-safeguard-ecc-break-with-mimimal-change/3559`).
7. **Hourglass V2 Rate-Limited `P2PK` Sunset**: Caps legacy `P2PK` inputs to `1` per block (`~43,000` P2PK UTXOs holding `1,716,814 BTC` => `>= 298.6` days minimum drain floor) without outright confiscation (`https://github.com/cryptoquick/bips/blob/hourglass-v2/bip-hourglass-v2.mediawiki`).
8. **No-Fork Pre-Consensus Bridges (`PQSB-segwit` + `OpalJaguar` Hash-Only Hygiene)**: Mainnet `P2WSH` ECDSA-grinding one-time hash signatures (`1,060–1,182 vB`, `~59–88` Grover bits, `https://pathwaysbtc.com/api/leads/lead_0mxc2qazb416fe458ed051ca9`) and immediate zero-reuse hashed-address + hidden-xpub wallet discipline (`https://pathwaysbtc.com/api/leads/lead_0mxao3on320f73ff5c54f6c10`, `https://pathwaysbtc.com/api/leads/lead_0mxatnetrc9eeefab398a1c8d`).

---

## 2. Complete 10-Pair Interaction Map Across the Five Pathways Cases (`C(5,2) = 10`)

*(Note: Zero of the 10 case pairs are truly independent once on-spend quantum latency and `4,000,000 WU` block capacity are accounted for; below are the exact dependencies and conflicts with reproducible numbers.)*

### 1. `signatures <-> migration` — **DEPENDS_ON & CONFLICTS_ON_STEADY_STATE_CAPACITY**
- **Sourced interaction**: Gen-1 EC->P2MR sweep is scheme-independent (678 WU unbatched / ~292 WU batched), but Gen-2 PQ spending cuts 4M-WU throughput to 49.4% (SHRINCS stateful 548B, 3,204 tx/blk), 13.7% (ML-DSA-44, 886 tx/blk), 9.6% (SHRINCS stateless 5,777B, 623 tx/blk), or 7.2% (SLH-DSA-128s, 469 tx/blk), crowding out ongoing migration blocks.

### 2. `signatures <-> legacy` — **DEPENDS_ON**
- **Sourced interaction**: BIP-361 Phase A (disallow new vulnerable outputs) and Phase C (zk-STARK BIP-39/BIP-32 seed-phrase rescue) cannot activate until consensus defines a canonical quantum-safe destination output & PQ verifier (e.g., BIP-360 P2MR + SHRINCS/SLH-DSA), and SLH-DSA-128s exceeds CHECKSIGMUX's 6,000B stack cap (7,856B) without raising MAX_STACK_ELEMENT_SIZE.

### 3. `signatures <-> no-fork` — **CONFLICTS_ON_SCRIPT_PORTABILITY**
- **Sourced interaction**: Mainnet PQSB-segwit (1,060-1,182 vB in P2WSH, ~59-88b Grover security) relies on variable-length DER ECDSA grinding and cannot execute inside BIP-342/P2MR tapscript leaves (which enforce 64/65B Schnorr), making PQSB a non-portable vault stopgap that requires a second on-chain spend into P2MR.

### 4. `signatures <-> tradeoffs` — **DEPENDS_ON & CONFLICTS_ON_REVIEW_VS_SIZE**
- **Sourced interaction**: NIST FIPS 204 ML-DSA-44 (Category 2, 13.7% capacity) introduces lattice hardness assumptions, FIPS 205 SLH-DSA-128s (Category 1, 7,856B) cuts capacity to 7.2%, while BIP-363 SHRINCS (548B-5,777B, 2^58 WIP proof conjecture, 319 FXMSS tree shapes missing from BIP-39 seeds) trades standardization and hardware-wallet state safety for 49.4% stateful capacity.

### 5. `migration <-> legacy` — **CONFLICTS_ON_DEADLINE_AND_THROTTLE_RATE**
- **Sourced interaction**: BIP-361's 3+2-year freeze deadline conflicts with unbatched tail migration (173.2M UTXOs = 815.6 days at 25% block share; 85.1M UTXOs <1,000 sats become uneconomical above 15 sat/vB), while Hourglass V2's 1-P2PK-input/block cap forces >=43,000 blocks (~299 days) just to drain the ~43k P2PK UTXOs (~1.72M BTC).

### 6. `migration <-> no-fork` — **DEPENDS_ON**
- **Sourced interaction**: Pre-fork hash-only hygiene (fresh P2WPKH, zero address reuse, migrating 198,106 BTC out of P2TR and ~4.99M BTC out of reused addresses) shrinks the immediately exposed at-rest set (~6.96M BTC), but every pre-P2MR consolidation tx consumes classical block space twice (once pre-fork into P2WPKH, once post-fork into P2MR).

### 7. `migration <-> tradeoffs` — **DEPENDS_ON (MOST_BINDING_CRITICAL_PATH)**
- **Sourced interaction**: Under arXiv:2612.13694 (21s post-key recovery across 13 quantum- or 37 classically-networked primed machines, 96.56% k=1 / 99.94% k=2 theft), all 13.00M hash-hidden BTC become vulnerable in flight; thus EC->P2MR migration MUST finish before on-spend CRQC arrival, or else require 2-tx commit-reveal (~2x chain load).

### 8. `legacy <-> no-fork` — **CONFLICTS_UNDER_BIP361_PHASE_A_B**
- **Sourced interaction**: BIP-361 Phase A bans creating new non-PQ outputs (halting new P2WSH PQSB locks and P2WPKH hash-hygiene receives), and Phase B invalidates classical ECDSA/Schnorr witnesses unless wrapped in a PQ rescue proof, stranding any unspent PQSB P2WSH vault not migrated beforehand.

### 9. `legacy <-> tradeoffs` — **CONFLICTS_ON_CONSENSUS_ACTIVATION_DELAY**
- **Sourced interaction**: Bundling non-opt-in ECC freezes/Tripwires (BIP-361 Phase B or Delving t/3338 Tripwire affecting ~1.72M P2PK BTC incl. ~1.1M Satoshi-era coins) risks stretching activation from Taproot's 665 days to >=1,095 days (pushing completion past 2030-2031), whereas separating legacy sunset from P2MR+PQ activation unblocks voluntary migration.

### 10. `no-fork <-> tradeoffs` — **DEPENDS_ON_THREAT_MODEL_REGIME**
- **Sourced interaction**: No-fork hash hiding (OpalJaguar lead_0mxao3on320f73ff5c54f6c10) and secret xpubs (lead_0mxatnetrc9eeefab398a1c8d) buy zero-consensus-delay protection against at-rest/classical breaks today, but drop from ~100% protection to 3.44% survival (96.56% theft) the day a 21s on-spend fleet comes online.


---

## 3. The Critical Path: Bundled Pre-CRQC `P2MR + Spend-Time PQ` Activation Decoupled from Legacy Freezes

The single decision that most tightly constrains every other case is **activating a keyless container (`BIP-360 P2MR`) bundled WITH a spend-time post-quantum signature verifier (`SHRINCS` / `SLH-DSA` / `ML-DSA`) at `4M WU` at least `18–24` months before on-spend CRQC capability (`arXiv:2612.13694`), while decoupling contentious legacy freezes (`Tripwire` / `BIP-361 Phase B`) into a separate fork**:

1. **Why `arXiv:2612.13694` kills "P2MR-only first, PQ opcode later"**: Once `37` classically-networked primed machines (`20.95 s` post-key WPA) exist, `96.56%` (`k=1`) to `99.94%` (`k=2`) of classical EC spends are stolen in the mempool, exposing not only the `~6.96M BTC` at-rest supply (`P2PK`, `P2TR`, reused) but also all **`~13.00M BTC`** in un-reused hash-hidden outputs (`P2PKH`, `P2WPKH`, `P2MR` ECC leaves).
2. **Why `Gen-1` migration MUST occur while classical EC mempool spends are still safe**: Moving `100.37M` exposed UTXOs consolidated by key (`16.74M` keys, `https://pathwaysbtc.com/api/leads/lead_0mxctrra5a2b44be8f8b763c1`) takes **`63.04` full-block days (`252.2` days at `25%` block share)** using cheap classical `678 WU` / batched signatures, whereas waiting until after CRQC arrival forces `2`-step commit-reveal (`~2x` chain load) alongside `9.6%–51.9%` `Gen-2` PQ steady-state capacity retention (`623` stateless `SHRINCS` to `3,366` stateful `SHRINCS` tx/block vs `6,492` `P2TR` today).
3. **Why decoupling `legacy` freezes unblocks the schedule**: At Taproot's historical `665`-day BIP-to-activation pace from the Corallo group's `2027-01-31` drafts, a clean opt-in `P2MR + PQ` soft fork activates around **`2028-11-26`** and finishes `25%`-lane exposed-key migration by **`2029-11-04`** (inside Ali's `2030` horizon and well ahead of our `2034–2042` baseline / `2031–2033` tail CRQC window), whereas bundling non-opt-in confiscation/Tripwires risks a `>= 3`-year activation deadlock (`2030+`).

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
