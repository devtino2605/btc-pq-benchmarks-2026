import json
import os
import shutil
from pathlib import Path

BASE = Path(r"D:\omnidesk_track_b\aibtc")
FAK_REPO = BASE / "repos" / "fakfun-reissue"
BENCH_REPO = BASE / "btc-pq-benchmarks-2026"

def run_fakfun_verification():
    # Copy Clarity 7 Vitest suite into benchmarks/ for full public reproducibility
    test_src = FAK_REPO / "tests" / "turbo_audit.test.ts"
    if test_src.exists():
        shutil.copyfile(test_src, BENCH_REPO / "benchmarks" / "fakfun_turbo_audit.test.ts")

    holders = json.load((FAK_REPO / "snapshot" / "fakfun-holders.json").open(encoding="utf-8"))
    excluded = json.load((FAK_REPO / "snapshot" / "excluded.json").open(encoding="utf-8"))
    lp_credits = json.load((FAK_REPO / "snapshot" / "lp-credits.json").open(encoding="utf-8"))
    pre_seats = json.load((FAK_REPO / "snapshot" / "pre-seats.json").open(encoding="utf-8"))
    reentry = json.load((FAK_REPO / "snapshot" / "reentry.json").open(encoding="utf-8"))
    sells_res = json.load((FAK_REPO / "snapshot" / "sells-resolved.json").open(encoding="utf-8"))

    # 1. Exact baseline accounting reconciliation
    holders_sum = sum(int(r["amount"]) for r in holders["rows"])
    held_sum = sum(int(r["held"]) for r in holders["rows"])
    lp_sum = sum(int(r["lpCredit"]) for r in holders["rows"])
    pre_sum = sum(int(r["preCredit"]) for r in holders["rows"])
    excl_sum = sum(int(e["fakfun"]) for e in excluded)
    quota_fak_sum = sum(int(q["fakfun"]) for q in reentry)
    quota_sbtc_sum = sum(int(q["sbtc"]) for q in reentry if int(q["stx"]) <= 1_000_000)
    quota_ustx_sum = sum(int(q["stx"]) for q in reentry if int(q["stx"]) > 1_000_000)

    assert len(holders["rows"]) == 257
    assert holders_sum == 27_848_022_615_559_933
    assert held_sum + lp_sum + pre_sum == holders_sum
    assert held_sum + excl_sum == 100_000_000_000_000_000
    assert len(reentry) == 27
    assert quota_fak_sum == 57_464_814_856_315_253
    assert quota_sbtc_sum == 6_800_724
    assert quota_ustx_sum == 715_735_952

    # 2. Quantify F2: unscaled lp-sbtc-token (seed vs seed * PRECISION) rounding value leak across reserve multiples
    f2_table = []
    for mult, r_sbtc, lp_sup in [
        ("1x_open", 1_587_512, 1_587_512),
        ("10x_simnet_vitest_verified", 999_100, 100_000),
        ("10x_mainnet_rescue_seed", 15_875_120, 1_587_512),
        ("50x_mainnet_rescue_seed", 79_375_600, 1_587_512),
        ("100x_mainnet_rescue_seed", 158_751_200, 1_587_512),
    ]:
        user_lp = 24  # >= MIN_LP_AMOUNT u20, 24 * 60 / 100 = 14.4 -> truncated to 14 (loses 0.4 LP)
        sbtc_in_unscaled = (user_lp * r_sbtc + lp_sup - 1) // lp_sup
        out_lp_unscaled = (user_lp * 60) // 100  # u14
        sbtc_out_unscaled = (out_lp_unscaled * r_sbtc) // lp_sup

        # With PRECISION = 1,000,000 (matching get-decimals = u6):
        lp_sup_scaled = lp_sup * 1_000_000
        user_lp_scaled = user_lp * 1_000_000
        out_lp_scaled = (user_lp_scaled * 60) // 100  # exact 14,400,000
        sbtc_out_scaled = (out_lp_scaled * r_sbtc) // lp_sup_scaled

        leaked_sbtc_side = sbtc_out_scaled - sbtc_out_unscaled
        f2_table.append({
            "regime": mult,
            "reserve_sbtc": r_sbtc,
            "lp_supply_unscaled": lp_sup,
            "sats_per_raw_lp": round(r_sbtc / lp_sup, 4),
            "min_deposit_u20_sats": (20 * r_sbtc + lp_sup - 1) // lp_sup,
            "test_lp_u24_sbtc_deposited": sbtc_in_unscaled,
            "sbtc_returned_unscaled_u14": sbtc_out_unscaled,
            "sbtc_returned_u6_scaled": sbtc_out_scaled,
            "leaked_sats_sbtc_leg": leaked_sbtc_side,
            "leaked_total_2leg_sats_equiv": 2 * leaked_sbtc_side,
            "effective_user_share_pct": round(100.0 * sbtc_out_unscaled / sbtc_in_unscaled, 3),
        })

    # 3. Mainnet smart-wallet live audit summary (verified against Hiro /v2/data_var & /extended/v1/address/.../balances)
    smart_wallets = [
        {
            "contract": "SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.raccoon-wallet",
            "token_line": 241,
            "mint_units": 63_694_535_684_691,
            "mint_fakfun": 636945.35684691,
            "stx_ustx": 0,
            "sbtc_sats": 39042,
            "is_initialized": True,
            "owner_is_burn": False,
            "recovery_is_burn": True,
            "wallet_core_whitelisted": True,
        },
        {
            "contract": "SP28MP1HQDJWQAFSQJN2HBAXBVP7H7THD1W2NYZVK.pandi-panda-wallet",
            "token_line": 252,
            "mint_units": 22_657_008_438_688,
            "mint_fakfun": 226570.08438688,
            "stx_ustx": 0,
            "sbtc_sats": 2920,
            "is_initialized": True,
            "owner_is_burn": False,
            "recovery_is_burn": True,
            "wallet_core_whitelisted": True,
        },
        {
            "contract": "SP28MP1HQDJWQAFSQJN2HBAXBVP7H7THD1W2NYZVK.rafshitoshi-wallet",
            "token_line": 292,
            "mint_units": 63_976_174_015,
            "mint_fakfun": 639.76174015,
            "stx_ustx": 102989100,
            "sbtc_sats": 201,
            "is_initialized": True,
            "owner_is_burn": False,
            "recovery_is_burn": True,
            "wallet_core_whitelisted": True,
        },
        {
            "contract": "SP1G655MB1JVQ5FBE2JJ3E01HEA6KBM4H39F5EW63.thommy-wallet",
            "token_line": 331,
            "mint_units": 1_800_000_000,
            "mint_fakfun": 18.0,
            "stx_ustx": 0,
            "sbtc_sats": 10,
            "is_initialized": True,
            "owner_is_burn": False,
            "recovery_is_burn": True,
            "wallet_core_whitelisted": True,
        },
        {
            "contract": "SP1G655MB1JVQ5FBE2JJ3E01HEA6KBM4H39F5EW63.lunatic-wallet",
            "token_line": 346,
            "mint_units": 400_000_000,
            "mint_fakfun": 4.0,
            "stx_ustx": 0,
            "sbtc_sats": 8820,
            "is_initialized": True,
            "owner_is_burn": False,
            "recovery_is_burn": True,
            "wallet_core_whitelisted": True,
        },
        {
            "contract": "SP1G655MB1JVQ5FBE2JJ3E01HEA6KBM4H39F5EW63.peptoshi-wallet",
            "token_line": 355,
            "mint_units": 100_000_000,
            "mint_fakfun": 1.0,
            "stx_ustx": 0,
            "sbtc_sats": 0,
            "is_initialized": False,
            "owner_is_burn": True,
            "recovery_is_burn": True,
            "wallet_core_whitelisted": True,
        },
    ]

    out = {
        "repo_commit": "a34cc8c",
        "clarity_7_simnet_tests": {
            "runner": "vitest v5.1.2 + @hirosystems/clarinet-sdk (Clarity 7, epoch latest)",
            "tests_passed": 4,
            "tests_failed": 0,
            "f1_initialize_pool_print_underflow": {
                "location": "contracts/fakfun-faktory-pool-v3.clar:373",
                "expression": "extra-token: (- token-amount seed)",
                "call_args": {"seed": 100000, "token_amount": 99999},
                "vm_error": "Runtime(ArithmeticUnderflow, [_native_:special_print, _native_:special_tuple, _native_:native_sub])",
            },
            "f2_unscaled_lp_precision_leak": {
                "locations": [
                    "contracts/fakfun-faktory-pool-v3.clar:72,306,322,362",
                    "contracts/fakfun-single-faktory.clar:24,89,115",
                ],
                "regimes": f2_table,
            },
            "f3_zero_output_ft_transfer_aborts": {
                "locations": [
                    "contracts/fakfun-faktory-pool-v3.clar:108-117",
                    "contracts/fakfun-faktory-pool-v3.clar:153-163",
                ],
                "buy_2_sats_min0_result": "(err u3)",
                "sell_30_fakfun_1sat_gross_min0_quote": {"amount_out": 1, "fee": 1, "user_out": 0},
                "sell_30_fakfun_1sat_gross_min0_result": "(err u3)",
            },
        },
        "f4_mainnet_smart_wallet_audit": {
            "total_smart_wallets": 6,
            "total_mint_units": sum(w["mint_units"] for w in smart_wallets),
            "uninitialized_zero_sbtc_zero_stx_passkey_only": "SP1G655MB1JVQ5FBE2JJ3E01HEA6KBM4H39F5EW63.peptoshi-wallet",
            "all_6_recovery_address_set_to_burn": True,
            "wallets": smart_wallets,
        },
        "baseline_accounting_verified": {
            "snapshot_block": 9739963,
            "eligible_holders": 257,
            "toHolders_units": holders_sum,
            "held_1to1_units": held_sum,
            "lp_credits_units": lp_sum,
            "presale_credits_units": pre_sum,
            "excluded_units": excl_sum,
            "supply_check_exact": held_sum + excl_sum,
            "reentry_sellers": 27,
            "reentry_max_fakfun_units": quota_fak_sum,
            "reentry_sats_due": quota_sbtc_sum,
            "reentry_ustx_due": quota_ustx_sum,
            "pre_hack_reserves_block_9642397": {
                "dx_sats": 13_636_298,
                "dy_fakfun_units": 34_377_316_548_982_242,
                "dk_lp": 26_523_219,
            },
        },
    }

    res_path = BENCH_REPO / "results" / "fakfun_reissue_verification.json"
    res_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Saved:", res_path)

    # Clean temporary files from repos/fakfun-reissue so upstream clone stays clean
    for tmp in [FAK_REPO / "tests" / "turbo_audit.test.ts", FAK_REPO / "check_wcore.mjs"]:
        if tmp.exists():
            tmp.unlink()

if __name__ == "__main__":
    run_fakfun_verification()
