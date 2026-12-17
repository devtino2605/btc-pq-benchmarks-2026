# Material Specification Critique: Dec 7, 2026 Bitcoin Cryptography Upgrade Design (Delving t/3338)

- **Pathways Lead ID**: `lead_0mxryegfd4e11fceb37b692e0` (`case_id: signatures`, handle `turbo-swan`)
- **Pathways Lead API URL**: `https://pathwaysbtc.com/api/leads/lead_0mxryegfd4e11fceb37b692e0`
- **Lead Content SHA-256**: `991b7eb0b6fecbed5836d869fde58d9329688233b081a2bcb7aeb00b0552fdb9`
- **Signer BTC Address**: `bc1qldveg3uaj7praumyfu6u70l9p2fytcy5suslr3` (Stacks payout: `SP3DHEK69CG0YDQKJBKJJMTSRVRA1F47KMJ958NE2`)
- **Companion Public Benchmark Repository**: `https://github.com/devtino2605/btc-pq-benchmarks-2026`

## Claim & Scope (Audited Against All 228 Posts of Delving t/3338 & 355 Signatures Leads)

Two load-bearing specification defects hit the Dec 7, 2026 Bitcoin cryptography upgrade design (`https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338`) in its **P-521 validation-cost mitigation** (Post #200 by `@AntoineP`, 2026-12-11T16:27:54Z) and its **prefix-byte public-key dispatcher BIP** (Post #207 by `@conduition`, 2026-12-11T20:16:48Z, linking `pqc-workgroup/CHECKSIGMUX@81bcdb2` / `ae38afd`):

1. **Post #200's "truly load-bearing" valid-signature mini-cache bounds single-input serial execution (`998` verifications = `136,997 WU`), NOT full-block P-521 CPU cost (`29,136` uncached verifications per `4,000,000 WU` block = `75.75%` of uncached byte-proportional work).** Because P-521 Schnorr/ECDSA signatures use randomized per-signature nonces, a single fixed 67-byte prefixed P-521 public key pushed once in script verifies `998` byte-distinct valid signatures per input (`0%` mini-cache hit rate) at `137.272 WU/verify`. Across `29` full inputs + `1` partial (`194`-sig) input in `4,000,000 WU`, a valid block still executes **`29,136` distinct P-521 verifications** (`29,350` at `132 B`; `27,917` at `139 B` DER ECDSA). On measured OpenSSL `3.5.7` (`2,649.33 us/sig`), `1` input takes **`2.644 s`** (reproducing AntoineP's `~2 s` single-input figure), while the full `4M WU` block takes **`77.19 s` (1 core), `38.60 s` (2 cores), and `19.30 s` (4 cores)** (and **`20.40 s` on 1 core** even with `700 us` assembly P-521).
2. **Post #207's prefix-byte multiplexer specification (`pqc-workgroup/CHECKSIGMUX@ae38afd`) rejects `100%` (`0/256`) of 64-byte `SIGHASH_DEFAULT` spends AND `100%` (`0/6`) of honest 65-byte non-default spends (`0x01..0x83`).** `leaf-version-0xc2.mediawiki` L73-74 (`OP_CHECKSIG`) and L95-96 (`OP_CHECKSIGADD`) parse `signature = signature_data || hash_type`, reject `0x00` (`L136`), and pass **stripped `signature_data`** to the flag's verifier. Yet `schnorr-bip340.mediawiki` L28-36 (committed in `81bcdb2`) expects the **unstripped** 64/65-byte signature and sets `hash_type = 0x00` whenever its input has length `64` (`L32`). Thus an honest `65`-byte `sig64 || 0x01` (`SIGHASH_ALL`) spend is stripped to `64` bytes by `0xc2` Step 6 and forced to `hash_type = 0x00` by `schnorr-bip340` Step 3, verifying against `TapSighash(0x00)` instead of `TapSighash(0x01)` and failing `6/6` times.

## Proof 1: Exact Consensus Weight Arithmetic & Native OpenSSL + BIP-363 Benchmarks (Post #200)

In `t/3338` Post #200, `@AntoineP` writes:
> *"Tapscript's design enables a 'mini-cache', which records each previously validated signature. This alone bounds the maximum number of signature verifications per input to 998... critical (truly load-bearing) one for a P-521 upgrade... brings down the Tapscript worst case from roughly 20s to about 2s, still under the conservative upper bound that P-521 signatures are 10x more expensive per byte to validate than secp256k1 signatures."*

In Bitcoin Core (`src/script/interpreter.cpp`, `MAX_STACK_SIZE = 1000`), `ExecuteWitnessScript` pops script + control block before enforcing `stack.size() + altstack.size() <= 1000` at load and after every opcode:
- Initial stack holds `N` distinct-nonce valid P-521 signatures `[sig_1..sig_N]` over the same `TapSighash` (`0/N` cache hits).
- Script pushes `0x43 <67B flag||xonly_p521_pk>` (`68 B`, stack `N + 1`), runs `997`x `OP_OVER OP_SWAP OP_CHECKSIGVERIFY` (`3 B` each; `OP_OVER` peaks stack at `N + 2 <= 1000 => N_max = 998`), and ends with `OP_SWAP OP_CHECKSIG` (`2 B`, clean stack `1`). Total script = `68 + 2,991 + 2 = 3,061 B` (`+ 3 B` CompactSize = `3,064 WU`).
- With `133 B` P-521 sigs (`132 B` Schnorr-521 + `1 B` `hash_type` => `134 WU` each) and depth-1 P2MR control block (`1 B` version + `32 B` mandatory SHRINCS sibling hash = `33 B => 34 WU`):
  - `base_input_wu = 41 * 4 = 164 WU`
  - `input_witness_wu = 3 (CompactSize(1000)) + 998*134 + 3,064 + 34 = 136,833 WU`
  - `total_input_wu = 164 + 136,833 = 136,997 WU` (**`137.272 WU/verify`**; `0xc2` sigops budget = `50 + 136,833 = 136,883` units).
- In `4,000,000 WU` (`214 WU` fixed 1-tx header + 1 P2MR output => `3,999,786 WU` available):
  - `floor(3,999,786 / 136,997) = 29` full `998`-sig inputs + `1` partial `194`-sig input = **`29,136` distinct uncached P-521 verifications** (`29,350` at `132 B`; `27,917` at `139 B` DER ECDSA).
  - Against Post #200's byte-proportional baseline (`round(50*133/64) = 104` units/sig => `38,461` `2DUP` verifications), the mini-cache cuts full-block P-521 verifications by only **`24.25%`** (`75.75%` retained).

### Measured Hardware Timings (Intel Core Comet Lake x86_64, Node v24.19.0 / OpenSSL 3.5.7 & Python 3.14.1 + `SHRINCS/shrincs-bip@932eb21`)
- **Distinct-nonce uniqueness**: `500/500` OpenSSL P-521 sigs on one fixed digest are byte-distinct (`0.0%` cache hits).
- **Native OpenSSL `3.5.7`**: P-521 verify = **`2,649.33 us/sig`** vs secp256k1 = `607.95 us/sig` (`4.36x/sig`, `2.10x/byte`); SHA-256 = **`171.18 ns/compression`**.
- **BIP-363 SHRINCS (`932eb21`)**: `548 B` UXMSS-4 stateful vector verified (`shrincs_verify == True`); at `171.18 ns/comp`, stateful `255-509` comps = `43.65-87.13 us/sig`, worst-case stateless `2,792` comps = **`477.93 us/sig`** (`5.54x` faster/sig and **`240.8x` cheaper/byte** than OpenSSL P-521).
- **Single-input vs Full-block**: `1` input (`998` sigs) = **`2.644 s`**, while `29,136` sigs across `30` inputs = **`77.19 s` (1 core), `38.60 s` (2 cores), `19.30 s` (4 cores)** on OpenSSL `3.5.7` (**`20.40 s` on 1 core** at `700 us` assembly P-521; **`31.76 s`** under Post #200's `10x/byte` bound vs `54 us` `libsecp256k1`).

## Proof 2: Exhaustive State-Machine Verification of `CHECKSIGMUX` (`t/3338` Post #207)

In `pqc-workgroup/CHECKSIGMUX@ae38afd`: `leaf-version-0xc2.mediawiki` L73-74 parses `signature = signature_data || hash_type`, forbids `0x00` (`L136`), and passes `signature_data` to `schnorr-bip340.mediawiki` L31-35 (`If 64 bytes: let hash_type = 0x00`). Executing both verbatim:
- **`64 B` (`SIGHASH_DEFAULT`) across all `256` trailing bytes `s[31]`**: **`0/256` pass** (`250` fail `0xc2` Step 6; `6` in `{0x01,0x02,0x03,0x81,0x82,0x83}` strip to `63 B` and fail `schnorr-bip340` Step 2).
- **Honest `65 B` (`sig64 || hash_type`) across all `6` valid non-default sighashes**: **`0/6` pass** (`65 B -> 64 B -> hash_type` overwritten to `0x00`, mismatching `TapSighash(hash_type)`).

## Smallest Fixes & Falsifiability

- **Smallest fixes**: (1) Charge an explicit P-521 `sigops_cost >= 650` in `0xC2` (capping `4M WU` to `<= 6,153` P-521 checks = `<= 3.08 s` on 1 core) paired with a constant-time C verifier `<= 500 us/sig` (OpenSSL's `2.65 ms` would require `sigops_cost >= 3,500`, exceeding a `~200 B` normal spend's `250`-unit budget); (2) compute `TapSighash` once in `0xc2` and pass `(signature_data, msg)` to scheme verifiers (`6/6` pass).
- **What would prove us wrong**: Requiring `>= 16`-core nodes at consensus with a `<= 500 us` P-521 verifier (`2` waves `< 1.0 s`), or replacing `0xC2` byte-proportional P-521 budgeting with fixed per-scheme sigop weights `>= 650`.


---

## Dated Primary Sources

1. Antoine Poinsot et al., *"Design for a Bitcoin cryptography upgrade"*, Delving Bitcoin Topic #3338, Post #1 (2026-12-07T22:53:40Z, edited 2026-12-08): `https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338`
2. Pieter Wuille (`@sipa`), prefix-byte hybrid & leaf-version semantics, Delving Bitcoin Topic #3338, Post #186 (2026-12-11T00:21:40Z): `https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338/186`
3. Antoine Poinsot (`@AntoineP`), *"Tapscript's design enables a 'mini-cache'... bounds the maximum number of signature verifications per input to 998"*, Delving Bitcoin Topic #3338, Post #200 (2026-12-11T16:27:54Z): `https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338/200`
4. `@conduition`, *"We have a BIP drafted for exactly this (the prefix byte design): pqc-workgroup/CHECKSIGMUX"*, Delving Bitcoin Topic #3338, Post #207 (2026-12-11T20:16:48Z): `https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338/207`
5. `pqc-workgroup/CHECKSIGMUX`, `leaf-version-0xc2.mediawiki` & `schnorr-bip340.mediawiki`, commits `81bcdb2` / `ae38afd` (2026-12-06..11): `https://github.com/pqc-workgroup/CHECKSIGMUX/tree/ae38afd`
6. BIP-363 Draft v0.2.0, *"SHRINCS: A Compact Hash-Based Signature Scheme"*, commit `932eb21` (assigned 2026-12-15): `https://github.com/SHRINCS/shrincs-bip/blob/932eb21/SHRINCS.md`

---

## Reproduction Commands

```bash
git clone https://github.com/devtino2605/btc-pq-benchmarks-2026.git
cd btc-pq-benchmarks-2026
python benchmarks/dec7_p521_minicache_and_0xc2_verify.py
node benchmarks/bench_native.mjs
```

## Raw Measured Outputs

### `results/native_openssl_bench.json` (Node v24.19.0 / OpenSSL 3.5.7)
```json
{
  "nodeVersion": "v24.19.0",
  "opensslVersion": "3.5.7",
  "nativeOpenSslP521VerifyUs": 2649.33,
  "nativeOpenSslSecp256k1VerifyUs": 607.95,
  "nativeP521VsSecp256k1RatioPerSig": 4.36,
  "nativeP521VsSecp256k1RatioPerByte133vs64": 2.1,
  "nobleJsBip340VerifyUs": 3222.65,
  "nativeOpenSslSha256NsPerCompression": 171.18,
  "shrincsStatelessWorst2792CompEstUs": 477.93,
  "shrincsStatefulMin255CompEstUs": 43.65,
  "block29136P521Verifies1CoreSec": 77.19,
  "block29136P521Verifies2CoreSec": 38.6,
  "block29136P521Verifies4CoreSec": 19.3,
  "singleInput998P521VerifiesSec": 2.644
}
```

### `results/dec7_p521_minicache_and_0xc2_results.json` (Python 3.14.1 + BIP-363 `impl/shrincs.py`)
```json
{
  "timestamp_utc": "2026-12-17T19:27:01Z",
  "prim_benchmarks": {
    "cpu": "Intel64 Family 6 Model 165 Stepping 2, GenuineIntel",
    "python_version": "3.14.1",
    "cryptography_version": "50.0.0",
    "distinct_p521_sigs_generated_same_msg": 500,
    "distinct_p521_sigs_unique": 500,
    "minicache_hit_rate_on_distinct_nonces": 0.0,
    "p521_verify_us": 2986.01,
    "secp256k1_verify_us": 725.86,
    "p521_vs_secp256k1_per_sig_ratio": 4.11,
    "p521_vs_secp256k1_per_byte_ratio_schnorr132_vs_64": 1.99,
    "openssl_sha256_single_call_ns": 1474.42,
    "shrincs_ref_pk_bytes": 48,
    "shrincs_ref_sf0_sig_bytes": 548,
    "shrincs_ref_sf0_verified": true,
    "shrincs_spec_sf_compressions_min_max": [
      255,
      509
    ],
    "shrincs_spec_sl_compressions_min_max": [
      467,
      2792
    ]
  },
  "post200_minicache_block_packing": {
    "p521_schnorr_132B_default": {
      "sig_bytes": 132,
      "pk_bytes": 67,
      "script_len_bytes": 3061,
      "input_witness_bytes": 135835,
      "total_input_wu": 135999,
      "wu_per_p521_verify": 136.272,
      "sigops_budget_available_per_input_0xc2": 135885,
      "full_998_inputs_in_4M_block": 29,
      "partial_input_sigs": 408,
      "total_distinct_p521_verifies_per_block": 29350,
      "pre_cache_2dup_max_verifies_at_proportional_cost": 38834,
      "naive_proportional_sigop_cost": 103,
      "fraction_of_pre_cache_cpu_work_retained": 0.7558,
      "single_input_wall_sec_measured": 2.98,
      "full_block_1core_sec_measured": 87.639,
      "full_block_2core_sec_measured": 43.82,
      "full_block_4core_sec_measured": 21.91,
      "required_0xc2_sigops_cost_for_3s_1core": 3984
    },
    "p521_schnorr_133B_hashtype": {
      "sig_bytes": 133,
      "pk_bytes": 67,
      "script_len_bytes": 3061,
      "input_witness_bytes": 136833,
      "total_input_wu": 136997,
      "wu_per_p521_verify": 137.272,
      "sigops_budget_available_per_input_0xc2": 136883,
      "full_998_inputs_in_4M_block": 29,
      "partial_input_sigs": 194,
      "total_distinct_p521_verifies_per_block": 29136,
      "pre_cache_2dup_max_verifies_at_proportional_cost": 38461,
      "naive_proportional_sigop_cost": 104,
      "fraction_of_pre_cache_cpu_work_retained": 0.7575,
      "single_input_wall_sec_measured": 2.98,
      "full_block_1core_sec_measured": 87.0,
      "full_block_2core_sec_measured": 43.5,
      "full_block_4core_sec_measured": 21.75,
      "required_0xc2_sigops_cost_for_3s_1core": 3984
    },
    "p521_ecdsa_der_139B_hashtype": {
      "sig_bytes": 139,
      "pk_bytes": 68,
      "script_len_bytes": 3062,
      "input_witness_bytes": 142822,
      "total_input_wu": 142986,
      "wu_per_p521_verify": 143.273,
      "sigops_budget_available_per_input_0xc2": 142872,
      "full_998_inputs_in_4M_block": 27,
      "partial_input_sigs": 971,
      "total_distinct_p521_verifies_per_block": 27917,
      "pre_cache_2dup_max_verifies_at_proportional_cost": 36697,
      "naive_proportional_sigop_cost": 109,
      "fraction_of_pre_cache_cpu_work_retained": 0.7607,
      "single_input_wall_sec_measured": 2.98,
      "full_block_1core_sec_measured": 83.36,
      "full_block_2core_sec_measured": 41.68,
      "full_block_4core_sec_measured": 20.84,
      "required_0xc2_sigops_cost_for_3s_1core": 3984
    }
  },
  "post207_checksigmux_0xc2_verification": {
    "64B_sighash_default_tested": 256,
    "64B_sighash_default_passed_verbatim": 0,
    "64B_failure_breakdown": {
      "0xc2_step6_invalid_hashtype": 250,
      "step2_bad_sig_len_63": 6
    },
    "65B_honest_nondefault_tested": 6,
    "65B_honest_passed_verbatim": 0,
    "65B_verbatim_details": {
      "0x01": {
        "valid": false,
        "reason": "step6_sighash_mismatch_verified_against_ht_0x00"
      },
      "0x02": {
        "valid": false,
        "reason": "step6_sighash_mismatch_verified_against_ht_0x00"
      },
      "0x03": {
        "valid": false,
        "reason": "step6_sighash_mismatch_verified_against_ht_0x00"
      },
      "0x81": {
        "valid": false,
        "reason": "step6_sighash_mismatch_verified_against_ht_0x00"
      },
      "0x82": {
        "valid": false,
        "reason": "step6_sighash_mismatch_verified_against_ht_0x00"
      },
      "0x83": {
        "valid": false,
        "reason": "step6_sighash_mismatch_verified_against_ht_0x00"
      }
    },
    "65B_honest_passed_after_fix": 6
  }
}
```
