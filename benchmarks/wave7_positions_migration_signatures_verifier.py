import json
import math
from datetime import datetime, timezone
from pathlib import Path

OUT_JSON = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026\results\wave7_positions_migration_signatures_results.json")


def varint_len(n: int) -> int:
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    return 5


def p2mr_1in_2out_tx(sig_b: int, pk_b: int, depth: int = 1, flag_b: int = 1):
    base_b = 137  # 4 ver + 1 vin + 41 in + 1 vout + 2*43 P2MR outs + 4 locktime
    script_b = 1 + (1 if (pk_b + flag_b) <= 75 else (2 if (pk_b + flag_b) <= 255 else 3)) + (pk_b + flag_b)
    ctrl_b = 1 + 32 * depth
    items = [sig_b, script_b, ctrl_b]
    wit_b = 2 + 1 + sum(varint_len(x) + x for x in items)
    wu = base_b * 4 + wit_b
    vb = wu / 4.0
    usable_wu = 3_999_600
    max_tx = usable_wu // wu
    return {
        "sig_bytes": sig_b,
        "pk_bytes": pk_b,
        "merkle_depth": depth,
        "wu": wu,
        "vbytes": round(vb, 2),
        "max_tx_per_4m_block": max_tx,
        "pct_of_p2tr_6492_tx": round(100.0 * max_tx / 6492.0, 2),
        "raw_sig_ratio_vs_64B_schnorr_pct": round(100.0 * 64.0 / sig_b, 2),
    }


def hop1_migration_table():
    """
    Hop 1 = classical EC-signed move into BIP-360 P2MR (OP_2 <32B>, 43 B vout = 172 WU).
    Note: PQ signature size ONLY hits Hop 2 (spending FROM P2MR later), NOT Hop 1!
    """
    blocks_per_day = 144.0
    block_wu = 4_000_000.0
    cohorts = {
        "top_90pct_value_dec2026": {"utxos": 952_109, "btc": 17_964_000, "avg_in_wu_1to1": 678.1, "avg_in_wu_10to1": 485.5},
        "top_98pct_value_dec2026": {"utxos": 7_108_293, "btc": 19_561_000, "avg_in_wu_1to1": 678.1, "avg_in_wu_10to1": 485.5},
        "exposed_keys_consolidated_blk975019": {
            "utxos": 100_367_587,
            "tx_count_key_grouped": 16_738_135,
            "btc": 7_163_412,
            # 100.37M inputs grouped into 16.74M key-consolidated txs (~6.00 inputs/tx avg; mixed P2PKH/P2WPKH/P2PK/P2TR ~362 WU/in + 214 WU header+P2MR/tx)
            "total_gwu": round((100_367_587 * 342.0 + 16_738_135 * 214.0) / 1e9, 4),
        },
        "full_utxo_set_dec2026": {"utxos": 165_400_000, "btc": 19_960_000, "avg_in_wu_1to1": 574.0, "avg_in_wu_10to1": 310.6},
    }
    out = {}
    for name, c in cohorts.items():
        if "total_gwu" in c:
            tot_wu = c["total_gwu"] * 1e9
            tot_vb = tot_wu / 4.0
            full_blocks = tot_wu / block_wu
            out[name] = {
                "utxos_swept": c["utxos"],
                "transactions": c["tx_count_key_grouped"],
                "btc_covered": c["btc"],
                "total_gvbytes": round(tot_vb / 1e9, 3),
                "full_4m_blocks": round(full_blocks, 1),
                "days_at_100pct": round(full_blocks / blocks_per_day, 2),
                "days_at_25pct": round(full_blocks / (0.25 * blocks_per_day), 2),
                "days_at_10pct": round(full_blocks / (0.10 * blocks_per_day), 2),
                "aggregate_fee_btc_at_5_sat_vb": round((tot_vb * 5.0) / 1e8, 2),
                "aggregate_fee_btc_at_25_sat_vb": round((tot_vb * 25.0) / 1e8, 2),
                "aggregate_fee_btc_at_50_sat_vb": round((tot_vb * 50.0) / 1e8, 2),
            }
        else:
            u = c["utxos"]
            wu_1 = u * c["avg_in_wu_1to1"]
            wu_10 = u * c["avg_in_wu_10to1"]
            out[name] = {
                "utxos_swept": u,
                "btc_covered": c["btc"],
                "unbatched_1to1_full_blocks": round(wu_1 / block_wu, 1),
                "unbatched_1to1_days_100pct": round((wu_1 / block_wu) / blocks_per_day, 2),
                "unbatched_1to1_days_25pct": round((wu_1 / block_wu) / (0.25 * blocks_per_day), 2),
                "batched_10to1_full_blocks": round(wu_10 / block_wu, 1),
                "batched_10to1_days_100pct": round((wu_10 / block_wu) / blocks_per_day, 2),
                "batched_10to1_days_25pct": round((wu_10 / block_wu) / (0.25 * blocks_per_day), 2),
                "batched_10to1_fee_btc_at_5_sat_vb": round(((wu_10 / 4.0) * 5.0) / 1e8, 2),
                "batched_10to1_fee_btc_at_50_sat_vb": round(((wu_10 / 4.0) * 50.0) / 1e8, 2),
            }
    # Economic dust stranding cutoffs (when input sweep fee >= UTXO value):
    # P2WPKH input = 68.0 vB; P2PKH input = 148.0 vB
    dust_cutoffs_sats = {
        f"at_{fr}_sat_vb": {"p2wpkh_68vb_min_economical_sats": 68 * fr, "p2pkh_148vb_min_economical_sats": 148 * fr}
        for fr in [2, 5, 10, 25, 50, 100]
    }
    return {"cohorts": out, "dust_stranding_cutoffs_sats": dust_cutoffs_sats}


def main():
    schemes = {
        "SHRINCS_stateful_q0_548B": p2mr_1in_2out_tx(548, 48, depth=1),
        "Cohen_Ring_8x_2561B": p2mr_1in_2out_tx(2561, 48, depth=1),
        "ML_DSA_44_FIPS204_2420B": p2mr_1in_2out_tx(2420, 1312, depth=1),
        "BGS_CC_stateless_3605B": p2mr_1in_2out_tx(3605, 48, depth=1),
        "ML_DSA_65_FIPS204_3309B": p2mr_1in_2out_tx(3309, 1952, depth=1),
        "SHRINCS_stateless_5777B": p2mr_1in_2out_tx(5777, 48, depth=1),
        "SLH_DSA_SHA2_128s_FIPS205_7856B": p2mr_1in_2out_tx(7856, 32, depth=1),
        "SLH_DSA_SHA2_128f_FIPS205_17088B": p2mr_1in_2out_tx(17088, 32, depth=1),
        "SLH_DSA_SHA2_256f_FIPS205_29856B": p2mr_1in_2out_tx(29856, 64, depth=1),
    }

    press_corrections = [
        {
            "id": "C1",
            "target": "Nine-Developer Dec 3, 2026 Joint Statement vs Press & Brief Attribution",
            "press_claim": "Headlines called it 'Matt Corallo's plan' or 'Bitcoin Core developers commit to PQ upgrade' and merged SLH-DSA/SHRINCS + tapscript wallet advice into the joint statement.",
            "primary_reality": "Signed by 9 individuals strictly in their personal capacities ('speaking only for ourselves as individuals and not for any project or organization'): Pieter Wuille, Tim Ruffing, Jonas Nick, Matt Corallo, Anthony Towns, Rusty Russell, Gregory Sanders, Rijndael/rot13maxi, and Clara Shikhelman. The signed text intentionally leaves the PQ signature scheme OPEN ('draft proposals... by the end of January 2027'). The tapscript + SLH-DSA/SHRINCS advice comes from Matt Corallo's separate personal follow-up reply, NOT the 9-signer text.",
        },
        {
            "id": "C2",
            "target": "Jan 2027 Drafting Target vs Activation / Deployment Date",
            "press_claim": "Secondary summaries framed end-of-January 2027 as when Bitcoin's PQ upgrade ships.",
            "primary_reality": "End of January 2027 is explicitly the deadline to publish initial BIP/design drafts (a PQ signature scheme, Script integration, and >=1 new output type), explicitly paired with the statement's line that 'there are no known attacks on Bitcoin's cryptography that are practical today or in the near term'.",
        },
        {
            "id": "C3",
            "target": "Muneeb Ali's Spoken 'Up to 97%' vs Slide 'Roughly 10x' vs Stacks Blog '~10%' (64B vs 2,420B)",
            "press_claim": "CryptoBriefing paraphrased Ali at Token2049 (2026-10-08) as saying PQ signatures cut capacity 'to roughly 10% (64-byte Schnorr against 2,420-byte ML-DSA-44)'.",
            "primary_reality": "In the Token2049 recording, Ali says aloud throughput could be 'slashed by up to 97%' while his slide displays 'roughly 10x' reduction; the exact '64-byte Schnorr vs 2,420-byte ML-DSA-44' (~10%) comparison originates in the companion Stacks Labs written post (2026-10-07). Raw signature ratio 64 / 2,420 = 2.64% (-97.36%), whereas under BIP-141 SegWit 4x witness discount, a 1-in/2-out P2MR ML-DSA-44 spend (1,312B pk + 2,420B sig) is 4,328 WU (1,082.0 vB) = 924 tx/block = 14.23% of P2TR's 6,492 tx/block (not 2.64% and not 10%).",
        },
        {
            "id": "C4",
            "target": "TokenPost '84 Transactions Per Block' Irreproducible Math Error",
            "press_claim": "TokenPost's coverage of Ali's warning claimed PQ signatures shrink Bitcoin blocks to ~84 transactions per block.",
            "primary_reality": "4,000,000 WU / 84 = 47,619 WU (11,904.75 vB) per transaction — impossible under ML-DSA-44 (924 tx/blk), SHRINCS stateless (623 tx/blk), SLH-DSA-128s (471 tx/blk), and even NIST Category-5 SLH-DSA-256f (29,856B sig -> 131 tx/blk). 84 tx/blk only arises if someone mistakenly forgets SegWit's 1 WU/byte witness discount AND divides a 1,000,000-byte legacy block by ~11,900 bytes.",
        },
        {
            "id": "C5",
            "target": "Ali's '2 Years + 2 Years' Phase Duration vs Hop-1 Classical Sweep Cost",
            "press_claim": "Press treated '2 years to upgrade + 2 years to migrate' as a physical block-space bottleneck driven by 2,420B PQ signatures.",
            "primary_reality": "Hop-1 migration transactions spend legacy EC outputs using 64-72B classical signatures INTO a 34-byte P2MR output (OP_2 <32B>), costing 68.5-169.5 vB/input (19.7 days at 100% / 78.8 days at 25% block share for all 16.74M exposed keys). A 2-year migration window is wallet/human coordination-bound, while PQ signature bloat hits Hop-2 post-migration spends.",
        },
        {
            "id": "C6",
            "target": "SHRINCS Standard Status vs NIST FIPS 205 SLH-DSA",
            "press_claim": "Secondary posts grouped 'SLH-DSA/SHRINCS' as if both were finalized NIST standards.",
            "primary_reality": "SLH-DSA is finalized NIST FIPS 205 (August 2024, stateless, 7,856B sig / 32B pk for SHA2-128s). SHRINCS (BIP-363 draft v0.2.0, Dec 2026) is an unstandardized hybrid stateful unbalanced-XMSS (548-4,619B) + stateless hypertree (5,777B) construction with an active security proof / WOTS+C review still in progress.",
        },
    ]

    res = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "hop2_p2mr_scheme_throughput_4m_wu": schemes,
        "hop1_classical_to_p2mr_migration_table": hop1_migration_table(),
        "verified_positions_press_corrections": press_corrections,
    }
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("Wrote wave7_positions_migration_signatures_results.json successfully!")
    print("ML-DSA-44 1-in/2-out P2MR:", schemes["ML_DSA_44_FIPS204_2420B"])
    print("SLH-DSA-128s 1-in/2-out P2MR:", schemes["SLH_DSA_SHA2_128s_FIPS205_7856B"])


if __name__ == "__main__":
    main()
