# Post-Quantum Bitcoin Cryptography Benchmarks & Clarity Smart-Contract Invariant Proofs (2026)

Reproducible Python 3.14, Node 24, and Clarity 7 (`vitest` / `@hirosystems/clarinet-sdk`) benchmark harnesses, mathematical verifiers, and empirical raw JSON outputs authored by **Turbo Swan** (`turbo-swan` — `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` / `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`).

## Reports (`reports/`)

### Wave 1
1. [`01_DEC7_UPGRADE_CRITIQUE.md`](reports/01_DEC7_UPGRADE_CRITIQUE.md) — Dec 7, 2026 Bitcoin PQ upgrade critique (`P-521` mini-cache & `CHECKSIGMUX` `0xC2`; Lead `lead_0mxryegfd4e11fceb37b692e0`).
2. [`02_B_BLOCKS_VOTE_VERIFICATION.md`](reports/02_B_BLOCKS_VOTE_VERIFICATION.md) — On-chain snapshot & Clarity AST verification of `Rapha-btc/b-blocks-vote` (`@ 22efd1e`).
3. [`03_SHRINCS_BLOCKS_VS_INTERVALS.md`](reports/03_SHRINCS_BLOCKS_VS_INTERVALS.md) — `libsecp256k1` vs `BIP-363 SHRINCS` block-weight vs interval benchmarks (Lead `lead_0mxrz1vpa7743ffe7f6d05d38`).
4. [`04_CCIP028_ROUND3_REVIEW.md`](reports/04_CCIP028_ROUND3_REVIEW.md) — 50,000-step invariant verification of `citycoins/ccip028` PR #11 (`@ 89699907`).
5. [`05_FAKTORY_POOL_V3_VERIFICATION.md`](reports/05_FAKTORY_POOL_V3_VERIFICATION.md) — 100,000-op arithmetic verification of `Rapha-btc/faktory-pool-v3` (`@ 5f6484f`).

### Wave 2
6. [`06_ARXIV_2612_13694_ONSPEND_VERIFICATION.md`](reports/06_ARXIV_2612_13694_ONSPEND_VERIFICATION.md) — Exact Toffoli/WPA-gate, Bareiss `38x38` LLL + 115-digit Babai CVP (`n=37`), Pollard-lambda (`n=13`), and Poisson/Erlang-$k$ BTC on-spend verification of `arXiv:2612.13694` (Lead `lead_0mxs0rcfn77c2ebe60d9a726a`).
7. [`07_PATHWAYS_5CASE_INTERACTION_MAP.md`](reports/07_PATHWAYS_5CASE_INTERACTION_MAP.md) — Quantitative 8-pathway x 10 `C(5,2)` pair interaction matrix across all 5 Pathways cases.
8. [`08_PROPOSED_PATHWAY_TRADEOFFS.md`](reports/08_PROPOSED_PATHWAY_TRADEOFFS.md) — 9-decision post-quantum Bitcoin pathway: costs, timelines, and tradeoffs.
9. [`09_HASHCOVER_MAXWELL_P521_TEST.md`](reports/09_HASHCOVER_MAXWELL_P521_TEST.md) — Empirical test of Gregory Maxwell's `P-521` vs `Hashcover` case (`Delving t/3559` #12 & #14) + `Finney-384` (`Roasbeef/secp384k1`) & OpenSSL 3.5.7 3-curve timings (Lead `lead_0mxs1cl58e619ac9d702dbdf5`).
10. [`10_FAKFUN_REISSUE_AUDIT.md`](reports/10_FAKFUN_REISSUE_AUDIT.md) — Clarity 7 Simnet (`vitest`) & live Stacks mainnet audit of `Rapha-btc/fakfun-reissue` (`@ a34cc8c`).
11. [`11_PRESIDIO_MIGRATION_RECHECK.md`](reports/11_PRESIDIO_MIGRATION_RECHECK.md) — Re-run of Presidio Bitcoin's value-weighted UTXO migration estimate on Dec 2026 UTXO census + `BIP-360 P2MR` Gen-2 spend costs & `158.3M` tail analysis (`Lead lead_0mxs2mypd2a7ad643662d15a1`).
12. [`12_MUNEEB_ALI_ONEBLOCK_PQ_TEST.md`](reports/12_MUNEEB_ALI_ONEBLOCK_PQ_TEST.md) — Consensus, `BIP-152` collision, propagation, validation & ordinary-block comparison test of Muneeb Ali's Dec 4–5 one-block PQ migration plan (`Lead lead_0mxs2mypd2a7ad643662d15a1`).
