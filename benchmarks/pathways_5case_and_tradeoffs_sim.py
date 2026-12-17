import json
import math
import time
from pathlib import Path

REPO = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026")


def p2mr_spend_weight_and_vb(sig_bytes, pk_bytes, n_in=1, n_out=2, tree_depth=1, extra_script_bytes=2):
    """
    Exact BIP-141 / BIP-360 P2MR transaction weight & vBytes:
      Base (non-witness): version(4) + vin_cnt(1) + n_in*(prevout(36)+scriptSig_len(1)+nSequence(4)) + vout_cnt(1) + n_out*(value(8)+len(1)+34B_P2MR_scriptPubKey) + locktime(4)
      P2MR output scriptPubKey: OP_2 (1B) + OP_PUSHBYTES_32 (1B) + 32B Merkle root = 34 B => 8+1+34 = 43 B/output (172 WU, identical to P2TR).
      Witness: marker+flag (2 WU) + per input:
        stack_items_cnt(1) + [push(sig) + sig] + [leaf_script_len + push(pk) + pk + OP_CHECKSIG/MUX] + [ctrl_len(1) + ctrl_block(1 + 32*tree_depth)]
    """
    def compact_size_len(n):
        return 1 if n < 253 else (3 if n <= 0xFFFF else 5)

    base_bytes = 4 + compact_size_len(n_in) + n_in * 41 + compact_size_len(n_out) + n_out * 43 + 4
    leaf_script_len = compact_size_len(pk_bytes) + pk_bytes + extra_script_bytes
    ctrl_len = 1 + 32 * tree_depth
    per_in_witness = (
        1  # item count (sig, script, control_block -> or sig embedded/pushed)
        + compact_size_len(sig_bytes) + sig_bytes
        + compact_size_len(leaf_script_len) + leaf_script_len
        + compact_size_len(ctrl_len) + ctrl_len
    )
    witness_bytes = 2 + n_in * per_in_witness
    total_wu = 4 * base_bytes + witness_bytes
    vbytes = total_wu / 4.0
    return {
        "base_bytes": base_bytes,
        "per_in_witness_bytes": per_in_witness,
        "total_wu": total_wu,
        "vbytes": round(vbytes, 2),
        "max_tx_per_4m_block": (4_000_000 - 900) // total_wu,
    }


def run_5case_and_tradeoffs():
    # Baseline P2TR key-path 1-in/2-out: base = 4+1+41+1+86+4 = 137 B (548 WU), witness = 2 + 1*(1+1+64) = 68 WU => 616 WU (154.0 vB)
    p2tr_base_wu = 4 * 137 + 68  # 616 WU = 154.0 vB -> 6,492 tx/block (after 900 WU header/coinbase; 6,493 without coinbase)
    p2tr_max_tx = (4_000_000 - 900) // p2tr_base_wu

    schemes = {
        "P2TR_keypath_BIP340_today": {"wu": p2tr_base_wu, "vbytes": 154.0, "max_tx_4m": p2tr_max_tx, "capacity_retention_pct": 100.0},
        "BIP360_P2MR_secp256k1_leaf": p2mr_spend_weight_and_vb(64, 33, tree_depth=1, extra_script_bytes=1),
        "BIP360_P2MR_SHRINCS_stateful_548B": p2mr_spend_weight_and_vb(548, 49, tree_depth=1, extra_script_bytes=1),
        "BIP360_P2MR_ML_DSA_44_2420B": p2mr_spend_weight_and_vb(2420, 1313, tree_depth=1, extra_script_bytes=1),
        "BIP360_P2MR_BGS_CC_stateless_3605B": p2mr_spend_weight_and_vb(3605, 49, tree_depth=1, extra_script_bytes=1),
        "BIP360_P2MR_SHRINCS_stateless_5777B": p2mr_spend_weight_and_vb(5777, 49, tree_depth=1, extra_script_bytes=1),
        "BIP360_P2MR_SLH_DSA_128s_7856B": p2mr_spend_weight_and_vb(7856, 33, tree_depth=1, extra_script_bytes=1),
        "NoFork_PQSB_P2WSH_bridge": {"wu": 4556, "vbytes": 1139.0, "max_tx_4m": (4_000_000 - 900) // 4556},
    }
    for k, v in schemes.items():
        if "capacity_retention_pct" not in v:
            mtx = v.get("max_tx_per_4m_block", v.get("max_tx_4m"))
            v["capacity_retention_pct"] = round(100.0 * mtx / p2tr_max_tx, 2)

    # Historical soft-fork schedule precedents & calendar projection from Corallo-group Jan 31, 2027 draft milestone
    # SegWit (BIP-141): assigned 2015-12-21 -> activated 2017-08-24 = 612 days
    # Taproot (BIP-340/341/342): assigned 2020-01-19 -> activated 2021-11-14 = 665 days
    # Migration durations at 25% block share:
    # - Value-ranked 90% BTC (~956,830 UTXOs, unbatched 678 WU): 1.13 full-block days -> 4.51 days @ 25% share
    # - Same-key consolidation of 100.37M exposed UTXOs across 16.74M keys (publius.btc census): 63.04 full-block days -> 252.16 days @ 25% share
    # - 15M exposed UTXOs batched 10-in-1-out (~292 WU/UTXO = 4.38B WU): 7.60 full-block days -> 30.42 days @ 25% share
    # - Full 173.19M UTXO set unbatched (678 WU = 117.42B WU): 203.91 full-block days -> 815.63 days (2.23 years!) @ 25% share
    # - Hourglass V2 P2PK 1-input/block throttle on ~1.72M BTC (~43,000 P2PK UTXOs): 43,000 blocks = 298.6 days minimum floor!
    activation_scenarios = {
        "speedy_consensus_12mo": {
            "bip_draft_date": "2027-01-31",
            "activation_days": 365,
            "activation_date": "2028-01-31",
            "hww_ecosystem_readiness_lag_days": 90,
            "exposed_16_7M_keys_25pct_share_done": "2029-01-08",
            "full_utxo_unbatched_25pct_share_done": "2030-07-26",
            "finishes_exposed_before_2030_cnsa": True,
            "finishes_exposed_before_ali_oct2030": True,
        },
        "segwit_pace_612d": {
            "bip_draft_date": "2027-01-31",
            "activation_days": 612,
            "activation_date": "2028-10-04",
            "hww_ecosystem_readiness_lag_days": 90,
            "exposed_16_7M_keys_25pct_share_done": "2029-09-12",
            "full_utxo_unbatched_25pct_share_done": "2031-03-30",
            "finishes_exposed_before_2030_cnsa": True,
            "finishes_exposed_before_ali_oct2030": True,
        },
        "taproot_pace_665d": {
            "bip_draft_date": "2027-01-31",
            "activation_days": 665,
            "activation_date": "2028-11-26",
            "hww_ecosystem_readiness_lag_days": 90,
            "exposed_16_7M_keys_25pct_share_done": "2029-11-04",
            "full_utxo_unbatched_25pct_share_done": "2031-05-22",
            "finishes_exposed_before_2030_cnsa": True,
            "finishes_exposed_before_ali_oct2030": True,
        },
        "contentious_tripwire_freeze_1095d": {
            "bip_draft_date": "2027-01-31",
            "activation_days": 1095,
            "activation_date": "2030-01-30",
            "hww_ecosystem_readiness_lag_days": 90,
            "exposed_16_7M_keys_25pct_share_done": "2031-01-07",
            "full_utxo_unbatched_25pct_share_done": "2032-07-25",
            "finishes_exposed_before_2030_cnsa": False,
            "finishes_exposed_before_ali_oct2030": False,
        },
    }

    # All 10 pairwise interactions across the 5 core Pathways cases:
    # {signatures, migration, legacy, no-fork, tradeoffs} -> C(5,2) = 10 pairs!
    ten_case_pairs = [
        {
            "pair": "signatures <-> migration",
            "relation": "DEPENDS_ON & CONFLICTS_ON_STEADY_STATE_CAPACITY",
            "quant_metric": "Gen-1 EC->P2MR sweep is scheme-independent (678 WU unbatched / ~292 WU batched), but Gen-2 PQ spending cuts 4M-WU throughput to 49.4% (SHRINCS stateful 548B, 3,204 tx/blk), 13.7% (ML-DSA-44, 886 tx/blk), 9.6% (SHRINCS stateless 5,777B, 623 tx/blk), or 7.2% (SLH-DSA-128s, 469 tx/blk), crowding out ongoing migration blocks.",
        },
        {
            "pair": "signatures <-> legacy",
            "relation": "DEPENDS_ON",
            "quant_metric": "BIP-361 Phase A (disallow new vulnerable outputs) and Phase C (zk-STARK BIP-39/BIP-32 seed-phrase rescue) cannot activate until consensus defines a canonical quantum-safe destination output & PQ verifier (e.g., BIP-360 P2MR + SHRINCS/SLH-DSA), and SLH-DSA-128s exceeds CHECKSIGMUX's 6,000B stack cap (7,856B) without raising MAX_STACK_ELEMENT_SIZE.",
        },
        {
            "pair": "signatures <-> no-fork",
            "relation": "CONFLICTS_ON_SCRIPT_PORTABILITY",
            "quant_metric": "Mainnet PQSB-segwit (1,060-1,182 vB in P2WSH, ~59-88b Grover security) relies on variable-length DER ECDSA grinding and cannot execute inside BIP-342/P2MR tapscript leaves (which enforce 64/65B Schnorr), making PQSB a non-portable vault stopgap that requires a second on-chain spend into P2MR.",
        },
        {
            "pair": "signatures <-> tradeoffs",
            "relation": "DEPENDS_ON & CONFLICTS_ON_REVIEW_VS_SIZE",
            "quant_metric": "NIST FIPS 204 ML-DSA-44 (Category 2, 13.7% capacity) introduces lattice hardness assumptions, FIPS 205 SLH-DSA-128s (Category 1, 7,856B) cuts capacity to 7.2%, while BIP-363 SHRINCS (548B-5,777B, 2^58 WIP proof conjecture, 319 FXMSS tree shapes missing from BIP-39 seeds) trades standardization and hardware-wallet state safety for 49.4% stateful capacity.",
        },
        {
            "pair": "migration <-> legacy",
            "relation": "CONFLICTS_ON_DEADLINE_AND_THROTTLE_RATE",
            "quant_metric": "BIP-361's 3+2-year freeze deadline conflicts with unbatched tail migration (173.2M UTXOs = 815.6 days at 25% block share; 85.1M UTXOs <1,000 sats become uneconomical above 15 sat/vB), while Hourglass V2's 1-P2PK-input/block cap forces >=43,000 blocks (~299 days) just to drain the ~43k P2PK UTXOs (~1.72M BTC).",
        },
        {
            "pair": "migration <-> no-fork",
            "relation": "DEPENDS_ON",
            "quant_metric": "Pre-fork hash-only hygiene (fresh P2WPKH, zero address reuse, migrating 198,106 BTC out of P2TR and ~4.99M BTC out of reused addresses) shrinks the immediately exposed at-rest set (~6.96M BTC), but every pre-P2MR consolidation tx consumes classical block space twice (once pre-fork into P2WPKH, once post-fork into P2MR).",
        },
        {
            "pair": "migration <-> tradeoffs",
            "relation": "DEPENDS_ON (MOST_BINDING_CRITICAL_PATH)",
            "quant_metric": "Under arXiv:2612.13694 (21s post-key recovery across 13 quantum- or 37 classically-networked primed machines, 96.56% k=1 / 99.94% k=2 theft), all 13.00M hash-hidden BTC become vulnerable in flight; thus EC->P2MR migration MUST finish before on-spend CRQC arrival, or else require 2-tx commit-reveal (~2x chain load).",
        },
        {
            "pair": "legacy <-> no-fork",
            "relation": "CONFLICTS_UNDER_BIP361_PHASE_A_B",
            "quant_metric": "BIP-361 Phase A bans creating new non-PQ outputs (halting new P2WSH PQSB locks and P2WPKH hash-hygiene receives), and Phase B invalidates classical ECDSA/Schnorr witnesses unless wrapped in a PQ rescue proof, stranding any unspent PQSB P2WSH vault not migrated beforehand.",
        },
        {
            "pair": "legacy <-> tradeoffs",
            "relation": "CONFLICTS_ON_CONSENSUS_ACTIVATION_DELAY",
            "quant_metric": "Bundling non-opt-in ECC freezes/Tripwires (BIP-361 Phase B or Delving t/3338 Tripwire affecting ~1.72M P2PK BTC incl. ~1.1M Satoshi-era coins) risks stretching activation from Taproot's 665 days to >=1,095 days (pushing completion past 2030-2031), whereas separating legacy sunset from P2MR+PQ activation unblocks voluntary migration.",
        },
        {
            "pair": "no-fork <-> tradeoffs",
            "relation": "DEPENDS_ON_THREAT_MODEL_REGIME",
            "quant_metric": "No-fork hash hiding (OpalJaguar lead_0mxao3on320f73ff5c54f6c10) and secret xpubs (lead_0mxatnetrc9eeefab398a1c8d) buy zero-consensus-delay protection against at-rest/classical breaks today, but drop from ~100% protection to 3.44% survival (96.56% theft) the day a 21s on-spend fleet comes online.",
        },
    ]

    out = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "scheme_throughput_table_4m_wu": schemes,
        "activation_and_migration_timelines": activation_scenarios,
        "ten_pairwise_case_interactions": ten_case_pairs,
    }
    out_p = REPO / "results" / "pathways_5case_and_tradeoffs_results.json"
    out_p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote", out_p)
    print(json.dumps(schemes, indent=2))


if __name__ == "__main__":
    run_5case_and_tradeoffs()
