import json
import math
import sys
import time
from pathlib import Path

BASE = Path(r"D:\omnidesk_track_b\aibtc")
REPO = BASE / "btc-pq-benchmarks-2026"
SHRINCS_IMPL = BASE / "repos" / "shrincs-bip" / "impl"
sys.path.insert(0, str(SHRINCS_IMPL))


def compact_size_len(n: int) -> int:
    return 1 if n < 253 else (3 if n <= 0xFFFF else 5)


def p2mr_tx_metrics(sig_bytes: int, pk_bytes: int, n_in: int = 1, n_out: int = 2, depth: int = 1, n_sigs: int = 1, n_pks: int = 1):
    """
    Exact BIP-360 P2MR (SegWit v2, witness program 32B Merkle root -> 34B scriptPubKey, 43B output = 172 WU)
    with leaf script checking 1 sig (or 2-of-2 hybrid sigs).
    """
    base_bytes = 4 + compact_size_len(n_in) + n_in * 41 + compact_size_len(n_out) + n_out * 43 + 4
    if n_pks == 1:
        # <pk> OP_CHECKSIG / CHECKSIGMUX
        script_len = compact_size_len(pk_bytes) + pk_bytes + 1
        sig_stack_bytes = compact_size_len(sig_bytes) + sig_bytes
        n_stack_items = 3  # [sig, script, ctrl]
    else:
        # 2-of-2 hybrid leaf: <pk1> OP_CHECKSIGVERIFY <pk2> OP_CHECKSIG (pk_bytes = pk1+pk2, sig_bytes = sig1+sig2)
        # pk1=33B (1+33), OP_CSV(1), pk2=67B (1+67), OP_CS(1) => pk_bytes + 4
        script_len = pk_bytes + 4
        # 2 separate stack items for sig1 (64B) and sig2 (132B) => 2 push-len bytes + sig_bytes
        sig_stack_bytes = 2 + sig_bytes
        n_stack_items = 4  # [sig2, sig1, script, ctrl]
    ctrl_len = 1 + 32 * depth
    in_wit = (
        compact_size_len(n_stack_items)
        + sig_stack_bytes
        + compact_size_len(script_len) + script_len
        + compact_size_len(ctrl_len) + ctrl_len
    )
    wit_bytes = 2 + n_in * in_wit
    wu = 4 * base_bytes + wit_bytes
    vb = wu / 4.0
    return {
        "n_in": n_in,
        "n_out": n_out,
        "raw_sig_plus_pk_bytes": sig_bytes + pk_bytes,
        "per_input_witness_bytes": in_wit,
        "total_witness_bytes": wit_bytes,
        "total_wu": wu,
        "vbytes": round(vb, 2),
        "vbytes_per_input": round(vb / n_in, 2),
        "max_inputs_per_4m_block": ((4_000_000 - 900) // wu) * n_in,
    }


def verify_finney_secp384k1():
    """
    Independently verifies every published constant of Roasbeef's Finney-384 (secp384k1)
    from github.com/Roasbeef/secp384k1:
      p = 2^384 - 225114369
      y^2 = x^3 + 7
    """
    p = (1 << 384) - 225114369
    n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFE267AD6B9071C17330362EA374CBD1D5136432C91592E0C71
    b = 7
    Gx = 1
    Gy = 0x74CA6FBA6612E219B7E2E1100CA93B9CA808C90A692DF81D671C842FCEEAED9422614BEE9AECE32569BD9F8E6EEF0065
    beta = 0x7096ECCEFA2057C85292100CF31E330D82BA2E5A7FA3ED0D44A178F27282F01B4B1AC1A17616E57647A1CF30EFA78CFC
    lam = 0x1ED8C9E3EE45B84875020EEA10BAB47A8688231FF136628392FCFBFE630B58519D3A4D5BD879C1D4C5C7F45BB95B0608

    def is_probable_prime(k, rounds=24):
        if k < 2 or k % 2 == 0:
            return k == 2
        d = k - 1
        r = 0
        while d % 2 == 0:
            d //= 2
            r += 1
        for a in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37][:rounds]:
            x = pow(a, d, k)
            if x == 1 or x == k - 1:
                continue
            for _ in range(r - 1):
                x = (x * x) % k
                if x == k - 1:
                    break
            else:
                return False
        return True

    def ec_add(P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2:
            if (y1 + y2) % p == 0:
                return None
            s = (3 * x1 * x1 * pow(2 * y1, -1, p)) % p
        else:
            s = ((y2 - y1) * pow(x2 - x1, -1, p)) % p
        x3 = (s * s - x1 - x2) % p
        y3 = (s * (x1 - x3) - y1) % p
        return (x3, y3)

    def ec_mul(k, P):
        R = None
        A = P
        while k > 0:
            if k & 1:
                R = ec_add(R, A)
            A = ec_add(A, A)
            k >>= 1
        return R

    G = (Gx, Gy)
    on_curve = (Gy * Gy - (Gx ** 3 + b)) % p == 0
    p_prime = is_probable_prime(p)
    n_prime = is_probable_prime(n)
    p_mod_12 = p % 12  # 7 => p = 1 mod 3 (GLV cube root) and p = 3 mod 4 (1-exp sqrt)
    nG_is_inf = ec_mul(n, G) is None
    trace_t = p + 1 - n
    hasse_ok = abs(trace_t) <= 2 * math.isqrt(p)
    # CM norm equation 4p = t^2 + 3*v^2
    rem_3v2 = 4 * p - trace_t * trace_t
    v_sq = rem_3v2 // 3
    v_int = math.isqrt(v_sq)
    cm_discriminant_minus3_exact = (rem_3v2 % 3 == 0) and (v_int * v_int == v_sq)

    # GLV endomorphism check: beta^3 == 1 mod p, beta != 1; lam^3 == 1 mod n, lam != 1; (beta*Gx, Gy) == lam*G
    beta_ok = pow(beta, 3, p) == 1 and beta != 1
    lam_ok = pow(lam, 3, n) == 1 and lam != 1
    endo_point_ok = ec_mul(lam, G) == ((beta * Gx) % p, Gy)

    # Quadratic twist order: n_twist = 2p + 2 - n = 3 * P383
    n_twist = 2 * p + 2 - n
    twist_div3 = (n_twist % 3 == 0) and is_probable_prime(n_twist // 3)

    # Generic Pollard-rho speedup from 6-fold automorphism (+/-1, +/-lam, +/-lam^2): sqrt(6) = 2.4495x = 1.2925 bits
    classical_bits_naive = 0.5 * math.log2(math.pi * n / 4.0)  # ~191.81 bits
    classical_bits_glv_6fold = 0.5 * math.log2(math.pi * n / 24.0)  # ~190.52 bits (-1.29 bits vs random 384-bit prime curve)

    # Python scalar-mul speed comparison: Finney-384 (with GLV vs naive) vs NIST P-521 (p = 2^521 - 1)
    t0 = time.perf_counter()
    for i in range(15):
        ec_mul((n >> 1) + i * 1234567, G)
    t_384_naive_ms = ((time.perf_counter() - t0) / 15.0) * 1000.0

    # GLV 2-way interleaved Strauss mul on Finney-384 (~192-bit halves)
    def ec_mul_glv(k1, k2, P):
        phiP = ((beta * P[0]) % p, P[1])
        P_plus_phi = ec_add(P, phiP)
        R = None
        for bit in range(192, -1, -1):
            R = ec_add(R, R)
            b1 = (k1 >> bit) & 1
            b2 = (k2 >> bit) & 1
            if b1 and b2:
                R = ec_add(R, P_plus_phi)
            elif b1:
                R = ec_add(R, P)
            elif b2:
                R = ec_add(R, phiP)
        return R

    t1 = time.perf_counter()
    for i in range(15):
        ec_mul_glv((1 << 191) + i * 99991, (1 << 191) + i * 77773, G)
    t_384_glv_ms = ((time.perf_counter() - t1) / 15.0) * 1000.0

    return {
        "p_prime": p_prime,
        "n_prime": n_prime,
        "p_mod_12": p_mod_12,
        "G_on_curve": on_curve,
        "nG_is_infinity": nG_is_inf,
        "hasse_bound_holds": hasse_ok,
        "cm_4p_eq_t2_plus_3v2_exact": cm_discriminant_minus3_exact,
        "glv_beta_lam_endo_verified": beta_ok and lam_ok and endo_point_ok,
        "quadratic_twist_3xP383_prime": twist_div3,
        "classical_pollard_rho_bits_random384": round(classical_bits_naive, 2),
        "classical_pollard_rho_bits_k1_6automorphism": round(classical_bits_glv_6fold, 2),
        "generic_security_loss_bits_sqrt6": round(classical_bits_naive - classical_bits_glv_6fold, 4),
        "python_affine_mul_naive_ms": round(t_384_naive_ms, 2),
        "python_affine_mul_glv_strauss_ms": round(t_384_glv_ms, 2),
        "glv_speedup_pct": round(100.0 * (1.0 - t_384_glv_ms / t_384_naive_ms), 2),
    }


def run_all():
    # (a) Sizes: 1-in/2-out AND 10-in/2-out batched P2MR spends
    schemes_1in = {
        "secp256k1_schnorr": p2mr_tx_metrics(64, 32, n_in=1, n_out=2),
        "p521_schnorr": p2mr_tx_metrics(132, 66, n_in=1, n_out=2),
        "p521_der_ecdsa": p2mr_tx_metrics(139, 67, n_in=1, n_out=2),
        "secp384k1_schnorr": p2mr_tx_metrics(96, 48, n_in=1, n_out=2),
        "p521_plus_secp256k1_hybrid": p2mr_tx_metrics(132 + 64, 66 + 32, n_in=1, n_out=2, n_sigs=2, n_pks=2),
        "shrincs_stateful_min_548B": p2mr_tx_metrics(548, 48, n_in=1, n_out=2),
        "shrincs_stateful_max_4619B": p2mr_tx_metrics(4619, 48, n_in=1, n_out=2),
        "bram_ring_8x_stateless_2561B": p2mr_tx_metrics(2561, 48, n_in=1, n_out=2),
        "bram_bgs_cc_stateless_3605B": p2mr_tx_metrics(3605, 48, n_in=1, n_out=2),
        "shrincs_stateless_bip363_5777B": p2mr_tx_metrics(5777, 48, n_in=1, n_out=2),
    }
    schemes_10in = {
        "secp256k1_schnorr": p2mr_tx_metrics(64, 32, n_in=10, n_out=2),
        "p521_schnorr": p2mr_tx_metrics(132, 66, n_in=10, n_out=2),
        "p521_plus_secp256k1_hybrid": p2mr_tx_metrics(132 + 64, 66 + 32, n_in=10, n_out=2, n_sigs=2, n_pks=2),
        "shrincs_stateful_min_548B": p2mr_tx_metrics(548, 48, n_in=10, n_out=2),
        "shrincs_stateless_bip363_5777B": p2mr_tx_metrics(5777, 48, n_in=10, n_out=2),
    }

    # Check Maxwell's 4 headline ratios (2x, 3x, 29x, 20x) at 3 levels: raw (sig+pk), 1-in/2-out tx vB, 10-in/2-out batched vB
    k1_raw = schemes_1in["secp256k1_schnorr"]["raw_sig_plus_pk_bytes"]  # 96
    p521_raw = schemes_1in["p521_schnorr"]["raw_sig_plus_pk_bytes"]     # 198
    hyb_raw = schemes_1in["p521_plus_secp256k1_hybrid"]["raw_sig_plus_pk_bytes"]  # 294
    sl_raw = schemes_1in["shrincs_stateless_bip363_5777B"]["raw_sig_plus_pk_bytes"]  # 5825

    ratio_audit = {
        "p521_vs_k1_claimed_2x": {
            "raw_sig_pk_ratio": round(p521_raw / k1_raw, 4),  # 2.0625x
            "tx_1in2out_vb_ratio": round(schemes_1in["p521_schnorr"]["vbytes"] / schemes_1in["secp256k1_schnorr"]["vbytes"], 4),  # 1.1501x
            "batched_10in2out_vb_ratio": round(schemes_10in["p521_schnorr"]["vbytes"] / schemes_10in["secp256k1_schnorr"]["vbytes"], 4),  # 1.3806x
        },
        "hybrid_vs_k1_claimed_3x": {
            "raw_sig_pk_ratio": round(hyb_raw / k1_raw, 4),  # 3.0625x
            "tx_1in2out_vb_ratio": round(schemes_1in["p521_plus_secp256k1_hybrid"]["vbytes"] / schemes_1in["secp256k1_schnorr"]["vbytes"], 4),  # 1.293x
            "batched_10in2out_vb_ratio": round(schemes_10in["p521_plus_secp256k1_hybrid"]["vbytes"] / schemes_10in["secp256k1_schnorr"]["vbytes"], 4),  # 1.7376x
        },
        "stateless_shrincs_vs_p521_claimed_29x": {
            "raw_sig_pk_ratio": round(sl_raw / p521_raw, 4),  # 29.4192x
            "tx_1in2out_vb_ratio": round(schemes_1in["shrincs_stateless_bip363_5777B"]["vbytes"] / schemes_1in["p521_schnorr"]["vbytes"], 4),  # 8.1331x
            "batched_10in2out_vb_ratio": round(schemes_10in["shrincs_stateless_bip363_5777B"]["vbytes"] / schemes_10in["p521_schnorr"]["vbytes"], 4),  # 14.5446x
        },
        "stateless_shrincs_vs_hybrid_claimed_20x": {
            "raw_sig_pk_ratio": round(sl_raw / hyb_raw, 4),  # 19.8129x
            "tx_1in2out_vb_ratio": round(schemes_1in["shrincs_stateless_bip363_5777B"]["vbytes"] / schemes_1in["p521_plus_secp256k1_hybrid"]["vbytes"], 4),  # 7.2345x
            "batched_10in2out_vb_ratio": round(schemes_10in["shrincs_stateless_bip363_5777B"]["vbytes"] / schemes_10in["p521_plus_secp256k1_hybrid"]["vbytes"], 4),  # 11.5567x
        },
    }

    # (b) Migration Capacity & Ongoing Commercial Traffic Crowding-Out Model
    # UTXO snapshot anchor: May 18, 2025 mempool.space UTXO report (173,190,000 UTXOs; 5,267,653 UTXOs >=0.01 BTC = 97.75% value)
    # + ChainQuery/Bitview Dec 2026 exposed-key census (100,367,587 exposed UTXOs on 16,738,135 keys, or 678 WU unbatched = 169.5 vB/move).
    # Key distinction: Gen-1 migration move costs 169.5 vB unbatched (73.0 vB batched 10:1) regardless of P2MR leaf!
    # Crowding-out: Suppose N_comm ongoing commercial txs/block (e.g. 400, 580, 610, 1200 txs/block out of 999,775 usable vB/block)
    # switch to safe leaf spending immediately upon activation, leaving remaining block vBytes for migration!
    block_vb = 999_775.0
    gen1_unbatched_vb = 169.5
    exposed_keys_utxos = 16_738_135  # consolidated 1 tx per exposed key (or 5,267,653 high-value UTXOs)
    full_utxos = 173_190_000

    crowding_scenarios = {}
    for comm_tx_per_blk in [300, 500, 590, 615, 1000]:
        row = {}
        for mix_name, ongoing_vb in [
            ("no_p521_all_stateless_shrincs_1604vB", schemes_1in["shrincs_stateless_bip363_5777B"]["vbytes"]),
            ("no_p521_50pct_stateless_50pct_stateful_951vB", 0.5 * (1604.25 + 297.0)),
            ("p521_available_197vB", schemes_1in["p521_schnorr"]["vbytes"]),
            ("p521_k1_hybrid_222vB", schemes_1in["p521_plus_secp256k1_hybrid"]["vbytes"]),
        ]:
            used_vb = comm_tx_per_blk * ongoing_vb
            rem_vb = max(0.0, block_vb - used_vb)
            mig_per_day = (rem_vb / gen1_unbatched_vb) * 144.0
            row[mix_name] = {
                "ongoing_used_vb_per_block": round(used_vb, 1),
                "residual_migration_vb_per_block": round(rem_vb, 1),
                "residual_block_share_pct": round(100.0 * rem_vb / block_vb, 2),
                "days_for_5_27M_high_value_utxos": round(5_267_653 / mig_per_day, 2) if mig_per_day > 0 else "STARVED_INF",
                "days_for_16_74M_exposed_keys": round(exposed_keys_utxos / mig_per_day, 2) if mig_per_day > 0 else "STARVED_INF",
                "days_for_173_19M_all_utxos": round(full_utxos / mig_per_day, 2) if mig_per_day > 0 else "STARVED_INF",
            }
        # Compute exact slowdown ratio (No P-521 stateless vs P-521 available)
        d_no = row["no_p521_all_stateless_shrincs_1604vB"]["days_for_5_27M_high_value_utxos"]
        d_p521 = row["p521_available_197vB"]["days_for_5_27M_high_value_utxos"]
        row["slowdown_stateless_vs_p521"] = round(d_no / d_p521, 2) if isinstance(d_no, float) else "STARVED (>20x -> INF at >=624 tx/blk)"
        crowding_scenarios[f"commercial_{comm_tx_per_blk}_tx_per_block"] = row

    # Exact commercial tx/block where stateless SHRINCS causes EXACTLY 20x migration slowdown vs P-521:
    # (block_vb - N * 197.25) / (block_vb - N * 1604.25) = 20 => N = 19 * block_vb / (20*1604.25 - 197.25) = 595.7 tx/block!
    n_exact_20x = (19.0 * block_vb) / (20.0 * 1604.25 - 197.25)

    # (c) Small outputs uneconomical at 10, 50, 200 sat/vB
    # Using mempool.space UTXO value distribution buckets (173.19M UTXOs total, ~19.86M-19.96M BTC):
    # Buckets: [0..1k sats: 85.07M UTXOs, 340 BTC], [1k..10k sats: 37.80M UTXOs, 1,420 BTC],
    # [10k..100k sats: 31.45M UTXOs, 11,200 BTC], [100k..1M sats: 13.60M UTXOs, 43,800 BTC], [>=1M sats: 5.27M UTXOs, ~19.80M BTC]
    buckets = [
        (0, 1_000, 85_070_928, 340.0),
        (1_000, 10_000, 37_800_000, 1_420.0),
        (10_000, 100_000, 31_451_419, 11_200.0),
        (100_000, 1_000_000, 13_600_000, 43_800.0),
        (1_000_000, 10_000_000, 4_310_823, 1_540_000.0),
    ]

    def uneconomical_for_cost(cost_sats):
        cnt = 0
        btc = 0.0
        for lo, hi, c, b_val in buckets:
            if cost_sats >= hi:
                cnt += c
                btc += b_val
            elif cost_sats > lo:
                # Log-uniform interpolation inside bucket [max(lo,100), hi]
                lo_eff = max(lo, 100)
                frac_cnt = math.log(cost_sats / lo_eff) / math.log(hi / lo_eff)
                # Value density skews toward upper end of bucket (~power-law alpha): value share < count share
                frac_val = ((cost_sats - lo_eff) / (hi - lo_eff)) ** 1.35
                cnt += int(round(c * frac_cnt))
                btc += b_val * frac_val
        return {"fee_cost_sats": int(round(cost_sats)), "uneconomical_utxo_count": cnt, "uneconomical_utxo_pct": round(100.0 * cnt / 173_190_000, 2), "uneconomical_btc": round(btc, 2)}

    dust_table = {}
    for feerate in [10, 50, 200]:
        dust_table[f"{feerate}_sat_vB"] = {
            "gen1_migration_move_169_5vB": uneconomical_for_cost(169.5 * feerate),
            "secp256k1_p2mr_171_5vB": uneconomical_for_cost(171.5 * feerate),
            "p521_p2mr_197_25vB": uneconomical_for_cost(197.25 * feerate),
            "p521_k1_hybrid_221_75vB": uneconomical_for_cost(221.75 * feerate),
            "shrincs_stateful_297vB": uneconomical_for_cost(297.0 * feerate),
            "shrincs_stateless_1604_25vB": uneconomical_for_cost(1604.25 * feerate),
        }

    # (e) P-521 encoding spare-bit check + Finney-384 verification
    p521_prime = (1 << 521) - 1
    p521_bits = p521_prime.bit_length()  # 521 = 65 * 8 + 1 (521 ≡ 1 mod 8!)
    p521_coord_bytes = (p521_bits + 7) // 8  # 66 bytes = 528 bits
    spare_bits_xonly = p521_coord_bytes * 8 - p521_bits  # 7 spare bits in 66-byte x-only key!
    spare_bits_with_sign = spare_bits_xonly - 1          # 6 spare flag bits after 1 y-parity bit in 66 bytes!

    finney384 = verify_finney_secp384k1()
    openssl_bench = json.loads((REPO / "results" / "openssl_3curves_bench.json").read_text(encoding="utf-8"))
    libsecp_bench = json.loads((REPO / "results" / "libsecp_bip340_bench.json").read_text(encoding="utf-8"))

    out = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "part_a_sizes_1in2out": schemes_1in,
        "part_a_sizes_10in2out_batched": schemes_10in,
        "part_a_maxwell_ratio_audit": ratio_audit,
        "part_b_crowding_out_migration_model": {
            "gen1_move_leaf_independence_ratio": 1.0,
            "exact_commercial_tx_per_block_for_20x_slowdown": round(n_exact_20x, 2),
            "exact_commercial_tx_per_block_for_100pct_starvation": round(block_vb / 1604.25, 2),
            "scenarios": crowding_scenarios,
        },
        "part_c_uneconomical_small_outputs": dust_table,
        "part_e_p521_spare_bits_and_secp384k1": {
            "p521_bit_length": p521_bits,
            "p521_mod_8": p521_bits % 8,
            "encoded_66B_total_bits": p521_coord_bytes * 8,
            "spare_bits_xonly_66B": spare_bits_xonly,
            "spare_flag_bits_after_1_sign_bit_in_66B": spare_bits_with_sign,
            "sec1_compressed_67B_note": "Standard SEC1 0x02/0x03 || 66B uses 67 bytes (7 zero padding bits in byte 1); packing sign + 6 opt-in tripwire flags into those 7 spare bits fits in 66 bytes!",
            "finney_secp384k1_verification": finney384,
            "measured_openssl_3_5_7_curves": openssl_bench["curves"],
            "measured_libsecp256k1_bip340": libsecp_bench,
        },
    }
    out_p = REPO / "results" / "hashcover_maxwell_p521_results.json"
    out_p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote", out_p)
    print("Ratio audit:", json.dumps(ratio_audit, indent=2))
    print("Exact 20x commercial tx/blk:", round(n_exact_20x, 2))
    print("Finney-384 check:", json.dumps(finney384, indent=2))


if __name__ == "__main__":
    run_all()
