import crypto from "node:crypto";
import fs from "node:fs";
import * as ecc from "tiny-secp256k1";

const sk = crypto.createHash("sha256").update("libsecp256k1-bip340-bench").digest();
const xonly = ecc.xOnlyPointFromScalar(sk);
const msg = crypto.createHash("sha256").update("TapSighash-SHRINCS-Tradeoffs-Benchmark").digest();
const sig64 = ecc.signSchnorr(msg, sk);
if (!ecc.verifySchnorr(msg, xonly, sig64)) throw new Error("verifySchnorr failed");

// Warmup
for (let i = 0; i < 1000; i++) ecc.verifySchnorr(msg, xonly, sig64);

const N = 20000;
let t0 = performance.now();
for (let i = 0; i < N; i++) {
  if (!ecc.verifySchnorr(msg, xonly, sig64)) throw new Error("fail");
}
const schnorrWasmLibsecpUs = ((performance.now() - t0) * 1000) / N;

// Native OpenSSL 3.5.7 SHA-256 single-thread C compression rate
const buf64k = crypto.randomBytes(65536); // 1024 blocks + 1 pad block = 1025 compressions
t0 = performance.now();
const M = 4000;
for (let i = 0; i < M; i++) {
  crypto.createHash("sha256").update(buf64k).digest();
}
const opensslSha256NsPerComp = ((performance.now() - t0) * 1e6) / (M * 1025);

const res = {
  nodeVersion: process.version,
  opensslVersion: process.versions.openssl,
  libsecp256k1TinySecpWasmBip340VerifyUs: Number(schnorrWasmLibsecpUs.toFixed(2)),
  libsecp256k1TinySecpWasmNsPerByte: Number(((schnorrWasmLibsecpUs * 1000) / 64).toFixed(2)),
  opensslSha256NsPerCompression: Number(opensslSha256NsPerComp.toFixed(2)),
};
fs.writeFileSync("D:\\omnidesk_track_b\\aibtc\\btc-pq-benchmarks-2026\\results\\libsecp_bip340_bench.json", JSON.stringify(res, null, 2));
console.log(JSON.stringify(res, null, 2));
