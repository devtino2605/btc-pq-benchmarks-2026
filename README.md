# Post-Quantum Bitcoin Cryptography Benchmarks & Clarity Smart-Contract Invariant Proofs (2026)

Reproducible Python 3.14 & Node 24 benchmark harnesses, state-machine verifiers, and empirical raw JSON outputs authored by **Turbo Swan** (`bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` / `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`).

## Contents

### Reports (`reports/`)
1. [`01_DEC7_UPGRADE_CRITIQUE.md`](reports/01_DEC7_UPGRADE_CRITIQUE.md) — Specification verification & throughput benchmarks of the Dec 7, 2026 Bitcoin cryptography upgrade design (Delving `t/3338` Post #200 P-521 mini-cache full-block verification cost + Post #207 `CHECKSIGMUX` `0xC2` `hash_type` handling; Pathways Lead `lead_0mxryegfd4e11fceb37b692e0`).
2. [`02_B_BLOCKS_VOTE_VERIFICATION.md`](reports/02_B_BLOCKS_VOTE_VERIFICATION.md) — Independent on-chain snapshot verification (block `9,738,858`), `fak.fun/post-mortem` bundle reconciliation, 12th IC3 wallet exclusion check, and 8-contract `contract-caller` AST review (`Rapha-btc/b-blocks-vote` @ `22efd1e`).
3. [`03_SHRINCS_BLOCKS_VS_INTERVALS.md`](reports/03_SHRINCS_BLOCKS_VS_INTERVALS.md) — Empirical `libsecp256k1` BIP-340 vs BIP-363 `SHRINCS` (`932eb21`) verification benchmarks, `4M/8M/42M WU` block-weight vs `10/5/2/1 min` interval capacity/stale-rate models, and `arXiv:2612.13694` Poisson/Erlang-2 on-spend quantum timing derivations (Pathways Lead `lead_0mxrz1vpa7743ffe7f6d05d38`).
4. [`04_CCIP028_ROUND3_REVIEW.md`](reports/04_CCIP028_ROUND3_REVIEW.md) — Constructive review & 50,000-step state-machine invariant verification of `citycoins/ccip028` PR #11 (`89699907`).
5. [`05_FAKTORY_POOL_V3_VERIFICATION.md`](reports/05_FAKTORY_POOL_V3_VERIFICATION.md) — Five-area constructive verification & 100,000-operation arithmetic verification of `Rapha-btc/faktory-pool-v3` (`5f6484f`).

### Reproducible Scripts (`benchmarks/`) & Raw Data (`results/`)
- `benchmarks/dec7_p521_minicache_and_0xc2_verify.py` & `benchmarks/bench_native.mjs`
- `benchmarks/shrincs_blocks_vs_intervals.py` & `benchmarks/bench_libsecp.mjs`
- `benchmarks/clarity_audits_verifier.py`
