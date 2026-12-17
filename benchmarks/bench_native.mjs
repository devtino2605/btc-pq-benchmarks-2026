import crypto from "node:crypto";
import fs from "node:fs";
import { schnorr } from "@noble/curves/secp256k1.js";

// 1. Native Node 24 OpenSSL C P-521 ECDSA verify vs OpenSSL secp256k1 ECDSA verify
const { privateKey: p521Priv, publicKey: p521Pub } = crypto.generateKeyPairSync("ec", { namedCurve: "secp521r1" });
const { privateKey: k1Priv, publicKey: k1Pub } = crypto.generateKeyPairSync("ec", { namedCurve: "secp256k1" });
const msg = Buffer.from("TapSighash-Dec7-P2MR-MiniCache-NativeOpenSSL-Bench", "utf8");

const p521Sigs = Array.from({ length: 500 }, () => crypto.sign("sha256", msg, p521Priv));
const k1Sigs = Array.from({ length: 500 }, () => crypto.sign("sha256", msg, k1Priv));

// Warmup
for (let i = 0; i < 50; i++) {
  crypto.verify("sha256", msg, p521Pub, p521Sigs[i]);
  crypto.verify("sha256", msg, k1Pub, k1Sigs[i]);
}

const N = 4000;
let t0 = performance.now();
for (let i = 0; i < N; i++) {
  if (!crypto.verify("sha256", msg, p521Pub, p521Sigs[i % 500])) throw new Error("fail");
}
const p521Us = ((performance.now() - t0) * 1000) / N;

t0 = performance.now();
for (let i = 0; i < N; i++) {
  if (!crypto.verify("sha256", msg, k1Pub, k1Sigs[i % 500])) throw new Error("fail");
}
const k1Us = ((performance.now() - t0) * 1000) / N;

// BIP-340 Schnorr via @noble/curves
const sk32 = crypto.randomBytes(32);
const pk32 = schnorr.getPublicKey(sk32);
const digest32 = crypto.createHash("sha256").update(msg).digest();
const bip340Sig = schnorr.sign(digest32, sk32);
for (let i = 0; i < 50; i++) schnorr.verify(bip340Sig, digest32, pk32);
t0 = performance.now();
for (let i = 0; i < 1000; i++) {
  if (!schnorr.verify(bip340Sig, digest32, pk32)) throw new Error("fail");
}
const nobleBip340Us = ((performance.now() - t0) * 1000) / 1000;

// Native OpenSSL SHA-256 throughput on 64 KB buffer (1,024 compressions per call)
const buf64k = crypto.randomBytes(65536);
t0 = performance.now();
for (let i = 0; i < 2000; i++) {
  crypto.createHash("sha256").update(buf64k).digest();
}
const sha256NsPerComp = ((performance.now() - t0) * 1e6) / (2000 * 1024);

const out = {
  nodeVersion: process.version,
  opensslVersion: process.versions.openssl,
  nativeOpenSslP521VerifyUs: Number(p521Us.toFixed(2)),
  nativeOpenSslSecp256k1VerifyUs: Number(k1Us.toFixed(2)),
  nativeP521VsSecp256k1RatioPerSig: Number((p521Us / k1Us).toFixed(2)),
  nativeP521VsSecp256k1RatioPerByte133vs64: Number(((p521Us / 133) / (k1Us / 64)).toFixed(2)),
  nobleJsBip340VerifyUs: Number(nobleBip340Us.toFixed(2)),
  nativeOpenSslSha256NsPerCompression: Number(sha256NsPerComp.toFixed(2)),
  shrincsStatelessWorst2792CompEstUs: Number(((2792 * sha256NsPerComp) / 1000).toFixed(2)),
  shrincsStatefulMin255CompEstUs: Number(((255 * sha256NsPerComp) / 1000).toFixed(2)),
  block29136P521Verifies1CoreSec: Number(((29136 * p521Us) / 1e6).toFixed(2)),
  block29136P521Verifies2CoreSec: Number(((29136 * p521Us) / 2e6).toFixed(2)),
  block29136P521Verifies4CoreSec: Number(((29136 * p521Us) / 4e6).toFixed(2)),
  singleInput998P521VerifiesSec: Number(((998 * p521Us) / 1e6).toFixed(3)),
};
fs.writeFileSync("D:\\omnidesk_track_b\\aibtc\\btc-pq-benchmarks-2026\\results\\native_openssl_bench.json", JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
