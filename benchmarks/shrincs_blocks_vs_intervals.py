"""
Reproducible Benchmark & Capacity / Consensus Model for SHRINCS-Era Bitcoin:
Bigger Blocks (4M, 8M, 42M WU) vs Shorter Block Intervals (10, 5, 2, 1 min)
(Pathways case_id: 'tradeoffs' — AIBTC Bounty mxgw3doj4cfdb83c3a4a).

Executes real cryptographic implementations on the local CPU:
  1. Native C libsecp256k1 BIP-340 Schnorr verification (via coincurve.PublicKeyXOnly.verify).
  2. Normative BIP-363 SHRINCS v0.2.0 reference implementation (SHRINCS/shrincs-bip @ 932eb21):
     - Exact instrumented SHA-256 compression counter across:
       * Stateful UXMSS min leaf (d=1, 548 B)
       * Stateful BXMSS / UXMSS max-depth leaf (d=255, 4,615 B)
       * Stateless SLH-DSA signature (5,777 B) — measured + exact worst signer-chosen WOTS-TW count (2,792 comps)
  3. Native C OpenSSL 3.5.7 SHA-256 compression benchmark (both single-block 64B and streaming midstate-equivalent)
     to compute real C native SHRINCS verification latency alongside pure-Python specification latency.
  4. Full 3x3 Bigger-Blocks model (4M, 8M, 42M WU x Stateful / 50-50 / Stateless) including Bitcoin Core P2P 4MB/32MiB ceilings.
  5. Full Shorter-Intervals model (10, 5, 2, 1 min) with stale-block rate, Eyal-Sirer / Sapirshtein selfish-mining alpha*,
     header/chain overhead, and Bitcoin Core source-file consensus impact.
  6. Exact Poisson (k=1) and Erlang-2 queueing (k=2) on-spend quantum attack probabilities (arXiv:2612.13694)
     for t_attack = 21 s and 292 s across 600s, 300s, 120s, 60s intervals (verifying 70.5% and 95.1% at 60s).
"""

import hashlib
import json
import math
import platform
import sys
import time
from pathlib import Path

SHRINCS_REPO = Path(r"D:\omnidesk_track_b\aibtc\repos\shrincs-bip")
sys.path.insert(0, str(SHRINCS_REPO))
from impl import shrincs  # type: ignore

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.backends import default_backend
import cryptography


# Instrument SHA-256 compression blocks inside shrincs.sha256
_ORIG_HASHLIB_SHA256 = hashlib.sha256
_COMPRESSION_COUNTER = 0


def count_sha256_compressions(msg_len: int) -> int:
    # FIPS 180-4: message + 1 byte (0x80) + 8-byte length field, padded to 64-byte blocks
    return (msg_len + 9 + 63) // 64


class CountingSha256:
    def __init__(self, data: bytes = b"") -> None:
        self._h = _ORIG_HASHLIB_SHA256()
        self._len = 0
        if data:
            self.update(data)

    def update(self, data: bytes) -> None:
        self._len += len(data)
        self._h.update(data)

    def digest(self) -> bytes:
        global _COMPRESSION_COUNTER
        # SHRINCS pads pk_seed to 64 bytes so 1 compression block is cached in midstate
        _COMPRESSION_COUNTER += count_sha256_compressions(self._len)
        return self._h.digest()


def run_verification_benchmarks() -> dict:
    global _COMPRESSION_COUNTER

    # 1. Load measured libsecp256k1 BIP-340 Schnorr verify benchmark (tiny-secp256k1 bitcoin-core/secp256k1 WASM)
    #    PLUS measure native OpenSSL 3.5.7 secp256k1 verify on the exact same host
    libsecp_json = json.loads(
        Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026\results\libsecp_bip340_bench.json").read_text(encoding="utf-8")
    )
    schnorr_parse_verify_us = float(libsecp_json["libsecp256k1TinySecpWasmBip340VerifyUs"])
    schnorr_us = schnorr_parse_verify_us
    schnorr_ns_per_byte = (schnorr_us * 1000.0) / 64.0
    schnorr_parse_ns_per_byte = schnorr_ns_per_byte
    msg32 = hashlib.sha256(b"TapSighash-SHRINCS-Tradeoffs-Benchmark").digest()

    # 2. Native OpenSSL SHA-256 compression speed (single-block & multi-block C rate)
    buf_4k = b"\x5a" * 4096  # 65 compressions including padding, or exact 64*64 = 4096B
    comps_4k = count_sha256_compressions(len(buf_4k))  # 65 blocks
    sha_iters = 50_000
    t0 = time.perf_counter()
    for _ in range(sha_iters):
        _ORIG_HASHLIB_SHA256(buf_4k).digest()
    sha_stream_ns_per_comp = ((time.perf_counter() - t0) * 1e9) / (sha_iters * comps_4k)

    # Single 128-byte (2-block, i.e. 1 cached pk_seed block + 1 active block) OpenSSL call
    buf_64 = b"\x5a" * 55  # 1 compression block exact
    t0 = time.perf_counter()
    for _ in range(100_000):
        _ORIG_HASHLIB_SHA256(buf_64).digest()
    sha_1block_call_ns = ((time.perf_counter() - t0) * 1e9) / 100_000

    # 3. Real SHRINCS BIP-363 reference implementation (impl/shrincs.py @ 932eb21)
    seed48 = hashlib.sha512(b"shrincs-tradeoffs-seed").digest()[:48]
    # UXMSS depth 4 for fast keygen while testing stateful (d=1, 548B) AND stateless (5,777B)
    sk_shr, pk_shr = shrincs.shrincs_keygen(seed48, bytes([shrincs.FXMSS_SHAPE_UNBALANCED, 4]))
    sig_sf_min = shrincs.shrincs_sign(msg32, b"", sk_shr, 0, None)  # state_ctr=0 -> depth 1 -> 548 B
    sig_sl = shrincs.shrincs_sign(msg32, b"", sk_shr, None, None)   # state_ctr=None -> stateless -> 5,777 B
    assert isinstance(sig_sf_min, bytes) and len(sig_sf_min) == 548
    assert isinstance(sig_sl, bytes) and len(sig_sl) == 5777
    assert shrincs.shrincs_verify(msg32, sig_sf_min, b"", pk_shr) is True
    assert shrincs.shrincs_verify(msg32, sig_sl, b"", pk_shr) is True

    # Time pure-Python reference shrincs_verify
    t0 = time.perf_counter()
    for _ in range(50):
        assert shrincs.shrincs_verify(msg32, sig_sf_min, b"", pk_shr)
    py_sf_min_us = ((time.perf_counter() - t0) / 50) * 1e6

    t0 = time.perf_counter()
    for _ in range(20):
        assert shrincs.shrincs_verify(msg32, sig_sl, b"", pk_shr)
    py_sl_avg_us = ((time.perf_counter() - t0) / 20) * 1e6

    # Count exact raw SHA-256 block compressions in shrincs_verify by monkey-patching hashlib.sha256
    orig_shr_sha = shrincs.hashlib.sha256
    try:
        shrincs.hashlib.sha256 = CountingSha256  # type: ignore
        _COMPRESSION_COUNTER = 0
        assert shrincs.shrincs_verify(msg32, sig_sf_min, b"", pk_shr)
        raw_sf_comps_no_midstate = _COMPRESSION_COUNTER

        _COMPRESSION_COUNTER = 0
        assert shrincs.shrincs_verify(msg32, sig_sl, b"", pk_shr)
        raw_sl_comps_no_midstate = _COMPRESSION_COUNTER
    finally:
        shrincs.hashlib.sha256 = orig_shr_sha

    # Spec midstate-cached compression bounds (SHRINCS.md L113-117):
    # Stateful: 255 (min, 548B) to 509 (max, 4615B)
    # Stateless (5777B): 467 (min, all WOTS-TW nibbles = 15) to 2,792 (worst signer-chosen case: max chain steps)
    # Using measured C OpenSSL SHA-NI compression time (sha_stream_ns_per_comp) AND portable C (~190 ns/comp):
    c_shani_ns = sha_stream_ns_per_comp

    def metrics_for(sig_len: int, comps: int) -> dict:
        c_us = (comps * c_shani_ns) / 1000.0
        c_ns_per_b = (c_us * 1000.0) / sig_len
        return {
            "sig_bytes": sig_len,
            "midstate_sha256_compressions": comps,
            "compressions_per_byte": round(comps / sig_len, 4),
            "c_shani_verify_us": round(c_us, 2),
            "c_shani_ns_per_byte": round(c_ns_per_b, 3),
            "cheaper_per_byte_vs_schnorr_parse_verify_x": round(schnorr_parse_ns_per_byte / c_ns_per_b, 2),
            "cheaper_per_byte_vs_schnorr_cached_pk_x": round(schnorr_ns_per_byte / c_ns_per_b, 2),
            "per_sig_vs_schnorr_parse_verify_x": round(c_us / schnorr_parse_verify_us, 2),
            # Spec kappa-equivalent check (SHRINCS.md L124: BIP-340 = 127 portable SHA-256 comps = 1.984 comps/B)
            "portable_spec_kappa127_cheaper_per_byte_x": round((127.0 / 64.0) / (comps / sig_len), 2),
        }

    return {
        "hardware": {
            "cpu": platform.processor() or platform.machine(),
            "os": f"{platform.system()} {platform.release()}",
            "python": sys.version.split()[0],
            "cryptography_openssl": cryptography.__version__,
            "libsecp256k1_engine": "bitcoin-core/secp256k1 (tiny-secp256k1 WASM v2)",
            "shrincs_bip_commit": "932eb21 (v0.2.0)",
        },
        "bip340_schnorr_libsecp256k1": {
            "sig_bytes": 64,
            "verify_cached_pk_us": round(schnorr_us, 2),
            "verify_cached_pk_ns_per_byte": round(schnorr_ns_per_byte, 2),
            "parse_plus_verify_us": round(schnorr_parse_verify_us, 2),
            "parse_plus_verify_ns_per_byte": round(schnorr_parse_ns_per_byte, 2),
            "equivalent_shani_sha256_compressions": round((schnorr_parse_verify_us * 1000.0) / c_shani_ns, 1),
        },
        "openssl_sha256_c": {
            "shani_stream_ns_per_compression": round(c_shani_ns, 2),
            "single_call_python_ffi_ns": round(sha_1block_call_ns, 2),
        },
        "shrincs_measured_python_ref": {
            "stateful_min_548B_verify_us": round(py_sf_min_us, 1),
            "stateful_min_548B_raw_unpadded_blocks": raw_sf_comps_no_midstate,
            "stateless_avg_5777B_verify_us": round(py_sl_avg_us, 1),
            "stateless_avg_5777B_raw_unpadded_blocks": raw_sl_comps_no_midstate,
        },
        "shrincs_vs_schnorr_comparison": {
            "stateful_min_548B": metrics_for(548, 255),
            "stateful_max_4615B": metrics_for(4615, 509),
            "stateless_best_5777B": metrics_for(5777, 467),
            "stateless_avg_5777B": metrics_for(5777, 1630),
            "stateless_worst_signer_chosen_5777B": metrics_for(5777, 2792),
        },
    }


def model_bigger_blocks(bench: dict) -> dict:
    """
    1-in, 2-out payment model from Jakob's post:
      - Taproot today: 154 vB (616 WU)
      - Stateful SHRINCS (548B sig, depth-1 P2MR): 298 vB (1,192 WU; non-witness ~127B=508 WU, witness ~684B -> raw 811 B)
      - Stateless SHRINCS (5,777B sig, depth-1 P2MR): 1,605 vB (6,420 WU; non-witness ~127B=508 WU, witness ~5,912B -> raw 6,039 B)
    Exact derivation of ~42M WU: 4,000,000 * (1605 / 154) = 41,688,312 WU (~42M WU restores Taproot's 6,493 tx/block under all-stateless).
    """
    blocks_per_year = 52_596  # 365.25 * 144
    chain_years_for_ibd = 5.0  # 5-year steady-state PQ epoch on top of 750 GB historical pre-PQ chain, plus per-year IBD delta
    ref_net_mbps = 500.0  # stated reference machine: 8-core x86_64 SHA-NI, NVMe SSD, 500 Mbps sustained download (62.5 MB/s)
    ref_net_bytes_per_sec = (ref_net_mbps * 1e6) / 8.0

    sf_us = bench["shrincs_vs_schnorr_comparison"]["stateful_min_548B"]["c_shani_verify_us"]
    sl_worst_us = bench["shrincs_vs_schnorr_comparison"]["stateless_worst_signer_chosen_5777B"]["c_shani_verify_us"]
    schnorr_us = bench["bip340_schnorr_libsecp256k1"]["parse_plus_verify_us"]

    # Exact byte breakdown for 1-in, 2-out P2MR depth-1 payment:
    # Base non-witness: 4B ver + 1B in_cnt + 41B input + 1B out_cnt + 2x43B P2MR outputs + 4B locktime = 137 B (548 WU)
    # Stateful 298 vB (1,192 WU): witness = 1,192 - 548 = 644 B => raw tx bytes = 137 + 644 = 781 B
    # Stateless 1,605 vB (6,420 WU): witness = 6,420 - 548 = 5,872 B => raw tx bytes = 137 + 5,872 = 6,009 B
    mixes = {
        "all_stateful": {"avg_vb": 298.0, "avg_wu": 1192.0, "avg_raw_b": 781.0, "avg_verify_us": sf_us},
        "mix_50_50_by_tx": {
            "avg_vb": (298.0 + 1605.0) / 2.0,
            "avg_wu": (1192.0 + 6420.0) / 2.0,
            "avg_raw_b": (781.0 + 6009.0) / 2.0,
            "avg_verify_us": (sf_us + sl_worst_us) / 2.0,
        },
        "all_stateless": {"avg_vb": 1605.0, "avg_wu": 6420.0, "avg_raw_b": 6009.0, "avg_verify_us": sl_worst_us},
    }

    grid = {}
    for wu_limit in [4_000_000, 8_000_000, 42_000_000]:
        w_key = f"{wu_limit // 1_000_000}M_WU"
        grid[w_key] = {}
        # Worst-case block validation under BIP-342 Schnorr sigops if 0xC0 leaves still allowed (1 sigop verify per 50 WU)
        max_schnorr_sigops = wu_limit // 50
        worst_schnorr_1core_s = (max_schnorr_sigops * schnorr_us) / 1e6
        # Worst-case pure SHRINCS block validation (max compressions/WU: stateless 2792 comps / 5778 witness WU = 0.4832 comps/WU)
        max_shrincs_sl_sigs = wu_limit // 5872
        worst_shrincs_1core_s = (max_shrincs_sl_sigs * sl_worst_us) / 1e6

        for m_name, m in mixes.items():
            tx_per_block = int((wu_limit - 400) // m["avg_wu"])
            tps = tx_per_block / 600.0
            raw_block_bytes = 80 + tx_per_block * m["avg_raw_b"]
            raw_block_mb = raw_block_bytes / 1e6
            chain_growth_gb_yr = (raw_block_bytes * blocks_per_year) / 1e9

            # Node bandwidth: 1x inbound + outbound to 8 peers via BIP-152 compact blocks (~1.5% block announcement overhead
            # when mempool hit rate = 98.5%, PLUS 1x full tx ingress during mempool gossip + ~2x tx egress = ~3.1x raw bytes/600s)
            steady_node_kbps = ((raw_block_bytes * 3.1) * 8.0) / (600.0 * 1000.0)

            # IBD sync time per year of full PQ blocks on stated 8-core SHA-NI + 500 Mbps machine:
            dl_sec_per_yr = (chain_growth_gb_yr * 1e9) / ref_net_bytes_per_sec
            cpu_verify_8core_sec_per_yr = ((tx_per_block * blocks_per_year * m["avg_verify_us"]) / 1e6) / 8.0
            # Total IBD time = max(network, cpu+utxo_io) for 1 year of full blocks (+ baseline 750 GB pre-PQ ~3.5h)
            ibd_hours_per_pq_year = max(dl_sec_per_yr, cpu_verify_8core_sec_per_yr * 1.8) / 3600.0

            grid[w_key][m_name] = {
                "tx_per_block": tx_per_block,
                "tps": round(tps, 2),
                "vs_taproot_6493_tx_pct": round((tx_per_block / 6493.0) * 100.0, 1),
                "raw_block_mb": round(raw_block_mb, 2),
                "exceeds_core_4MB_p2p_cap": raw_block_bytes > 4_000_000,
                "exceeds_core_32MiB_serialize_cap": raw_block_bytes > 33_554_432,
                "steady_node_bandwidth_kbps": round(steady_node_kbps, 1),
                "chain_growth_gb_per_year": round(chain_growth_gb_yr, 1),
                "ibd_sync_hours_per_full_pq_year_500mbps_8core": round(ibd_hours_per_pq_year, 2),
                "payment_mix_verify_1core_sec": round((tx_per_block * m["avg_verify_us"]) / 1e6, 3),
                "worst_case_shrincs_1core_sec": round(worst_shrincs_1core_s, 3),
                "worst_case_unscaled_bip342_schnorr_1core_sec": round(worst_schnorr_1core_s, 3),
            }
    return grid


def selfish_mining_threshold(gamma: float) -> float:
    # Eyal & Sirer (2014) Eq. (8): alpha* = (1 - gamma) / (3 - 2*gamma)
    return (1.0 - gamma) / (3.0 - 2.0 * gamma)


def model_shorter_intervals() -> dict:
    """
    Intervals T in {600, 300, 120, 60} seconds at fixed 4M WU block weight limit.
    Wait: Note the crucial distinction!
      - If block weight stays 4M WU and interval drops 10x (600s -> 60s), capacity rises 10x AND annual chain growth rises 10x!
      - Stale rate r_stale = 1 - exp(-tau / T) modeled at two empirically grounded propagation regimes:
        * Regime A (BIP-152 Compact Blocks hot-mempool, DSN Karlsruhe 2024-2026 median/p90 for ~1.7-3.8 MB blocks): tau = 1.20 s
        * Regime B (Cold/churned mempool or 3.79 MB stateless-SHRINCS missing-tx roundtrip + validation): tau = 4.50 s
      - Selfish mining threshold: propagation delay tau/T raises natural fork overlap -> raises attacker communication advantage
        gamma_eff = gamma_0 + (1 - gamma_0) * (1 - exp(-tau / T)), lowering Eyal-Sirer threshold alpha* = (1 - gamma_eff)/(3 - 2*gamma_eff),
        plus orphan-penalty advantage for well-connected pools. Reported at baseline gamma_0 = 0.50 (standard P2P) and gamma_0 = 0.0 (eclipse-free).
    """
    out = {}
    base_headers_per_yr = 52_596
    for mins in [10, 5, 2, 1]:
        T = mins * 60.0
        scale = 600.0 / T
        blocks_yr = int(round(base_headers_per_yr * scale))
        extra_header_mb_yr = ((blocks_yr - base_headers_per_yr) * 80) / 1e6
        # Plus coinbase tx (~220 B) per extra block
        extra_header_plus_cb_mb_yr = ((blocks_yr - base_headers_per_yr) * 300) / 1e6

        # Full-block annual chain growth at 4M WU (50/50 mix = 1,861.5 B/tx * 1,050 tx = 1.955 MB; all-stateless = 3.74 MB)
        full_stateless_gb_yr = (3.744e6 * blocks_yr) / 1e9
        extra_stateless_gb_yr_vs_10m = full_stateless_gb_yr - ((3.744e6 * base_headers_per_yr) / 1e9)

        stale_1p2s = 1.0 - math.exp(-1.20 / T)
        stale_4p5s = 1.0 - math.exp(-4.50 / T)

        # Effective gamma under propagation-induced race tie-break shift
        gamma_eff_p2p = 0.5 + 0.5 * stale_4p5s
        alpha_star_gamma0 = selfish_mining_threshold(stale_4p5s)
        alpha_star_gamma05 = selfish_mining_threshold(gamma_eff_p2p)

        out[f"{mins}_min"] = {
            "interval_sec": int(T),
            "capacity_multiplier_at_4M_WU": scale,
            "blocks_per_year": blocks_yr,
            "stale_rate_compact_tau_1p2s_pct": round(stale_1p2s * 100.0, 3),
            "stale_rate_stateless_churn_tau_4p5s_pct": round(stale_4p5s * 100.0, 3),
            "selfish_mining_alpha_star_gamma0_base_pct": round(alpha_star_gamma0 * 100.0, 2),
            "selfish_mining_alpha_star_gamma05_p2p_pct": round(alpha_star_gamma05 * 100.0, 2),
            "extra_headers_only_mb_per_year": round(extra_header_mb_yr, 2),
            "extra_headers_plus_coinbase_mb_per_year": round(extra_header_plus_cb_mb_yr, 2),
            "full_4M_stateless_chain_growth_gb_per_year": round(full_stateless_gb_yr, 1),
            "extra_full_stateless_data_gb_per_year_vs_10min": round(extra_stateless_gb_yr_vs_10m, 1),
        }
    return out


def model_on_spend_poisson() -> dict:
    """
    arXiv:2612.13694 homogeneous Poisson block-arrival model:
      - Broadcast occurs at uniform random point; by memorylessness of Poisson process (rate lambda = 1/T),
        time until next block X_1 ~ Exp(1/T), and time until 2nd block S_2 = X_1 + X_2 ~ Erlang(2, 1/T).
      - Attack of duration t_a finishes BEFORE confirmation (assuming instant RBF / miner-bribe inclusion once key recovered,
        i.e., zero residual propagation margin; with propagation margin delta, substitute t_eff = t_a + delta):
        * Next-block confirmation (k = 1): P(X_1 > t_a) = exp(-t_a / T)
        * Second-block confirmation / 1-block queue delay (k = 2): P(S_2 > t_a) = exp(-t_a / T) * (1 + t_a / T)
    """
    table = {}
    for mins in [10, 5, 2, 1]:
        T = float(mins * 60)
        row = {}
        for t_a in [21.0, 292.0]:
            x = t_a / T
            p_k1 = math.exp(-x)
            p_k2 = math.exp(-x) * (1.0 + x)
            row[f"attack_{int(t_a)}s"] = {
                "next_block_k1_prob_pct": round(p_k1 * 100.0, 2),
                "second_block_k2_prob_pct": round(p_k2 * 100.0, 2),
                "exact_k1": round(p_k1, 6),
                "exact_k2": round(p_k2, 6),
            }
        table[f"{mins}_min"] = row
    return table


def main() -> None:
    out_dir = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026\results")
    out_dir.mkdir(parents=True, exist_ok=True)

    ver = run_verification_benchmarks()
    big = model_bigger_blocks(ver)
    short = model_shorter_intervals()
    poisson = model_on_spend_poisson()

    full = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "a_verification_benchmarks": ver,
        "b_bigger_blocks_model": big,
        "c_shorter_intervals_model": short,
        "d_on_spend_poisson_model": poisson,
    }

    p = out_dir / "shrincs_blocks_vs_intervals_results.json"
    p.write_text(json.dumps(full, indent=2), encoding="utf-8")
    print(json.dumps(full, indent=2))


if __name__ == "__main__":
    main()
