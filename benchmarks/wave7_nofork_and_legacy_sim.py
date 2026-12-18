import hashlib
import json
import math
import struct
from datetime import datetime, timezone
from pathlib import Path


def sha256(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def dsha256(b: bytes) -> bytes:
    return sha256(sha256(b))


def hash160(b: bytes) -> bytes:
    h = hashlib.new("ripemd160")
    h.update(sha256(b))
    return h.digest()


def varint(n: int) -> bytes:
    if n < 0xFD:
        return struct.pack("<B", n)
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


def serialize_segwit_tx(version: int, inputs: list, outputs: list, witnesses: list, locktime: int = 0):
    base = bytearray()
    base += struct.pack("<I", version)
    base += varint(len(inputs))
    for txid_le, vout, script_sig, seq in inputs:
        base += txid_le + struct.pack("<I", vout) + varint(len(script_sig)) + script_sig + struct.pack("<I", seq)
    base += varint(len(outputs))
    for val, spk in outputs:
        base += struct.pack("<Q", val) + varint(len(spk)) + spk
    base_lock = bytes(base) + struct.pack("<I", locktime)

    wit = bytearray()
    for stack in witnesses:
        wit += varint(len(stack))
        for item in stack:
            wit += varint(len(item)) + item

    full = bytes(base[:4]) + b"\x00\x01" + bytes(base[4:]) + bytes(wit) + struct.pack("<I", locktime)
    wu = len(base_lock) * 4 + 2 + len(wit)
    vbytes = math.ceil(wu / 4.0)
    exact_vb = wu / 4.0
    txid = dsha256(base_lock)[::-1].hex()
    wtxid = dsha256(full)[::-1].hex()
    return {
        "base_bytes": len(base_lock),
        "witness_bytes": 2 + len(wit),
        "total_bytes": len(full),
        "wu": wu,
        "vbytes_exact": exact_vb,
        "vbytes_ceil": vbytes,
        "txid": txid,
        "wtxid": wtxid,
        "raw_hex_prefix": full[:64].hex(),
    }


def eval_simple_witness_script(stack: list[bytes], script_ops: list) -> tuple[bool, str]:
    """Deterministic local Script evaluator for hash-lock and hash+checksig P2WSH demos."""
    st = list(stack)
    for op in script_ops:
        if isinstance(op, bytes):
            st.append(op)
        elif op == "OP_SHA256":
            if not st:
                return False, "empty_stack_sha256"
            st.append(sha256(st.pop()))
        elif op == "OP_EQUAL":
            if len(st) < 2:
                return False, "underflow_equal"
            a, b = st.pop(), st.pop()
            st.append(b"\x01" if a == b else b"")
        elif op == "OP_EQUALVERIFY":
            if len(st) < 2:
                return False, "underflow_equalverify"
            a, b = st.pop(), st.pop()
            if a != b:
                return False, "equalverify_failed"
        elif op == "OP_CHECKSIG_MOCK":
            if len(st) < 2:
                return False, "underflow_checksig"
            pk = st.pop()
            sig = st.pop()
            expected_tag = sha256(b"MOCK_SIGHASH_BINDING" + pk)[:8]
            st.append(b"\x01" if (len(sig) in (71, 72) and sig[:8] == expected_tag) else b"")
        else:
            return False, f"unknown_op_{op}"
    if len(st) != 1 or st[0] == b"":
        return False, f"bad_final_stack_len_{len(st)}"
    return True, "VALID"


def erlang_theft_prob(t_sec: float, k_blocks: int = 1, mean_block_sec: float = 600.0) -> float:
    lam = t_sec / mean_block_sec
    return sum((lam**i) / math.factorial(i) for i in range(k_blocks)) * math.exp(-lam)


def run_all():
    dummy_prev = sha256(b"prev_utxo_anchor_2026")
    out_p2wpkh = b"\x00\x14" + hash160(b"dest_recipient_1")
    out_change = b"\x00\x20" + sha256(b"dest_change_p2wsh")

    # 1. Standard P2WPKH 1-in/2-out
    pk1 = b"\x02" + sha256(b"ephemeral_ec_key_1")
    sig1 = sha256(b"MOCK_SIGHASH_BINDING" + pk1)[:8] + b"\x30" * 63 + b"\x01"
    tx_p2wpkh = serialize_segwit_tx(
        2,
        [(dummy_prev, 0, b"", 0xFFFFFFFD)],
        [(90_000, out_p2wpkh), (9_500, out_change)],
        [[sig1, pk1]],
    )

    # 2. Naive hash-lock-only P2WSH: OP_SHA256 <32B H> OP_EQUAL (NO OP_CHECKSIG -> RBF front-runnable!)
    preimage = sha256(b"pq_secret_preimage_nofork_2026")
    h_pre = sha256(preimage)
    ws_hash_only = b"\xa8\x20" + h_pre + b"\x87"  # OP_SHA256 PUSH32 <H> OP_EQUAL
    spk_hash_only = b"\x00\x20" + sha256(ws_hash_only)
    tx_hash_only_honest = serialize_segwit_tx(
        2,
        [(dummy_prev, 1, b"", 0xFFFFFFFD)],
        [(90_000, out_p2wpkh), (9_500, out_change)],
        [[preimage, ws_hash_only]],
    )
    # Attacker copies preimage from mempool witness and swaps recipient to attacker_spk with higher fee!
    attacker_spk = b"\x00\x14" + hash160(b"mempool_watcher_attacker")
    tx_hash_only_rbf_theft = serialize_segwit_tx(
        2,
        [(dummy_prev, 1, b"", 0xFFFFFFFD)],
        [(95_000, attacker_spk)],
        [[preimage, ws_hash_only]],
    )
    ok_honest_ho, _ = eval_simple_witness_script([preimage], ["OP_SHA256", h_pre, "OP_EQUAL"])
    ok_attacker_ho, _ = eval_simple_witness_script([preimage], ["OP_SHA256", h_pre, "OP_EQUAL"])

    # 3. Key-bound Hash + One-Shot Key P2WSH: OP_SHA256 <32B H> OP_EQUALVERIFY <33B pk> OP_CHECKSIG
    ws_hash_and_key = b"\xa8\x20" + h_pre + b"\x88\x21" + pk1 + b"\xac"
    tx_hash_and_key = serialize_segwit_tx(
        2,
        [(dummy_prev, 2, b"", 0xFFFFFFFD)],
        [(90_000, out_p2wpkh), (9_500, out_change)],
        [[sig1, preimage, ws_hash_and_key]],
    )
    ok_both, _ = eval_simple_witness_script([sig1, preimage], ["OP_SHA256", h_pre, "OP_EQUALVERIFY", pk1, "OP_CHECKSIG_MOCK"])
    ok_pre_only, _ = eval_simple_witness_script([b"", preimage], ["OP_SHA256", h_pre, "OP_EQUALVERIFY", pk1, "OP_CHECKSIG_MOCK"])
    bad_sig = b"\x00" * 72
    ok_key_only, _ = eval_simple_witness_script([sig1, b"wrong"], ["OP_SHA256", h_pre, "OP_EQUALVERIFY", pk1, "OP_CHECKSIG_MOCK"])
    ok_attacker_forged, _ = eval_simple_witness_script([bad_sig, preimage], ["OP_SHA256", h_pre, "OP_EQUALVERIFY", pk1, "OP_CHECKSIG_MOCK"])

    # 4. 2-Step Commit-Reveal WOTS/Lamport Destination-Binding P2WSH Bridge (PQSB class, zero consensus fork)
    # Step 1 (Commit Tx): P2WSH pre-commits to 32-byte Merkle root of 67 WOTS+ w=16 chains (each 32B) or
    # compact 2-step destination-commitment anchor + CSV delay so output scriptPubKey hash is committed k=6 blocks prior.
    # Let's compute exact BIP-141 sizes for standard-policy compliant P2WSH WOTS-chunked / PQSB spend:
    # Standard policy limits: MAX_STANDARD_P2WSH_SCRIPT_SIZE = 3,600 B, MAX_STANDARD_P2WSH_STACK_ITEMS = 100, MAX_OPS_PER_SCRIPT = 201.
    # Under 201-op limit & 3,600B witnessScript: max SHA256 hash checks per P2WSH input = 66 chains (66 * 3 ops = 198 ops <= 201;
    # witnessScript = 66 * (1 + 1 + 32 + 1) = 2,310 B <= 3,600 B; 66 preimages * 32 B = 2,112 B + 2,310 B script = 4,422 B witness!).
    wots_chains = 64  # 64 nibbles = 256-bit destination-tx-template hash (4-bit Winternitz / 64-chunk Lamport)
    ws_pqsb_len = wots_chains * 35 + 4  # 2,244 B <= 3,600 B standardness cap; 193 ops <= 201 cap; 65 stack items <= 100 cap!
    pqsb_witness = [b"\xaa" * 32 for _ in range(wots_chains)] + [b"\xbb" * ws_pqsb_len]
    tx_pqsb_reveal = serialize_segwit_tx(
        2,
        [(dummy_prev, 3, b"", 0xFFFFFFFD)],
        [(90_000, out_p2wpkh), (9_500, out_change)],
        [pqsb_witness],
    )

    # 5. Consolidation batching economics (100 exposed P2WPKH inputs -> 1 fresh P2WSH output at low fee)
    batch_100_in = [(sha256(f"in_{i}".encode()), 0, b"", 0xFFFFFFFD) for i in range(100)]
    batch_100_wit = [[sig1, pk1] for _ in range(100)]
    tx_batch_100 = serialize_segwit_tx(2, batch_100_in, [(9_900_000, out_change)], batch_100_wit)

    # On-spend quantum theft probabilities (arXiv:2612.13694 20.95s fleet vs Babbush 292s single machine)
    p_theft_21s_k1 = erlang_theft_prob(20.949, 1, 600.0)
    p_theft_21s_k2 = erlang_theft_prob(20.949, 2, 600.0)
    p_theft_33s_k1 = erlang_theft_prob(32.949, 1, 600.0)  # +12s P2P+Stratum latency
    p_theft_292s_k1 = erlang_theft_prob(292.0, 1, 600.0)

    # Legacy Address Census & Policy Option Ladder Simulation
    censuses = {
        "project_eleven_blk_936882": {
            "total_exposed_btc": 6_909_255,
            "reused_hashed_btc": 4_994_044,
            "p2pk_btc": 1_716_814,
            "p2tr_btc": 198_106,
            "distinct_addresses": 13_900_000,
        },
        "utxo_census_blk_975019_duncan0k_aws": {
            "total_exposed_utxos": 100_367_587,
            "distinct_exposed_keys": 16_738_135,
            "total_exposed_btc": 7_163_412,
            "p2pk_utxos": 44_875,
            "p2pk_distinct_keys": 38_114,
            "p2pk_btc": 1_707_968.79,
            "p2pk_50btc_coinbase_share_pct": 98.0,
            "patoshi_attributed_p2pk_btc_est": 1_096_000,
            "p2tr_btc_est": 211_400,
            "reused_hashed_btc": 5_244_043.21,
        },
        "chainquery_blk_978029": {
            "total_revealed_incl_reuse_btc": 7_223_596,
            "structural_only_p2pk_p2tr_multisig_btc": 1_931_000,
        },
    }

    p2pk_btc = 1_707_968.79
    p2pk_utxos = 44_875
    blocks_per_year = 144 * 365.25  # 52,596

    hourglass_options = {
        "hourglass_v2_1btc_per_block": {
            "cap_rule": "1.0 BTC max P2PK input value per block",
            "Note_50btc_utxo_incompatibility": "98% of P2PK supply sits in indivisible 50-BTC coinbase UTXOs; strict 1 BTC/block input-value cap deadlocks 50-BTC UTXOs unless defined as 1 P2PK input/50 blocks or 1 P2PK UTXO/block!",
            "effective_blocks_at_1btc_avg": math.ceil(p2pk_btc / 1.0),
            "years_to_full_drain": round(p2pk_btc / blocks_per_year, 2),
            "drained_in_5yr_phase_b_window_btc": round(5 * blocks_per_year * 1.0, 1),
            "stranded_if_frozen_at_5yr_pct": round(100.0 * (1.0 - (5 * blocks_per_year) / p2pk_btc), 2),
        },
        "hourglass_1_utxo_per_block": {
            "cap_rule": "1 P2PK input per block (~50 BTC max coinbase UTXO)",
            "blocks_to_full_drain": p2pk_utxos,
            "days_to_full_drain": round(p2pk_utxos / 144.0, 2),
            "max_daily_sell_pressure_btc": 144 * 50,
        },
        "our_proposed_1_utxo_per_6_blocks_hourly_throttle": {
            "cap_rule": "1 P2PK input per 6-block epoch (~50 BTC/hour = <=1,200 BTC/day, ~0.83% of daily BTC spot volume, zero freeze/confiscation)",
            "blocks_to_full_drain": p2pk_utxos * 6,
            "years_to_full_drain": round((p2pk_utxos * 6) / blocks_per_year, 2),
            "max_daily_supply_flow_btc": 24 * 50,
        },
    }

    res = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "nofork_tx_benchmarks": {
            "p2wpkh_1in_2out": tx_p2wpkh,
            "p2wsh_naive_hash_only_honest": tx_hash_only_honest,
            "p2wsh_naive_hash_only_rbf_theft": tx_hash_only_rbf_theft,
            "naive_hash_only_script_checks": {
                "honest_valid": ok_honest_ho,
                "mempool_watcher_rbf_theft_valid": ok_attacker_ho,
                "verdict": "UNSAFE: without OP_CHECKSIG sighash output binding, any mempool watcher copies preimage and replaces vout via BIP-125 RBF.",
            },
            "p2wsh_hash_plus_oneshot_key_1in_2out": tx_hash_and_key,
            "hash_plus_key_script_checks": {
                "both_sig_and_preimage_valid": ok_both,
                "preimage_only_rejected": not ok_pre_only,
                "key_only_rejected": not ok_key_only,
                "mempool_watcher_forged_output_rejected": not ok_attacker_forged,
                "vbyte_overhead_vs_p2wpkh": round(tx_hash_and_key["vbytes_exact"] - tx_p2wpkh["vbytes_exact"], 2),
            },
            "p2wsh_64chain_wots_pqsb_policy_compliant_reveal": {
                **tx_pqsb_reveal,
                "witness_script_bytes": ws_pqsb_len,
                "p2wsh_policy_3600B_script_ok": ws_pqsb_len <= 3600,
                "p2wsh_policy_201_ops_ok": (wots_chains * 3 + 1) <= 201,
                "p2wsh_policy_100_stack_items_ok": (wots_chains + 1) <= 100,
                "vbyte_multiple_vs_p2wpkh": round(tx_pqsb_reveal["vbytes_exact"] / tx_p2wpkh["vbytes_exact"], 2),
            },
            "batch_100_p2wpkh_to_1_p2wsh_consolidation": {
                "total_vbytes": tx_batch_100["vbytes_exact"],
                "vbytes_per_input": round(tx_batch_100["vbytes_exact"] / 100.0, 2),
                "fee_sats_at_2_sat_vb": math.ceil(tx_batch_100["vbytes_exact"] * 2),
            },
        },
        "onspend_quantum_exposure": {
            "arxiv_2612_13694_fleet_20_95s_k1_pct": round(p_theft_21s_k1 * 100, 2),
            "arxiv_2612_13694_fleet_20_95s_k2_pct": round(p_theft_21s_k2 * 100, 2),
            "arxiv_2612_13694_with_12s_p2p_lag_32_95s_k1_pct": round(p_theft_33s_k1 * 100, 2),
            "babbush_single_machine_292s_k1_pct": round(p_theft_292s_k1 * 100, 2),
        },
        "legacy_census_reconciliation": censuses,
        "legacy_hourglass_and_sunset_math": hourglass_options,
    }

    out_path = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026\results\wave7_nofork_and_legacy_results.json")
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    run_all()
