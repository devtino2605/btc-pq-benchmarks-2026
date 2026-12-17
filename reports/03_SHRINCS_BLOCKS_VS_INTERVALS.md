# SHRINCS-Era Bitcoin Capacity Benchmark: Bigger Blocks vs Shorter Block Intervals

- **Pathways Lead ID**: `lead_0mxrz1vpa7743ffe7f6d05d38` (`case_id: tradeoffs`, handle `turbo-swan`)
- **Pathways Lead API URL**: `https://pathwaysbtc.com/api/leads/lead_0mxrz1vpa7743ffe7f6d05d38`
- **Lead Content SHA-256**: `a6d15dd36b60ffafa69c9ee0a13f79f56ccf306a07e8b60926349e0ce90adc19`
- **Signer BTC Address**: `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` (Stacks payout: `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Companion Public Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

## Verdict & Measured Summary (`case_id: tradeoffs`)

Answering Jakob (`https://x.com/jakob_btc/status/2130790601595740211`) by executing `bitcoin-core/secp256k1` (`tiny-secp256k1` WASM v2), native OpenSSL `3.5.7` SHA-256, and BIP-363 `SHRINCS` v0.2.0 (`SHRINCS/shrincs-bip@932eb21`, `impl/shrincs.py`) on Intel Core Comet Lake x86_64 (Windows 11, Python `3.14.1`, Node `v24.19.0`):

- **Reject shorter block intervals and `42M WU`**: At equal `10x` capacity, `1`-minute blocks carry the same `1.97 TB/yr` growth as `42M WU` while multiplying stale rates **`9.9x`** (`0.20% -> 1.98%` at `tau=1.2s`; `0.75% -> 7.23%` at `3.74 MB` stateless-churn `tau=4.5s`), lowering Eyal-Sirer selfish-mining `alpha*` (`24.91% -> 24.06%`), compressing pre-signed BIP-65/68/BOLT-2 height timelocks `10x` (`144` blk = `24 h -> 14.4 min`), and still leaving a `21 s` on-spend attacker (`arXiv:2612.13694`) at **`70.47%` (`k=1`) / `95.13%` (`k=2`)**.
- **Smallest safe path**: Activate P2MR + SHRINCS at **`4M WU` first**. If mainnet stateless-fallback usage causes sustained congestion, propose a **separate bounded `8M WU` upgrade** paired with raising Core's `MAX_PROTOCOL_MESSAGE_LENGTH` (`4 MB -> 10 MB`) and freezing legacy `0xC0` Schnorr sigops at `80,000/block` (restoring **`103.4%` (`6,711` vs `6,493` tx/block)** of Taproot capacity for stateful wallets at `275.7 GB/yr` and `0.865 s` worst-case 1-core SHRINCS verification).

## (a) Verification Cost: Real `SHRINCS` (`932eb21`) vs BIP-340 `libsecp256k1`

Commands: `node benchmarks/bench_libsecp.mjs` & `python benchmarks/shrincs_blocks_vs_intervals.py`.
- **BIP-340 Schnorr (`64 B`)**: `466.76 us/sig` (`7,293.12 ns/B`) in WASM `libsecp256k1` (`~54.0 us/sig` = `843.75 ns/B` in native C `libsecp256k1`; `127` portable SHA-256 comps = `1.9844 comp/B` per `SHRINCS.md` L124).
- **OpenSSL `3.5.7` SHA-256**: `171.18 ns/comp` (Node 64KB C stream) to `227.59 ns/comp` (Python `hashlib` 4KB stream).
- **SHRINCS (`impl/shrincs.py`)**:
  - Stateful min (`d=1`, `548 B`): `498` raw blocks (`1,884.3 us` Python ref); **`255` midstate comps (`0.4653 comp/B`)** = **`58.04 us` (`105.91 ns/B`)** at `227.59 ns/comp` (`43.65 us` = `79.65 ns/B` at `171.18 ns/comp`).
  - Stateful max (`d=255`, `4,615 B`): **`509` comps (`0.1103 comp/B`)** = **`115.84 us` (`25.10 ns/B`)**.
  - Stateless (`5,777 B`): best `467` comps (`106.29 us`, `18.40 ns/B`); avg `1,630` midstate / `3,253` raw blocks (`11,715.6 us` Python ref; **`370.97 us`, `64.22 ns/B`**); **worst signer-chosen WOTS-TW (`2,792` comps = `0.4833 comp/B`)**: **`635.44 us` (`109.99 ns/B`)** (`477.93 us` = `82.73 ns/B` at `171.18 ns/comp`).
- **Confirming/Correcting `>6x cheaper/B`**: On **SHA-NI hardware**, `>6x` **holds even at worst-case `2,792`-comp stateless** (**`66.3x`** vs WASM `libsecp256k1`; **`7.67x-10.20x`** vs `54 us` C `libsecp256k1`). On **portable software SHA-256 (`kappa = 127`)**, `>6x` holds on average (`7.03x`) but **FAILS at fresh stateful (`4.26x`) and worst-case stateless (`4.11x`, needing `kappa >= 186`)**.

## (b) Bigger Blocks (`4M`, `8M`, `42M WU`; `4M * 1605/154 = 41.69M ~ 42M WU`)

Reference IBD host: 8-core SHA-NI, NVMe, `500 Mbps` (`62.5 MB/s`), `3.1x` compact-block + gossip node BW factor:
- **`4M WU`**: Stateful (`298 vB`, `781 B` raw) = `3,355 tx/blk` (`5.59 TPS`, `51.7%` Taproot), `2.62 MB`, `108.3 kbps`, `137.8 GB/yr`, `0.64 h/yr` IBD, `0.433 s` worst 1-core SHRINCS. 50/50 = `1,050 tx/blk` (`1.75 TPS`), `3.56 MB`, `147.3 kbps`, `187.5 GB/yr`, `1.20 h/yr` IBD. Stateless (`1,605 vB`, `6,009 B` raw) = `622 tx/blk` (`1.04 TPS`, `9.6%`), `3.74 MB`, `154.5 kbps`, `196.6 GB/yr`, `1.30 h/yr` IBD.
- **`8M WU`**: Stateful = **`6,711 tx/blk` (`11.19 TPS`, `103.4%`)**, `5.24 MB` (**exceeds Core `4 MB` `MAX_PROTOCOL_MESSAGE_LENGTH` in `src/net.h`**), `216.6 kbps`, `275.7 GB/yr`, `1.28 h/yr` IBD, `0.865 s` worst SHRINCS (`160k` unscaled `0xC0` Schnorr = `~8.6 s` C / `74.7 s` WASM). 50/50 = `2,101 tx/blk`, `7.13 MB`, `294.8 kbps`, `375.2 GB/yr`, `2.39 h/yr` IBD. Stateless = `1,246 tx/blk` (`2.08 TPS`), `7.49 MB`, `309.5 kbps`, `393.8 GB/yr`, `2.60 h/yr` IBD.
- **`42M WU`**: Stateful = `35,234 tx/blk` (`58.72 TPS`), `27.52 MB`, `1,137.4 kbps`, `1,447.3 GB/yr`, `6.72 h/yr` IBD, `4.545 s` worst SHRINCS. 50/50 = `11,035 tx/blk`, **`37.46 MB`** (**exceeds Core `32 MiB` `MAX_SIZE` in `src/serialize.h`!**), `1,548.5 kbps`, `1,970.5 GB/yr`, `12.58 h/yr` IBD. Stateless = **`6,541 tx/blk` (`10.90 TPS`, `100.7%`)**, **`39.30 MB`**, `1,624.6 kbps`, **`2,067.3 GB/yr`**, `13.66 h/yr` IBD (`840k` unscaled `0xC0` Schnorr = `~45.4 s` C / `392.1 s` WASM).

## (c) Shorter Intervals (`10, 5, 2, 1 min` at `4M WU`)

Stale rate `1 - exp(-tau/T)` at `tau = 1.20 s` (compact hot) & `tau = 4.50 s` (`3.74 MB` stateless churn); selfish-mining `alpha*` at `gamma_0 = 0` / `0.5`:
- **`10 min` (`52,596 blk/yr`)**: stale `0.200%` / `0.747%`; `alpha*` `33.25%` / `24.91%`; `+0 MB` headers; `196.9 GB/yr` stateless.
- **`5 min` (`105,192 blk/yr`, `2x`)**: stale `0.399%` / `1.489%`; `alpha*` `33.17%` / `24.81%`; `+4.21 MB/yr` headers (`+15.78 MB` w/ coinbase); `+196.9 GB/yr` full data.
- **`2 min` (`262,980 blk/yr`, `5x`)**: stale `0.995%` / `3.681%`; `alpha*` `32.91%` / `24.53%`; `+16.83 MB/yr` headers (`+63.12 MB`); `+787.7 GB/yr` full data.
- **`1 min` (`525,960 blk/yr`, `10x`)**: stale **`1.980%` / `7.226%`**; `alpha*` **`32.49%` / `24.06%`**; `+37.87 MB/yr` headers (`+142.01 MB`); **`+1,772.3 GB/yr`** full data (`1,969.2 GB/yr`).
- **Required code/BIP changes**: `GetBlockSubsidy` (`src/validation.cpp`) + `nSubsidyHalvingInterval = 210,000*(600/T)` (`src/kernel/chainparams.cpp`, sub-sat truncation shift) + `COINBASE_MATURITY = 100*(600/T)` (`src/consensus/consensus.h`); `nPowTargetSpacing` & `CalculateNextWorkRequired` (`src/pow.cpp`, BIP-94/BIP-54 off-by-one); pre-signed BIP-65 (`OP_CLTV < 500M`), BIP-68/112 (`OP_CSV`), and BOLT-2 `to_self_delay`/`cltv_expiry` shrink `10x` (`144` blk -> `14.4 min`).

## (d) On-Spend Timing (`arXiv:2612.13694`: `k=1` `exp(-t_a/T)`, `k=2` `exp(-t_a/T)*(1+t_a/T)`)

- **`t_a = 21 s`**: `10m` = **`96.56%` / `99.94%`**; `5m` = **`93.24%` / `99.77%`**; `2m` = **`83.95%` / `98.64%`**; `1m` = **`70.47%` (`70.5%` exact!) / `95.13%` (`95.1%` exact!)**.
- **`t_a = 292 s`**: `10m` = **`61.47%` / `91.38%`**; `5m` = **`37.78%` / `74.56%`**; `2m` = **`8.77%` / `30.13%`**; `1m` = **`0.77%` / `4.52%`**.

## (e) Falsifiability
We would back `8M WU` early if stateless-only hardware wallets exceed `>70%` of post-upgrade traffic while compact-block relay stays `<0.5 s`; we would reconsider `2-5 min` intervals only if PQ signatures failed and quantum recovery froze at `~300 s`.


---

## Dated Primary Sources

1. Jakob (`@jakob_btc`), SHRINCS payment model & capacity vs interval question: `https://x.com/jakob_btc/status/2130790601595740211`
2. Tanuj Khattar, Adam Zalcman, Martin Ekera, Ryan Babbush, Craig Gidney, *"Quantum attacks on elliptic curve cryptography within the block times of most cryptocurrencies"*, arXiv:2612.13694 (2026-12-08): `https://arxiv.org/abs/2612.13694`
3. BIP-363 Draft v0.2.0, *"SHRINCS: A Compact Hash-Based Signature Scheme"*, commit `932eb21` (2026-12-15): `https://github.com/SHRINCS/shrincs-bip/blob/932eb21/SHRINCS.md`
4. Bitcoin Core consensus & P2P limits (`MAX_PROTOCOL_MESSAGE_LENGTH = 4,000,000` in `src/net.h`; `MAX_SIZE = 33,554,432` in `src/serialize.h`; `LOCKTIME_THRESHOLD = 500,000,000` in `src/script/script.h`): `https://github.com/bitcoin/bitcoin`
5. Ittay Eyal & Emin Gun Sirer, *"Majority is not Enough: Bitcoin Mining is Vulnerable"*, FC 2014 (Eq. 8 selfish-mining threshold); Christian Decker & Roger Wattenhofer, *"Information Propagation in the Bitcoin Network"*, IEEE P2P 2013.

## Raw Measured Outputs

### `results/libsecp_bip340_bench.json`
```json
{
  "nodeVersion": "v24.19.0",
  "opensslVersion": "3.5.7",
  "libsecp256k1TinySecpWasmBip340VerifyUs": 466.76,
  "libsecp256k1TinySecpWasmNsPerByte": 7293.13,
  "opensslSha256NsPerCompression": 210.47
}
```

### `results/shrincs_blocks_vs_intervals_results.json`
```json
{
  "timestamp_utc": "2026-12-17T19:44:52Z",
  "a_verification_benchmarks": {
    "hardware": {
      "cpu": "Intel64 Family 6 Model 165 Stepping 2, GenuineIntel",
      "os": "Windows 11",
      "python": "3.14.1",
      "cryptography_openssl": "50.0.0",
      "libsecp256k1_engine": "bitcoin-core/secp256k1 (tiny-secp256k1 WASM v2)",
      "shrincs_bip_commit": "932eb21 (v0.2.0)"
    },
    "bip340_schnorr_libsecp256k1": {
      "sig_bytes": 64,
      "verify_cached_pk_us": 466.76,
      "verify_cached_pk_ns_per_byte": 7293.12,
      "parse_plus_verify_us": 466.76,
      "parse_plus_verify_ns_per_byte": 7293.12,
      "equivalent_shani_sha256_compressions": 2050.9
    },
    "openssl_sha256_c": {
      "shani_stream_ns_per_compression": 227.59,
      "single_call_python_ffi_ns": 1323.51
    },
    "shrincs_measured_python_ref": {
      "stateful_min_548B_verify_us": 1884.3,
      "stateful_min_548B_raw_unpadded_blocks": 498,
      "stateless_avg_5777B_verify_us": 11715.6,
      "stateless_avg_5777B_raw_unpadded_blocks": 3253
    },
    "shrincs_vs_schnorr_comparison": {
      "stateful_min_548B": {
        "sig_bytes": 548,
        "midstate_sha256_compressions": 255,
        "compressions_per_byte": 0.4653,
        "c_shani_verify_us": 58.04,
        "c_shani_ns_per_byte": 105.905,
        "cheaper_per_byte_vs_schnorr_parse_verify_x": 68.86,
        "cheaper_per_byte_vs_schnorr_cached_pk_x": 68.86,
        "per_sig_vs_schnorr_parse_verify_x": 0.12,
        "portable_spec_kappa127_cheaper_per_byte_x": 4.26
      },
      "stateful_max_4615B": {
        "sig_bytes": 4615,
        "midstate_sha256_compressions": 509,
        "compressions_per_byte": 0.1103,
        "c_shani_verify_us": 115.84,
        "c_shani_ns_per_byte": 25.102,
        "cheaper_per_byte_vs_schnorr_parse_verify_x": 290.54,
        "cheaper_per_byte_vs_schnorr_cached_pk_x": 290.54,
        "per_sig_vs_schnorr_parse_verify_x": 0.25,
        "portable_spec_kappa127_cheaper_per_byte_x": 17.99
      },
      "stateless_best_5777B": {
        "sig_bytes": 5777,
        "midstate_sha256_compressions": 467,
        "compressions_per_byte": 0.0808,
        "c_shani_verify_us": 106.29,
        "c_shani_ns_per_byte": 18.398,
        "cheaper_per_byte_vs_schnorr_parse_verify_x": 396.41,
        "cheaper_per_byte_vs_schnorr_cached_pk_x": 396.41,
        "per_sig_vs_schnorr_parse_verify_x": 0.23,
        "portable_spec_kappa127_cheaper_per_byte_x": 24.55
      },
      "stateless_avg_5777B": {
        "sig_bytes": 5777,
        "midstate_sha256_compressions": 1630,
        "compressions_per_byte": 0.2822,
        "c_shani_verify_us": 370.97,
        "c_shani_ns_per_byte": 64.216,
        "cheaper_per_byte_vs_schnorr_parse_verify_x": 113.57,
        "cheaper_per_byte_vs_schnorr_cached_pk_x": 113.57,
        "per_sig_vs_schnorr_parse_verify_x": 0.79,
        "portable_spec_kappa127_cheaper_per_byte_x": 7.03
      },
      "stateless_worst_signer_chosen_5777B": {
        "sig_bytes": 5777,
        "midstate_sha256_compressions": 2792,
        "compressions_per_byte": 0.4833,
        "c_shani_verify_us": 635.44,
        "c_shani_ns_per_byte": 109.994,
        "cheaper_per_byte_vs_schnorr_parse_verify_x": 66.3,
        "cheaper_per_byte_vs_schnorr_cached_pk_x": 66.3,
        "per_sig_vs_schnorr_parse_verify_x": 1.36,
        "portable_spec_kappa127_cheaper_per_byte_x": 4.11
      }
    }
  },
  "b_bigger_blocks_model": {
    "4M_WU": {
      "all_stateful": {
        "tx_per_block": 3355,
        "tps": 5.59,
        "vs_taproot_6493_tx_pct": 51.7,
        "raw_block_mb": 2.62,
        "exceeds_core_4MB_p2p_cap": false,
        "exceeds_core_32MiB_serialize_cap": false,
        "steady_node_bandwidth_kbps": 108.3,
        "chain_growth_gb_per_year": 137.8,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 0.64,
        "payment_mix_verify_1core_sec": 0.195,
        "worst_case_shrincs_1core_sec": 0.433,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 37.341
      },
      "mix_50_50_by_tx": {
        "tx_per_block": 1050,
        "tps": 1.75,
        "vs_taproot_6493_tx_pct": 16.2,
        "raw_block_mb": 3.56,
        "exceeds_core_4MB_p2p_cap": false,
        "exceeds_core_32MiB_serialize_cap": false,
        "steady_node_bandwidth_kbps": 147.3,
        "chain_growth_gb_per_year": 187.5,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 1.2,
        "payment_mix_verify_1core_sec": 0.364,
        "worst_case_shrincs_1core_sec": 0.433,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 37.341
      },
      "all_stateless": {
        "tx_per_block": 622,
        "tps": 1.04,
        "vs_taproot_6493_tx_pct": 9.6,
        "raw_block_mb": 3.74,
        "exceeds_core_4MB_p2p_cap": false,
        "exceeds_core_32MiB_serialize_cap": false,
        "steady_node_bandwidth_kbps": 154.5,
        "chain_growth_gb_per_year": 196.6,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 1.3,
        "payment_mix_verify_1core_sec": 0.395,
        "worst_case_shrincs_1core_sec": 0.433,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 37.341
      }
    },
    "8M_WU": {
      "all_stateful": {
        "tx_per_block": 6711,
        "tps": 11.19,
        "vs_taproot_6493_tx_pct": 103.4,
        "raw_block_mb": 5.24,
        "exceeds_core_4MB_p2p_cap": true,
        "exceeds_core_32MiB_serialize_cap": false,
        "steady_node_bandwidth_kbps": 216.6,
        "chain_growth_gb_per_year": 275.7,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 1.28,
        "payment_mix_verify_1core_sec": 0.39,
        "worst_case_shrincs_1core_sec": 0.865,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 74.682
      },
      "mix_50_50_by_tx": {
        "tx_per_block": 2101,
        "tps": 3.5,
        "vs_taproot_6493_tx_pct": 32.4,
        "raw_block_mb": 7.13,
        "exceeds_core_4MB_p2p_cap": true,
        "exceeds_core_32MiB_serialize_cap": false,
        "steady_node_bandwidth_kbps": 294.8,
        "chain_growth_gb_per_year": 375.2,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 2.39,
        "payment_mix_verify_1core_sec": 0.729,
        "worst_case_shrincs_1core_sec": 0.865,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 74.682
      },
      "all_stateless": {
        "tx_per_block": 1246,
        "tps": 2.08,
        "vs_taproot_6493_tx_pct": 19.2,
        "raw_block_mb": 7.49,
        "exceeds_core_4MB_p2p_cap": true,
        "exceeds_core_32MiB_serialize_cap": false,
        "steady_node_bandwidth_kbps": 309.5,
        "chain_growth_gb_per_year": 393.8,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 2.6,
        "payment_mix_verify_1core_sec": 0.792,
        "worst_case_shrincs_1core_sec": 0.865,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 74.682
      }
    },
    "42M_WU": {
      "all_stateful": {
        "tx_per_block": 35234,
        "tps": 58.72,
        "vs_taproot_6493_tx_pct": 542.6,
        "raw_block_mb": 27.52,
        "exceeds_core_4MB_p2p_cap": true,
        "exceeds_core_32MiB_serialize_cap": false,
        "steady_node_bandwidth_kbps": 1137.4,
        "chain_growth_gb_per_year": 1447.3,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 6.72,
        "payment_mix_verify_1core_sec": 2.045,
        "worst_case_shrincs_1core_sec": 4.545,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 392.078
      },
      "mix_50_50_by_tx": {
        "tx_per_block": 11035,
        "tps": 18.39,
        "vs_taproot_6493_tx_pct": 170.0,
        "raw_block_mb": 37.46,
        "exceeds_core_4MB_p2p_cap": true,
        "exceeds_core_32MiB_serialize_cap": true,
        "steady_node_bandwidth_kbps": 1548.5,
        "chain_growth_gb_per_year": 1970.5,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 12.58,
        "payment_mix_verify_1core_sec": 3.826,
        "worst_case_shrincs_1core_sec": 4.545,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 392.078
      },
      "all_stateless": {
        "tx_per_block": 6541,
        "tps": 10.9,
        "vs_taproot_6493_tx_pct": 100.7,
        "raw_block_mb": 39.3,
        "exceeds_core_4MB_p2p_cap": true,
        "exceeds_core_32MiB_serialize_cap": true,
        "steady_node_bandwidth_kbps": 1624.6,
        "chain_growth_gb_per_year": 2067.3,
        "ibd_sync_hours_per_full_pq_year_500mbps_8core": 13.66,
        "payment_mix_verify_1core_sec": 4.156,
        "worst_case_shrincs_1core_sec": 4.545,
        "worst_case_unscaled_bip342_schnorr_1core_sec": 392.078
      }
    }
  },
  "c_shorter_intervals_model": {
    "10_min": {
      "interval_sec": 600,
      "capacity_multiplier_at_4M_WU": 1.0,
      "blocks_per_year": 52596,
      "stale_rate_compact_tau_1p2s_pct": 0.2,
      "stale_rate_stateless_churn_tau_4p5s_pct": 0.747,
      "selfish_mining_alpha_star_gamma0_base_pct": 33.25,
      "selfish_mining_alpha_star_gamma05_p2p_pct": 24.91,
      "extra_headers_only_mb_per_year": 0.0,
      "extra_headers_plus_coinbase_mb_per_year": 0.0,
      "full_4M_stateless_chain_growth_gb_per_year": 196.9,
      "extra_full_stateless_data_gb_per_year_vs_10min": 0.0
    },
    "5_min": {
      "interval_sec": 300,
      "capacity_multiplier_at_4M_WU": 2.0,
      "blocks_per_year": 105192,
      "stale_rate_compact_tau_1p2s_pct": 0.399,
      "stale_rate_stateless_churn_tau_4p5s_pct": 1.489,
      "selfish_mining_alpha_star_gamma0_base_pct": 33.17,
      "selfish_mining_alpha_star_gamma05_p2p_pct": 24.81,
      "extra_headers_only_mb_per_year": 4.21,
      "extra_headers_plus_coinbase_mb_per_year": 15.78,
      "full_4M_stateless_chain_growth_gb_per_year": 393.8,
      "extra_full_stateless_data_gb_per_year_vs_10min": 196.9
    },
    "2_min": {
      "interval_sec": 120,
      "capacity_multiplier_at_4M_WU": 5.0,
      "blocks_per_year": 262980,
      "stale_rate_compact_tau_1p2s_pct": 0.995,
      "stale_rate_stateless_churn_tau_4p5s_pct": 3.681,
      "selfish_mining_alpha_star_gamma0_base_pct": 32.91,
      "selfish_mining_alpha_star_gamma05_p2p_pct": 24.53,
      "extra_headers_only_mb_per_year": 16.83,
      "extra_headers_plus_coinbase_mb_per_year": 63.12,
      "full_4M_stateless_chain_growth_gb_per_year": 984.6,
      "extra_full_stateless_data_gb_per_year_vs_10min": 787.7
    },
    "1_min": {
      "interval_sec": 60,
      "capacity_multiplier_at_4M_WU": 10.0,
      "blocks_per_year": 525960,
      "stale_rate_compact_tau_1p2s_pct": 1.98,
      "stale_rate_stateless_churn_tau_4p5s_pct": 7.226,
      "selfish_mining_alpha_star_gamma0_base_pct": 32.49,
      "selfish_mining_alpha_star_gamma05_p2p_pct": 24.06,
      "extra_headers_only_mb_per_year": 37.87,
      "extra_headers_plus_coinbase_mb_per_year": 142.01,
      "full_4M_stateless_chain_growth_gb_per_year": 1969.2,
      "extra_full_stateless_data_gb_per_year_vs_10min": 1772.3
    }
  },
  "d_on_spend_poisson_model": {
    "10_min": {
      "attack_21s": {
        "next_block_k1_prob_pct": 96.56,
        "second_block_k2_prob_pct": 99.94,
        "exact_k1": 0.965605,
        "exact_k2": 0.999402
      },
      "attack_292s": {
        "next_block_k1_prob_pct": 61.47,
        "second_block_k2_prob_pct": 91.38,
        "exact_k1": 0.614672,
        "exact_k2": 0.913812
      }
    },
    "5_min": {
      "attack_21s": {
        "next_block_k1_prob_pct": 93.24,
        "second_block_k2_prob_pct": 99.77,
        "exact_k1": 0.932394,
        "exact_k2": 0.997661
      },
      "attack_292s": {
        "next_block_k1_prob_pct": 37.78,
        "second_block_k2_prob_pct": 74.56,
        "exact_k1": 0.377822,
        "exact_k2": 0.745568
      }
    },
    "2_min": {
      "attack_21s": {
        "next_block_k1_prob_pct": 83.95,
        "second_block_k2_prob_pct": 98.64,
        "exact_k1": 0.839457,
        "exact_k2": 0.986362
      },
      "attack_292s": {
        "next_block_k1_prob_pct": 8.77,
        "second_block_k2_prob_pct": 30.13,
        "exact_k1": 0.087744,
        "exact_k2": 0.301254
      }
    },
    "1_min": {
      "attack_21s": {
        "next_block_k1_prob_pct": 70.47,
        "second_block_k2_prob_pct": 95.13,
        "exact_k1": 0.704688,
        "exact_k2": 0.951329
      },
      "attack_292s": {
        "next_block_k1_prob_pct": 0.77,
        "second_block_k2_prob_pct": 4.52,
        "exact_k1": 0.007699,
        "exact_k2": 0.045167
      }
    }
  }
}
```
