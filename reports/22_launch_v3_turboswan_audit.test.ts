import { describe, expect, it } from "vitest";
import { Cl, cvToValue } from "@stacks/transactions";
import * as fs from "fs";
import * as path from "path";

const accounts = simnet.getAccounts();
const deployer = accounts.get("deployer")!;
const w1 = accounts.get("wallet_1")!;
const w2 = accounts.get("wallet_2")!;
const w3 = accounts.get("wallet_3")!;
const w4 = accounts.get("wallet_4")!;
const w5 = accounts.get("wallet_5")!;
const w6 = accounts.get("wallet_6")!;
const w7 = accounts.get("wallet_7")!;
const w8 = accounts.get("wallet_8")!;
const SMH8 = "SMH8FRN30ERW1SX26NJTJCKTDR3H27NRJ6W75WQE";
const ZERO_SBTC_USER = "SP2J6ZY48GV1EZ5V2V5RB9MP66SW86PYKKNRV9EJ7";
const SBTC = "SM3VDXK3WZZSA84XXFKAFAF15NNZX32CTSG82JFQ4.sbtc-token";

const seatBuyers = [
  deployer, w1, w2, w3, w4, w5, w6, w7, w8,
  "ST2PABAF9FTAJYNFZH93XENAJ8FVY99RRM4DF2YCW"
];

function sbtcBal(who: string): bigint {
  const cv: any = cvToValue(
    simnet.callReadOnlyFn(SBTC, "get-balance", [Cl.principal(who)], deployer).result
  );
  return BigInt(cv.value);
}

function ftBal(contract: string, who: string): bigint {
  const cv: any = cvToValue(
    simnet.callReadOnlyFn(contract, "get-balance", [Cl.principal(who)], deployer).result
  );
  return BigInt(cv.value);
}

function getHashBuf(contractName: string): Uint8Array {
  const res = simnet.callReadOnlyFn(
    "hash-helper",
    "get-hash",
    [Cl.contractPrincipal(deployer, contractName)],
    deployer
  ).result as any;
  const hex: string = cvToValue(res).value.replace(/^0x/, "");
  return Uint8Array.from(Buffer.from(hex, "hex"));
}

function bootCanonicalLaunch(suffix = "") {
  const dexName = `tkn-faktory-dex-v3${suffix}`;
  const preName = `tkn-pre-faktory-v3${suffix}`;
  const bonusName = `tkn-bonus-faktory-v3${suffix}`;
  const poolName = `tkn-faktory-pool-v3${suffix}`;
  const tknName = `tkn-faktory-v3${suffix}`;

  expect(simnet.callPublicFn("fakfun-core-v3", "set-dex-hash", [Cl.buffer(getHashBuf(dexName))], deployer).result).toBeDefined();
  expect(simnet.callPublicFn("fakfun-core-v3", "set-pre-hash", [Cl.buffer(getHashBuf(preName))], deployer).result).toBeDefined();
  expect(simnet.callPublicFn("fakfun-core-v3", "set-bonus-hash", [Cl.buffer(getHashBuf(bonusName))], deployer).result).toBeDefined();
  expect(simnet.callPublicFn("fakfun-core-v3", "set-pool-hash", [Cl.buffer(getHashBuf(poolName))], deployer).result).toBeDefined();

  let tknSrc = fs
    .readFileSync(path.join(__dirname, "..", "contracts", "launch", "tkn-faktory-v3.clar"), "utf8")
    .replace(/\r\n/g, "\n");
  if (suffix) {
    tknSrc = tknSrc
      .replace(/\.tkn-faktory-dex-v3/g, `.${dexName}`)
      .replace(/\.tkn-pre-faktory-v3/g, `.${preName}`)
      .replace(/\.tkn-faktory-pool-v3/g, `.${poolName}`)
      .replace(/\.tkn-bonus-faktory-v3/g, `.${bonusName}`);
  }
  simnet.deployContract(tknName, tknSrc, { clarityVersion: 7 }, deployer);

  if (sbtcBal(seatBuyers[9]) < 200000n) {
    simnet.callPublicFn(SBTC, "transfer", [Cl.uint(300000), Cl.principal(deployer), Cl.principal(seatBuyers[9]), Cl.none()], deployer);
  }
  for (const buyer of seatBuyers) {
    const r = simnet.callPublicFn(preName, "buy-up-to", [Cl.uint(2), Cl.none()], buyer);
    expect(r.result).toBeOk(Cl.uint(2));
  }
  return { dexName, preName, bonusName, poolName, tknName };
}

describe("fak.fun Launch v3 Novel Findings Reproduction & Fix Verification (Clarity 7)", () => {
  it("F-1: reproduces curve sell & fakfun-core-v3.place-order gross-vs-net amount-out overstatement and composing-router err u1 revert, then verifies fix", () => {
    const { dexName, preName, bonusName, poolName, tknName } = bootCanonicalLaunch();
    const dexP = Cl.contractPrincipal(deployer, dexName);
    const preP = Cl.contractPrincipal(deployer, preName);
    const bonusP = Cl.contractPrincipal(deployer, bonusName);
    const poolP = Cl.contractPrincipal(deployer, poolName);
    const tknP = Cl.contractPrincipal(deployer, tknName);

    // 1. Curve buy of 2,000,000 sats via core.place-order (0x00)
    const buyRes = simnet.callPublicFn(
      "fakfun-core-v3",
      "place-order",
      [dexP, tknP, preP, poolP, bonusP, Cl.uint(2000000), Cl.some(Cl.bufferFromHex("00"))],
      w1
    );
    const boughtTokens = BigInt((cvToValue(buyRes.result) as any).value);
    expect(boughtTokens).toBeGreaterThan(0n);

    // 2. Small curve sell where gross stx-out > stx-to-receiver by 3-sat floor fee
    const qSmall: any = cvToValue(simnet.callReadOnlyFn(dexName, "get-out", [Cl.uint(55000000000)], deployer).result).value;
    const smallGross = BigInt(qSmall["stx-out"].value);
    const smallFee = BigInt(qSmall.fee.value);
    const smallNet = BigInt(qSmall["stx-to-receiver"].value);
    expect(smallGross).toBeGreaterThanOrEqual(4n);
    expect(smallGross - smallNet).toBe(smallFee);

    const w1SbtcBefore = sbtcBal(w1);
    const smallSell = simnet.callPublicFn(
      "fakfun-core-v3",
      "place-order",
      [dexP, tknP, preP, poolP, bonusP, Cl.uint(55000000000), Cl.some(Cl.bufferFromHex("01"))],
      w1
    );
    // BUG: core.place-order returns gross stx-out while wallet only receives stx-to-receiver!
    expect(smallSell.result).toBeOk(Cl.uint(smallGross));
    const w1ActualDelta = sbtcBal(w1) - w1SbtcBefore;
    expect(w1ActualDelta).toBe(smallNet);
    expect(smallGross - w1ActualDelta).toBe(smallFee);

    // 3. Composing router forwarding place-order's returned ubtc-out from a 0-sBTC seller reverts (err u1)!
    expect(sbtcBal(ZERO_SBTC_USER)).toBe(0n);
    const sellChunk = 5000000000000000n;
    simnet.callPublicFn(tknName, "transfer", [Cl.uint(sellChunk), Cl.principal(w1), Cl.principal(ZERO_SBTC_USER), Cl.none()], w1);

    const forwardBug = simnet.callPublicFn(
      "composing-sell-router",
      "sell-and-forward",
      [dexP, tknP, preP, poolP, bonusP, Cl.uint(sellChunk), Cl.principal(w8)],
      ZERO_SBTC_USER
    );
    expect(forwardBug.result).toBeErr(Cl.uint(1));

    // 4. PATCH VERIFICATION: deploy fixed launch set where dex.sell returns (ok stx-to-receiver)
    const simDir = path.join(__dirname, "..", "contracts", "simnet");
    const dexFixedSrc = fs
      .readFileSync(path.join(simDir, "tkn-faktory-dex-v3.clar"), "utf8")
      .replace("(ok stx-out))))", "(ok stx-to-receiver))))");
    simnet.deployContract("tkn-faktory-dex-v3-fx1", dexFixedSrc, { clarityVersion: 7 }, deployer);
    simnet.deployContract("tkn-pre-faktory-v3-fx1", fs.readFileSync(path.join(simDir, "tkn-pre-faktory-v3.clar"), "utf8"), { clarityVersion: 7 }, deployer);
    simnet.deployContract("tkn-bonus-faktory-v3-fx1", fs.readFileSync(path.join(simDir, "tkn-bonus-faktory-v3.clar"), "utf8"), { clarityVersion: 7 }, deployer);
    simnet.deployContract("tkn-faktory-pool-v3-fx1", fs.readFileSync(path.join(simDir, "tkn-faktory-pool-v3.clar"), "utf8"), { clarityVersion: 7 }, deployer);

    const fx = bootCanonicalLaunch("-fx1");
    simnet.callPublicFn(
      "fakfun-core-v3",
      "place-order",
      [
        Cl.contractPrincipal(deployer, fx.dexName),
        Cl.contractPrincipal(deployer, fx.tknName),
        Cl.contractPrincipal(deployer, fx.preName),
        Cl.contractPrincipal(deployer, fx.poolName),
        Cl.contractPrincipal(deployer, fx.bonusName),
        Cl.uint(2000000),
        Cl.some(Cl.bufferFromHex("00"))
      ],
      w1
    );
    simnet.callPublicFn(fx.tknName, "transfer", [Cl.uint(sellChunk), Cl.principal(w1), Cl.principal(ZERO_SBTC_USER), Cl.none()], w1);
    const w8Before = sbtcBal(w8);
    const forwardFixed = simnet.callPublicFn(
      "composing-sell-router",
      "sell-and-forward",
      [
        Cl.contractPrincipal(deployer, fx.dexName),
        Cl.contractPrincipal(deployer, fx.tknName),
        Cl.contractPrincipal(deployer, fx.preName),
        Cl.contractPrincipal(deployer, fx.poolName),
        Cl.contractPrincipal(deployer, fx.bonusName),
        Cl.uint(sellChunk),
        Cl.principal(w8)
      ],
      ZERO_SBTC_USER
    );
    const netForwarded = BigInt((cvToValue(forwardFixed.result) as any).value);
    expect(netForwarded).toBeGreaterThan(0n);
    expect(sbtcBal(w8) - w8Before).toBe(netForwarded);
  });

  it("F-2a & F-3: reproduces dead dex faktory role, hardcoded SPV9K21 core approval blocking non-SPV9K21 execute (err u403), and graduated remove-liquidity zero-sBTC LP burn, then verifies fixes", () => {
    const { dexName, preName, bonusName, poolName, tknName } = bootCanonicalLaunch();
    const dexP = Cl.contractPrincipal(deployer, dexName);
    const preP = Cl.contractPrincipal(deployer, preName);
    const bonusP = Cl.contractPrincipal(deployer, bonusName);
    const poolP = Cl.contractPrincipal(deployer, poolName);
    const tknP = Cl.contractPrincipal(deployer, tknName);

    // F-3a: Rotate mutable `faktory` on tkn-faktory-dex-v3 to a fresh principal -> updates state, but receives 0 sats & 0 tokens across trade + graduation!
    const rotatedTarget = "SP3FBR2AGK5H9QBDH3EEN6DF8EK8JY7RX8QJ5SVTE";
    expect(simnet.callPublicFn(dexName, "propose-faktory", [Cl.principal(rotatedTarget)], SMH8).result.type).toBe("ok");
    expect(simnet.callPublicFn(dexName, "confirm-faktory", [], rotatedTarget).result.type).toBe("ok");
    const feeAddrs: any = cvToValue(simnet.callReadOnlyFn(dexName, "get-fee-addresses", [], deployer).result);
    expect(feeAddrs.faktory.value).toBe(rotatedTarget);
    const sbtcRot0 = sbtcBal(rotatedTarget);

    // Graduate the launch (TARGET_STX = 21,000,000; current stx-balance = 1,000,000 -> ubtc = 20,500,000 crosses target)
    const gradBuy = simnet.callPublicFn(
      "fakfun-core-v3",
      "place-order",
      [dexP, tknP, preP, poolP, bonusP, Cl.uint(20500000), Cl.some(Cl.bufferFromHex("00"))],
      w1
    );
    expect(BigInt((cvToValue(gradBuy.result) as any).value)).toBeGreaterThan(0n);
    expect(sbtcBal(rotatedTarget) - sbtcRot0).toBe(0n);
    expect(ftBal(tknName, rotatedTarget)).toBe(0n);

    // F-3c: Graduated tkn-faktory-pool-v3 hardcoded 'SPV9K21...fakfun-core-v3 instead of .fakfun-core-v3 -> local core.execute fails (err u403)!
    const execUnapproved = simnet.callPublicFn(
      "fakfun-core-v3",
      "execute",
      [poolP, tknP, Cl.uint(50000), Cl.uint(1), Cl.uint(0), Cl.some(Cl.bufferFromHex("00"))],
      w2
    );
    expect(execUnapproved.result).toBeErr(Cl.uint(403));

    // F-2a: w2 adds 100 LP units directly, w1 sells tokens so reserve-sbtc < lp-supply, then w2 removes 1 LP with min-sbtc=0 -> burns 1 LP for 0 sats!
    simnet.callPublicFn(tknName, "transfer", [Cl.uint(500000000000000n), Cl.principal(w1), Cl.principal(w2), Cl.none()], w1);
    const addLp = simnet.callPublicFn(poolName, "add-liquidity", [tknP, Cl.uint(100), Cl.uint(10000000), Cl.uint(500000000000000n)], w2);
    expect(addLp.result).toBeDefined();
    expect(ftBal(poolName, w2)).toBe(100n);

    const sellPool = simnet.callPublicFn(poolName, "sell", [tknP, Cl.uint(2000000000000000n), Cl.uint(1)], w1);
    expect(sellPool.result).toBeDefined();
    const resAfterSell: any = cvToValue(simnet.callReadOnlyFn(poolName, "get-reserves-quote", [], deployer).result);
    expect(BigInt(resAfterSell.sbtc.value)).toBeLessThan(BigInt(resAfterSell["lp-supply"].value));

    const w2SbtcBefore = sbtcBal(w2);
    const remZeroSbtc = simnet.callPublicFn(poolName, "remove-liquidity", [tknP, Cl.uint(1), Cl.uint(0), Cl.uint(0)], w2);
    expect(remZeroSbtc.result).toBeDefined();
    // BUG: 1 LP share burned permanently while sBTC returned = 0n!
    expect(ftBal(poolName, w2)).toBe(99n);
    expect(sbtcBal(w2) - w2SbtcBefore).toBe(0n);

    // PATCH VERIFICATION for F-2a & F-3c:
    const simDir = path.join(__dirname, "..", "contracts", "simnet");
    const poolFixedSrc = fs
      .readFileSync(path.join(simDir, "tkn-faktory-pool-v3.clar"), "utf8")
      .replace("'SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.fakfun-core-v3", ".fakfun-core-v3")
      .replace(
        "(asserts! (>= token-amt min-token) ERR_TOO_MUCH_SLIPPAGE)\n    (try! (ft-burn? lp-sbtc-token lp sender))",
        "(asserts! (>= token-amt min-token) ERR_TOO_MUCH_SLIPPAGE)\n    (asserts! (and (> sbtc u0) (> token-amt u0)) ERR_ZERO_DEPOSIT)\n    (try! (ft-burn? lp-sbtc-token lp sender))"
      );
    simnet.deployContract("tkn-faktory-dex-v3-fx2", fs.readFileSync(path.join(simDir, "tkn-faktory-dex-v3.clar"), "utf8"), { clarityVersion: 7 }, deployer);
    simnet.deployContract("tkn-pre-faktory-v3-fx2", fs.readFileSync(path.join(simDir, "tkn-pre-faktory-v3.clar"), "utf8"), { clarityVersion: 7 }, deployer);
    simnet.deployContract("tkn-bonus-faktory-v3-fx2", fs.readFileSync(path.join(simDir, "tkn-bonus-faktory-v3.clar"), "utf8"), { clarityVersion: 7 }, deployer);
    simnet.deployContract("tkn-faktory-pool-v3-fx2", poolFixedSrc, { clarityVersion: 7 }, deployer);

    const fx2 = bootCanonicalLaunch("-fx2");
    const fx2PoolP = Cl.contractPrincipal(deployer, fx2.poolName);
    const fx2TknP = Cl.contractPrincipal(deployer, fx2.tknName);
    simnet.callPublicFn(
      "fakfun-core-v3",
      "place-order",
      [
        Cl.contractPrincipal(deployer, fx2.dexName),
        fx2TknP,
        Cl.contractPrincipal(deployer, fx2.preName),
        fx2PoolP,
        Cl.contractPrincipal(deployer, fx2.bonusName),
        Cl.uint(20500000),
        Cl.some(Cl.bufferFromHex("00"))
      ],
      w1
    );

    // Fixed F-3c: core.execute works immediately after graduation without manual approve-caller!
    const execFixed = simnet.callPublicFn(
      "fakfun-core-v3",
      "execute",
      [fx2PoolP, fx2TknP, Cl.uint(50000), Cl.uint(1), Cl.uint(0), Cl.some(Cl.bufferFromHex("00"))],
      w2
    );
    expect(execFixed.result).toBeDefined();
    expect((cvToValue(execFixed.result) as any).value).toBeDefined();

    // Fixed F-2a: zero-leg remove-liquidity cleanly aborts with ERR_ZERO_DEPOSIT (err u409) instead of burning LP for 0 sats!
    simnet.callPublicFn(fx2.tknName, "transfer", [Cl.uint(500000000000000n), Cl.principal(w1), Cl.principal(w2), Cl.none()], w1);
    simnet.callPublicFn(fx2.poolName, "add-liquidity", [fx2TknP, Cl.uint(100), Cl.uint(10000000), Cl.uint(500000000000000n)], w2);
    simnet.callPublicFn(fx2.poolName, "sell", [fx2TknP, Cl.uint(2000000000000000n), Cl.uint(1)], w1);
    const remBlocked = simnet.callPublicFn(fx2.poolName, "remove-liquidity", [fx2TknP, Cl.uint(1), Cl.uint(0), Cl.uint(0)], w2);
    expect(remBlocked.result).toBeErr(Cl.uint(409));
    expect(ftBal(fx2.poolName, w2)).toBe(100n);
  });

  it("F-2b: reproduces generic faktory-pool-v3 initialize-pool-direct (extra-token=u0) genesis zero-token remove-liquidity LP burn and verifies fix", () => {
    const { dexName, preName, bonusName, poolName, tknName } = bootCanonicalLaunch();
    const dexP = Cl.contractPrincipal(deployer, dexName);
    const preP = Cl.contractPrincipal(deployer, preName);
    const bonusP = Cl.contractPrincipal(deployer, bonusName);
    const poolP = Cl.contractPrincipal(deployer, poolName);
    const tknP = Cl.contractPrincipal(deployer, tknName);

    // Give w1 tokens to seed a direct pool
    simnet.callPublicFn(
      "fakfun-core-v3",
      "place-order",
      [dexP, tknP, preP, poolP, bonusP, Cl.uint(100000), Cl.some(Cl.bufferFromHex("00"))],
      w1
    );
    simnet.callPublicFn(tknName, "transfer", [Cl.uint(500000), Cl.principal(w1), Cl.principal(deployer), Cl.none()], w1);

    // Deploy unmodified generic contracts/faktory-pool-v3.clar
    const genPoolSrc = fs
      .readFileSync(path.join(__dirname, "..", "contracts", "faktory-pool-v3.clar"), "utf8")
      .replace(/\r\n/g, "\n")
      .replace("'SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.faktory-dex-trait-v3.pool-trait", ".faktory-dex-trait-v3.pool-trait");
    simnet.deployContract("faktory-pool-v3-gen", genPoolSrc, { clarityVersion: 7 }, deployer);
    simnet.callPublicFn("faktory-pool-v3-gen", "set-gated", [Cl.bool(false)], deployer);

    // Initialize direct pool with seed=10000 and extra-token=u0 -> 1-unit asset probe leaves reserve-token = 9999 < lp-supply = 10000 immediately at genesis!
    const initDirect = simnet.callPublicFn(
      "faktory-pool-v3-gen",
      "initialize-pool-direct",
      [tknP, Cl.stringAscii("TKN"), Cl.uint(10000), Cl.uint(0), Cl.stringAscii("LP-GEN"), Cl.stringAscii("LPG")],
      deployer
    );
    expect(initDirect.result).toBeOk(Cl.bool(true));

    const res0: any = cvToValue(simnet.callReadOnlyFn("faktory-pool-v3-gen", "get-reserves-quote", [], deployer).result);
    expect(BigInt(res0.token.value)).toBe(9999n);
    expect(BigInt(res0["lp-supply"].value)).toBe(10000n);

    // w1 adds 10 LP and immediately removes 1 LP with min-token=0 (no trades needed!) -> burns 1 LP while receiving 0 TKN tokens!
    simnet.callPublicFn("faktory-pool-v3-gen", "add-liquidity", [tknP, Cl.uint(10), Cl.uint(20), Cl.uint(20)], w1);
    expect(ftBal("faktory-pool-v3-gen", w1)).toBe(10n);

    const w1TknBefore = ftBal(tknName, w1);
    const remGen = simnet.callPublicFn("faktory-pool-v3-gen", "remove-liquidity", [tknP, Cl.uint(1), Cl.uint(0), Cl.uint(0)], w1);
    expect(remGen.result).toBeDefined();
    expect(ftBal("faktory-pool-v3-gen", w1)).toBe(9n);
    expect(ftBal(tknName, w1) - w1TknBefore).toBe(0n);

    // PATCH VERIFICATION on generic faktory-pool-v3
    const genPoolFixed = genPoolSrc.replace(
      "(asserts! (>= token-amt min-token) ERR_TOO_MUCH_SLIPPAGE)\n    (try! (ft-burn? lp-sbtc-token lp sender))",
      "(asserts! (>= token-amt min-token) ERR_TOO_MUCH_SLIPPAGE)\n    (asserts! (and (> sbtc u0) (> token-amt u0)) ERR_ZERO_DEPOSIT)\n    (try! (ft-burn? lp-sbtc-token lp sender))"
    );
    simnet.deployContract("faktory-pool-v3-gen-fx", genPoolFixed, { clarityVersion: 7 }, deployer);
    simnet.callPublicFn("faktory-pool-v3-gen-fx", "set-gated", [Cl.bool(false)], deployer);
    expect(
      simnet.callPublicFn(
        "faktory-pool-v3-gen-fx",
        "initialize-pool-direct",
        [tknP, Cl.stringAscii("TKN"), Cl.uint(10000), Cl.uint(0), Cl.stringAscii("LP-GEN-FX"), Cl.stringAscii("LPGX")],
        deployer
      ).result
    ).toBeOk(Cl.bool(true));
    simnet.callPublicFn("faktory-pool-v3-gen-fx", "add-liquidity", [tknP, Cl.uint(10), Cl.uint(20), Cl.uint(20)], w1);
    const remGenBlocked = simnet.callPublicFn("faktory-pool-v3-gen-fx", "remove-liquidity", [tknP, Cl.uint(1), Cl.uint(0), Cl.uint(0)], w1);
    expect(remGenBlocked.result).toBeErr(Cl.uint(409));
    expect(ftBal("faktory-pool-v3-gen-fx", w1)).toBe(10n);
  });
});
