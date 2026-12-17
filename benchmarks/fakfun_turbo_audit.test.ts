import { describe, expect, it } from "vitest";
import { Cl, cvToValue } from "@stacks/transactions";
import fs from "node:fs";

const accounts = simnet.getAccounts();
const deployer = accounts.get("deployer")!;
const alice = accounts.get("wallet_1")!;
const bob = accounts.get("wallet_2")!;
const SBTC = "SM3VDXK3WZZSA84XXFKAFAF15NNZX32CTSG82JFQ4.sbtc-token";
const pool = `${deployer}.fakfun-faktory-pool-v3`;
const single = `${deployer}.fakfun-single-faktory`;
const token = Cl.contractPrincipal(deployer, "fakfun-faktory-v2");

function sbtc(who: string) {
  return BigInt(cvToValue(simnet.callReadOnlyFn(SBTC, "get-balance", [Cl.principal(who)], deployer).result).value);
}

describe("Turbo Swan Clarity 7 defensive audit suite for fakfun-reissue", () => {
  it("F1: initialize-pool panics with ArithmeticUnderflow at pool-v3:373 (- token-amount seed) when token-amount < seed", () => {
    const poolProbeSrc = fs.readFileSync("contracts/fakfun-faktory-pool-v3.clar", "utf8")
      .replace("(define-constant REISSUE_TOKEN .fakfun-faktory-v2)", `(define-constant REISSUE_TOKEN '${deployer})`);
    simnet.deployContract("pool-f1-probe", poolProbeSrc, { clarityVersion: 7 }, deployer);
    let panicMsg = "";
    try {
      simnet.callPublicFn(`${deployer}.pool-f1-probe`, "initialize-pool", [Cl.uint(100000), Cl.uint(99999)], deployer);
    } catch (e: any) {
      panicMsg = String(e);
    }
    expect(panicMsg).toContain("ArithmeticUnderflow");
  });

  it("F2: unscaled lp-sbtc-token (seed instead of seed * PRECISION) leaks value via out-lp truncation when reserve-sbtc > lp-supply", () => {
    // Fund pool with 100,000 real sats matching initial opening LP = 100,000
    expect(simnet.callPublicFn(SBTC, "transfer", [Cl.uint(100000), Cl.principal(alice), Cl.principal(pool), Cl.none()], alice).result).toBeOk(Cl.bool(true));

    // Net buy inflow of 900,000 sats from alice raises reserve-sbtc ~10x (to 999,100 sats) while lp-supply stays 100,000 (1 raw LP = 9.991 sats)
    const bigBuy = simnet.callPublicFn(pool, "buy", [token, Cl.uint(900000), Cl.uint(1)], alice);
    expect(bigBuy.result.type).toBe("ok");

    // Bob deposits lp-amount = u24 single-sided (at constant price, 0 trades afterward)
    const bobSbtc0 = sbtc(bob);
    const dep = simnet.callPublicFn(single, "deposit-sbtc-for-lp", [token, Cl.uint(24)], bob);
    expect(dep.result).toBeOk(Cl.uint(24));
    const sbtcPaid = bobSbtc0 - sbtc(bob); // ceil(24 * 999100 / 100000) = 240 sats

    // Advance past LOCK_PERIOD (12,960 blocks) with ZERO price movement
    simnet.mineEmptyBurnBlocks(12960);
    const wd = simnet.callPublicFn(single, "withdraw-lp-tokens", [token], bob);
    // out-lp = floor(24 * 60 / 100) = 14 (loses 0.4 LP = ~4 sats sBTC + ~4 sats FAKFUN!)
    expect(wd.result).toBeOk(Cl.uint(14));
    const sbtcBack = sbtc(bob) - (bobSbtc0 - sbtcPaid);

    // Exact 60% of 239.784 sats LP leg is 143.87 sats (floor = 143 sats under u6 scaled LP), but Bob only receives 139 sats!
    console.log("F2_ROUNDING_LEAK:", { sbtcPaid: Number(sbtcPaid), sbtcBack: Number(sbtcBack), expectedScaledFloor: 143, leakedSatsSbtcSide: 143 - Number(sbtcBack) });
    expect(sbtcPaid).toBe(240n);
    expect(sbtcBack).toBe(139n);
  });

  it("F3: pool-v3 buy(u2, u0) and 1-sat-gross sell(u3000000000, u0) fail with raw FT (err u3) due to missing (> amount u0) guards", () => {
    expect(simnet.callPublicFn(SBTC, "transfer", [Cl.uint(100000), Cl.principal(alice), Cl.principal(pool), Cl.none()], alice).result).toBeOk(Cl.bool(true));
    const buy2 = simnet.callPublicFn(pool, "buy", [token, Cl.uint(2), Cl.uint(0)], alice);
    expect(buy2.result).toBeErr(Cl.uint(3));

    expect(simnet.callPublicFn(pool, "buy", [token, Cl.uint(1000), Cl.uint(1)], alice).result.type).toBe("ok");
    const qSell = cvToValue(simnet.callReadOnlyFn(pool, "get-exchange-quote", [Cl.uint(3000000000), Cl.bool(false)], alice).result);
    expect(BigInt(qSell["amount-out"].value)).toBe(1n);
    expect(BigInt(qSell["fee"].value)).toBe(1n);
    expect(BigInt(qSell["user-out"].value)).toBe(0n);

    const sell1 = simnet.callPublicFn(pool, "sell", [token, Cl.uint(3000000000), Cl.uint(0)], alice);
    expect(sell1.result).toBeErr(Cl.uint(3));
  });
});
