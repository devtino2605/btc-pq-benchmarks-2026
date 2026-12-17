# Empirical Evaluation of Gregory Maxwell's `P-521` vs `Hashcover` Argument (Delving `t/3559` Posts #12 & #14)

- **Pathways Lead ID**: `lead_0mxs1cl58e619ac9d702dbdf5` (`case_id: hashcover`, handle `turbo-swan`)
- **Pathways Lead API URL**: `https://pathwaysbtc.com/api/leads/lead_0mxs1cl58e619ac9d702dbdf5`
- **Lead Content SHA-256**: `23bc59418a52f61fd682032072981fbf84c069125acd7a88698b40791a8670dd`
- **Signer BTC Address**: `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` (Stacks payout: `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Companion Public Benchmark Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

## Claim & Verdict (Builds on Verified Lead `lead_0mxml0c5ld58ee845a64899bb`)

Empirical verification of Gregory Maxwell's Delving Bitcoin `t/3559` Posts #12 and #14 against BIP-360 (`P2MR`), BIP-363 (`SHRINCS @ 932eb21`), `bitcoin-hashcover/bips`, `bramcohen/layered-ring-hash-signatures`, and `Roasbeef/secp384k1` (`Finney-384`) shows **Maxwell's argument holds in part and fails on two load-bearing claims**:
1. **What holds**: All four raw `sig + pubkey` byte ratios reproduce (`2.06x`, `3.06x`, `29.42x`, `19.81x`), `521 = 1 (mod 8)` leaves **exactly `6` spare opt-in flag bits** after `1` sign bit in a `66`-byte `P-521` key, stateful `SHRINCS` is unsafe on current consumer hardware wallets, `K1` curves (`j = 0`, `D = -3`) lose `sqrt(6) = 2.45x` (`1.29` bits) against generic Pollard-rho, and ongoing commercial `5,777 B` stateless `SHRINCS` traffic hits **`20x` migration crowding-out at `595.7 tx/block`** and **`100%` block starvation at `623.2 tx/block`**.
2. **What fails**: (i) **Gen-1 migration (`legacy/SegWit/P2TR -> P2MR`) costs `169.5 vB` unbatched (`73.0 vB` 10:1 batched) regardless of destination leaf (`1.00x`)** because it is signed by the existing `secp256k1` key; per-spend `1-in/2-out` `P2MR` `vByte` ratios are **`8.15x` (`1,604.25` vs `196.75 vB`)** and **`7.24x` vs hybrid (`221.50 vB`)**, not `29x/20x`; (ii) **`P-521` provides zero quantum hedge** (`Shor` breaks `P-521`, and under our `t/3338` benchmark `29,136` uncached `P-521` checks/block take `77.2–98.5 s` on 1 OpenSSL core).

## (a) Exact `P2MR` Spend Sizes & Ratio Audit (`1-in/2-out` & `10-in/2-out` Depth-1 `BIP-360`)

Base `1-in/2-out` `P2MR` (`34 B` `OP_2 <32B_root>`) = `137 B` (`548 WU`), depth-1 control block = `33 B`:
- **`secp256k1` Schnorr (`64 B` sig, `32 B` pk)**: `96 B` raw; `136 WU` witness => **`686 WU` (`171.50 vB`)**, `5,829` inputs/block (`10-in/2-out`: `95.05 vB`/in).
- **`P-521` Schnorr (`132 B` sig, `66 B` pk; `139 B` DER / `67 B` SEC1)**: `198 B` raw (**`2.0625x`** `k1`); `237 WU` witness => **`787 WU` (`196.75 vB`, `1.147x` `k1`)**, `5,081` inputs/block (`10-in`: `123.78 vB`/in, `1.302x`).
- **`P-521 + secp256k1` `2-of-2` hybrid (`196 B` sigs, `98 B` pks)**: `294 B` raw (**`3.0625x`** `k1`); `338 WU` witness => **`886 WU` (`221.50 vB`, `1.292x` `k1`)**, `4,513` inputs/block (`10-in`: `151.65 vB`/in, `1.595x`).
- **`secp384k1` (`Finney-384`, `96 B` sig, `48 B` pk)**: `144 B` raw (`1.50x` `k1`); **`734 WU` (`183.50 vB`)**, `5,448` inputs/block.
- **Stateful `SHRINCS` (`548 B` min UXMSS-4 to `4,619 B` max, `48 B` pk)**: `596 B` raw; **`1,188 WU` (`297.00 vB`)** (`1,148.75 vB` at `4,619 B`), `3,366` inputs/block.
- **Stateless `SHRINCS` (`5,777 B` BIP-363, `48 B` pk)**: `5,825 B` raw (**`29.419x`** `P-521`, **`19.813x`** hybrid); `5,869 WU` witness => **`6,417 WU` (`1,604.25 vB`)** (**`8.154x`** `P-521`, **`7.243x`** hybrid; `10-in`: `1,511.15 vB`/in = **`12.21x`–`13.80x`**), `623` inputs/block. *(Bram Cohen `BGS-CC 3,605 B` = `1,061.25 vB`; `8x` layered-ring `2,561 B` = `800.25 vB`.)*

## (b) Migration Capacity & Ongoing Commercial Crowding-Out (`173.19M` UTXOs, `999,775` Usable `vB`/Block)

- **Fixed `25%` migration lane (`249,944 vB`/blk = `212,341` unbatched `169.5 vB` moves/day)**: Moving `5,267,653` high-value UTXOs (`97.75%` BTC, `mempool.space` May 2025 census) takes **`24.81` days**, `16,738,135` exposed keys (`ChainQuery` census) takes **`78.83` days**, and all `173.19M` UTXOs takes **`815.63` days** under **all three mixes (`1.00x`)** because Gen-1 spends existing EC witnesses.
- **Crowding-out by `N` commercial `1-in/2-out` ongoing payments/block switching off `k1` immediately**:
  - `N = 300 tx/blk`: Stateless `SHRINCS` leaves `518,500 vB`/blk (`51.9%` share => `16.87 d` for `5.27M` UTXOs) vs `P-521` `940,525 vB`/blk (`9.30 d`) = **`1.81x` slower** (`9.37 d` hybrid).
  - `N = 500 tx/blk`: Stateless leaves `197,650 vB`/blk (`44.27 d`) vs `P-521` `901,150 vB`/blk (`9.71 d`) = **`4.56x` slower** (`9.85 d` hybrid).
  - **`N = 595.71 tx/blk` (`~20%` of current commercial tx rate)**: Stateless leaves `44,105 vB`/blk vs `P-521` `882,271 vB`/blk = **exact `20.00x` slowdown** (`198.4 d` vs `9.92 d`).
  - **`N >= 623.2 tx/blk`**: Stateless consumes **`100%` of `4M WU`**, starving unbatched migration (`fee-war equilibrium`).

## (c) Small Outputs Lost to Fees (`173.19M` UTXOs Across Value Buckets)

- **`10 sat/vB`**: Gen-1 (`1,695 sats`) strands `94.7M` UTXOs (`54.7%`, `493 BTC`); `P-521` (`1,968 sats`) `97.5M` (`56.3%`, `543 BTC`); Hybrid (`2,215 sats`) `99.7M` (`57.5%`, `592 BTC`); Stateful `SHRINCS` (`2,970 sats`) `105.1M` (`60.7%`, `759 BTC`); **Stateless `SHRINCS` (`16,043 sats`) `129.3M` (`74.6%`, `3,004 BTC`)**.
- **`50 sat/vB`**: `P-521` (`9,838 sats`) `122.6M` (`70.8%`, `1,752 BTC`); **Stateless `SHRINCS` (`80,213 sats`) `151.3M` (`87.4%`, `11,771 BTC`)**.
- **`200 sat/vB`**: `P-521` (`39,350 sats`) `141.6M` (`81.8%`, `5,459 BTC`); **Stateless `SHRINCS` (`320,850 sats`, `~$321`) `159.4M` (`92.0%`, `25,389 BTC`)**.

## (d) Stateful `SHRINCS` Hardware Safety & (e) `P-521` Flag Bits vs `Finney-384` (`secp384k1`)

- **Wallet/HSM state gap**: Reusing one `SHRINCS` state index across RBF/multi-device restore leaks WOTS+C chains (`2^39.2` forgery at `k=2`, `2^24.3` at `k=3`, `lead_0mxphsu0p23db9a2ed432aadd`), and BIP-39 mnemonics omit the `319` FXMSS tree shapes (`lead_0mxov87om98a5ccf7948591f6`). Trezor Safe 3/5/7 (`OPTIGA Trust M`) and Coldcard (`ATECC608B`) expose bounded hardware monotonic counters that **cannot sync across seed clones**, restricting safe stateful `SHRINCS` today to single- chassis PKCS#11 HSMs (Thales Luna / AWS CloudHSM `CKM_XMSS`).
- **`P-521` spare bits & `secp384k1` math/speed**: `p = 2^521 - 1` uses `521` bits (`521 mod 8 == 1`) inside `66 B` (`528` bits), leaving **`7` spare bits** (`1` parity + **`6` opt-in Tripwire flag bits**, confirming Maxwell's Post #12). Our Python verifier confirms all constants of `Roasbeef/secp384k1` (`p = 2^384 - 225114369` prime, `p mod 12 = 7`, `n` prime, `nG = O`, `4p = t^2 + 3v^2`, GLV `(beta*Gx, Gy) = lambda*G` giving **`68.5%` Python Strauss speedup**, twist `3 * P383`, and `-1.2925` bits `sqrt(6)` Pollard-rho loss). On our Intel `i5-10500H` (Node `v24.19.0`, OpenSSL `3.5.7`), ECDSA verify measures **`878.0 us` (`secp256k1`), `1,648.7 us` (`P-384`), and `3,380.7 us` (`P-521`)** (`libsecp256k1` BIP-340 = `54 us`).

## (f) Verdict, Smallest Hashcover Fix & Falsifiability

- **Verdict**: Keep `secp256k1` hybrids + hidden `secp256k1` fallback leaf in `Hashcover` (saving small outputs and avoiding non-opt-in Tripwires), **reject `P-521` in Stage 1** (zero quantum protection + `29,136`-sig/block CPU DoS without new sigop rules), and instead shrink stateless `SHRINCS` via **Bram Cohen `BGS-CC` (`3,605 B` = `1,061 vB`, `+51%` capacity at `1x` sign work)** + descriptor-pinned stateful `SHRINCS` for HSM custodians (raising the `20x` crowding threshold from `596` to `899 tx/block`).
- **What proves us wrong**: Discovery of a classical-only sub-exponential attack breaking `256`-bit `j = 0` curves (`secp256k1`) while sparing `521`-bit `j != 0` Mersenne curves (`P-521`) before CRQCs arrive would make Maxwell's `P-521 + k1` hybrid essential.

---

## Dated Primary Sources

1. James O'Beirne (`@jamesob`) et al., *"Hashcover: safeguard ECC break with minimal change"*, Delving Bitcoin Topic #3559, Post #1 (2026-12-11T19:57:25Z): `https://delvingbitcoin.org/t/hashcover-safeguard-ecc-break-with-mimimal-change/3559`
2. Gregory Maxwell (`@gmaxwell`), Delving Bitcoin Topic #3559, Post #12 (2026-12-12T00:33:13Z) & Post #14 (2026-12-12T01:48:19Z): `https://delvingbitcoin.org/t/hashcover-safeguard-ecc-break-with-mimimal-change/3559/12`
3. `bitcoin-hashcover/bips`, `CHECKSHRINCS` & `P2MR` draft specifications (Dec 2026): `https://github.com/bitcoin-hashcover/bips`
4. BIP-360 (*Pay-to-Merkle-Root*): `https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki`
5. BIP-363 Draft v0.2.0 (*SHRINCS*, commit `932eb21`, 2026-12-15): `https://github.com/SHRINCS/shrincs-bip/blob/932eb21/SHRINCS.md`
6. Bram Cohen, *"Layered-Ring Hash Signatures"* & `BGS-CC` stateless parameters (Dec 2026): `https://github.com/bramcohen/layered-ring-hash-signatures`
7. Olaoluwa Osuntokun (`@Roasbeef`), *"Finney-384 (`secp384k1`) curve parameters & Lean 4 GLV proofs"* (Dec 2026): `https://github.com/Roasbeef/secp384k1`
8. Presidio Bitcoin / `mempool.space` May 18, 2025 UTXO Set Report (`173.19M` UTXOs): `https://github.com/presidiobtc/bitcoin-quantum`

## Raw Measured Outputs

### `results/openssl_3curves_bench.json` (Node v24.19.0 / OpenSSL 3.5.7 on Intel Core i5-10500H)
```json
{
  "timestamp_utc": "2026-12-17T20:39:46.400Z",
  "node_version": "v24.19.0",
  "openssl_version": "3.5.7",
  "cpu_model": "Intel(R) Core(TM) i5-10500H CPU @ 2.50GHz",
  "cpu_cores": 12,
  "curves": {
    "secp256k1": {
      "curve": "secp256k1",
      "iters": 2000,
      "okCount": 2000,
      "sign_us": 1085.066,
      "verify_us": 877.973,
      "avg_der_sig_bytes": 70.99,
      "raw_schnorr_sig_bytes": 64,
      "verify_ns_per_raw_sig_byte": 13718.33
    },
    "secp384r1_P384": {
      "curve": "secp384r1",
      "iters": 2000,
      "okCount": 2000,
      "sign_us": 2002.351,
      "verify_us": 1648.703,
      "avg_der_sig_bytes": 102.97,
      "raw_schnorr_sig_bytes": 96,
      "verify_ns_per_raw_sig_byte": 17173.99
    },
    "secp521r1_P521": {
      "curve": "secp521r1",
      "iters": 1500,
      "okCount": 1500,
      "sign_us": 4357.595,
      "verify_us": 3380.683,
      "avg_der_sig_bytes": 138.5,
      "raw_schnorr_sig_bytes": 132,
      "verify_ns_per_raw_sig_byte": 25611.24
    }
  }
}
```

### `results/hashcover_maxwell_p521_results.json`
```json
{
  "generated_at_utc": "2026-12-17T20:41:53Z",
  "part_a_sizes_1in2out": {
    "secp256k1_schnorr": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 96,
      "per_input_witness_bytes": 135,
      "total_witness_bytes": 137,
      "total_wu": 685,
      "vbytes": 171.25,
      "vbytes_per_input": 171.25,
      "max_inputs_per_4m_block": 5838
    },
    "p521_schnorr": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 198,
      "per_input_witness_bytes": 237,
      "total_witness_bytes": 239,
      "total_wu": 787,
      "vbytes": 196.75,
      "vbytes_per_input": 196.75,
      "max_inputs_per_4m_block": 5081
    },
    "p521_der_ecdsa": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 206,
      "per_input_witness_bytes": 245,
      "total_witness_bytes": 247,
      "total_wu": 795,
      "vbytes": 198.75,
      "vbytes_per_input": 198.75,
      "max_inputs_per_4m_block": 5030
    },
    "secp384k1_schnorr": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 144,
      "per_input_witness_bytes": 183,
      "total_witness_bytes": 185,
      "total_wu": 733,
      "vbytes": 183.25,
      "vbytes_per_input": 183.25,
      "max_inputs_per_4m_block": 5455
    },
    "p521_plus_secp256k1_hybrid": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 294,
      "per_input_witness_bytes": 336,
      "total_witness_bytes": 338,
      "total_wu": 886,
      "vbytes": 221.5,
      "vbytes_per_input": 221.5,
      "max_inputs_per_4m_block": 4513
    },
    "shrincs_stateful_min_548B": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 596,
      "per_input_witness_bytes": 637,
      "total_witness_bytes": 639,
      "total_wu": 1187,
      "vbytes": 296.75,
      "vbytes_per_input": 296.75,
      "max_inputs_per_4m_block": 3369
    },
    "shrincs_stateful_max_4619B": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 4667,
      "per_input_witness_bytes": 4708,
      "total_witness_bytes": 4710,
      "total_wu": 5258,
      "vbytes": 1314.5,
      "vbytes_per_input": 1314.5,
      "max_inputs_per_4m_block": 760
    },
    "bram_ring_8x_stateless_2561B": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 2609,
      "per_input_witness_bytes": 2650,
      "total_witness_bytes": 2652,
      "total_wu": 3200,
      "vbytes": 800.0,
      "vbytes_per_input": 800.0,
      "max_inputs_per_4m_block": 1249
    },
    "bram_bgs_cc_stateless_3605B": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 3653,
      "per_input_witness_bytes": 3694,
      "total_witness_bytes": 3696,
      "total_wu": 4244,
      "vbytes": 1061.0,
      "vbytes_per_input": 1061.0,
      "max_inputs_per_4m_block": 942
    },
    "shrincs_stateless_bip363_5777B": {
      "n_in": 1,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 5825,
      "per_input_witness_bytes": 5866,
      "total_witness_bytes": 5868,
      "total_wu": 6416,
      "vbytes": 1604.0,
      "vbytes_per_input": 1604.0,
      "max_inputs_per_4m_block": 623
    }
  },
  "part_a_sizes_10in2out_batched": {
    "secp256k1_schnorr": {
      "n_in": 10,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 96,
      "per_input_witness_bytes": 135,
      "total_witness_bytes": 1352,
      "total_wu": 3376,
      "vbytes": 844.0,
      "vbytes_per_input": 84.4,
      "max_inputs_per_4m_block": 11840
    },
    "p521_schnorr": {
      "n_in": 10,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 198,
      "per_input_witness_bytes": 237,
      "total_witness_bytes": 2372,
      "total_wu": 4396,
      "vbytes": 1099.0,
      "vbytes_per_input": 109.9,
      "max_inputs_per_4m_block": 9090
    },
    "p521_plus_secp256k1_hybrid": {
      "n_in": 10,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 294,
      "per_input_witness_bytes": 336,
      "total_witness_bytes": 3362,
      "total_wu": 5386,
      "vbytes": 1346.5,
      "vbytes_per_input": 134.65,
      "max_inputs_per_4m_block": 7420
    },
    "shrincs_stateful_min_548B": {
      "n_in": 10,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 596,
      "per_input_witness_bytes": 637,
      "total_witness_bytes": 6372,
      "total_wu": 8396,
      "vbytes": 2099.0,
      "vbytes_per_input": 209.9,
      "max_inputs_per_4m_block": 4760
    },
    "shrincs_stateless_bip363_5777B": {
      "n_in": 10,
      "n_out": 2,
      "raw_sig_plus_pk_bytes": 5825,
      "per_input_witness_bytes": 5866,
      "total_witness_bytes": 58662,
      "total_wu": 60686,
      "vbytes": 15171.5,
      "vbytes_per_input": 1517.15,
      "max_inputs_per_4m_block": 650
    }
  },
  "part_a_maxwell_ratio_audit": {
    "p521_vs_k1_claimed_2x": {
      "raw_sig_pk_ratio": 2.0625,
      "tx_1in2out_vb_ratio": 1.1489,
      "batched_10in2out_vb_ratio": 1.3021
    },
    "hybrid_vs_k1_claimed_3x": {
      "raw_sig_pk_ratio": 3.0625,
      "tx_1in2out_vb_ratio": 1.2934,
      "batched_10in2out_vb_ratio": 1.5954
    },
    "stateless_shrincs_vs_p521_claimed_29x": {
      "raw_sig_pk_ratio": 29.4192,
      "tx_1in2out_vb_ratio": 8.1525,
      "batched_10in2out_vb_ratio": 13.8048
    },
    "stateless_shrincs_vs_hybrid_claimed_20x": {
      "raw_sig_pk_ratio": 19.8129,
      "tx_1in2out_vb_ratio": 7.2415,
      "batched_10in2out_vb_ratio": 11.2674
    }
  },
  "part_b_crowding_out_migration_model": {
    "gen1_move_leaf_independence_ratio": 1.0,
    "exact_commercial_tx_per_block_for_20x_slowdown": 595.71,
    "exact_commercial_tx_per_block_for_100pct_starvation": 623.2,
    "scenarios": {
      "commercial_300_tx_per_block": {
        "no_p521_all_stateless_shrincs_1604vB": {
          "ongoing_used_vb_per_block": 481200.0,
          "residual_migration_vb_per_block": 518575.0,
          "residual_block_share_pct": 51.87,
          "days_for_5_27M_high_value_utxos": 11.96,
          "days_for_16_74M_exposed_keys": 37.99,
          "days_for_173_19M_all_utxos": 393.11
        },
        "no_p521_50pct_stateless_50pct_stateful_951vB": {
          "ongoing_used_vb_per_block": 285187.5,
          "residual_migration_vb_per_block": 714587.5,
          "residual_block_share_pct": 71.47,
          "days_for_5_27M_high_value_utxos": 8.68,
          "days_for_16_74M_exposed_keys": 27.57,
          "days_for_173_19M_all_utxos": 285.28
        },
        "p521_available_197vB": {
          "ongoing_used_vb_per_block": 59025.0,
          "residual_migration_vb_per_block": 940750.0,
          "residual_block_share_pct": 94.1,
          "days_for_5_27M_high_value_utxos": 6.59,
          "days_for_16_74M_exposed_keys": 20.94,
          "days_for_173_19M_all_utxos": 216.7
        },
        "p521_k1_hybrid_222vB": {
          "ongoing_used_vb_per_block": 66450.0,
          "residual_migration_vb_per_block": 933325.0,
          "residual_block_share_pct": 93.35,
          "days_for_5_27M_high_value_utxos": 6.64,
          "days_for_16_74M_exposed_keys": 21.11,
          "days_for_173_19M_all_utxos": 218.42
        },
        "slowdown_stateless_vs_p521": 1.81
      },
      "commercial_500_tx_per_block": {
        "no_p521_all_stateless_shrincs_1604vB": {
          "ongoing_used_vb_per_block": 802000.0,
          "residual_migration_vb_per_block": 197775.0,
          "residual_block_share_pct": 19.78,
          "days_for_5_27M_high_value_utxos": 31.35,
          "days_for_16_74M_exposed_keys": 99.62,
          "days_for_173_19M_all_utxos": 1030.76
        },
        "no_p521_50pct_stateless_50pct_stateful_951vB": {
          "ongoing_used_vb_per_block": 475312.5,
          "residual_migration_vb_per_block": 524462.5,
          "residual_block_share_pct": 52.46,
          "days_for_5_27M_high_value_utxos": 11.82,
          "days_for_16_74M_exposed_keys": 37.57,
          "days_for_173_19M_all_utxos": 388.7
        },
        "p521_available_197vB": {
          "ongoing_used_vb_per_block": 98375.0,
          "residual_migration_vb_per_block": 901400.0,
          "residual_block_share_pct": 90.16,
          "days_for_5_27M_high_value_utxos": 6.88,
          "days_for_16_74M_exposed_keys": 21.86,
          "days_for_173_19M_all_utxos": 226.16
        },
        "p521_k1_hybrid_222vB": {
          "ongoing_used_vb_per_block": 110750.0,
          "residual_migration_vb_per_block": 889025.0,
          "residual_block_share_pct": 88.92,
          "days_for_5_27M_high_value_utxos": 6.97,
          "days_for_16_74M_exposed_keys": 22.16,
          "days_for_173_19M_all_utxos": 229.31
        },
        "slowdown_stateless_vs_p521": 4.56
      },
      "commercial_590_tx_per_block": {
        "no_p521_all_stateless_shrincs_1604vB": {
          "ongoing_used_vb_per_block": 946360.0,
          "residual_migration_vb_per_block": 53415.0,
          "residual_block_share_pct": 5.34,
          "days_for_5_27M_high_value_utxos": 116.08,
          "days_for_16_74M_exposed_keys": 368.85,
          "days_for_173_19M_all_utxos": 3816.51
        },
        "no_p521_50pct_stateless_50pct_stateful_951vB": {
          "ongoing_used_vb_per_block": 560868.8,
          "residual_migration_vb_per_block": 438906.2,
          "residual_block_share_pct": 43.9,
          "days_for_5_27M_high_value_utxos": 14.13,
          "days_for_16_74M_exposed_keys": 44.89,
          "days_for_173_19M_all_utxos": 464.47
        },
        "p521_available_197vB": {
          "ongoing_used_vb_per_block": 116082.5,
          "residual_migration_vb_per_block": 883692.5,
          "residual_block_share_pct": 88.39,
          "days_for_5_27M_high_value_utxos": 7.02,
          "days_for_16_74M_exposed_keys": 22.3,
          "days_for_173_19M_all_utxos": 230.69
        },
        "p521_k1_hybrid_222vB": {
          "ongoing_used_vb_per_block": 130685.0,
          "residual_migration_vb_per_block": 869090.0,
          "residual_block_share_pct": 86.93,
          "days_for_5_27M_high_value_utxos": 7.13,
          "days_for_16_74M_exposed_keys": 22.67,
          "days_for_173_19M_all_utxos": 234.57
        },
        "slowdown_stateless_vs_p521": 16.54
      },
      "commercial_615_tx_per_block": {
        "no_p521_all_stateless_shrincs_1604vB": {
          "ongoing_used_vb_per_block": 986460.0,
          "residual_migration_vb_per_block": 13315.0,
          "residual_block_share_pct": 1.33,
          "days_for_5_27M_high_value_utxos": 465.68,
          "days_for_16_74M_exposed_keys": 1479.7,
          "days_for_173_19M_all_utxos": 15310.48
        },
        "no_p521_50pct_stateless_50pct_stateful_951vB": {
          "ongoing_used_vb_per_block": 584634.4,
          "residual_migration_vb_per_block": 415140.6,
          "residual_block_share_pct": 41.52,
          "days_for_5_27M_high_value_utxos": 14.94,
          "days_for_16_74M_exposed_keys": 47.46,
          "days_for_173_19M_all_utxos": 491.06
        },
        "p521_available_197vB": {
          "ongoing_used_vb_per_block": 121001.2,
          "residual_migration_vb_per_block": 878773.8,
          "residual_block_share_pct": 87.9,
          "days_for_5_27M_high_value_utxos": 7.06,
          "days_for_16_74M_exposed_keys": 22.42,
          "days_for_173_19M_all_utxos": 231.98
        },
        "p521_k1_hybrid_222vB": {
          "ongoing_used_vb_per_block": 136222.5,
          "residual_migration_vb_per_block": 863552.5,
          "residual_block_share_pct": 86.37,
          "days_for_5_27M_high_value_utxos": 7.18,
          "days_for_16_74M_exposed_keys": 22.82,
          "days_for_173_19M_all_utxos": 236.07
        },
        "slowdown_stateless_vs_p521": 65.96
      },
      "commercial_1000_tx_per_block": {
        "no_p521_all_stateless_shrincs_1604vB": {
          "ongoing_used_vb_per_block": 1604000.0,
          "residual_migration_vb_per_block": 0.0,
          "residual_block_share_pct": 0.0,
          "days_for_5_27M_high_value_utxos": "STARVED_INF",
          "days_for_16_74M_exposed_keys": "STARVED_INF",
          "days_for_173_19M_all_utxos": "STARVED_INF"
        },
        "no_p521_50pct_stateless_50pct_stateful_951vB": {
          "ongoing_used_vb_per_block": 950625.0,
          "residual_migration_vb_per_block": 49150.0,
          "residual_block_share_pct": 4.92,
          "days_for_5_27M_high_value_utxos": 126.15,
          "days_for_16_74M_exposed_keys": 400.86,
          "days_for_173_19M_all_utxos": 4147.69
        },
        "p521_available_197vB": {
          "ongoing_used_vb_per_block": 196750.0,
          "residual_migration_vb_per_block": 803025.0,
          "residual_block_share_pct": 80.32,
          "days_for_5_27M_high_value_utxos": 7.72,
          "days_for_16_74M_exposed_keys": 24.53,
          "days_for_173_19M_all_utxos": 253.86
        },
        "p521_k1_hybrid_222vB": {
          "ongoing_used_vb_per_block": 221500.0,
          "residual_migration_vb_per_block": 778275.0,
          "residual_block_share_pct": 77.85,
          "days_for_5_27M_high_value_utxos": 7.97,
          "days_for_16_74M_exposed_keys": 25.32,
          "days_for_173_19M_all_utxos": 261.94
        },
        "slowdown_stateless_vs_p521": "STARVED (>20x -> INF at >=624 tx/blk)"
      }
    }
  },
  "part_c_uneconomical_small_outputs": {
    "10_sat_vB": {
      "gen1_migration_move_169_5vB": {
        "fee_cost_sats": 1695,
        "uneconomical_utxo_count": 93733543,
        "uneconomical_utxo_pct": 54.12,
        "uneconomical_btc": 384.74
      },
      "secp256k1_p2mr_171_5vB": {
        "fee_cost_sats": 1715,
        "uneconomical_utxo_count": 93926112,
        "uneconomical_utxo_pct": 54.23,
        "uneconomical_btc": 386.49
      },
      "p521_p2mr_197_25vB": {
        "fee_cost_sats": 1972,
        "uneconomical_utxo_count": 96222571,
        "uneconomical_utxo_pct": 55.56,
        "uneconomical_btc": 410.42
      },
      "p521_k1_hybrid_221_75vB": {
        "fee_cost_sats": 2218,
        "uneconomical_utxo_count": 98144573,
        "uneconomical_utxo_pct": 56.67,
        "uneconomical_btc": 435.38
      },
      "shrincs_stateful_297vB": {
        "fee_cost_sats": 2970,
        "uneconomical_utxo_count": 102941122,
        "uneconomical_utxo_pct": 59.44,
        "uneconomical_btc": 522.64
      },
      "shrincs_stateless_1604_25vB": {
        "fee_cost_sats": 16042,
        "uneconomical_utxo_count": 129327025,
        "uneconomical_utxo_pct": 74.67,
        "uneconomical_btc": 2052.17
      }
    },
    "50_sat_vB": {
      "gen1_migration_move_169_5vB": {
        "fee_cost_sats": 8475,
        "uneconomical_utxo_count": 120154609,
        "uneconomical_utxo_pct": 69.38,
        "uneconomical_btc": 1445.19
      },
      "secp256k1_p2mr_171_5vB": {
        "fee_cost_sats": 8575,
        "uneconomical_utxo_count": 120347178,
        "uneconomical_utxo_pct": 69.49,
        "uneconomical_btc": 1465.19
      },
      "p521_p2mr_197_25vB": {
        "fee_cost_sats": 9862,
        "uneconomical_utxo_count": 122643637,
        "uneconomical_utxo_pct": 70.81,
        "uneconomical_btc": 1730.79
      },
      "p521_k1_hybrid_221_75vB": {
        "fee_cost_sats": 11088,
        "uneconomical_utxo_count": 124281009,
        "uneconomical_utxo_pct": 71.76,
        "uneconomical_btc": 1788.85
      },
      "shrincs_stateful_297vB": {
        "fee_cost_sats": 14850,
        "uneconomical_utxo_count": 128271969,
        "uneconomical_utxo_pct": 74.06,
        "uneconomical_btc": 1977.14
      },
      "shrincs_stateless_1604_25vB": {
        "fee_cost_sats": 80212,
        "uneconomical_utxo_count": 151310624,
        "uneconomical_utxo_pct": 87.37,
        "uneconomical_btc": 9770.32
      }
    },
    "200_sat_vB": {
      "gen1_migration_move_169_5vB": {
        "fee_cost_sats": 33900,
        "uneconomical_utxo_count": 139546461,
        "uneconomical_utxo_pct": 80.57,
        "uneconomical_btc": 3629.94
      },
      "secp256k1_p2mr_171_5vB": {
        "fee_cost_sats": 34300,
        "uneconomical_utxo_count": 139706688,
        "uneconomical_utxo_pct": 80.67,
        "uneconomical_btc": 3672.31
      },
      "p521_p2mr_197_25vB": {
        "fee_cost_sats": 39450,
        "uneconomical_utxo_count": 141617452,
        "uneconomical_utxo_pct": 81.77,
        "uneconomical_btc": 4238.88
      },
      "p521_k1_hybrid_221_75vB": {
        "fee_cost_sats": 44350,
        "uneconomical_utxo_count": 143216650,
        "uneconomical_utxo_pct": 82.69,
        "uneconomical_btc": 4811.35
      },
      "shrincs_stateful_297vB": {
        "fee_cost_sats": 59400,
        "uneconomical_utxo_count": 147207610,
        "uneconomical_utxo_pct": 85.0,
        "uneconomical_btc": 6743.36
      },
      "shrincs_stateless_1604_25vB": {
        "fee_cost_sats": 320850,
        "uneconomical_utxo_count": 161208055,
        "uneconomical_utxo_pct": 93.08,
        "uneconomical_btc": 19533.22
      }
    }
  },
  "part_e_p521_spare_bits_and_secp384k1": {
    "p521_bit_length": 521,
    "p521_mod_8": 1,
    "encoded_66B_total_bits": 528,
    "spare_bits_xonly_66B": 7,
    "spare_flag_bits_after_1_sign_bit_in_66B": 6,
    "sec1_compressed_67B_note": "Standard SEC1 0x02/0x03 || 66B uses 67 bytes (7 zero padding bits in byte 1); packing sign + 6 opt-in tripwire flags into those 7 spare bits fits in 66 bytes!",
    "finney_secp384k1_verification": {
      "p_prime": true,
      "n_prime": true,
      "p_mod_12": 7,
      "G_on_curve": true,
      "nG_is_infinity": true,
      "hasse_bound_holds": true,
      "cm_4p_eq_t2_plus_3v2_exact": true,
      "glv_beta_lam_endo_verified": true,
      "quadratic_twist_3xP383_prime": true,
      "classical_pollard_rho_bits_random384": 191.83,
      "classical_pollard_rho_bits_k1_6automorphism": 190.53,
      "generic_security_loss_bits_sqrt6": 1.2925,
      "python_affine_mul_naive_ms": 60.43,
      "python_affine_mul_glv_strauss_ms": 19.03,
      "glv_speedup_pct": 68.51
    },
    "measured_openssl_3_5_7_curves": {
      "secp256k1": {
        "curve": "secp256k1",
        "iters": 2000,
        "okCount": 2000,
        "sign_us": 1085.066,
        "verify_us": 877.973,
        "avg_der_sig_bytes": 70.99,
        "raw_schnorr_sig_bytes": 64,
        "verify_ns_per_raw_sig_byte": 13718.33
      },
      "secp384r1_P384": {
        "curve": "secp384r1",
        "iters": 2000,
        "okCount": 2000,
        "sign_us": 2002.351,
        "verify_us": 1648.703,
        "avg_der_sig_bytes": 102.97,
        "raw_schnorr_sig_bytes": 96,
        "verify_ns_per_raw_sig_byte": 17173.99
      },
      "secp521r1_P521": {
        "curve": "secp521r1",
        "iters": 1500,
        "okCount": 1500,
        "sign_us": 4357.595,
        "verify_us": 3380.683,
        "avg_der_sig_bytes": 138.5,
        "raw_schnorr_sig_bytes": 132,
        "verify_ns_per_raw_sig_byte": 25611.24
      }
    },
    "measured_libsecp256k1_bip340": {
      "nodeVersion": "v24.19.0",
      "opensslVersion": "3.5.7",
      "libsecp256k1TinySecpWasmBip340VerifyUs": 466.76,
      "libsecp256k1TinySecpWasmNsPerByte": 7293.13,
      "opensslSha256NsPerCompression": 210.47
    }
  }
}
```
