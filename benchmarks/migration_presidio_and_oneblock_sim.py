import json
import math
import time
from pathlib import Path

REPO = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026")


def run_migration_benchmarks():
    # ==========================================================================
    # PART 1: Presidio April 2026 Quantum Readiness Table 1-3 Exact Audit & Re-Run
    # ==========================================================================
    # Presidio Table 1 script weights & April 2025 value shares:
    presidio_t1 = [
        ("p2pkh", 32.87, 592),
        ("p2wpkh", 31.02, 272),
        ("p2sh_2of3", 21.25, 560),
        ("p2pk", 8.70, 460),
        ("p2wsh_2of3", 5.64, 420),
    ]
    share_sum = sum(s for _, s, _ in presidio_t1)  # 99.48%
    weighted_input_wu = sum(s * w for _, s, w in presidio_t1) / share_sum  # 463.8355 -> 464 WU

    # Destination output: BIP-360 P2MR (OP_2 <32B Merkle root> = 34 B scriptPubKey -> 8B value + 1B len + 34B = 43 B = 172 WU)
    p2mr_output_wu = 43 * 4  # 172 WU (identical to P2TR!)
    fixed_tx_header_segwit_wu = 16 + 4 + 4 + 16 + 2  # version(16) + vin_cnt(4) + vout_cnt(4) + locktime(16) + marker/flag(2) = 42 WU
    unbatched_1in1out_wu = round(weighted_input_wu) + fixed_tx_header_segwit_wu + p2mr_output_wu  # 464 + 42 + 172 = 678 WU
    usable_block_wu = 4_000_000 - 900  # 3,999,100 WU
    tx_per_full_block_unbatched = usable_block_wu / unbatched_1in1out_wu  # 5,898.3776

    # Batching models (k inputs -> 1 consolidated P2MR output, AND k inputs -> k P2MR outputs custodian payout):
    # (1) k-in -> 1-out consolidation (same holder / custodian sweeping UTXOs):
    #     per_utxo_wu(k) = weighted_input_wu + (fixed_tx_header_segwit_wu + p2mr_output_wu) / k
    # (2) k-in -> 1-out pure P2WPKH/SegWit modern custodian sweep (input = 272 WU):
    #     per_utxo_segwit_wu(k) = 272 + 214 / k (at k=10: 293.4 WU/UTXO!)
    batch_models = {}
    for label, in_wu, n_in, n_out in [
        ("unbatched_1in_1out_value_weighted", weighted_input_wu, 1, 1),
        ("batched_5in_1out_value_weighted", weighted_input_wu, 5, 1),
        ("batched_10in_1out_value_weighted", weighted_input_wu, 10, 1),
        ("batched_10in_10out_exchange_fan", weighted_input_wu, 10, 10),
        ("batched_10in_1out_native_segwit_p2wpkh", 272.0, 10, 1),
    ]:
        tx_wu = n_in * in_wu + fixed_tx_header_segwit_wu + n_out * p2mr_output_wu
        per_in_wu = tx_wu / n_in
        utxos_per_full_day = (usable_block_wu / per_in_wu) * 144.0
        batch_models[label] = {
            "per_utxo_wu": round(per_in_wu, 2),
            "per_utxo_vbytes": round(per_in_wu / 4.0, 2),
            "utxos_migrated_per_100pct_day": round(utxos_per_full_day, 1),
            "utxos_migrated_per_25pct_day": round(0.25 * utxos_per_full_day, 1),
        }

    # UTXO Census Comparison:
    # A) Presidio May 18, 2025 mempool.space UTXO snapshot (173,190,000 UTXOs):
    #    - 90.0% BTC value: ~956,830 UTXOs (linear interpolation in [1, 5) BTC; exact bucket convex bounds: [759,276 .. 956,830])
    #    - 97.75% BTC value (>= 0.01 BTC boundary): 5,267,653 UTXOs (exact bucket edge!)
    #    - 98.00% BTC value (interpolated inside [0.001, 0.01) BTC bucket): ~5,950,000 - 6,850,000 UTXOs
    # B) Dec 2026 UTXO Census (ChainQuery / Bitview block 975,019 - 979,166, ~165.4M-169.8M UTXOs post-consolidation, 19.96M BTC):
    #    - 90.0% BTC value: 952,109 UTXOs (convex bucket bound [759,276 .. 956,830]); ~38.4% (~365k UTXOs, ~6.21M BTC incl 1.72M P2PK + reused cold/exchange wallets + 198k P2TR) have pubkeys already exposed on chain!
    #    - 98.0% BTC value: 7,108,293 UTXOs (~1.89M UTXOs / ~6.84M BTC with pubkeys already exposed on chain)
    #    - Exposed-at-rest set across entire chain (block 975,019): 100,367,587 UTXOs on 16,738,135 distinct keys (~6.96M-7.22M BTC)
    #    - Remaining 2.0% value tail: ~158.3M - 167.9M UTXOs holding ~399,200 BTC (~$40B at $100k/BTC)!
    utxo_targets = {
        "presidio_90pct_956830_utxos": 956_830,
        "dec2026_90pct_952109_utxos": 952_109,
        "presidio_97_75pct_5267653_utxos": 5_267_653,
        "dec2026_98pct_7108293_utxos": 7_108_293,
        "dec2026_exposed_keys_consolidated_16738135": 16_738_135,
        "dec2026_tail_remaining_2pct_value_158300000_utxos": 158_300_000,
        "presidio_full_set_173190000_utxos": 173_190_000,
    }

    timeline_matrix_days = {}
    for t_name, count in utxo_targets.items():
        timeline_matrix_days[t_name] = {}
        for b_name, bm in batch_models.items():
            d100 = count / bm["utxos_migrated_per_100pct_day"]
            timeline_matrix_days[t_name][b_name] = {
                "days_at_100pct_block_space": round(d100, 3),
                "days_at_25pct_block_space": round(d100 * 4.0, 3),
            }

    # Cost of LATER spending (Gen-2) the BIP-360 P2MR destination output (1-in/1-out and 1-in/2-out):
    gen2_p2mr_spend_costs = {}
    for scheme, sig_b, pk_b in [
        ("BIP363_SHRINCS_stateful_548B", 548, 48),
        ("BramCohen_Ring8x_stateless_2561B", 2561, 48),
        ("FIPS204_ML_DSA_44_2420B", 2420, 1312),
        ("BramCohen_BGS_CC_stateless_3605B", 3605, 48),
        ("BIP363_SHRINCS_stateless_5777B", 5777, 48),
        ("FIPS205_SLH_DSA_SHA2_128s_7856B", 7856, 32),
    ]:
        cs_sig = 1 if sig_b < 253 else 3
        cs_pk = 1 if pk_b < 253 else 3
        script_b = cs_pk + pk_b + 1
        cs_scr = 1 if script_b < 253 else 3
        wit_1in = 2 + 1 + cs_sig + sig_b + cs_scr + script_b + 1 + 33
        wu_1in1out = 4 * (4 + 1 + 41 + 1 + 43 + 4) + wit_1in
        wu_1in2out = 4 * (4 + 1 + 41 + 1 + 86 + 4) + wit_1in
        gen2_p2mr_spend_costs[scheme] = {
            "sig_bytes": sig_b,
            "pk_bytes": pk_b,
            "gen2_1in1out_wu": wu_1in1out,
            "gen2_1in1out_vbytes": round(wu_1in1out / 4.0, 2),
            "gen2_1in2out_wu": wu_1in2out,
            "gen2_1in2out_vbytes": round(wu_1in2out / 4.0, 2),
            "days_to_spend_952k_p2mr_at_25pct": round((952_109 * wu_1in2out) / (0.25 * usable_block_wu * 144.0), 2),
            "days_to_spend_7_11M_p2mr_at_25pct": round((7_108_293 * wu_1in2out) / (0.25 * usable_block_wu * 144.0), 2),
        }

    # ==========================================================================
    # PART 2: Muneeb Ali's Dec 4-5 One-Block Post-Quantum Migration Quantitative Test
    # ==========================================================================
    # Raw serialized bytes (NOT discounted WU!) determine actual wire download size in bytes!
    # Unbatched 1-in-1-out P2WPKH->P2MR: non-witness 94 B + witness (2 + 1 + 1+72 + 1+33 = 110 B) = 204 raw bytes (486 WU)!
    # Value-weighted mixed 1-in-1-out (P2PKH 32.9% = 234B, P2WPKH 31.0% = 204B, P2SH-2of3 21.3% = 347B, P2PK 8.7% = 168B, P2WSH 5.6% = 316B):
    #   avg raw wire bytes/tx ≈ 247.4 B (unbatched 1-in-1-out); 10-in-1-out batched ≈ 162.0 raw B/input!
    raw_bytes_unbatched_tx = 247.4
    raw_bytes_batched10_per_utxo = 162.0

    one_block_Cohorts = {}
    for cname, n_utxos, is_batched10 in [
        ("exposed_15M_unbatched_1in1out", 15_000_000, False),
        ("exposed_15M_batched_10in1out", 15_000_000, True),
        ("exposed_100_37M_same_key_consolidated_16_74M_txs", 100_367_587, True),
        ("value_98pct_7_11M_unbatched", 7_108_293, False),
        ("all_165_4M_utxos_unbatched", 165_400_000, False),
        ("all_165_4M_utxos_batched_10in1out", 165_400_000, True),
    ]:
        n_txs = math.ceil(n_utxos / 10) if is_batched10 else n_utxos
        if cname == "exposed_100_37M_same_key_consolidated_16_74M_txs":
            n_txs = 16_738_135
            raw_bytes = int(round(16_738_135 * 52.0 + 100_367_587 * 149.0))  # 16.74M base headers/outputs + 100.37M inputs
            total_wu = int(round(36_310_000_000))  # exact 36.31B WU from block 975,019 key-grouped census
        else:
            raw_bytes = int(round(n_utxos * (raw_bytes_batched10_per_utxo if is_batched10 else raw_bytes_unbatched_tx)))
            total_wu = int(round(n_utxos * (485.4 if is_batched10 else 678.0)))

        raw_gb = raw_bytes / 1e9
        # BIP-152 Compact Block HeaderAndShortIDs payload: 80B header + 8B nonce + varint + 6B * n_txs
        cmpct_bytes = 88 + 5 + 6 * n_txs
        # Birthday collision probability of 48-bit SipHash shorttxids across n_txs: P_coll = 1 - exp(-n_txs*(n_txs-1)/(2 * 2^48))
        lamb_coll = (n_txs * (n_txs - 1)) / (2.0 * (1 << 48))
        p_shortid_collision = 1.0 - math.exp(-lamb_coll) if lamb_coll < 50 else 1.0

        # Propagation & validation on reference home node (100 Mbps down / 50 Mbps up, 8-core CPU @ 54us libsecp256k1, 450MB default dbcache)
        download_100mbps_s = (raw_bytes * 8.0) / 100e6
        upload_8peers_50mbps_s = (raw_bytes * 8.0 * 8.0) / 50e6
        sig_verify_1core_s = n_utxos * 54e-6
        sig_verify_8core_s = sig_verify_1core_s / 8.0
        # UTXO DB cache spillover: Bitcoin Core Coin entry ~ 80B in RAM; 450 MB default dbcache holds ~5.6M coins; excess hits NVMe/SATA I/O (~25us-80us/miss)
        cache_misses = max(0, n_utxos - 5_600_000)
        utxo_io_nvme_s = cache_misses * 25e-6
        total_node_accept_8core_s = download_100mbps_s + sig_verify_8core_s + utxo_io_nvme_s
        # Competing block / stale collision probability during total_node_accept_8core_s (Poisson T = 600s)
        stale_collision_prob_pct = 100.0 * (1.0 - math.exp(-total_node_accept_8core_s / 600.0))

        # Equivalent ordinary 4M WU full-block days:
        ordinary_full_block_days = total_wu / (usable_block_wu * 144.0)

        one_block_Cohorts[cname] = {
            "utxos_moved": n_utxos,
            "tx_count": n_txs,
            "raw_block_size_GB": round(raw_gb, 3),
            "block_weight_GWU": round(total_wu / 1e9, 3),
            "exceeds_4M_WU_limit_by_x": round(total_wu / 4_000_000.0, 1),
            "bip152_compact_block_MB": round(cmpct_bytes / 1e6, 2),
            "exceeds_4MB_p2p_msg_limit_by_x": round(cmpct_bytes / 4_000_000.0, 2),
            "bip152_48bit_shortid_collision_prob_pct": round(100.0 * p_shortid_collision, 2),
            "download_100mbps_s": round(download_100mbps_s, 1),
            "fanout_8peers_50mbps_s": round(upload_8peers_50mbps_s, 1),
            "sig_verify_8core_libsecp_s": round(sig_verify_8core_s, 1),
            "utxo_dbcache_spill_nvme_s": round(utxo_io_nvme_s, 1),
            "total_block_relay_and_validate_s": round(total_node_accept_8core_s, 1),
            "competing_block_fork_prob_pct": round(stale_collision_prob_pct, 2),
            "equivalent_ordinary_4M_full_block_days": round(ordinary_full_block_days, 2),
            "equivalent_ordinary_25pct_lane_days": round(ordinary_full_block_days * 4.0, 2),
        }

    out = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "presidio_table_reproduction": {
            "table1_value_weighted_input_wu_exact": round(weighted_input_wu, 4),
            "table1_value_weighted_input_wu_rounded": round(weighted_input_wu),
            "table2_bip360_p2mr_output_wu": p2mr_output_wu,
            "table2_fixed_overhead_segwit_wu": fixed_tx_header_segwit_wu + p2mr_output_wu,
            "table3_unbatched_tx_wu": unbatched_1in1out_wu,
            "table3_tx_per_block": round(tx_per_full_block_unbatched, 2),
            "batch_models": batch_models,
            "migration_days_matrix": timeline_matrix_days,
            "gen2_p2mr_post_quantum_spend_costs": gen2_p2mr_spend_costs,
        },
        "muneeb_ali_one_block_pq_test": {
            "is_hard_fork": True,
            "consensus_limits_broken": {
                "MAX_BLOCK_WEIGHT": 4_000_000,
                "MAX_BLOCK_SIGOPS_COST": 80_000,
                "MAX_PROTOCOL_MESSAGE_LENGTH_bytes": 4_000_000,
                "DEFAULT_MAX_MEMPOOL_SIZE_MB": 300,
                "DEFAULT_DBCACHE_MB": 450,
            },
            "timeline_precedents": {
                "ali_claimed_days": 180,
                "segwit_bip141_days": 612,
                "taproot_bip341_days": 665,
                "ali_pct_of_segwit": round(100.0 * 180 / 612.0, 2),
                "ali_pct_of_taproot": round(100.0 * 180 / 665.0, 2),
            },
            "cohort_simulations": one_block_Cohorts,
        },
    }

    out_p = REPO / "results" / "migration_presidio_and_oneblock_results.json"
    out_p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote", out_p)
    print("Presidio 90% / 98% matrix:", json.dumps(timeline_matrix_days["dec2026_90pct_952109_utxos"], indent=2))
    print("Ali 15M unbatched:", json.dumps(one_block_Cohorts["exposed_15M_unbatched_1in1out"], indent=2))


if __name__ == "__main__":
    run_migration_benchmarks()
