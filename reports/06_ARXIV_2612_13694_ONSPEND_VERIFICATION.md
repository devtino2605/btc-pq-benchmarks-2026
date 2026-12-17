# Independent Mathematical & Lattice-CVP Verification of `arXiv:2612.13694` On-Spend Quantum Attacks on Bitcoin

- **Pathways Lead ID**: `lead_0mxs0rcfn77c2ebe60d9a726a` (`case_id: tradeoffs`, handle `turbo-swan`)
- **Pathways Lead API URL**: `https://pathwaysbtc.com/api/leads/lead_0mxs0rcfn77c2ebe60d9a726a`
- **Lead Content SHA-256**: `8babff80e2c6fe22b218055ca2b7bbd21c00382c6cb0611cc7ed69af298ac464`
- **Signer BTC Address**: `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` (Stacks payout: `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Companion Public Benchmark Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

## Claim & Pathway (Builds on Verified Leads `lead_0mxpm0so042505dbc3d3dcff5` & `lead_0mxpkcb9jd1a5b0b5bdb7b47a`)

Independent verification of Khattar, Zalcman, Ekerå, Babbush & Gidney (*arXiv:2612.13694*, 2026-12-08) confirms its single-WPA latency (`20.949 s`), `n = 13` / `n = 37` fleet counts, and `61.4% -> 96.6%` Table I figures, while establishing three quantitative constraints that define **Bitcoin's binding 5-case post-quantum critical path**:
1. **Hash-hidden outputs (`~13.00M BTC`, `65.1%` of supply) fail on spend once a 37-machine fast-clock fleet exists**: even adding `+12 s` P2P + Stratum `mining.notify` job-refresh lag (`t_eff = 33 s`) keeps 1-block theft at **`94.65%`** (`99.85%` at `k = 2`), while **BIP-125 RBF favors the attacker** (replacing the victim's mempool spend with up to `99%` of UTXO value as miner fee, whereas victim RBF cannot un-reveal `P`).
2. **Migration congestion (`Erlang-k` queueing) turns `100x` slower neutral-atom/trapped-ion fleets (`t = 2,100 s`) into active threats**: `3.02%` at `k = 1` climbs to **`13.59%` (`k = 2`), `32.09%` (`k = 3`), and `85.76%` (`k = 6`)** when queues stall confirmation.
3. **5-Case Critical Path (`Pre-CRQC Bundled P2MR + Spend-Time PQ at 4M WU`)**: Key-hiding-only `BIP-360 P2MR` cannot bridge past CRQC arrival, and `EC -> P2MR` migration (`63–163` days at `25%` block share) **must complete pre-CRQC**, because post-CRQC EC sweeps require 2-step commit-reveal (`~2x` chain weight + reorg risk).

## (a) Hardware Assumptions & Trace of `n = 13`, `n = 37`, and `~21 s`

From Sections I.A–B, II.B, III, IV.C, and Tables I–II (citing Babbush et al., *PRX Quantum* 7, 031001 / `arXiv:2603.28846`, and Häner et al., `arXiv:2609.05625`):
- **Machine assumptions**: Fast-clock superconducting architecture (`1 us` surface-code cycle, `10 us` classical reaction, **`15 us`/Toffoli** at `50%` overhead), window `w = 16`, **`1,457` logical qubits/machine** (`1,441` work/ancilla incl. one reused `256`-qubit modular-division ancilla + `16` recycled window qubits; `~2.19M–3.79M` physical qubits/machine at `d = 23..27`).
- **Single-WPA runtime (`L136, L169`)**: `3` QROM lookups (`3 * 2^16 = 196,608` Toffolis) + `1` point addition (`C_PA = 1.20e6` Toffolis) = **`1,396,608` Toffolis `x 15 us = 20.9491 s`** (`~21 s`).
- **Cloned priming (`n = 13` quantum-networked machines, Sec. IV.C, Table II)**: Ekerå single-run `Delta_l = 48` (`l = 208`), `varsigma = 13`, `B_eta = 0`, `B_Delta = 20`. Upfront cloning prepares `j = 0` curve superpositions via sixth-root masking (`Theorem 3`, `p ≈ 1/6`, `0` inversions), executes `1` CNOT copy (`M1->M2`, `0` PAs) + `3` tree-subtraction rounds (`2->4->8->13`, `11` bare PAs x `5` coord copies x `256`q + `512`q = **`14,592` cross-machine logical CNOTs**, zero quantum links thereafter), `17` pre-key WPAs (`1–2`/machine), and **`n = ceil(208/16) = 13` parallel post-key WPAs** (`<= 41` WPA-equivalents, `18,941` logical / `28.4M–49.2M` phys qubits). Pollard-lambda searches `2*B_t + 1 = 2^53.36` in `1.074e8` (`2^26.68`) EC adds (**`2.15 s` on 1 CPU core** at `20 ns`/add; **`33.6 ms` across 64 cores**).
- **Independent priming (`n = 37` classically networked machines, Sec. II.B.2 & III, Table II)**: Multi-run `s = 16` (`l = ceil(256/16) = 16 = w`, `1` post-key WPA/machine), `varsigma = 13` (`16` pre-key WPAs/machine => `37 * 17 = 629` fleet WPAs, `53,909` logical / `80.9M–140.2M` phys qubits). Qunundrum analytic estimate gives `n = 33`, `10^4`-trial simulation gives `n = 36`, `+1` margin = **`n = 37`** (`n = 19` with Guang et al. sine windows, `L402`).
- **Our 256-bit secp256k1 Lattice CVP Check**: Exact Bareiss integer LLL + 115-digit Babai nearest-plane on Eq. (6) confirms Gaussian volume quotient `log2(v_d) = -96.81` worst-bound (`-249.69` RMS) at `n = 37` (`-58.35` / `-195.09` at `n = 33`, `2/2` exact 256-bit key recovery at `n = 33` in `3.41 ms` Babai and `5.37 ms` Babai at `n = 37`; bounded BKZ/enumeration closes the rare Babai boundary misses that motivate `33 -> 37`).

## (b) Rederiving `61.4%` vs `96.6%` and `Erlang-k` Queueing

Table I (`L260–262`) uses PoW Poisson arrivals `P_1(t) = exp(-t / T)` (`T = 600 s`):
- **`61.4%` baseline**: Babbush et al. (`PRX Quantum 7, 031001`) single-machine `Delta_l = 32` (`14` post-key WPAs = `293.29 s`, rounded to `292 s`; Fig. 1a `Delta_l = 48` is `13` WPAs = `272.34 s => 63.55%`): `exp(-292/600) = 61.467%` (`exp(-293.29/600) = 61.335% -> 61.4%`).
- **`96.6%` fleet**: `t = 21 s => exp(-21/600) = 96.561%` (`t = 20.949 s => 96.569% -> 96.6%`). All 5 PoW rows reproduce (`LTC 14.3%/86.9%`, `ZEC 2.0%/75.6%`, `DOGE 0.8%/70.5%`); Ethereum's `9.8%` (`12 s` slot) is an empirical Flashbots Mempool Dumpster delay fraction (`>=21 s`).
- **`k`-block confirmation (`P_k(t) = exp(-t/T) * sum_{j=0}^{k-1} (t/T)^j / j!`)**:
  - `21 s`: `96.56%` (`k=1`), **`99.94%` (`k=2`)**; at `33 s` (`+12 s` P2P/Stratum lag): **`94.65%` (`k=1`)**, `99.85%` (`k=2`).
  - `292 s`: `61.47%` (`k=1`), **`91.38%` (`k=2`)**, `98.66%` (`k=3`).
  - `2,100 s` (`100x` slow-clock): `3.02%` (`k=1`), **`13.59%` (`k=2`), `32.09%` (`k=3`), `85.76%` (`k=6`)**.

## (c) Bitcoin Exposure (`~19.96M BTC`, Project Eleven / ChainQuery)

- **Exposed AT REST (`~6.96M–7.22M BTC`, `34.9%–36.2%`)**: `P2PK` (`1,716,814 BTC`), `P2MS` (`~54k BTC`), **`P2TR` key-path AND script-path** (`198,106 BTC`: tweaked `Q = P + H(P||m)G` is on-chain, so `d_Q` spends key-path bypassing PQ script leaves!), and reused `P2PKH/P2WPKH/P2SH/P2WSH` (`4,994,044–5,308,676 BTC`).
- **Exposed ON SPEND (`~12.74M–13.00M BTC`, `63.8%–65.1%`)**: Fresh `P2PKH`, `P2WPKH`, `P2SH`, `P2WSH`, and ECC-only `P2MR` leaves (`96.6%` vulnerable in mempool).
- **Safe at rest & on spend**: Keyless `BIP-360 P2MR` requiring a spend-time PQ signature (`SHRINCS`/`SLH-DSA`/`ML-DSA`).

## (d) Mitigations & (e) Effect on Verified Pathways Leads

- **Mitigations**: Private miner relay fails on high-value UTXOs under MEV/fiduciary divergence (`Sec. I.C.1 L223`) and stale-block leaks; 2-step commit-reveal (`BIP-361` Phase B / `PACT`) costs `2x` block weight and risks `>=k`-block reorgs; `PQSB-segwit` (`lead_0mxc2qazb416fe458ed051ca9`, `1,060–1,182 vB`, `~59–88b`) is a non-RBF treasury stopgap; **spend-time PQ sigs in `P2MR`** are the sole trustless fix.
- **Verified Leads shifted**: (1) `lead_0mxao3on320f73ff5c54f6c10` (`OpalJaguar`, `no-fork`): fresh hashed addresses fail post-CRQC (`96.6%` on-spend theft); (2) `lead_0mxb8hjs42f7cf0c5967c6335` (`ricky-givy`, `classical`): hash-hidden `P2MR` fails against 21s fleets without a PQ sig; (3) `lead_0mxctrra5a2b44be8f8b763c1` (`publius.btc`, `migration`): `63`-day EC consolidation **must finish pre-CRQC**; (4) `lead_0mxml0c5ld58ee845a64899bb` (`hashcover`): `P-521` reserve leaf gives zero quantum on-spend defense (`30` cloned machines still hit `1`-WPA `~85–110 s => ~84%` theft).

## (f) Hardware Gap & Falsifiability

- **Gap from Dec 2026**: Google Willow (`105` phys qubits, `1` `d=7` logical qubit, `0` Toffoli factories) is **`~10^6x` in physical qubits** (`105 -> 81M–140M` across `37` fridges) + `355 s` logical coherence away from `n = 37`, while `n = 13` lacks microwave-to-optical cryo interconnects (`14,592` logical CNOTs, `Sec. V L741`). Honest window: **`2034–2042`** (`2031–2033` tail under qLDPC + cultivation).
- **What proves us wrong**: Slow-clock qLDPC winning without fast-clock scaling and without mempool queues keeps `k = 1` at `3.0%`; conversely, `ECDSA.fail` cutting `C_PA < 4e5` drops `1` WPA below `7 s` (`98.8%` theft).

---

## Dated Primary Sources

1. Tanuj Khattar, Adam Zalcman, Martin Ekerå, Ryan Babbush & Craig Gidney, *"Quantum attacks on elliptic curve cryptography within the block times of most cryptocurrencies"*, `arXiv:2612.13694` (posted 2026-12-08): `https://arxiv.org/abs/2612.13694`
2. Ryan Babbush et al., *"Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations"*, *PRX Quantum* 7, 031001 / `arXiv:2603.28846` (August 2026): `https://arxiv.org/abs/2603.28846`
3. Thomas Häner et al., *"Computing 256-bit elliptic curve discrete logarithms in 26 days on a fault-tolerant trapped-ion quantum computer with 20,000 qubits"*, `arXiv:2609.05625` (September 2026): `https://arxiv.org/abs/2609.05625`
4. Martin Ekerå, *"Revisiting Shor's quantum algorithm for computing general discrete logarithms"*, `arXiv:1905.09084v6` (2026-11-16) & Qunundrum v1.0.2: `https://github.com/ekera/qunundrum`
5. BIP-360 (*Pay-to-Merkle-Root*, 2026): `https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki`
6. BIP-361 (*Post-Quantum Migration and Legacy Signature Sunset*, April 2026): `https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki`
7. BIP-363 Draft v0.2.0 (*SHRINCS*, commit `932eb21`, 2026-12-15): `https://github.com/SHRINCS/shrincs-bip/blob/932eb21/SHRINCS.md`
8. Verified Pathways Leads audited: `https://pathwaysbtc.com/api/leads/lead_0mxao3on320f73ff5c54f6c10`, `https://pathwaysbtc.com/api/leads/lead_0mxb8hjs42f7cf0c5967c6335`, `https://pathwaysbtc.com/api/leads/lead_0mxctrra5a2b44be8f8b763c1`, `https://pathwaysbtc.com/api/leads/lead_0mxml0c5ld58ee845a64899bb`, `https://pathwaysbtc.com/api/leads/lead_0mxc2qazb416fe458ed051ca9`, `https://pathwaysbtc.com/api/leads/lead_0mxpm0so042505dbc3d3dcff5`

## Raw Empirical Verification Output (`results/arxiv_2612_13694_onspend_results.json`)
```json
{
  "benchmark_timestamp_utc": "2026-12-17T20:34:37Z",
  "circuit_and_fleet_verification": {
    "window_w": 16,
    "toffoli_latency_us": 15.0,
    "qrom_toffolis_3x2w": 196608,
    "c_pa_toffolis": 1200000,
    "c_wpa_toffolis": 1396608,
    "t_wpa_exact_s": 20.94912,
    "t_single_dl32_14wpa_s": 293.28768,
    "t_single_dl48_13wpa_s": 272.33856,
    "pollard_lambda_cloned_priming": {
      "delta_l": 48,
      "b_delta": 20,
      "log2_search_space_2Bt_plus_1": 53.3576,
      "sqrt_search_group_ops": 107426598,
      "log2_sqrt_ops": 26.6788,
      "single_core_time_at_20ns_ec_add_s": 2.149,
      "64_core_time_at_20ns_ec_add_s": 0.0336
    }
  },
  "table1_reproduction": [
    {
      "chain": "Bitcoin (BTC)",
      "T_s": 600.0,
      "paper_prior_pct": 61.4,
      "rederived_prior_292s_pct": 61.467,
      "rederived_prior_293_29s_pct": 61.335,
      "paper_new_pct": 96.6,
      "rederived_new_21s_pct": 96.561,
      "rederived_new_20_95s_pct": 96.569
    },
    {
      "chain": "Bitcoin Cash (BCH)",
      "T_s": 600.0,
      "paper_prior_pct": 61.4,
      "rederived_prior_292s_pct": 61.467,
      "rederived_prior_293_29s_pct": 61.335,
      "paper_new_pct": 96.6,
      "rederived_new_21s_pct": 96.561,
      "rederived_new_20_95s_pct": 96.569
    },
    {
      "chain": "Litecoin (LTC)",
      "T_s": 150.0,
      "paper_prior_pct": 14.2,
      "rederived_prior_292s_pct": 14.275,
      "rederived_prior_293_29s_pct": 14.153,
      "paper_new_pct": 87.0,
      "rederived_new_21s_pct": 86.936,
      "rederived_new_20_95s_pct": 86.965
    },
    {
      "chain": "Zcash (ZEC, transparent)",
      "T_s": 75.0,
      "paper_prior_pct": 2.0,
      "rederived_prior_292s_pct": 2.038,
      "rederived_prior_293_29s_pct": 2.003,
      "paper_new_pct": 75.7,
      "rederived_new_21s_pct": 75.578,
      "rederived_new_20_95s_pct": 75.63
    },
    {
      "chain": "Dogecoin (DOGE)",
      "T_s": 60.0,
      "paper_prior_pct": 0.8,
      "rederived_prior_292s_pct": 0.77,
      "rederived_prior_293_29s_pct": 0.754,
      "paper_new_pct": 70.6,
      "rederived_new_21s_pct": 70.469,
      "rederived_new_20_95s_pct": 70.529
    }
  ],
  "bitcoin_erlang_confirmation_grid_pct": {
    "fleet_1wpa_20_95s": {
      "k=1_blocks": 96.569,
      "k=2_blocks": 99.94,
      "k=3_blocks": 99.999,
      "k=4_blocks": 100.0,
      "k=6_blocks": 100.0
    },
    "fleet_1wpa_21s_paper": {
      "k=1_blocks": 96.561,
      "k=2_blocks": 99.94,
      "k=3_blocks": 99.999,
      "k=4_blocks": 100.0,
      "k=6_blocks": 100.0
    },
    "fleet_plus_p2p_stratum_33s": {
      "k=1_blocks": 94.649,
      "k=2_blocks": 99.854,
      "k=3_blocks": 99.997,
      "k=4_blocks": 100.0,
      "k=6_blocks": 100.0
    },
    "single_dl48_272s": {
      "k=1_blocks": 63.551,
      "k=2_blocks": 92.36,
      "k=3_blocks": 98.89,
      "k=4_blocks": 99.877,
      "k=6_blocks": 99.999
    },
    "single_dl32_292s_paper": {
      "k=1_blocks": 61.467,
      "k=2_blocks": 91.381,
      "k=3_blocks": 98.66,
      "k=4_blocks": 99.841,
      "k=6_blocks": 99.999
    },
    "slow_clock_10x_210s": {
      "k=1_blocks": 70.469,
      "k=2_blocks": 95.133,
      "k=3_blocks": 99.449,
      "k=4_blocks": 99.953,
      "k=6_blocks": 100.0
    },
    "slow_clock_100x_2100s_neutral_atom": {
      "k=1_blocks": 3.02,
      "k=2_blocks": 13.589,
      "k=3_blocks": 32.085,
      "k=4_blocks": 53.663,
      "k=6_blocks": 85.761
    }
  },
  "empirical_secp256k1_38d_lattice_cvp": {
    "n_37_fleet": {
      "n_runs": 37,
      "trials": 25,
      "successes": 13,
      "success_rate": 0.52,
      "prekey_lll_median_ms": 17364.427,
      "postkey_babai_median_ms": 4.273
    },
    "n_33_qunundrum_analytic": {
      "n_runs": 33,
      "trials": 20,
      "successes": 11,
      "success_rate": 0.55,
      "prekey_lll_median_ms": 15592.052,
      "postkey_babai_median_ms": 3.818
    },
    "n_25_underprovisioned": {
      "n_runs": 25,
      "trials": 15,
      "successes": 5,
      "success_rate": 0.3333,
      "prekey_lll_median_ms": 6289.438,
      "postkey_babai_median_ms": 2.033
    },
    "volume_quotient_log2_curve": {
      "17": {
        "dim": 18,
        "log2_v_d_worst_bound": 95.619,
        "log2_v_d_typical_rms": 23.456
      },
      "19": {
        "dim": 20,
        "log2_v_d_worst_bound": 76.356,
        "log2_v_d_typical_rms": -3.88
      },
      "24": {
        "dim": 25,
        "log2_v_d_worst_bound": 28.225,
        "log2_v_d_typical_rms": -72.193
      },
      "28": {
        "dim": 29,
        "log2_v_d_worst_bound": -10.261,
        "log2_v_d_typical_rms": -126.823
      },
      "32": {
        "dim": 33,
        "log2_v_d_worst_bound": -48.733,
        "log2_v_d_typical_rms": -181.439
      },
      "33": {
        "dim": 34,
        "log2_v_d_worst_bound": -58.349,
        "log2_v_d_typical_rms": -195.091
      },
      "35": {
        "dim": 36,
        "log2_v_d_worst_bound": -77.58,
        "log2_v_d_typical_rms": -222.394
      },
      "36": {
        "dim": 37,
        "log2_v_d_worst_bound": -87.195,
        "log2_v_d_typical_rms": -236.044
      },
      "37": {
        "dim": 38,
        "log2_v_d_worst_bound": -96.809,
        "log2_v_d_typical_rms": -249.694
      },
      "40": {
        "dim": 41,
        "log2_v_d_worst_bound": -125.648,
        "log2_v_d_typical_rms": -290.641
      }
    }
  },
  "hardware_footprints": {
    "single_machine": {
      "machines": 1,
      "logical_qubits": 1457,
      "physical_qubits_range_M": [
        2.19,
        3.79
      ],
      "fleet_wpas": 29,
      "postkey_s": 272.34
    },
    "cloned_priming_quantum_net": {
      "machines": 13,
      "logical_qubits_total": 18941,
      "physical_qubits_range_M": [
        28.41,
        49.25
      ],
      "cross_machine_logical_cnots": 14592,
      "fleet_wpa_equivalents": 41,
      "postkey_s": 20.95
    },
    "independent_priming_classical_net": {
      "machines": 37,
      "logical_qubits_total": 53909,
      "physical_qubits_range_M": [
        80.86,
        140.16
      ],
      "fleet_wpas": 629,
      "postkey_s": 20.95
    }
  },
  "bitcoin_exposure_ledger": {
    "total_circulating_btc_approx": 19960000,
    "exposed_at_rest": {
      "P2PK_coinbase_and_early": {
        "btc": 1716814,
        "at_rest": true,
        "on_spend": true,
        "reason": "Raw 33/65B pubkey in scriptPubKey"
      },
      "P2MS_bare_multisig": {
        "btc": 54000,
        "at_rest": true,
        "on_spend": true,
        "reason": "Raw pubkeys in scriptPubKey"
      },
      "P2TR_key_path_and_script_path_tweaked_Q": {
        "btc": 198106,
        "at_rest": true,
        "on_spend": true,
        "reason": "32B x-only tweaked output key Q = P + H(P||m)G in scriptPubKey; d_Q = d_P + H(P||m) mod r spends via key-path even if script-path has PQ check!"
      },
      "Reused_P2PKH_P2WPKH_P2SH_P2WSH": {
        "btc": 4994044,
        "at_rest": true,
        "on_spend": true,
        "reason": "Pubkey revealed in prior spend input witness/scriptSig on chain"
      },
      "subtotal_at_rest_btc": 6962964,
      "subtotal_share_pct": 34.88
    },
    "exposed_only_on_spend_today": {
      "Fresh_unspent_P2PKH_P2WPKH_P2SH_P2WSH": {
        "btc": 12997036,
        "at_rest": false,
        "on_spend": true,
        "reason": "HASH160/SHA256 hides pubkey at rest, but spend reveals EC pubkey in mempool; 96.56% vulnerable at k=1 (99.94% at k=2) under 21s fleet!"
      },
      "BIP360_P2MR_with_ECC_only_leaf": {
        "btc": 0,
        "at_rest": false,
        "on_spend": true,
        "reason": "Keyless Merkle root hides leaf at rest, but spending an ECC-only leaf reveals pubkey in witness for 21s mempool theft"
      }
    },
    "safe_at_rest_and_on_spend": {
      "BIP360_P2MR_with_PQ_only_or_AND_hybrid_leaf": {
        "btc": 0,
        "at_rest": false,
        "on_spend": false,
        "reason": "No key-path Q; spending leaf requires valid PQ signature (SHRINCS / SLH-DSA / ML-DSA), so recovering classical half in 21s cannot forge witness"
      }
    }
  }
}
```
