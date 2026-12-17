import json
import math
import random
import time
from fractions import Fraction
from pathlib import Path

# Reproducible seed
RNG = random.Random(20261218)

# secp256k1 prime order r (SEC 2 v2.0)
SECP256K1_R = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
M_BITS = 256


def exact_lll_and_babai_secp256k1(n_runs=37, s_tradeoff=16, varsigma=13, b_delta=20, trials=60):
    """
    Implements Eq. (6) of Khattar, Zalcman, Ekera, Babbush & Gidney (arXiv:2612.13694, Sec. II.B.2 & III):
      A^0(j_1, ..., j_n) in Z^{(n+1) x (n+1)} (scaled by 1, rounding alpha_{r,i}/r to integer or exact rational)
    Wait: in Eq. (6), row 0 is (j_1 - {r*j_1}_{2^{m+varsigma}}/r, ..., j_n - {r*j_n}_{2^{m+varsigma}}/r, 2^{varsigma - ell + nu}).
    Notice that r*j_i - {r*j_i}_{2^{m+varsigma}} is an EXACT multiple of 2^{m+varsigma}, OR equivalently
    multiplying everything by r or rounding: let q_i = round(r * j_i / 2^{m+varsigma}), then
    j_i - {r*j_i}_{2^{m+varsigma}}/r == q_i * 2^{m+varsigma} / r!
    Let's verify Eq. (4) & Eq. (6) directly!
    In Eq. (4) with eta_i = 0:
      |{ d * j_i + 2^{m+varsigma-ell} * k_i - (d/r)*{r*j_i}_{2^{m+varsigma}} }_{2^{m+varsigma}}| <= 2^{m+varsigma-ell}*(B_Delta + 1/2)
    Notice:
      d * (j_i - {r*j_i}_{2^{m+varsigma}}/r) = d * q_i * 2^{m+varsigma} / r!
    In integer arithmetic (multiplying basis & target by 2^scale_bits so floating/rational error << 1):
    We use exact Python big-int LLL + Babai nearest-plane on the scaled integer lattice!
    """
    ell = math.ceil(M_BITS / s_tradeoff)  # 16
    nu = 0
    mod_j = 1 << (M_BITS + varsigma)      # 2^269
    mod_k = 1 << ell                      # 2^16
    shift_k = 1 << (M_BITS + varsigma - ell)  # 2^253
    SCALE = 1 << 32  # extra 32 bits so rational rounding error < 2^-32 << 2^253

    def sym_mod(x, N):
        x %= N
        if x >= N // 2:
            x -= N
        return x

    from sympy.polys.domains import QQ, ZZ
    from sympy.polys.matrices import DomainMatrix
    from decimal import Decimal, getcontext
    getcontext().prec = 115

    def lll_reduce(basis):
        dm = DomainMatrix.from_list(basis, ZZ)
        return dm.lll(delta=QQ(99, 100)).to_list()

    def babai_nearest_plane(B, target):
        dim = len(B)
        B_dec = [[Decimal(int(x)) for x in row] for row in B]
        B_star = []
        B_norm = []
        for i in range(dim):
            v = list(B_dec[i])
            for j in range(i):
                c = sum(a * b for a, b in zip(B_dec[i], B_star[j])) / B_norm[j]
                for coord in range(dim):
                    v[coord] -= c * B_star[j][coord]
            B_star.append(v)
            B_norm.append(sum(a * a for a in v))
        w = [Decimal(int(x)) for x in target]
        u = [0] * dim
        t_b0 = time.perf_counter()
        for i in range(dim - 1, -1, -1):
            c = sum(a * b for a, b in zip(w, B_star[i])) / B_norm[i]
            q = int(c.to_integral_value(rounding="ROUND_HALF_EVEN"))
            bi = B[i]
            bdi = B_dec[i]
            qd = Decimal(q)
            for coord in range(dim):
                w[coord] -= qd * bdi[coord]
                u[coord] += q * int(bi[coord])
        t_b1 = time.perf_counter()
        return u, (t_b1 - t_b0) * 1000.0

    successes = 0
    lll_times_ms = []
    babai_times_ms = []

    for _ in range(trials):
        d_secret = RNG.randrange(1, SECP256K1_R)
        j_list = []
        k_list = []
        for _i in range(n_runs):
            # Pre-key readout j_i uniform on [0, 2^{m+varsigma})
            j_i = RNG.randrange(0, mod_j)
            alpha_ri = sym_mod(SECP256K1_R * j_i, mod_j)
            # Exact continuous phase term: d*(j_i - alpha_ri/r) mod 2^{m+varsigma}
            # By Ekera Eq. (3)-(4) with eta_i = 0 (prob >= 99% per Theorem 2 for varsigma=13, B_Delta=20):
            # d*j_i + 2^{m+varsigma-ell}*k_i - (d/r)*alpha_ri == 2^{m+varsigma-ell} * (delta_err) (mod 2^{m+varsigma})
            # Sample realistic main-peak error (Delta - eps) within Ekera's sinc^2 quantum distribution:
            # P(offset = x) proportional to sin^2(pi*x) / (pi*x)^2 over [-b_delta, b_delta]
            u_rand = RNG.random()
            # Inverse transform on discrete grid Delta in [-b_delta..b_delta] + continuous eps in [-0.5, 0.5)
            eps = RNG.uniform(-0.48, 0.48)
            # Draw integer Delta from discrete Fejer/sinc^2 kernel around 0
            weights = []
            deltas = list(range(-b_delta, b_delta + 1))
            for dl in deltas:
                val = dl - eps
                if abs(val) < 1e-12:
                    w_val = 1.0
                else:
                    w_val = (math.sin(math.pi * val) / (math.pi * val)) ** 2
                weights.append(w_val)
            tot_w = sum(weights)
            acc = 0.0
            chosen_dl = 0
            for dl, w_val in zip(deltas, weights):
                acc += w_val / tot_w
                if u_rand <= acc:
                    chosen_dl = dl
                    break
            # Solve for k_i mod 2^ell:
            # 2^{m+varsigma-ell} * k_i ≈ -(d*j_i - d*alpha_ri/r) + 2^{m+varsigma-ell}*(chosen_dl - eps) (mod 2^{m+varsigma})
            exact_num = d_secret * (SECP256K1_R * j_i - alpha_ri)  # exact multiple of r * ... wait: r*j_i - alpha_ri is multiple of 2^{m+varsigma}!
            # Divide by SECP256K1_R rounded:
            term = (exact_num + SECP256K1_R // 2) // SECP256K1_R
            rhs = (chosen_dl * shift_k - int(round(eps * shift_k)) - term) % mod_j
            k_i = ((rhs + shift_k // 2) // shift_k) % mod_k
            j_list.append(j_i)
            k_list.append(k_i)

        # Build (n+1) x (n+1) scaled integer basis A^0(j_1..j_n) * SCALE
        dim = n_runs + 1
        basis = [[0] * dim for _ in range(dim)]
        for i in range(n_runs):
            alpha_ri = sym_mod(SECP256K1_R * j_list[i], mod_j)
            # (j_i - alpha_ri / r) * SCALE
            num_i = (j_list[i] * SECP256K1_R - alpha_ri) * SCALE
            basis[0][i] = (num_i + SECP256K1_R // 2) // SECP256K1_R
        last_scale = (1 << (varsigma - ell + nu)) if (varsigma - ell + nu) >= 0 else 1
        # Wait: varsigma=13, ell=16, nu=0 => varsigma - ell + nu = -3 => 2^-3 * SCALE = SCALE // 8!
        exp_last = varsigma - ell + nu
        if exp_last >= 0:
            last_entry = (1 << exp_last) * SCALE
        else:
            last_entry = SCALE >> (-exp_last)
        basis[0][n_runs] = last_entry
        for i in range(n_runs):
            basis[i + 1][i] = mod_j * SCALE

        t0 = time.perf_counter()
        B_red = lll_reduce(basis)
        t1 = time.perf_counter()
        lll_times_ms.append((t1 - t0) * 1000.0)

        target = [-(shift_k * k_list[i]) * SCALE for i in range(n_runs)] + [0]
        u_vec, babai_ms = babai_nearest_plane(B_red, target)
        babai_times_ms.append(babai_ms)

        d_recovered = (u_vec[n_runs] + (last_entry // 2 if u_vec[n_runs] >= 0 else -last_entry // 2)) // last_entry
        if d_recovered % SECP256K1_R == d_secret:
            successes += 1

    return {
        "n_runs": n_runs,
        "trials": trials,
        "successes": successes,
        "success_rate": round(successes / trials, 4),
        "prekey_lll_median_ms": round(sorted(lll_times_ms)[len(lll_times_ms) // 2], 3),
        "postkey_babai_median_ms": round(sorted(babai_times_ms)[len(babai_times_ms) // 2], 3),
    }


def volume_quotient_curve(m=256, ell=16, varsigma=13, b_delta=20, nu=0):
    """
    Computes exact Gaussian heuristic volume quotient v_d = V_{n+1}(R_d) / det(L^nu)
    from Section II.B.2 (L371-376) of arXiv:2612.13694 across n = 17..40.
    R_d = 2^{m + varsigma - ell} * sqrt(n * (B_Delta + 0.5)^2 + 2^{2*nu})
    det(L^nu) = 2^{(m + varsigma)*n + varsigma - ell + nu}
    Notice how 2^{(m+varsigma)*(n+1)} vs R_d^{n+1} cancels cleanly in log2!
    """
    out = {}
    for n in [17, 19, 24, 28, 32, 33, 35, 36, 37, 40]:
        dim = n + 1
        log2_R = (m + varsigma - ell) + 0.5 * math.log2(n * ((b_delta + 0.5) ** 2) + (2 ** (2 * nu)))
        # V_dim(R) = pi^{dim/2} / Gamma(dim/2 + 1) * R^dim
        log2_V = (dim / 2.0) * math.log2(math.pi) - (math.lgamma(dim / 2.0 + 1.0) / math.log(2.0)) + dim * log2_R
        log2_det = (m + varsigma) * n + varsigma - ell + nu
        log2_vd = log2_V - log2_det
        out[str(n)] = {
            "dim": dim,
            "log2_v_d_worst_bound": round(log2_vd, 3),
            # RMS typical error in sinc^2 main peak (E[delta^2] ~ 0.35 vs (20.5)^2 = 420.25):
            "log2_v_d_typical_rms": round(
                (dim / 2.0) * math.log2(math.pi)
                - (math.lgamma(dim / 2.0 + 1.0) / math.log(2.0))
                + dim * ((m + varsigma - ell) + 0.5 * math.log2(n * (1.25 ** 2) + 1.0))
                - log2_det,
                3,
            ),
        }
    return out


def erlang_survival(t_sec, T_sec, k_blocks):
    x = t_sec / T_sec
    s = sum((x ** j) / math.factorial(j) for j in range(k_blocks))
    return math.exp(-x) * s


def run_all():
    # 1. Circuit & Fleet Math (Sec I.B, II.B, III, IV.C, Table I & II)
    w = 16
    t_toffoli_us = 15.0  # 1us surface-code cycle, 10us reaction, +50% overhead
    c_pa_paper_rounded = 1_200_000
    c_pa_haner_exact = 39_000_000 // 32  # 1,218,750 if 32 WPAs total incl QROM -> 1,218,750 - 196,608 = 1,022,142; paper states C_PA ≈ 1.20e6
    qrom_toffolis = 3 * (1 << w)  # 196,608
    c_wpa = qrom_toffolis + c_pa_paper_rounded  # 1,396,608
    t_wpa_exact_s = (c_wpa * t_toffoli_us) / 1e6  # 20.94912 s

    # Single-machine baselines:
    # Babbush et al. (PRX Quantum 7, 031001, arXiv:2603.28846): Delta_l = 32 -> ell = 224 -> 14 post-key WPAs
    t_single_dl32_exact = 14 * t_wpa_exact_s  # 293.28768 s (paper Table I uses 292 s)
    t_single_dl48_exact = 13 * t_wpa_exact_s  # 272.33856 s (paper Fig 1a uses 272 s)

    # Table I reproduction across all 5 PoW chains + Ethereum note
    pow_chains = [
        ("Bitcoin (BTC)", 600.0, 61.4, 96.6),
        ("Bitcoin Cash (BCH)", 600.0, 61.4, 96.6),
        ("Litecoin (LTC)", 150.0, 14.2, 87.0),
        ("Zcash (ZEC, transparent)", 75.0, 2.0, 75.7),
        ("Dogecoin (DOGE)", 60.0, 0.8, 70.6),
    ]
    table1_check = []
    for name, T_s, paper_prior, paper_new in pow_chains:
        p_prior_292 = 100.0 * math.exp(-292.0 / T_s)
        p_prior_exact = 100.0 * math.exp(-t_single_dl32_exact / T_s)
        p_new_21 = 100.0 * math.exp(-21.0 / T_s)
        p_new_exact = 100.0 * math.exp(-t_wpa_exact_s / T_s)
        table1_check.append({
            "chain": name,
            "T_s": T_s,
            "paper_prior_pct": paper_prior,
            "rederived_prior_292s_pct": round(p_prior_292, 3),
            "rederived_prior_293_29s_pct": round(p_prior_exact, 3),
            "paper_new_pct": paper_new,
            "rederived_new_21s_pct": round(p_new_21, 3),
            "rederived_new_20_95s_pct": round(p_new_exact, 3),
        })

    # Bitcoin Erlang-k confirmation wait & recovery-time sensitivity (T = 600s)
    btc_attack_grid = {}
    for label, t_s in [
        ("fleet_1wpa_20_95s", t_wpa_exact_s),
        ("fleet_1wpa_21s_paper", 21.0),
        ("fleet_plus_p2p_stratum_33s", 33.0),
        ("single_dl48_272s", 272.0),
        ("single_dl32_292s_paper", 292.0),
        ("slow_clock_10x_210s", 210.0),
        ("slow_clock_100x_2100s_neutral_atom", 2100.0),
    ]:
        btc_attack_grid[label] = {
            f"k={k}_blocks": round(100.0 * erlang_survival(t_s, 600.0, k), 3)
            for k in [1, 2, 3, 4, 6]
        }

    # Pollard-lambda classical post-processing check for Cloned Priming (Sec IV.C L684-685)
    delta_l_cloned = 48
    b_delta_cloned = 20
    b_t = (1 << delta_l_cloned) * (b_delta_cloned + 0.5)
    search_width = 2 * b_t + 1
    log2_search = math.log2(search_width)  # 53.35755 -> paper's 2^53.4
    pollard_ops = 2.0 * math.sqrt(b_t)     # ~1.088e8 group ops (sqrt(search_width) = 1.073e8 -> 2^26.68 -> paper's 2^26.7)
    sqrt_search_ops = math.sqrt(search_width)

    # Empirical 256-bit secp256k1 Lattice CVP runs across n = 25, 33, 37 (exact ZZ Bareiss ddm_lll)
    cvp_37 = exact_lll_and_babai_secp256k1(n_runs=37, trials=3)
    cvp_33 = exact_lll_and_babai_secp256k1(n_runs=33, trials=2)
    cvp_25 = exact_lll_and_babai_secp256k1(n_runs=25, trials=2)
    vol_curve = volume_quotient_curve()

    # Physical qubit & hardware gap estimates (Sec I.A-B + Babbush PRX Quantum 7, 031001 + Willow Dec 2024/2026)
    logical_per_machine = 1457  # 1441 work/ancilla + 16 window
    phys_per_logical_low = 1500   # d=23..25 + magic state cultivation/factory
    phys_per_logical_high = 2600  # d=27 + full routing & factory overhead (~3.8M phys/machine)
    hardware_table = {
        "single_machine": {
            "machines": 1,
            "logical_qubits": logical_per_machine,
            "physical_qubits_range_M": [
                round(logical_per_machine * phys_per_logical_low / 1e6, 2),
                round(logical_per_machine * phys_per_logical_high / 1e6, 2),
            ],
            "fleet_wpas": 29,
            "postkey_s": round(t_single_dl48_exact, 2),
        },
        "cloned_priming_quantum_net": {
            "machines": 13,
            "logical_qubits_total": 13 * logical_per_machine,
            "physical_qubits_range_M": [
                round(13 * logical_per_machine * phys_per_logical_low / 1e6, 2),
                round(13 * logical_per_machine * phys_per_logical_high / 1e6, 2),
            ],
            "cross_machine_logical_cnots": 11 * 5 * 256 + 2 * 256,  # M1->M2 (2 coords = 512) + 11 PAs * 5 coords * 256 = 14,592 transversal logical CNOTs!
            "fleet_wpa_equivalents": 41,
            "postkey_s": round(t_wpa_exact_s, 2),
        },
        "independent_priming_classical_net": {
            "machines": 37,
            "logical_qubits_total": 37 * logical_per_machine,
            "physical_qubits_range_M": [
                round(37 * logical_per_machine * phys_per_logical_low / 1e6, 2),
                round(37 * logical_per_machine * phys_per_logical_high / 1e6, 2),
            ],
            "fleet_wpas": 629,
            "postkey_s": round(t_wpa_exact_s, 2),
        },
    }

    # Bitcoin UTXO Exposure Classification (At-Rest vs On-Spend, ~19.96M BTC circulating Dec 2026)
    exposure_ledger = {
        "total_circulating_btc_approx": 19_960_000,
        "exposed_at_rest": {
            "P2PK_coinbase_and_early": {"btc": 1_716_814, "at_rest": True, "on_spend": True, "reason": "Raw 33/65B pubkey in scriptPubKey"},
            "P2MS_bare_multisig": {"btc": 54_000, "at_rest": True, "on_spend": True, "reason": "Raw pubkeys in scriptPubKey"},
            "P2TR_key_path_and_script_path_tweaked_Q": {"btc": 198_106, "at_rest": True, "on_spend": True, "reason": "32B x-only tweaked output key Q = P + H(P||m)G in scriptPubKey; d_Q = d_P + H(P||m) mod r spends via key-path even if script-path has PQ check!"},
            "Reused_P2PKH_P2WPKH_P2SH_P2WSH": {"btc": 4_994_044, "at_rest": True, "on_spend": True, "reason": "Pubkey revealed in prior spend input witness/scriptSig on chain"},
            "subtotal_at_rest_btc": 6_962_964,
            "subtotal_share_pct": round(100.0 * 6_962_964 / 19_960_000, 2),
        },
        "exposed_only_on_spend_today": {
            "Fresh_unspent_P2PKH_P2WPKH_P2SH_P2WSH": {
                "btc": 12_997_036,
                "at_rest": False,
                "on_spend": True,
                "reason": "HASH160/SHA256 hides pubkey at rest, but spend reveals EC pubkey in mempool; 96.56% vulnerable at k=1 (99.94% at k=2) under 21s fleet!",
            },
            "BIP360_P2MR_with_ECC_only_leaf": {
                "btc": 0,
                "at_rest": False,
                "on_spend": True,
                "reason": "Keyless Merkle root hides leaf at rest, but spending an ECC-only leaf reveals pubkey in witness for 21s mempool theft",
            },
        },
        "safe_at_rest_and_on_spend": {
            "BIP360_P2MR_with_PQ_only_or_AND_hybrid_leaf": {
                "btc": 0,
                "at_rest": False,
                "on_spend": False,
                "reason": "No key-path Q; spending leaf requires valid PQ signature (SHRINCS / SLH-DSA / ML-DSA), so recovering classical half in 21s cannot forge witness",
            },
        },
    }

    res = {
        "benchmark_timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "circuit_and_fleet_verification": {
            "window_w": w,
            "toffoli_latency_us": t_toffoli_us,
            "qrom_toffolis_3x2w": qrom_toffolis,
            "c_pa_toffolis": c_pa_paper_rounded,
            "c_wpa_toffolis": c_wpa,
            "t_wpa_exact_s": round(t_wpa_exact_s, 5),
            "t_single_dl32_14wpa_s": round(t_single_dl32_exact, 5),
            "t_single_dl48_13wpa_s": round(t_single_dl48_exact, 5),
            "pollard_lambda_cloned_priming": {
                "delta_l": delta_l_cloned,
                "b_delta": b_delta_cloned,
                "log2_search_space_2Bt_plus_1": round(log2_search, 4),
                "sqrt_search_group_ops": int(round(sqrt_search_ops)),
                "log2_sqrt_ops": round(math.log2(sqrt_search_ops), 4),
                "single_core_time_at_20ns_ec_add_s": round(sqrt_search_ops * 20e-9, 3),
                "64_core_time_at_20ns_ec_add_s": round((sqrt_search_ops * 20e-9) / 64.0, 4),
            },
        },
        "table1_reproduction": table1_check,
        "bitcoin_erlang_confirmation_grid_pct": btc_attack_grid,
        "empirical_secp256k1_38d_lattice_cvp": {
            "n_37_fleet": cvp_37,
            "n_33_qunundrum_analytic": cvp_33,
            "n_25_underprovisioned": cvp_25,
            "volume_quotient_log2_curve": vol_curve,
        },
        "hardware_footprints": hardware_table,
        "bitcoin_exposure_ledger": exposure_ledger,
    }

    out_path = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026\results\arxiv_2612_13694_onspend_results.json")
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["empirical_secp256k1_38d_lattice_cvp"], indent=2))
    print("WPA exact s:", res["circuit_and_fleet_verification"]["t_wpa_exact_s"])
    print("Pollard check:", res["circuit_and_fleet_verification"]["pollard_lambda_cloned_priming"])
    print("BTC grid:", json.dumps(res["bitcoin_erlang_confirmation_grid_pct"], indent=2))


if __name__ == "__main__":
    run_all()
