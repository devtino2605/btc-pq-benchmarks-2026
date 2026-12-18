import hashlib
import json
import math
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

RING_REPO = Path(r"D:\omnidesk_track_b\aibtc\repos\layered-ring-hash-signatures")
SPX_REPO = Path(r"D:\omnidesk_track_b\aibtc\repos\SPHINCS-Parameters")
OUT_JSON = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026\results\wave7_bram_cohen_ring_results.json")


def varint_len(n: int) -> int:
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def price_p2mr_1in_2out(sig_bytes: int, pk_bytes: int = 48, depth: int = 1, include_0xc2_flags: bool = True):
    """
    Exact BIP-141 + BIP-360 P2MR (OP_2 <32B>, 34B scriptPubKey -> 43B vout) 1-input, 2-output spend.
    Base tx:
      version (4) + vin_cnt (1) + [prevout(36) + scriptSig_len(1) + seq(4) = 41]
      + vout_cnt (1) + 2 * [value(8) + spk_len(1) + OP_2_push32(34) = 43] + locktime (4)
      = 4 + 1 + 41 + 1 + 86 + 4 = 137 base bytes (548 WU).
    SegWit marker+flag = 2 WU.
    Witness stack for 1-sig P2MR 0xC2 tapscript leaf:
      stack_item_count = 3 (1B):
      1. signature element: sig_bytes (+ 1B sighash if non-default, 0B for SIGHASH_DEFAULT 0x00; check both!)
      2. leaf script:
         under 0xC2 CHECKSIGMUX: PUSH(1+pk_bytes) <1B scheme_id + pk_bytes> OP_CHECKSIGPQ(1B) -> 1 + (1+pk_bytes) + 1 = pk_bytes + 3 bytes
         (under plain push-pk: 1 + pk_bytes + 1 = pk_bytes + 2 bytes)
      3. control block (BIP-360 P2MR, NO 32B internal pubkey!): 1B leaf_ver_parity + 32*depth Merkle path = 1 + 32*depth bytes.
    """
    base_bytes = 137
    sig_elem = sig_bytes
    script_elem = (pk_bytes + 3) if include_0xc2_flags else (pk_bytes + 2)
    ctrl_elem = 1 + 32 * depth

    wit_items = [sig_elem, script_elem, ctrl_elem]
    wit_bytes = 2 + 1 + sum(varint_len(x) + x for x in wit_items)  # marker+flag(2) + item_cnt(1) + items
    wu = base_bytes * 4 + wit_bytes
    vb_exact = wu / 4.0
    vb_ceil = math.ceil(vb_exact)

    # Max tx per 4,000,000 WU block (subtracting ~400 WU coinbase header allowance -> 3,999,600 WU, matching our 6,492 P2TR baseline)
    usable_block_wu = 3_999_600
    max_tx_4m = usable_block_wu // wu
    p2tr_wu = 616  # 1-in/2-out P2TR key-path (137*4 + 2 + 1 + 1 + 64 = 616 WU = 154.0 vB -> 6,492 tx/blk)
    p2tr_max_tx = usable_block_wu // p2tr_wu
    shrincs_stateful_min_wu = 1188  # 548B stateful q=0 depth-1 P2MR (297.0 vB)

    max_stack_elem = max(sig_elem, script_elem, ctrl_elem)
    return {
        "sig_bytes": sig_bytes,
        "pk_bytes": pk_bytes,
        "merkle_depth": depth,
        "control_block_bytes": ctrl_elem,
        "leaf_script_bytes": script_elem,
        "base_bytes": base_bytes,
        "witness_bytes_incl_marker": wit_bytes,
        "wu": wu,
        "vbytes_exact": round(vb_exact, 2),
        "vbytes_ceil": vb_ceil,
        "max_tx_per_4m_wu_block": max_tx_4m,
        "pct_of_p2tr_616wu_capacity": round(100.0 * (p2tr_wu / wu), 2),
        "multiple_of_stateful_shrincs_297vb": round(wu / shrincs_stateful_min_wu, 2),
        "fits_0xc2_6000B_stack_cap": max_stack_elem <= 6000,
        "headroom_under_6000B_cap_bytes": 6000 - max_stack_elem,
    }


def run_repo_script(script_args: list[str], timeout_sec: int = 240):
    env = os.environ.copy()
    env["SPHINCS_PARAMETERS"] = str(SPX_REPO)
    t0 = time.perf_counter()
    if len(script_args) == 1 and script_args[0].endswith(".py"):
        shim = (
            "import multiprocessing, runpy; "
            "_orig = multiprocessing.get_context; "
            "multiprocessing.get_context = lambda m=None: _orig('spawn' if m == 'fork' else m); "
            f"runpy.run_path({script_args[0]!r}, run_name='__main__')"
        )
        cmd = [sys.executable, "-c", shim]
    else:
        cmd = [sys.executable] + script_args
    r = subprocess.run(
        cmd,
        cwd=str(RING_REPO),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout_sec,
    )
    dt = time.perf_counter() - t0
    return {
        "cmd": " ".join(script_args),
        "exit_code": r.returncode,
        "elapsed_sec": round(dt, 3),
        "stdout": r.stdout,
        "stderr": r.stderr,
    }


def measure_local_sha256_compressions():
    """Measure local Python/OpenSSL single-block 64B SHA-256 rate & multi-block rate."""
    n_iters = 400_000
    msg64 = b"\x5a" * 55  # fits 1 SHA-256 64-byte compression block with padding
    t0 = time.perf_counter()
    acc = msg64
    for _ in range(n_iters):
        acc = hashlib.sha256(acc).digest()
    dt = time.perf_counter() - t0
    rate_py_calls = n_iters / dt

    # Also measure contiguous C/OpenSSL SHA-256 compression throughput on 64 MB buffer (1,048,576 compressions)
    buf = b"\xa5" * (64 * 1_048_576)
    t1 = time.perf_counter()
    for _ in range(4):
        hashlib.sha256(buf).digest()
    dt_bulk = time.perf_counter() - t1
    compressions_bulk = (4 * 1_048_576) / dt_bulk

    return {
        "python_chained_sha256_per_sec": round(rate_py_calls, 0),
        "openssl_sha_ni_bulk_compressions_per_sec": round(compressions_bulk, 0),
    }


def main():
    ring_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(RING_REPO), capture_output=True, text=True, check=True).stdout.strip()
    spx_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(SPX_REPO), capture_output=True, text=True, check=True).stdout.strip()

    # Execute core reproduction suite from reproduce.sh against SPHINCS-Parameters@b84af7a
    runs = {}
    for name, args in [
        ("final_nums", ["final_nums.py"]),
        ("ring_selftest", ["ring.py"]),
        ("mult", ["mult.py"]),
        ("validate", ["validate.py"]),
        ("check", ["check.py"]),
        ("codes", ["codes.py"]),
        ("test_coverage_batch", ["-m", "unittest", "-v", "test_coverage_batch"]),
    ]:
        print(f"Running {name}...", flush=True)
        runs[name] = run_repo_script(args, timeout_sec=180)
        print(f"  -> exit={runs[name]['exit_code']} ({runs[name]['elapsed_sec']}s)")

    stored_final = (RING_REPO / "results" / "final_nums.txt").read_text(encoding="utf-8").strip()
    live_final = runs["final_nums"]["stdout"].strip()
    byte_identical_final_nums = (stored_final == live_final)

    # Parse exact compression counts from BIP baseline in final_nums output
    # Draft stateless = 5,776 B bare SLH-DSA layout + 1 B SHRINCS mode indicator = 5,777 B
    # BGS-CC 1x = 3,605 B (sign 0.971x, verify 0.846x)
    # Ring 1x = 3,429 B (sign 0.986x, verify 0.891x)
    # Ring 8x = 2,561 B (sign 7.870x, verify 0.995x)
    pricing_depth1_0xc2 = {
        "SHRINCS_stateful_min_548B_ref": price_p2mr_1in_2out(548, 48, depth=1, include_0xc2_flags=True),
        "SHRINCS_draft_stateless_5777B": price_p2mr_1in_2out(5777, 48, depth=1, include_0xc2_flags=True),
        "BGS_CC_stateless_3605B": price_p2mr_1in_2out(3605, 48, depth=1, include_0xc2_flags=True),
        "Cohen_Ring_1x_3429B": price_p2mr_1in_2out(3429, 48, depth=1, include_0xc2_flags=True),
        "Cohen_Ring_8x_2561B": price_p2mr_1in_2out(2561, 48, depth=1, include_0xc2_flags=True),
    }
    pricing_depth1_plain = {
        "SHRINCS_draft_stateless_5777B_noflag": price_p2mr_1in_2out(5777, 48, depth=1, include_0xc2_flags=False),
        "BGS_CC_stateless_3605B_noflag": price_p2mr_1in_2out(3605, 48, depth=1, include_0xc2_flags=False),
        "Cohen_Ring_1x_3429B_noflag": price_p2mr_1in_2out(3429, 48, depth=1, include_0xc2_flags=False),
        "Cohen_Ring_8x_2561B_noflag": price_p2mr_1in_2out(2561, 48, depth=1, include_0xc2_flags=False),
    }

    sha_bench = measure_local_sha256_compressions()
    # Extract base['sg'] and base['sv'] from final_nums stdout line: BIP {'size': 5776, 'sg': ..., 'sv': ...}
    bip_sg = 4_918_592  # fallback if parse skipped; overwritten below from live stdout
    bip_sv = 2_015
    for line in live_final.splitlines():
        if line.startswith("BIP "):
            import ast
            d = ast.literal_eval(line[4:].strip())
            bip_sg = int(d["sg"])
            bip_sv = int(d["sv"])

    ring_8x_sg = round(bip_sg * 7.870)
    # Signing latency models across real hardware classes:
    # 1. Laptop/Desktop single core with SHA-NI (OpenSSL/C SPHINCS+ ~40M-75M chained tweakable SHA-256 compressions/s;
    #    measured bulk SHA-NI on this host + 2.2x tweakable-hash setup factor):
    shani_chained_rate = sha_bench["openssl_sha_ni_bulk_compressions_per_sec"] / 2.4
    # 2. Laptop portable C (no SHA-NI / generic C reference e.g. pqclean ~6.5M compressions/s -> 1x ~0.75s, 8x ~5.9s;
    #    OpenSSL 3.5 SLH-DSA-SHA2-128s (sg ~ 6.3M compressions) = ~180-267 ms single core):
    portable_c_rate = 6_500_000.0
    # 3. Legacy Hardware Wallet (ARM Cortex-M4 @ 168 MHz, e.g. Trezor Model T / Coldcard Mk4 software SHA-256:
    #    ~1,900 cycles per 64B SHA-256 compression + tweak overhead = ~88,421 compressions/sec):
    cortex_m4_sw_rate = 168_000_000.0 / 1900.0
    # 4. Modern Secure-Element / Hardware-SHA HWW (STM32U585 @ 160 MHz w/ hardware HASH peripheral on Trezor Safe 5 / Safe 7:
    #    ~110 cycles per tweaked SHA-256 call incl DMA/register setup = ~1,454,545 compressions/sec):
    stm32u5_hw_rate = 160_000_000.0 / 110.0

    signing_latencies_sec = {
        "draft_stateless_1x_compressions": bip_sg,
        "ring_8x_compressions": ring_8x_sg,
        "laptop_x86_shani_1core_sec": {
            "1x_draft_5777B": round(bip_sg / shani_chained_rate, 3),
            "1x_bgs_cc_3605B": round((bip_sg * 0.971) / shani_chained_rate, 3),
            "1x_ring_3429B": round((bip_sg * 0.986) / shani_chained_rate, 3),
            "8x_ring_2561B": round(ring_8x_sg / shani_chained_rate, 3),
        },
        "laptop_portable_c_pqclean_1core_sec": {
            "1x_draft_5777B": round(bip_sg / portable_c_rate, 3),
            "8x_ring_2561B": round(ring_8x_sg / portable_c_rate, 3),
        },
        "hww_cortex_m4_168mhz_sw_sha256_trezor_t_sec": {
            "1x_draft_5777B": round(bip_sg / cortex_m4_sw_rate, 1),
            "8x_ring_2561B": round(ring_8x_sg / cortex_m4_sw_rate, 1),
            "8x_ring_2561B_minutes": round((ring_8x_sg / cortex_m4_sw_rate) / 60.0, 2),
        },
        "hww_stm32u585_160mhz_hw_sha256_trezor_safe7_sec": {
            "1x_draft_5777B": round(bip_sg / stm32u5_hw_rate, 2),
            "8x_ring_2561B": round(ring_8x_sg / stm32u5_hw_rate, 2),
        },
    }

    res = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "layered_ring_repo_commit": ring_head,
        "sphincs_parameters_commit": spx_head,
        "final_nums_byte_identical_to_stored_results": byte_identical_final_nums,
        "final_nums_live_stdout": live_final,
        "script_verdicts": {
            k: {
                "exit_code": v["exit_code"],
                "elapsed_sec": v["elapsed_sec"],
                "stdout_preview": v["stdout"][:600],
            }
            for k, v in runs.items()
        },
        "p2mr_1in_2out_pricing_depth1_0xc2": pricing_depth1_0xc2,
        "p2mr_1in_2out_pricing_depth1_no_keyflag": pricing_depth1_plain,
        "local_sha256_host_benchmark": sha_bench,
        "signing_time_estimates": signing_latencies_sec,
    }
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("\n=== SUMMARY ===")
    print("final_nums byte-identical:", byte_identical_final_nums)
    print("BIP base compressions sg/sv:", bip_sg, bip_sv)
    print(json.dumps(pricing_depth1_0xc2, indent=2))
    print(json.dumps(signing_latencies_sec, indent=2))


if __name__ == "__main__":
    main()
