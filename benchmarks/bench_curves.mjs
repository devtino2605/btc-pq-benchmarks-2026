import crypto from "node:crypto";
import fs from "node:fs";
import os from "node:os";

function benchCurve(curveName, sigBytesApprox, iters = 1500) {
  const { privateKey, publicKey } = crypto.generateKeyPairSync("ec", { namedCurve: curveName });
  const msg = crypto.randomBytes(32);

  // Warmup
  for (let i = 0; i < 100; i++) {
    const s = crypto.sign("sha256", msg, privateKey);
    crypto.verify("sha256", msg, publicKey, s);
  }

  const sigs = [];
  const t0 = process.hrtime.bigint();
  for (let i = 0; i < iters; i++) {
    const m = Buffer.alloc(32);
    m.writeUInt32LE(i, 0);
    sigs.push([m, crypto.sign("sha256", m, privateKey)]);
  }
  const t1 = process.hrtime.bigint();
  const signUs = Number(t1 - t0) / 1000.0 / iters;

  const t2 = process.hrtime.bigint();
  let okCount = 0;
  for (let i = 0; i < iters; i++) {
    if (crypto.verify("sha256", sigs[i][0], publicKey, sigs[i][1])) okCount++;
  }
  const t3 = process.hrtime.bigint();
  const verifyUs = Number(t3 - t2) / 1000.0 / iters;
  const avgDerLen = sigs.reduce((a, b) => a + b[1].length, 0) / iters;

  return {
    curve: curveName,
    iters,
    okCount,
    sign_us: Number(signUs.toFixed(3)),
    verify_us: Number(verifyUs.toFixed(3)),
    avg_der_sig_bytes: Number(avgDerLen.toFixed(2)),
    raw_schnorr_sig_bytes: sigBytesApprox,
    verify_ns_per_raw_sig_byte: Number(((verifyUs * 1000.0) / sigBytesApprox).toFixed(2)),
  };
}

const results = {
  timestamp_utc: new Date().toISOString(),
  node_version: process.version,
  openssl_version: process.versions.openssl,
  cpu_model: os.cpus()[0]?.model || "unknown",
  cpu_cores: os.cpus().length,
  curves: {
    secp256k1: benchCurve("secp256k1", 64, 2000),
    secp384r1_P384: benchCurve("secp384r1", 96, 2000),
    secp521r1_P521: benchCurve("secp521r1", 132, 1500),
  },
};

const outPath = "D:\\\\omnidesk_track_b\\\\aibtc\\\\btc-pq-benchmarks-2026\\\\results\\\\openssl_3curves_bench.json";
fs.writeFileSync(outPath, JSON.stringify(results, null, 2), "utf-8");
console.log(JSON.stringify(results, null, 2));
