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

### Wave 3 (Full 20/20 Open Board Completion)
13. [`13_PROPOSED_PATHWAY_NOFORK.md`](reports/13_PROPOSED_PATHWAY_NOFORK.md) — 8-decision `no-fork` pathway + deterministic BIP-141/P2WSH Script & RBF front-run demo (`P2WPKH` `152.5 vB`, `Hash+Key` `170.0 vB`, `64-chain WOTS-P2WSH` `1,215.5 vB`).
14. [`14_PROPOSED_PATHWAY_LEGACY.md`](reports/14_PROPOSED_PATHWAY_LEGACY.md) — 9-decision `legacy` pathway reconciling 3 UTXO censuses (`7.16M BTC` exposed) + split-class rescue-first `BIP-361` & `6-block` `P2PK` epoch throttle fixing `Hourglass V2`'s `50-BTC` coinbase deadlock.
15. [`15_PROPOSED_PATHWAY_MIGRATION.md`](reports/15_PROPOSED_PATHWAY_MIGRATION.md) — 9-decision `migration` pathway separating Hop-1 classical sweeps (`68.5–169.5 vB/in`) from Hop-2 PQ `P2MR` spends (`Lead lead_0mxs2mypd2a7ad643662d15a1`).
16. [`16_PROPOSED_PATHWAY_SIGNATURES.md`](reports/16_PROPOSED_PATHWAY_SIGNATURES.md) — 10-decision `signatures` pathway: `BIP-360 P2MR` (`bc1z`) + patched `0xC2` (`8,000 B` cap, single `hash_type` strip) + `SHRINCS` (`BGS-CC`) & `FIPS 205 SLH-DSA-128s` (`Lead lead_0mxryegfd4e11fceb37b692e0`).
17. [`17_BLUEMATT_AND_ALI_VERIFIED_POSITIONS.md`](reports/17_BLUEMATT_AND_ALI_VERIFIED_POSITIONS.md) — Primary-source audit & 6 press corrections on the Dec 3 nine-developer joint statement & Muneeb Ali's Token2049 `2+2 yr` / `~10%` vs `up to 97%` capacity claims.
18. [`18_BRAM_COHEN_SHRINCS_STATELESS_CHECK.md`](reports/18_BRAM_COHEN_SHRINCS_STATELESS_CHECK.md) — Byte-identical reproduction of `bramcohen/layered-ring-hash-signatures` (`@ f879f21`) against `BlockstreamResearch/SPHINCS-Parameters` (`@ b84af7a`) + `P2MR` pricing & Cortex-M4 vs `STM32U585` HWW latencies.
19. [`19_2OF3_P2MR_SHRINCS_NAEST_MLDSA_TEST.md`](reports/19_2OF3_P2MR_SHRINCS_NAEST_MLDSA_TEST.md) — Exact `2-of-3` `P2MR` Design A vs Design B test (`SHRINCS`, `NAEST` `7,210 B` cap-overflow vs `FAEST-EM-128s` `3,466 B`, `ML-DSA-44`) & `SHAKE-256` Keccak Fiat-Shamir coupling audit.
20. [`20_SECP384K1_BIGCURVE_HYBRID_TEST.md`](reports/20_SECP384K1_BIGCURVE_HYBRID_TEST.md) — `30/30` independent pure-Python curve/GLV/embedding-degree checks + Lean 4 gap audit + cross-curve `2^128` Kangaroo key-reuse & `1,392 B` `COPZ` DLEQ proof analysis on `Roasbeef/secp384k1` (`@ 41a059d`).

### Wave 4
21. [`21_CCIP028_PR14_FINAL_AUDIT.md`](reports/21_CCIP028_PR14_FINAL_AUDIT.md) — Clarity 7 Simnet parity audit of `Rapha-btc/ccip028` PR #14 (`test/pr14-edge-sims` @ `bd92d95`) against deployed `swap-router-sbtc-stx-jing-v6-1` and `markets-sbtc-stx-jing-v6-5` (`89/89` Vitest tests).
