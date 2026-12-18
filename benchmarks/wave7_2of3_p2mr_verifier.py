import json
import math
from datetime import datetime, timezone
from pathlib import Path

OUT_JSON = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026\results\wave7_2of3_p2mr_results.json")


def varint_len(n: int) -> int:
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def pushdata_len(item_len: int) -> int:
    if item_len == 0:
        return 1  # OP_0
    if item_len <= 75:
        return 1 + item_len
    if item_len <= 255:
        return 2 + item_len
    if item_len <= 65535:
        return 3 + item_len
    return 5 + item_len


SCHEMES = {
    "SHRINCS_stateful_min": {
        "family": "Hash-based (stateful unbalanced XMSS leaf, q=0)",
        "spec": "BIP-363 SHRINCS Draft v0.2.0 (commit 932eb21)",
        "pk_bytes": 48,
        "sig_bytes": 548,
    },
    "SHRINCS_stateful_max": {
        "family": "Hash-based (stateful deep leaf, q=8191)",
        "spec": "BIP-363 SHRINCS Draft v0.2.0",
        "pk_bytes": 48,
        "sig_bytes": 4619,
    },
    "SHRINCS_stateless": {
        "family": "Hash-based (stateless seed-restore fallback)",
        "spec": "BIP-363 SHRINCS Draft v0.2.0",
        "pk_bytes": 48,
        "sig_bytes": 5777,
    },
    "NAEST_watchonly": {
        "family": "Symmetric AES-128 VOLE-in-the-head (nested AES estimate, watch-only)",
        "spec": "Nick / Jakob NAEST estimate (Delving / X 2129953490743267397)",
        "pk_bytes": 32,
        "sig_bytes": 7210,
    },
    "NAEST_stealth": {
        "family": "Symmetric AES-128 VOLE-in-the-head (nested AES estimate, stealth/rerandomizable)",
        "spec": "Nick / Jakob NAEST stealth estimate",
        "pk_bytes": 32,
        "sig_bytes": 8570,
    },
    "FAEST_EM_128s": {
        "family": "Symmetric AES-128 Even-Mansour VOLE-in-the-head",
        "spec": "FAEST v2.0/v3.0 Specification (NIST PQC Round 2 Additional Signatures)",
        "pk_bytes": 32,
        "sig_bytes": 3466,  # FAEST-EM-128s v3.0 compact spec (3,906 B in v2.0; both fit <6,000B!)
    },
    "FAEST_128f": {
        "family": "Symmetric AES-128 fast VOLE-in-the-head",
        "spec": "FAEST v2.0/v3.0 Specification",
        "pk_bytes": 32,
        "sig_bytes": 5924,
    },
    "ML_DSA_44": {
        "family": "Module-Lattice (Module-LWE + Module-SIS + SHAKE-128/256 Fiat-Shamir)",
        "spec": "NIST FIPS 204 (ML-DSA-44, Category 2)",
        "pk_bytes": 1312,
        "sig_bytes": 2420,
    },
    "ML_DSA_65": {
        "family": "Module-Lattice (Module-LWE + Module-SIS + SHAKE-128/256 Fiat-Shamir)",
        "spec": "NIST FIPS 204 (ML-DSA-65, Category 3)",
        "pk_bytes": 1952,
        "sig_bytes": 3309,
    },
}


def price_design_b_pair(s1_key: str, s2_key: str, merkle_depth: int, hashtype_byte: int = 1, key_flag_byte: int = 1):
    """
    Design B: 3 leaves in P2MR (one per 2-of-2 pair). Unused 3rd key stays hidden!
    Leaf script: <flag||pk1> OP_CHECKSIGVERIFY_0xC2 <flag||pk2> OP_CHECKSIG_0xC2
    Witness stack: [sig2 (+hashtype), sig1 (+hashtype), leaf_script, control_block(1 + 32*depth)]
    Base 1-in/2-out P2MR tx = 137 bytes (548 WU).
    """
    s1, s2 = SCHEMES[s1_key], SCHEMES[s2_key]
    base_bytes = 137
    sig1_el = s1["sig_bytes"] + hashtype_byte
    sig2_el = s2["sig_bytes"] + hashtype_byte
    pk1_push = pushdata_len(s1["pk_bytes"] + key_flag_byte)
    pk2_push = pushdata_len(s2["pk_bytes"] + key_flag_byte)
    leaf_script_len = pk1_push + 1 + pk2_push + 1  # 2 checksig opcodes
    ctrl_len = 1 + 32 * merkle_depth

    items = [sig2_el, sig1_el, leaf_script_len, ctrl_len]
    wit_bytes = 2 + varint_len(len(items)) + sum(varint_len(x) + x for x in items)
    wu = base_bytes * 4 + wit_bytes
    vb_exact = wu / 4.0
    max_elem = max(items)
    return {
        "design": "B_pair_leaf",
        "pair": f"{s1_key} + {s2_key}",
        "merkle_depth": merkle_depth,
        "control_block_bytes": ctrl_len,
        "leaf_script_bytes": leaf_script_len,
        "sig1_elem_bytes": sig1_el,
        "sig2_elem_bytes": sig2_el,
        "witness_bytes_incl_marker": wit_bytes,
        "total_tx_bytes": base_bytes + wit_bytes,
        "wu": wu,
        "vbytes_exact": round(vb_exact, 2),
        "vbytes_ceil": math.ceil(vb_exact),
        "multiple_of_154vb_p2tr": round(vb_exact / 154.0, 2),
        "max_stack_element_bytes": max_elem,
        "fits_0xc2_6000B_element_cap": max_elem <= 6000,
        "fits_legacy_10000B_script_cap": leaf_script_len <= 10000,
        "fits_400k_wu_standard_tx": wu <= 400_000,
        "max_inputs_in_400k_wu_standard_tx": (400_000 - (14 + 86) * 4 - 2) // (41 * 4 + (wit_bytes - 2)),
    }


def price_design_a_threshold(s_shr: str, s_aes: str, s_lat: str, active_pair: tuple[str, str], hashtype_byte: int = 1, key_flag_byte: int = 1):
    """
    Design A: 1 single leaf in P2MR (depth=0, control_block = 1 byte!) revealing ALL THREE keys:
    <flag||pk_shr> OP_CHECKSIG_0xC2 <flag||pk_aes> OP_CHECKSIGADD_0xC2 <flag||pk_lat> OP_CHECKSIGADD_0xC2 OP_2 OP_NUMEQUAL
    Witness stack: 3 signature slots (2 non-empty sigs + 1 empty OP_0 0-byte item for the unused leg) + leaf_script + 1B control_block.
    """
    keys = [s_shr, s_aes, s_lat]
    base_bytes = 137
    leaf_script_len = (
        pushdata_len(SCHEMES[s_shr]["pk_bytes"] + key_flag_byte) + 1
        + pushdata_len(SCHEMES[s_aes]["pk_bytes"] + key_flag_byte) + 1
        + pushdata_len(SCHEMES[s_lat]["pk_bytes"] + key_flag_byte) + 1
        + 1 + 1  # OP_2 OP_NUMEQUAL
    )
    ctrl_len = 1  # depth 0 in BIP-360 P2MR!
    sig_elems = []
    for k in reversed(keys):
        if k in active_pair:
            sig_elems.append(SCHEMES[k]["sig_bytes"] + hashtype_byte)
        else:
            sig_elems.append(0)  # empty witness vector for skipped OP_CHECKSIGADD leg

    items = sig_elems + [leaf_script_len, ctrl_len]
    wit_bytes = 2 + varint_len(len(items)) + sum(varint_len(x) + x for x in items)
    wu = base_bytes * 4 + wit_bytes
    vb_exact = wu / 4.0
    max_elem = max(items)
    return {
        "design": "A_single_threshold_leaf_depth0",
        "three_keys_revealed": keys,
        "active_signing_pair": f"{active_pair[0]} + {active_pair[1]}",
        "merkle_depth": 0,
        "control_block_bytes": ctrl_len,
        "leaf_script_bytes": leaf_script_len,
        "witness_bytes_incl_marker": wit_bytes,
        "total_tx_bytes": base_bytes + wit_bytes,
        "wu": wu,
        "vbytes_exact": round(vb_exact, 2),
        "vbytes_ceil": math.ceil(vb_exact),
        "multiple_of_154vb_p2tr": round(vb_exact / 154.0, 2),
        "max_stack_element_bytes": max_elem,
        "fits_0xc2_6000B_element_cap": max_elem <= 6000,
        "fits_400k_wu_standard_tx": wu <= 400_000,
        "max_inputs_in_400k_wu_standard_tx": (400_000 - (14 + 86) * 4 - 2) // (41 * 4 + (wit_bytes - 2)),
    }


def main():
    # Design B: unbalanced 3-leaf tree [depth 1 for routine SHRINCS+ML-DSA-44, depth 2 for the two backup pairs]
    # AND balanced depth-2 for comparison!
    design_b_naest = [
        price_design_b_pair("SHRINCS_stateful_min", "ML_DSA_44", merkle_depth=1),
        price_design_b_pair("SHRINCS_stateful_min", "ML_DSA_44", merkle_depth=2),
        price_design_b_pair("SHRINCS_stateful_min", "ML_DSA_44", merkle_depth=1, hashtype_byte=0),  # SIGHASH_DEFAULT 0B
        price_design_b_pair("SHRINCS_stateless", "ML_DSA_44", merkle_depth=1),
        price_design_b_pair("SHRINCS_stateful_min", "NAEST_watchonly", merkle_depth=2),
        price_design_b_pair("SHRINCS_stateless", "NAEST_watchonly", merkle_depth=2),
        price_design_b_pair("NAEST_watchonly", "ML_DSA_44", merkle_depth=2),
        price_design_b_pair("NAEST_stealth", "ML_DSA_44", merkle_depth=2),
    ]
    design_b_faest = [
        price_design_b_pair("SHRINCS_stateful_min", "FAEST_EM_128s", merkle_depth=2),
        price_design_b_pair("FAEST_EM_128s", "ML_DSA_44", merkle_depth=2),
        price_design_b_pair("SHRINCS_stateless", "FAEST_EM_128s", merkle_depth=2),
        price_design_b_pair("SHRINCS_stateful_min", "FAEST_128f", merkle_depth=2),
    ]

    design_a_naest = [
        price_design_a_threshold("SHRINCS_stateful_min", "NAEST_watchonly", "ML_DSA_44", ("SHRINCS_stateful_min", "ML_DSA_44")),
        price_design_a_threshold("SHRINCS_stateless", "NAEST_watchonly", "ML_DSA_44", ("SHRINCS_stateless", "ML_DSA_44")),
        price_design_a_threshold("SHRINCS_stateful_min", "NAEST_watchonly", "ML_DSA_44", ("SHRINCS_stateful_min", "NAEST_watchonly")),
        price_design_a_threshold("SHRINCS_stateful_min", "NAEST_watchonly", "ML_DSA_44", ("NAEST_watchonly", "ML_DSA_44")),
    ]
    design_a_faest = [
        price_design_a_threshold("SHRINCS_stateful_min", "FAEST_EM_128s", "ML_DSA_44", ("SHRINCS_stateful_min", "ML_DSA_44")),
        price_design_a_threshold("SHRINCS_stateful_min", "FAEST_EM_128s", "ML_DSA_44", ("SHRINCS_stateful_min", "FAEST_EM_128s")),
        price_design_a_threshold("SHRINCS_stateful_min", "FAEST_EM_128s", "ML_DSA_44", ("FAEST_EM_128s", "ML_DSA_44")),
    ]

    res = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "parameter_sets": SCHEMES,
        "design_b_with_naest": design_b_naest,
        "design_b_with_faest_em_128s_fix": design_b_faest,
        "design_a_with_naest": design_a_naest,
        "design_a_with_faest_em_128s_fix": design_a_faest,
        "assumption_independence_audit": {
            "at_rest_outer_commitment": "SINGLE POINT OF FAILURE: P2MR output script OP_2 <32B MerkleRoot> relies purely on 256-bit SHA-256 second-preimage/collision resistance (128-bit Grover quantum floor). None of the 3 signature families protects at rest beyond SHA-256.",
            "shared_internal_primitives": {
                "SHRINCS": ["SHA-256 (tweakable PRF, WOTS+C chains, XMSS/hypertree)"],
                "ML_DSA_44_FIPS_204": ["Module-LWE", "Module-SIS", "SHAKE-128 (ExpandA matrix generation)", "SHAKE-256 (Fiat-Shamir challenge c = H(mu || w1), message mu, PRF) — Keccak sponge!"],
                "NAEST_and_FAEST": ["AES-128 / Rijndael-EM one-wayness", "SHAKE-256 / Keccak VOLE-in-the-head Fiat-Shamir challenge & tree PRG!"],
            },
            "cross_scheme_coupling_finding": "A Fiat-Shamir / Keccak (SHAKE-256) cryptanalytic flaw simultaneously impacts BOTH ML-DSA-44 and FAEST/NAEST! Only SHRINCS (SHA-256 Davies-Meyer) + ML-DSA-44 (Module-LWE/SIS + Keccak) avoids sharing the hash primitive if ML-DSA's Keccak and SHRINCS's SHA-256 are independent.",
            "stateful_footgun": "SHRINCS stateful q-leaf reuse across unsynced devices degrades WOTS+C few-time security rapidly; backup restore forces 5,777 B stateless fallback (+1,307 vB penalty).",
        },
    }
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
