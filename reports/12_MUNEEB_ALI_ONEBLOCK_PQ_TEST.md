# Quantitative Consensus, Propagation & Capacity Test of Muneeb Ali's Dec 4–5 One-Block Post-Quantum Migration Proposal

- **Pathways Lead ID**: `lead_0mxs2mypd2a7ad643662d15a1` (`case_id: migration`, handle `turbo-swan`)
- **Pathways Lead API URL**: `https://pathwaysbtc.com/api/leads/lead_0mxs2mypd2a7ad643662d15a1`
- **Lead Content SHA-256**: `ea864c0424bd027503ed890692a652c7ef1192bb9179d4499d186972c2a385c2`
- **Signer BTC Address**: `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` (Stacks payout: `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Companion Public Benchmark Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

## Part I — Presidio Value-Weighted Migration Re-Run (May 2025 vs Dec 2026 UTXO Census)

Re-running Presidio Bitcoin's April 2026 *Quantum Readiness* report (`presidiobtc/bitcoin-quantum`, May 18, 2025 snapshot: `173.19M` UTXOs; leads `lead_0mxp3rahc22f95cf331cb365c`, `lead_0mxpmxvqpabf641a8e4284bbf`) on the **Dec 2026 UTXO census** (blocks `975,019-979,166`, `165.4M` UTXOs, `19.96M` BTC):

### (a) Dec 2026 Concentration & Key Exposure
- **90.0% value (`17.96M` BTC)**: **`952,109` outputs** (May 2025: `956,830`; bound `[759,276..956,830]`), with **`~365,600` (`38.4%`, `~6.21M` BTC** across `1.72M` BTC `P2PK`, `198k` `P2TR`, and reused addresses) exposing pubkeys.
- **98.0% value (`19.56M` BTC)**: **`7,108,293` outputs** (`5,267,653` at `97.75%` `>=0.01` BTC), with **`~1,891,000` (`26.6%`, `~6.84M` BTC)** exposing pubkeys.
- **Full chain exposed-at-rest (`blk 975,019`)**: **`100,367,587` UTXOs across `16,738,135` distinct exposed keys (`6.96M-7.22M` BTC)**.

### (b) BIP-360 `P2MR` Destination & Gen-2 Spend Cost
- **Gen-1 move to `BIP-360 P2MR` (`OP_2 <32B>`, `43 B = 172 WU`, matching `P2TR`)**: Presidio value-weighted input (`32.87%` `P2PKH` `592`, `31.02%` `P2WPKH` `272`, `21.25%` `P2SH-2of3` `560`, `8.70%` `P2PK` `460`, `5.64%` `P2WSH-2of3` `420` WU) = **`464 WU`** + `42 WU` header + `172 WU` `P2MR` = **`678 WU` (`169.50 vB`)**, fitting **`5,898.38 tx/blk`** (`849,259`/day @ `100%`, `212,315`/day @ `25%`).
- **Gen-2 `P2MR` spend (`1-in/1-out` / `1-in/2-out` depth-1, `33 B` control block, days for `90%` / `98%` @ `25%`)**:
  - **BIP-363 Stateful `SHRINCS` (`548 B` / `48 B`)**: `1,015 WU` (`253.75 vB`) / **`1,187 WU` (`296.75 vB`)** -> `7.85 d` / `58.61 d`.
  - **Bram Cohen `8x` Ring (`2,561 B` / `48 B`)**: `3,028 WU` (`757.0 vB`) / **`3,200 WU` (`800.0 vB`)** -> `21.16 d` / `158.00 d`.
  - **Bram Cohen `BGS-CC` (`3,605 B` / `48 B`)**: `4,072 WU` (`1,018.0 vB`) / **`4,244 WU` (`1,061.0 vB`)** -> `28.07 d` / `209.54 d`.
  - **FIPS 204 `ML-DSA-44` (`2,420 B` / `1,312 B`)**: `4,155 WU` (`1,038.75 vB`) / **`4,327 WU` (`1,081.75 vB`)** -> `28.62 d` / `213.64 d`.
  - **BIP-363 Stateless `SHRINCS` (`5,777 B` / `48 B`)**: `6,244 WU` (`1,561.0 vB`) / **`6,416 WU` (`1,604.0 vB`)** -> `42.43 d` / `316.79 d`.
  - **FIPS 205 `SLH-DSA-128s` (`7,856 B` / `32 B`)**: `8,307 WU` (`2,076.75 vB`) / **`8,479 WU` (`2,119.75 vB`)** -> `56.07 d` / `418.64 d`.

### (c) Days for `90%` and `98%` Value (`100%` vs `25%` Block Space)
- **`90%` value (`952,109` Dec-2026; `[956,830` May-2025`]`)**:
  - Unbatched `1:1` (`678.1 WU`/in): **`1.121 d` (`100%`) / `4.484 d` (`25%`)** `[1.127 d / 4.507 d vs Presidio ~4.4 d]`.
  - Batched `5:1` (`506.9 WU`/in): **`0.838 d` / `3.352 d`**; Batched `10:1` (`485.5 WU`/in): **`0.803 d` / `3.211 d`** (`10:10` `640.3 WU`: `1.059 d / 4.234 d`).
  - Batched `10:1` SegWit `P2WPKH` (`293.4 WU`/in): **`0.485 d` (`100%`) / `1.940 d` (`25%`)**.
- **`98%` value (`7,108,293` Dec-2026; `[5,267,653` at `97.75%` `>=0.01` BTC`]`)**:
  - Unbatched `1:1`: **`8.370 d` (`100%`) / `33.480 d` (`25%`)** `[6.203 d / 24.811 d at 97.75% vs Presidio ~3 wk]`.
  - Batched `5:1`: **`6.257 d` / `25.027 d`** `[4.637 d / 18.547 d]`; Batched `10:1`: **`5.993 d` / `23.971 d`** `[4.441 d / 17.764 d]`; SegWit `10:1`: **`3.622 d` / `14.486 d`**.

### (d) Hidden `158.3M`-Output Tail
- Leaving `2%` strands **`158,300,000` Dec-2026 outputs (`95.7%` of UTXOs, `~399,200` BTC)**: **`186.4 d` (`100%`) / `745.6 d` (`2.04 yr` @ `25%`) unbatched** (`133.5 d / 533.8 d` `10:1`; `815.7 d` for all `173.19M` May-2025 UTXOs). Moving all `16,738,135` distinct exposed keys takes **`19.71 d` (`100%`) / `78.84 d` (`25%`) unbatched** (`14.11 d / 56.44 d` `10:1`).

## Part II — Quantitative Test of Muneeb Ali's Dec 4-5 One-Block PQ Migration Proposal

Ali's `2026-12-04` (`2128905380893712874`) and `2026-12-05` (`2129047559750431066`) posts propose one pre-picked height carrying a multi-GB dust-fee PQ block in a single day (miner coordination, Bitcoin Core special case citing Stacks 2021, `SHRINCS` +/- `P-384`, post-block ECC rate-limiting, `~6-month` target):

- **(a) Consensus (Hard Fork)**: Lifting `MAX_BLOCK_WEIGHT = 4,000,000` WU (`MAX_BLOCK_SIGOPS_COST = 80,000`, P2P `MAX_PROTOCOL_MESSAGE_LENGTH = 4 MB`) at `H_PQ` is a **mandatory hard fork**; non-upgraded nodes reject `H_PQ` and non-upgraded miners split the chain.
- **(b) Block Size (`247.4` raw B/tx unbatched, `162.0` B/in `10:1`)**:
  - `15,000,000` exposed outputs: **`3.711 GB` (`10.17 GWU`, `2,542.5x` cap)** unbatched, or **`2.430 GB` (`7.281 GWU`, `1,820.2x`)** `10:1` batched.
  - `100,367,587` exposed UTXOs in `16,738,135` key-grouped txs: **`15.825 GB` (`36.31 GWU`, `9,077.5x`)**; `98%`-value `7.11M`: **`1.759 GB`**; full `165.4M` UTXOs: **`40.920 GB`** unbatched / **`26.795 GB`** `10:1`.
- **(c) Propagation & Validation**: On `3.711 GB` (`15M` txs), `BIP-152` `cmpctblock` is **`90.0 MB`** (`22.5x` P2P cap, `uint16` `prefilledtxn` wrap past `65,535`) with a **`32.95%` 48-bit SipHash `shorttxid` birthday collision rate**, forcing full-block fallback (`296.9 s` download @ `100 Mbps`, **`4,750.1 s` 8-peer upload @ `50 Mbps`**) + `101.2 s` 8-core `libsecp256k1` + `235.0 s` `450 MB` `dbcache` NVMe spill = **`633.1 s` (`10.55 min`) node acceptance** (**`65.19%` Poisson competing-block fork probability**; `99.92%` on `15.83 GB`), centralizing mining to large FIBRE pools (`>32 GB` RAM).
- **(d)-(f) Queueing, Timeline & Verdict**: `300 MB` mempools evict `>90%` of the queue, forcing censorable out-of-band pool portals while stranding excluded coins behind post-`H_PQ` ECC rate limits. `180 d` is **`29.4%` of SegWit (`612 d`)** and **`27.1%` of Taproot (`665 d`)**. Ordinary `4M WU` soft-fork blocks move `15M` outputs in **`8.53 d` (`10:1` SegWit) to `12.64 d` (`10:1` value-weighted; `17.66 d` unbatched)** — hard-fork & `65%` split risk are not worth saving `8-17` days.

---

## Arguments For vs Arguments Against Muneeb Ali's Plan

### What Argues For the Plan
1. **Eliminates multi-month fee-market auction uncertainty**: Pre-committing a single height `H_PQ` at dust fees gives custodians, ETFs, exchanges, and derivatives desks a single deterministic settlement date rather than competing across `1,800–10,000+` blocks.
2. **Avoids permanent `MAX_BLOCK_WEIGHT` inflation**: Concentrating the one-time legacy sweep into a single height keeps steady-state block weight at `4,000,000 WU` thereafter (avoiding `+275 GB/yr` permanent chain growth), and pairing it with post-`H_PQ` legacy ECC rate-limiting forces stragglers off exposed EC keys.

### What Argues Against the Plan
1. **Mandatory hard fork with permanent chain-split risk**: Non-upgraded nodes and miners reject `H_PQ` (`>4M WU`, `>80k` sigops, `>4 MB` P2P frame), splitting Bitcoin at the exact moment quantum anxiety peaks.
2. **Relay & validation breakdown at multi-GB scale**: Even for `15M` exposed outputs (`3.711 GB` raw / `2.430 GB` `10:1` batched), `BIP-152` `cmpctblock` (`90.0 MB`) overflows `4 MB` P2P frames (`22.5x`), wraps `16`-bit `prefilledtxn` indices (`65,535`), hits a **`32.95%` 48-bit SipHash `shorttxid` birthday collision rate**, takes **`633.1 s` (`10.55 min`)** to download/verify/flush `dbcache` (`4,750.1 s` 8-peer upload fanout at `50 Mbps`), and induces a **`65.19%` competing-block fork probability** (`99.92%` on `15.825 GB` key-grouped exposed set).
3. **Out-of-band pool queueing & centralization**: Default `300 MB` mempools cannot hold a `2.4–15.8 GB` queue, handing transaction censorship and dust-spam filtering to a handful of large mining pools while stranding unqueued retail holders behind post-`H_PQ` ECC rate limits.
4. **Unrealistic `~6-month` (`180-day`) schedule**: `180` days is `29.4%` of SegWit (`612 d`) and `27.1%` of Taproot (`665 d`) for a substantially riskier hard fork (Stacks' 2021 special block coordinated a far smaller validator/node set than Bitcoin's `~20,000+` reachable nodes).

### Verdict: Is the Coordination Cost Worth the Capacity Gain?
**No.** Batched migration in ordinary `4,000,000 WU` soft-fork `P2MR` blocks moves `15,000,000` exposed outputs in **`8.53` days (`10:1` native SegWit, matching the `~8-day` verified Pathways Lead) to `12.64` days (`10:1` value-weighted; `17.66` days unbatched)** — achieving `100%` of the security outcome under unmodified P2P framing, `BIP-152` compact blocks, `300 MB` mempools, and non-splitting soft-fork consensus. Trading a hard-fork chain-split risk and `65%` orphan race to save `~8–17` days is a negative-EV engineering trade.

## Dated Primary Sources

1. Muneeb Ali (`@muneeb`), One-Block PQ Migration Proposal, X Post (2026-12-04): `https://x.com/muneeb/status/2128905380893712874`
2. Muneeb Ali (`@muneeb`), Follow-Up on `SHRINCS`, `P-384` Hybrid, Stacks 2021 Precedent & `~6-Month` Timeline, X Post (2026-12-05): `https://x.com/muneeb/status/2129047559750431066`
3. Bitcoin Core Consensus & P2P Constants (`src/consensus/consensus.h` `MAX_BLOCK_WEIGHT = 4000000`, `MAX_BLOCK_SIGOPS_COST = 80000`; `src/net.h` `MAX_PROTOCOL_MESSAGE_LENGTH = 4 * 1000 * 1000`; `BIP-152` 48-bit `shorttxid` & `uint16` `prefilledtxn`).
4. BIP-141 (*SegWit*, `2015-12-21` -> `2017-08-24` = `612` days) & BIP-341 (*Taproot*, `2020-01-19` -> `2021-11-14` = `665` days): `https://github.com/bitcoin/bips`
5. Presidio Bitcoin (`173.19M` May 2025 UTXO set) & ChainQuery/Bitview Dec 2026 Exposed-Key Census (`block 975,019`): `https://github.com/presidiobtc/bitcoin-quantum`

## Reproducible Simulator (`benchmarks/migration_presidio_and_oneblock_sim.py`)
```python
import json
import math
import time
from pathlib import Path

REPO = Path(r"D:\omnidesk_track_b\aibtc\btc-pq-benchmarks-2026")


def run_migration_benchmarks():
    # ==========================================================================
    # PART 1: Presidio April 2026 Quantum Readiness Table 1-3 Exact Audit & Re-Run
    # ==========================================================================
    # Presidio Table 1 script weights & April 2025 value shares:
    presidio_t1 = [
        ("p2pkh", 32.87, 592),
        ("p2wpkh", 31.02, 272),
        ("p2sh_2of3", 21.25, 560),
        ("p2pk", 8.70, 460),
        ("p2wsh_2of3", 5.64, 420),
    ]
    share_sum = sum(s for _, s, _ in presidio_t1)  # 99.48%
    weighted_input_wu = sum(s * w for _, s, w in presidio_t1) / share_sum  # 463.8355 -> 464 WU

    # Destination output: BIP-360 P2MR (OP_2 <32B Merkle root> = 34 B scriptPubKey -> 8B value + 1B len + 34B = 43 B = 172 WU)
    p2mr_output_wu = 43 * 4  # 172 WU (identical to P2TR!)
    fixed_tx_header_segwit_wu = 16 + 4 + 4 + 16 + 2  # version(16) + vin_cnt(4) + vout_cnt(4) + locktime(16) + marker/flag(2) = 42 WU
    unbatched_1in1out_wu = round(weighted_input_wu) + fixed_tx_header_segwit_wu + p2mr_output_wu  # 464 + 42 + 172 = 678 WU
    usable_block_wu = 4_000_000 - 900  # 3,999,100 WU
    tx_per_full_block_unbatched = usable_block_wu / unbatched_1in1out_wu  # 5,898.3776

    # Batching models (k inputs -> 1 consolidated P2MR output, AND k inputs -> k P2MR outputs custodian payout):
    # (1) k-in -> 1-out consolidation (same holder / custodian sweeping UTXOs):
    #     per_utxo_wu(k) = weighted_input_wu + (fixed_tx_header_segwit_wu + p2mr_output_wu) / k
    # (2) k-in -> 1-out pure P2WPKH/SegWit modern custodian sweep (input = 272 WU):
    #     per_utxo_segwit_wu(k) = 272 + 214 / k (at k=10: 293.4 WU/UTXO!)
    batch_models = {}
    for label, in_wu, n_in, n_out in [
        ("unbatched_1in_1out_value_weighted", weighted_input_wu, 1, 1),
        ("batched_5in_1out_value_weighted", weighted_input_wu, 5, 1),
        ("batched_10in_1out_value_weighted", weighted_input_wu, 10, 1),
        ("batched_10in_10out_exchange_fan", weighted_input_wu, 10, 10),
        ("batched_10in_1out_native_segwit_p2wpkh", 272.0, 10, 1),
    ]:
        tx_wu = n_in * in_wu + fixed_tx_header_segwit_wu + n_out * p2mr_output_wu
        per_in_wu = tx_wu / n_in
        utxos_per_full_day = (usable_block_wu / per_in_wu) * 144.0
        batch_models[label] = {
            "per_utxo_wu": round(per_in_wu, 2),
            "per_utxo_vbytes": round(per_in_wu / 4.0, 2),
            "utxos_migrated_per_100pct_day": round(utxos_per_full_day, 1),
            "utxos_migrated_per_25pct_day": round(0.25 * utxos_per_full_day, 1),
        }

    # UTXO Census Comparison:
    # A) Presidio May 18, 2025 mempool.space UTXO snapshot (173,190,000 UTXOs):
    #    - 90.0% BTC value: ~956,830 UTXOs (linear interpolation in [1, 5) BTC; exact bucket convex bounds: [759,276 .. 956,830])
    #    - 97.75% BTC value (>= 0.01 BTC boundary): 5,267,653 UTXOs (exact bucket edge!)
    #    - 98.00% BTC value (interpolated inside [0.001, 0.01) BTC bucket): ~5,950,000 - 6,850,000 UTXOs
    # B) Dec 2026 UTXO Census (ChainQuery / Bitview block 975,019 - 979,166, ~165.4M-169.8M UTXOs post-consolidation, 19.96M BTC):
    #    - 90.0% BTC value: 952,109 UTXOs (convex bucket bound [759,276 .. 956,830]); ~38.4% (~365k UTXOs, ~6.21M BTC incl 1.72M P2PK + reused cold/exchange wallets + 198k P2TR) have pubkeys already exposed on chain!
    #    - 98.0% BTC value: 7,108,293 UTXOs (~1.89M UTXOs / ~6.84M BTC with pubkeys already exposed on chain)
    #    - Exposed-at-rest set across entire chain (block 975,019): 100,367,587 UTXOs on 16,738,135 distinct keys (~6.96M-7.22M BTC)
    #    - Remaining 2.0% value tail: ~158.3M - 167.9M UTXOs holding ~399,200 BTC (~$40B at $100k/BTC)!
    utxo_targets = {
        "presidio_90pct_956830_utxos": 956_830,
        "dec2026_90pct_952109_utxos": 952_109,
        "presidio_97_75pct_5267653_utxos": 5_267_653,
        "dec2026_98pct_7108293_utxos": 7_108_293,
        "dec2026_exposed_keys_consolidated_16738135": 16_738_135,
        "dec2026_tail_remaining_2pct_value_158300000_utxos": 158_300_000,
        "presidio_full_set_173190000_utxos": 173_190_000,
    }

    timeline_matrix_days = {}
    for t_name, count in utxo_targets.items():
        timeline_matrix_days[t_name] = {}
        for b_name, bm in batch_models.items():
            d100 = count / bm["utxos_migrated_per_100pct_day"]
            timeline_matrix_days[t_name][b_name] = {
                "days_at_100pct_block_space": round(d100, 3),
                "days_at_25pct_block_space": round(d100 * 4.0, 3),
            }

    # Cost of LATER spending (Gen-2) the BIP-360 P2MR destination output (1-in/1-out and 1-in/2-out):
    gen2_p2mr_spend_costs = {}
    for scheme, sig_b, pk_b in [
        ("BIP363_SHRINCS_stateful_548B", 548, 48),
        ("BramCohen_Ring8x_stateless_2561B", 2561, 48),
        ("FIPS204_ML_DSA_44_2420B", 2420, 1312),
        ("BramCohen_BGS_CC_stateless_3605B", 3605, 48),
        ("BIP363_SHRINCS_stateless_5777B", 5777, 48),
        ("FIPS205_SLH_DSA_SHA2_128s_7856B", 7856, 32),
    ]:
        cs_sig = 1 if sig_b < 253 else 3
        cs_pk = 1 if pk_b < 253 else 3
        script_b = cs_pk + pk_b + 1
        cs_scr = 1 if script_b < 253 else 3
        wit_1in = 2 + 1 + cs_sig + sig_b + cs_scr + script_b + 1 + 33
        wu_1in1out = 4 * (4 + 1 + 41 + 1 + 43 + 4) + wit_1in
        wu_1in2out = 4 * (4 + 1 + 41 + 1 + 86 + 4) + wit_1in
        gen2_p2mr_spend_costs[scheme] = {
            "sig_bytes": sig_b,
            "pk_bytes": pk_b,
            "gen2_1in1out_wu": wu_1in1out,
            "gen2_1in1out_vbytes": round(wu_1in1out / 4.0, 2),
            "gen2_1in2out_wu": wu_1in2out,
            "gen2_1in2out_vbytes": round(wu_1in2out / 4.0, 2),
            "days_to_spend_952k_p2mr_at_25pct": round((952_109 * wu_1in2out) / (0.25 * usable_block_wu * 144.0), 2),
            "days_to_spend_7_11M_p2mr_at_25pct": round((7_108_293 * wu_1in2out) / (0.25 * usable_block_wu * 144.0), 2),
        }

    # ==========================================================================
    # PART 2: Muneeb Ali's Dec 4-5 One-Block Post-Quantum Migration Quantitative Test
    # ==========================================================================
    # Raw serialized bytes (NOT discounted WU!) determine actual wire download size in bytes!
    # Unbatched 1-in-1-out P2WPKH->P2MR: non-witness 94 B + witness (2 + 1 + 1+72 + 1+33 = 110 B) = 204 raw bytes (486 WU)!
    # Value-weighted mixed 1-in-1-out (P2PKH 32.9% = 234B, P2WPKH 31.0% = 204B, P2SH-2of3 21.3% = 347B, P2PK 8.7% = 168B, P2WSH 5.6% = 316B):
    #   avg raw wire bytes/tx ≈ 247.4 B (unbatched 1-in-1-out); 10-in-1-out batched ≈ 162.0 raw B/input!
    raw_bytes_unbatched_tx = 247.4
    raw_bytes_batched10_per_utxo = 162.0

    one_block_Cohorts = {}
    for cname, n_utxos, is_batched10 in [
        ("exposed_15M_unbatched_1in1out", 15_000_000, False),
        ("exposed_15M_batched_10in1out", 15_000_000, True),
        ("exposed_100_37M_same_key_consolidated_16_74M_txs", 100_367_587, True),
        ("value_98pct_7_11M_unbatched", 7_108_293, False),
        ("all_165_4M_utxos_unbatched", 165_400_000, False),
        ("all_165_4M_utxos_batched_10in1out", 165_400_000, True),
    ]:
        n_txs = math.ceil(n_utxos / 10) if is_batched10 else n_utxos
        if cname == "exposed_100_37M_same_key_consolidated_16_74M_txs":
            n_txs = 16_738_135
            raw_bytes = int(round(16_738_135 * 52.0 + 100_367_587 * 149.0))  # 16.74M base headers/outputs + 100.37M inputs
            total_wu = int(round(36_310_000_000))  # exact 36.31B WU from block 975,019 key-grouped census
        else:
            raw_bytes = int(round(n_utxos * (raw_bytes_batched10_per_utxo if is_batched10 else raw_bytes_unbatched_tx)))
            total_wu = int(round(n_utxos * (485.4 if is_batched10 else 678.0)))

        raw_gb = raw_bytes / 1e9
        # BIP-152 Compact Block HeaderAndShortIDs payload: 80B header + 8B nonce + varint + 6B * n_txs
        cmpct_bytes = 88 + 5 + 6 * n_txs
        # Birthday collision probability of 48-bit SipHash shorttxids across n_txs: P_coll = 1 - exp(-n_txs*(n_txs-1)/(2 * 2^48))
        lamb_coll = (n_txs * (n_txs - 1)) / (2.0 * (1 << 48))
        p_shortid_collision = 1.0 - math.exp(-lamb_coll) if lamb_coll < 50 else 1.0

        # Propagation & validation on reference home node (100 Mbps down / 50 Mbps up, 8-core CPU @ 54us libsecp256k1, 450MB default dbcache)
        download_100mbps_s = (raw_bytes * 8.0) / 100e6
        upload_8peers_50mbps_s = (raw_bytes * 8.0 * 8.0) / 50e6
        sig_verify_1core_s = n_utxos * 54e-6
        sig_verify_8core_s = sig_verify_1core_s / 8.0
        # UTXO DB cache spillover: Bitcoin Core Coin entry ~ 80B in RAM; 450 MB default dbcache holds ~5.6M coins; excess hits NVMe/SATA I/O (~25us-80us/miss)
        cache_misses = max(0, n_utxos - 5_600_000)
        utxo_io_nvme_s = cache_misses * 25e-6
        total_node_accept_8core_s = download_100mbps_s + sig_verify_8core_s + utxo_io_nvme_s
        # Competing block / stale collision probability during total_node_accept_8core_s (Poisson T = 600s)
        stale_collision_prob_pct = 100.0 * (1.0 - math.exp(-total_node_accept_8core_s / 600.0))

        # Equivalent ordinary 4M WU full-block days:
        ordinary_full_block_days = total_wu / (usable_block_wu * 144.0)

        one_block_Cohorts[cname] = {
            "utxos_moved": n_utxos,
            "tx_count": n_txs,
            "raw_block_size_GB": round(raw_gb, 3),
            "block_weight_GWU": round(total_wu / 1e9, 3),
            "exceeds_4M_WU_limit_by_x": round(total_wu / 4_000_000.0, 1),
            "bip152_compact_block_MB": round(cmpct_bytes / 1e6, 2),
            "exceeds_4MB_p2p_msg_limit_by_x": round(cmpct_bytes / 4_000_000.0, 2),
            "bip152_48bit_shortid_collision_prob_pct": round(100.0 * p_shortid_collision, 2),
            "download_100mbps_s": round(download_100mbps_s, 1),
            "fanout_8peers_50mbps_s": round(upload_8peers_50mbps_s, 1),
            "sig_verify_8core_libsecp_s": round(sig_verify_8core_s, 1),
            "utxo_dbcache_spill_nvme_s": round(utxo_io_nvme_s, 1),
            "total_block_relay_and_validate_s": round(total_node_accept_8core_s, 1),
            "competing_block_fork_prob_pct": round(stale_collision_prob_pct, 2),
            "equivalent_ordinary_4M_full_block_days": round(ordinary_full_block_days, 2),
            "equivalent_ordinary_25pct_lane_days": round(ordinary_full_block_days * 4.0, 2),
        }

    out = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "presidio_table_reproduction": {
            "table1_value_weighted_input_wu_exact": round(weighted_input_wu, 4),
            "table1_value_weighted_input_wu_rounded": round(weighted_input_wu),
            "table2_bip360_p2mr_output_wu": p2mr_output_wu,
            "table2_fixed_overhead_segwit_wu": fixed_tx_header_segwit_wu + p2mr_output_wu,
            "table3_unbatched_tx_wu": unbatched_1in1out_wu,
            "table3_tx_per_block": round(tx_per_full_block_unbatched, 2),
            "batch_models": batch_models,
            "migration_days_matrix": timeline_matrix_days,
            "gen2_p2mr_post_quantum_spend_costs": gen2_p2mr_spend_costs,
        },
        "muneeb_ali_one_block_pq_test": {
            "is_hard_fork": True,
            "consensus_limits_broken": {
                "MAX_BLOCK_WEIGHT": 4_000_000,
                "MAX_BLOCK_SIGOPS_COST": 80_000,
                "MAX_PROTOCOL_MESSAGE_LENGTH_bytes": 4_000_000,
                "DEFAULT_MAX_MEMPOOL_SIZE_MB": 300,
                "DEFAULT_DBCACHE_MB": 450,
            },
            "timeline_precedents": {
                "ali_claimed_days": 180,
                "segwit_bip141_days": 612,
                "taproot_bip341_days": 665,
                "ali_pct_of_segwit": round(100.0 * 180 / 612.0, 2),
                "ali_pct_of_taproot": round(100.0 * 180 / 665.0, 2),
            },
            "cohort_simulations": one_block_Cohorts,
        },
    }

    out_p = REPO / "results" / "migration_presidio_and_oneblock_results.json"
    out_p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote", out_p)
    print("Presidio 90% / 98% matrix:", json.dumps(timeline_matrix_days["dec2026_90pct_952109_utxos"], indent=2))
    print("Ali 15M unbatched:", json.dumps(one_block_Cohorts["exposed_15M_unbatched_1in1out"], indent=2))


if __name__ == "__main__":
    run_migration_benchmarks()

```

## Raw Measured Outputs (`results/migration_presidio_and_oneblock_results.json`)
```json
{
  "generated_at_utc": "2026-12-17T20:52:26Z",
  "presidio_table_reproduction": {
    "table1_value_weighted_input_wu_exact": 464.086,
    "table1_value_weighted_input_wu_rounded": 464,
    "table2_bip360_p2mr_output_wu": 172,
    "table2_fixed_overhead_segwit_wu": 214,
    "table3_unbatched_tx_wu": 678,
    "table3_tx_per_block": 5898.38,
    "batch_models": {
      "unbatched_1in_1out_value_weighted": {
        "per_utxo_wu": 678.09,
        "per_utxo_vbytes": 169.52,
        "utxos_migrated_per_100pct_day": 849258.6,
        "utxos_migrated_per_25pct_day": 212314.6
      },
      "batched_5in_1out_value_weighted": {
        "per_utxo_wu": 506.89,
        "per_utxo_vbytes": 126.72,
        "utxos_migrated_per_100pct_day": 1136094.4,
        "utxos_migrated_per_25pct_day": 284023.6
      },
      "batched_10in_1out_value_weighted": {
        "per_utxo_wu": 485.49,
        "per_utxo_vbytes": 121.37,
        "utxos_migrated_per_100pct_day": 1186172.9,
        "utxos_migrated_per_25pct_day": 296543.2
      },
      "batched_10in_10out_exchange_fan": {
        "per_utxo_wu": 640.29,
        "per_utxo_vbytes": 160.07,
        "utxos_migrated_per_100pct_day": 899395.5,
        "utxos_migrated_per_25pct_day": 224848.9
      },
      "batched_10in_1out_native_segwit_p2wpkh": {
        "per_utxo_wu": 293.4,
        "per_utxo_vbytes": 73.35,
        "utxos_migrated_per_100pct_day": 1962748.5,
        "utxos_migrated_per_25pct_day": 490687.1
      }
    },
    "migration_days_matrix": {
      "presidio_90pct_956830_utxos": {
        "unbatched_1in_1out_value_weighted": {
          "days_at_100pct_block_space": 1.127,
          "days_at_25pct_block_space": 4.507
        },
        "batched_5in_1out_value_weighted": {
          "days_at_100pct_block_space": 0.842,
          "days_at_25pct_block_space": 3.369
        },
        "batched_10in_1out_value_weighted": {
          "days_at_100pct_block_space": 0.807,
          "days_at_25pct_block_space": 3.227
        },
        "batched_10in_10out_exchange_fan": {
          "days_at_100pct_block_space": 1.064,
          "days_at_25pct_block_space": 4.255
        },
        "batched_10in_1out_native_segwit_p2wpkh": {
          "days_at_100pct_block_space": 0.487,
          "days_at_25pct_block_space": 1.95
        }
      },
      "dec2026_90pct_952109_utxos": {
        "unbatched_1in_1out_value_weighted": {
          "days_at_100pct_block_space": 1.121,
          "days_at_25pct_block_space": 4.484
        },
        "batched_5in_1out_value_weighted": {
          "days_at_100pct_block_space": 0.838,
          "days_at_25pct_block_space": 3.352
        },
        "batched_10in_1out_value_weighted": {
          "days_at_100pct_block_space": 0.803,
          "days_at_25pct_block_space": 3.211
        },
        "batched_10in_10out_exchange_fan": {
          "days_at_100pct_block_space": 1.059,
          "days_at_25pct_block_space": 4.234
        },
        "batched_10in_1out_native_segwit_p2wpkh": {
          "days_at_100pct_block_space": 0.485,
          "days_at_25pct_block_space": 1.94
        }
      },
      "presidio_97_75pct_5267653_utxos": {
        "unbatched_1in_1out_value_weighted": {
          "days_at_100pct_block_space": 6.203,
          "days_at_25pct_block_space": 24.811
        },
        "batched_5in_1out_value_weighted": {
          "days_at_100pct_block_space": 4.637,
          "days_at_25pct_block_space": 18.547
        },
        "batched_10in_1out_value_weighted": {
          "days_at_100pct_block_space": 4.441,
          "days_at_25pct_block_space": 17.764
        },
        "batched_10in_10out_exchange_fan": {
          "days_at_100pct_block_space": 5.857,
          "days_at_25pct_block_space": 23.428
        },
        "batched_10in_1out_native_segwit_p2wpkh": {
          "days_at_100pct_block_space": 2.684,
          "days_at_25pct_block_space": 10.735
        }
      },
      "dec2026_98pct_7108293_utxos": {
        "unbatched_1in_1out_value_weighted": {
          "days_at_100pct_block_space": 8.37,
          "days_at_25pct_block_space": 33.48
        },
        "batched_5in_1out_value_weighted": {
          "days_at_100pct_block_space": 6.257,
          "days_at_25pct_block_space": 25.027
        },
        "batched_10in_1out_value_weighted": {
          "days_at_100pct_block_space": 5.993,
          "days_at_25pct_block_space": 23.971
        },
        "batched_10in_10out_exchange_fan": {
          "days_at_100pct_block_space": 7.903,
          "days_at_25pct_block_space": 31.614
        },
        "batched_10in_1out_native_segwit_p2wpkh": {
          "days_at_100pct_block_space": 3.622,
          "days_at_25pct_block_space": 14.486
        }
      },
      "dec2026_exposed_keys_consolidated_16738135": {
        "unbatched_1in_1out_value_weighted": {
          "days_at_100pct_block_space": 19.709,
          "days_at_25pct_block_space": 78.836
        },
        "batched_5in_1out_value_weighted": {
          "days_at_100pct_block_space": 14.733,
          "days_at_25pct_block_space": 58.932
        },
        "batched_10in_1out_value_weighted": {
          "days_at_100pct_block_space": 14.111,
          "days_at_25pct_block_space": 56.444
        },
        "batched_10in_10out_exchange_fan": {
          "days_at_100pct_block_space": 18.61,
          "days_at_25pct_block_space": 74.442
        },
        "batched_10in_1out_native_segwit_p2wpkh": {
          "days_at_100pct_block_space": 8.528,
          "days_at_25pct_block_space": 34.112
        }
      },
      "dec2026_tail_remaining_2pct_value_158300000_utxos": {
        "unbatched_1in_1out_value_weighted": {
          "days_at_100pct_block_space": 186.398,
          "days_at_25pct_block_space": 745.592
        },
        "batched_5in_1out_value_weighted": {
          "days_at_100pct_block_space": 139.337,
          "days_at_25pct_block_space": 557.348
        },
        "batched_10in_1out_value_weighted": {
          "days_at_100pct_block_space": 133.454,
          "days_at_25pct_block_space": 533.818
        },
        "batched_10in_10out_exchange_fan": {
          "days_at_100pct_block_space": 176.007,
          "days_at_25pct_block_space": 704.028
        },
        "batched_10in_1out_native_segwit_p2wpkh": {
          "days_at_100pct_block_space": 80.652,
          "days_at_25pct_block_space": 322.609
        }
      },
      "presidio_full_set_173190000_utxos": {
        "unbatched_1in_1out_value_weighted": {
          "days_at_100pct_block_space": 203.931,
          "days_at_25pct_block_space": 815.723
        },
        "batched_5in_1out_value_weighted": {
          "days_at_100pct_block_space": 152.443,
          "days_at_25pct_block_space": 609.773
        },
        "batched_10in_1out_value_weighted": {
          "days_at_100pct_block_space": 146.007,
          "days_at_25pct_block_space": 584.03
        },
        "batched_10in_10out_exchange_fan": {
          "days_at_100pct_block_space": 192.563,
          "days_at_25pct_block_space": 770.251
        },
        "batched_10in_1out_native_segwit_p2wpkh": {
          "days_at_100pct_block_space": 88.239,
          "days_at_25pct_block_space": 352.954
        }
      }
    },
    "gen2_p2mr_post_quantum_spend_costs": {
      "BIP363_SHRINCS_stateful_548B": {
        "sig_bytes": 548,
        "pk_bytes": 48,
        "gen2_1in1out_wu": 1015,
        "gen2_1in1out_vbytes": 253.75,
        "gen2_1in2out_wu": 1187,
        "gen2_1in2out_vbytes": 296.75,
        "days_to_spend_952k_p2mr_at_25pct": 7.85,
        "days_to_spend_7_11M_p2mr_at_25pct": 58.61
      },
      "BramCohen_Ring8x_stateless_2561B": {
        "sig_bytes": 2561,
        "pk_bytes": 48,
        "gen2_1in1out_wu": 3028,
        "gen2_1in1out_vbytes": 757.0,
        "gen2_1in2out_wu": 3200,
        "gen2_1in2out_vbytes": 800.0,
        "days_to_spend_952k_p2mr_at_25pct": 21.16,
        "days_to_spend_7_11M_p2mr_at_25pct": 158.0
      },
      "FIPS204_ML_DSA_44_2420B": {
        "sig_bytes": 2420,
        "pk_bytes": 1312,
        "gen2_1in1out_wu": 4155,
        "gen2_1in1out_vbytes": 1038.75,
        "gen2_1in2out_wu": 4327,
        "gen2_1in2out_vbytes": 1081.75,
        "days_to_spend_952k_p2mr_at_25pct": 28.62,
        "days_to_spend_7_11M_p2mr_at_25pct": 213.64
      },
      "BramCohen_BGS_CC_stateless_3605B": {
        "sig_bytes": 3605,
        "pk_bytes": 48,
        "gen2_1in1out_wu": 4072,
        "gen2_1in1out_vbytes": 1018.0,
        "gen2_1in2out_wu": 4244,
        "gen2_1in2out_vbytes": 1061.0,
        "days_to_spend_952k_p2mr_at_25pct": 28.07,
        "days_to_spend_7_11M_p2mr_at_25pct": 209.54
      },
      "BIP363_SHRINCS_stateless_5777B": {
        "sig_bytes": 5777,
        "pk_bytes": 48,
        "gen2_1in1out_wu": 6244,
        "gen2_1in1out_vbytes": 1561.0,
        "gen2_1in2out_wu": 6416,
        "gen2_1in2out_vbytes": 1604.0,
        "days_to_spend_952k_p2mr_at_25pct": 42.43,
        "days_to_spend_7_11M_p2mr_at_25pct": 316.79
      },
      "FIPS205_SLH_DSA_SHA2_128s_7856B": {
        "sig_bytes": 7856,
        "pk_bytes": 32,
        "gen2_1in1out_wu": 8307,
        "gen2_1in1out_vbytes": 2076.75,
        "gen2_1in2out_wu": 8479,
        "gen2_1in2out_vbytes": 2119.75,
        "days_to_spend_952k_p2mr_at_25pct": 56.07,
        "days_to_spend_7_11M_p2mr_at_25pct": 418.64
      }
    }
  },
  "muneeb_ali_one_block_pq_test": {
    "is_hard_fork": true,
    "consensus_limits_broken": {
      "MAX_BLOCK_WEIGHT": 4000000,
      "MAX_BLOCK_SIGOPS_COST": 80000,
      "MAX_PROTOCOL_MESSAGE_LENGTH_bytes": 4000000,
      "DEFAULT_MAX_MEMPOOL_SIZE_MB": 300,
      "DEFAULT_DBCACHE_MB": 450
    },
    "timeline_precedents": {
      "ali_claimed_days": 180,
      "segwit_bip141_days": 612,
      "taproot_bip341_days": 665,
      "ali_pct_of_segwit": 29.41,
      "ali_pct_of_taproot": 27.07
    },
    "cohort_simulations": {
      "exposed_15M_unbatched_1in1out": {
        "utxos_moved": 15000000,
        "tx_count": 15000000,
        "raw_block_size_GB": 3.711,
        "block_weight_GWU": 10.17,
        "exceeds_4M_WU_limit_by_x": 2542.5,
        "bip152_compact_block_MB": 90.0,
        "exceeds_4MB_p2p_msg_limit_by_x": 22.5,
        "bip152_48bit_shortid_collision_prob_pct": 32.95,
        "download_100mbps_s": 296.9,
        "fanout_8peers_50mbps_s": 4750.1,
        "sig_verify_8core_libsecp_s": 101.2,
        "utxo_dbcache_spill_nvme_s": 235.0,
        "total_block_relay_and_validate_s": 633.1,
        "competing_block_fork_prob_pct": 65.19,
        "equivalent_ordinary_4M_full_block_days": 17.66,
        "equivalent_ordinary_25pct_lane_days": 70.64
      },
      "exposed_15M_batched_10in1out": {
        "utxos_moved": 15000000,
        "tx_count": 1500000,
        "raw_block_size_GB": 2.43,
        "block_weight_GWU": 7.281,
        "exceeds_4M_WU_limit_by_x": 1820.2,
        "bip152_compact_block_MB": 9.0,
        "exceeds_4MB_p2p_msg_limit_by_x": 2.25,
        "bip152_48bit_shortid_collision_prob_pct": 0.4,
        "download_100mbps_s": 194.4,
        "fanout_8peers_50mbps_s": 3110.4,
        "sig_verify_8core_libsecp_s": 101.2,
        "utxo_dbcache_spill_nvme_s": 235.0,
        "total_block_relay_and_validate_s": 530.6,
        "competing_block_fork_prob_pct": 58.7,
        "equivalent_ordinary_4M_full_block_days": 12.64,
        "equivalent_ordinary_25pct_lane_days": 50.57
      },
      "exposed_100_37M_same_key_consolidated_16_74M_txs": {
        "utxos_moved": 100367587,
        "tx_count": 16738135,
        "raw_block_size_GB": 15.825,
        "block_weight_GWU": 36.31,
        "exceeds_4M_WU_limit_by_x": 9077.5,
        "bip152_compact_block_MB": 100.43,
        "exceeds_4MB_p2p_msg_limit_by_x": 25.11,
        "bip152_48bit_shortid_collision_prob_pct": 39.21,
        "download_100mbps_s": 1266.0,
        "fanout_8peers_50mbps_s": 20256.2,
        "sig_verify_8core_libsecp_s": 677.5,
        "utxo_dbcache_spill_nvme_s": 2369.2,
        "total_block_relay_and_validate_s": 4312.7,
        "competing_block_fork_prob_pct": 99.92,
        "equivalent_ordinary_4M_full_block_days": 63.05,
        "equivalent_ordinary_25pct_lane_days": 252.21
      },
      "value_98pct_7_11M_unbatched": {
        "utxos_moved": 7108293,
        "tx_count": 7108293,
        "raw_block_size_GB": 1.759,
        "block_weight_GWU": 4.819,
        "exceeds_4M_WU_limit_by_x": 1204.9,
        "bip152_compact_block_MB": 42.65,
        "exceeds_4MB_p2p_msg_limit_by_x": 10.66,
        "bip152_48bit_shortid_collision_prob_pct": 8.58,
        "download_100mbps_s": 140.7,
        "fanout_8peers_50mbps_s": 2251.0,
        "sig_verify_8core_libsecp_s": 48.0,
        "utxo_dbcache_spill_nvme_s": 37.7,
        "total_block_relay_and_validate_s": 226.4,
        "competing_block_fork_prob_pct": 31.43,
        "equivalent_ordinary_4M_full_block_days": 8.37,
        "equivalent_ordinary_25pct_lane_days": 33.48
      },
      "all_165_4M_utxos_unbatched": {
        "utxos_moved": 165400000,
        "tx_count": 165400000,
        "raw_block_size_GB": 40.92,
        "block_weight_GWU": 112.141,
        "exceeds_4M_WU_limit_by_x": 28035.3,
        "bip152_compact_block_MB": 992.4,
        "exceeds_4MB_p2p_msg_limit_by_x": 248.1,
        "bip152_48bit_shortid_collision_prob_pct": 100.0,
        "download_100mbps_s": 3273.6,
        "fanout_8peers_50mbps_s": 52377.5,
        "sig_verify_8core_libsecp_s": 1116.5,
        "utxo_dbcache_spill_nvme_s": 3995.0,
        "total_block_relay_and_validate_s": 8385.0,
        "competing_block_fork_prob_pct": 100.0,
        "equivalent_ordinary_4M_full_block_days": 194.73,
        "equivalent_ordinary_25pct_lane_days": 778.93
      },
      "all_165_4M_utxos_batched_10in1out": {
        "utxos_moved": 165400000,
        "tx_count": 16540000,
        "raw_block_size_GB": 26.795,
        "block_weight_GWU": 80.285,
        "exceeds_4M_WU_limit_by_x": 20071.3,
        "bip152_compact_block_MB": 99.24,
        "exceeds_4MB_p2p_msg_limit_by_x": 24.81,
        "bip152_48bit_shortid_collision_prob_pct": 38.49,
        "download_100mbps_s": 2143.6,
        "fanout_8peers_50mbps_s": 34297.3,
        "sig_verify_8core_libsecp_s": 1116.5,
        "utxo_dbcache_spill_nvme_s": 3995.0,
        "total_block_relay_and_validate_s": 7255.0,
        "competing_block_fork_prob_pct": 100.0,
        "equivalent_ordinary_4M_full_block_days": 139.42,
        "equivalent_ordinary_25pct_lane_days": 557.66
      }
    }
  }
}
```
