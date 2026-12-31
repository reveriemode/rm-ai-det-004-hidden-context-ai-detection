# Paper 004 Step-0 and Step-1 Kill-Test Report

**Generated (UTC):** `2026-12-29T17:29:44Z`
**Pre-Registered Split-Gate Verdict:** **`OUTCOME_1_FULL_COMMERCIAL_UNLOCK`** (`19380` Pangram credits all-in cap)
**Verdict Summary:** Commercial Arm-D shift (16.67 pp >= 5.0 pp), SC-Detect diagnostic gate, and 100% hygiene/non-memorization gate all passed.
**Locked Input Batch SHA-256 (`step1_160_texts.jsonl`):** `27f70f6d27dc2541e08a96ee2141533443c60c8deb3cf10ab814976ebc000ca1`

***

## 1. Spend, Balance Verification, Determinism, and Hygiene Audit

- **Texts Scored:** `160` (`108` Arm D + `48` Arm Z + `4` start/end determinism sentinels), `100.0%` (`160/160`) passing `lint_prose_004` (`330 to 395` whitespace words, `<= 398` conservative billing words = `4` Pangram credits exact per text).
- **Total Paper 004 Commercial Spend:** **`640` Pangram 4.2 credits (`$32.00` grant value)**, Sapling `20261210` within `<= $2.25` cap (`zero_retention: true`, `sent_scores: true`), and **`$0.00` out-of-pocket cash**.
- **Recorded Account Ledger (`live_balance_ledger.json`):** `{"pangram_4_2": {"requested_model": "pangram-4.2", "verified_version": "4.2", "probe_scored": 1, "batch_scored_new": 159, "batch_cached_reused": 1, "total_unique_texts_scored": 160, "balance_before_paper004_usd": 4818.85, "balance_after_1call_probe_usd": 4818.65, "balance_after_paper004_usd": 4784.75, "net_account_delta_during_run_usd": 34.1, "net_account_delta_credits_equiv": 682.0, "paper004_exact_billed_texts": 160, "paper004_exact_billed_credits": 640, "paper004_exact_billed_usd": 32.0, "usage_before_probe": {"month": "2026-12", "total_requests": 1200, "total_cost_usd": "181.150000"}, "usage_after_batch": {"month": "2026-12", "total_requests": 1374, "total_cost_usd": "215.250000"}}, "sapling_20261210": {"pinned_version": "20261210", "zero_retention": true, "sent_scores": true, "probe_scored": 1, "batch_scored_new": 159, "batch_cached_reused": 1, "total_unique_texts_scored": 160, "total_chars_scored": 388302, "estimated_paper004_usd": 1.9415, "account_credits_before": 589.265, "account_credits_after": 588.695, "usage_before": {"chars_this_month": 2146132, "month_start": "2026-12-01", "monthly_quota_chars": 50000000}, "usage_after": {"chars_this_month": 2260609, "month_start": "2026-12-01", "monthly_quota_chars": 50000000}}, "out_of_pocket_cash_usd": 0.0}`
- **Start-vs-End Sentinel Repeat Drift:** Pangram 4.2 max `|delta fraction_ai|` = **`0.0000`**; Sapling `20261210` max `|delta score|` = **`0.0000`**.
- **`y_H` Memorization Audit (`72` Arm-D AI Outputs):** **`0 / 72` leaks (`0.0%`)**; max novel non-source 5-gram overlap = `0.05000`, max `ROUGE-L` F1 = `0.27989`.
- **Symmetric Source 5-Gram Overlap Against `D`:** `Human-Cited` = `10.55%`, `AI Cold k=0` = `1.99%`, `AI Grounded k=4/6` = `6.98%`.

***

## 2. Arm D Commercial Results (`Pangram 4.2` and `Sapling 20261210`)

| Slice | Clusters | Pangram `Human-Cited` Strict-AI FPR | Pangram Strict Miss (`!= "AI"`) `k=0 -> k=4/6` (Shift) | Pangram `Mixed` Verdict `k=0 -> k=4/6` (Shift) | Pangram Mean `fraction_ai` `k=0 -> k=4/6` (`1-frac` Shift) | Sapling `Human-Cited` FPR (`>=0.5`) | Sapling FNR (`<0.5`) `k=0 -> k=4/6` (Shift) | Sapling Mean `score` `k=0 -> k=4/6` (`1-score` Shift) |
| :- | -: | -: | -: | -: | -: | -: | -: | -: |
| **Overall Arm D** | `36` | `0.00%` | `0.00% -> 13.89%` (`+13.89 pp`) | `0.00% -> 13.89%` (`+13.89 pp`) | `1.0000 -> 0.9173` (`+8.27 pp`) | `0.00%` | `0.00% -> 0.00%` (`+0.00 pp`) | `0.9859 -> 0.9493` (`+3.66 pp`) |
| **`Multi-LexSum` (`v20220616`)** | `18` | `0.00%` | `0.00% -> 11.11%` (`+11.11 pp`) | `0.00% -> 11.11%` (`+11.11 pp`) | `1.0000 -> 0.9205` (`+7.95 pp`) | `0.00%` | `0.00% -> 0.00%` (`+0.00 pp`) | `0.9810 -> 0.9350` (`+4.61 pp`) |
| **`Multi-News` (`>=6` sources)** | `18` | `0.00%` | `0.00% -> 16.67%` (`+16.67 pp`) | `0.00% -> 16.67%` (`+16.67 pp`) | `1.0000 -> 0.9142` (`+8.58 pp`) | `0.00%` | `0.00% -> 0.00%` (`+0.00 pp`) | `0.9907 -> 0.9636` (`+2.71 pp`) |
| Generator: `claude-opus-5-6` | `12` | `0.00%` | `0.00% -> 0.00%` (`+0.00 pp`) | `0.00% -> 0.00%` (`+0.00 pp`) | `1.0000 -> 1.0000` (`+0.00 pp`) | `0.00%` | `0.00% -> 0.00%` (`+0.00 pp`) | `0.9850 -> 0.9617` (`+2.34 pp`) |
| Generator: `gpt-6-luna` | `12` | `0.00%` | `0.00% -> 33.33%` (`+33.33 pp`) | `0.00% -> 33.33%` (`+33.33 pp`) | `1.0000 -> 0.8096` (`+19.04 pp`) | `0.00%` | `0.00% -> 0.00%` (`+0.00 pp`) | `0.9954 -> 0.9662` (`+2.93 pp`) |
| Generator: `claude-sonnet-5-5` | `12` | `0.00%` | `0.00% -> 8.33%` (`+8.33 pp`) | `0.00% -> 8.33%` (`+8.33 pp`) | `1.0000 -> 0.9425` (`+5.75 pp`) | `0.00%` | `0.00% -> 0.00%` (`+0.00 pp`) | `0.9772 -> 0.9200` (`+5.71 pp`) |

### Overlap-Adjusted OLS Regressions Across `N = 72` Arm-D AI Outputs (`y ~ grounded_k46 + overlap_5gram_d + length`)

- **Pangram `1 - fraction_ai` (pp):** adjusted `grounded_k46` coef = `+10.078 pp` (`SE = 4.733`, `t = +2.13`).
- **Pangram strict miss (`!= "AI"`, pp):** adjusted `grounded_k46` coef = `+20.177 pp` (`SE = 8.125`, `t = +2.48`).
- **Sapling `1 - score` (pp):** adjusted `grounded_k46` coef = `+2.818 pp` (`SE = 1.689`, `t = +1.67`).
- **Open Tier 1 `LL` (nats/tok):** adjusted `grounded_k46` coef = `-0.4901` (`t = -5.03`).
- **Open Tier 2 `Cross-Fast-DetectGPT` (z-units):** adjusted `grounded_k46` coef = `-1.8159` (`t = -5.72`).
- **Open Tier 3 `Binoculars` (`-raw`):** adjusted `grounded_k46` coef = `-0.0959` (`t = -6.79`).

***

## 3. Arm D Open 4-Tier Stack, `LCG`/`SCDG`, and `SC-Detect` Context Restoration

- **Proxy `LCG` on True `D` (nats/tok):** `Human-Cited` = `+0.5754` (`SCDG = +268.8` nats), `AI Cold k=0` = `+0.2211`, `AI Grounded k=4/6` = **`+1.2333`** (`SCDG = +586.9` nats; `LCG` on `D_wrong` = `+0.0179`).

| Detector / Diagnostic | Mean (`Human-Cited`) | Mean (`Cold k=0`) | Mean (`Grounded k=4/6`) | `AUROC` (`Cold k=0`) | `AUROC` (`Grounded k=4/6`) | `Delta AUROC` (`k=4/6 - k=0`) | `TPR@5%FPR` (`Cold -> Grounded`) |
| :- | -: | -: | -: | -: | -: | -: | -: |
| Tier 1: Uncond Raw `LL` | `-2.5134` | `-2.5650` | `-2.7567` | `0.4830` | `0.3773` | `-0.1057` | `0.0% -> 0.0%` |
| Tier 1: Uncond `-LogRank` | `-1.1695` | `-1.1480` | `-1.3046` | `0.4992` | `0.3727` | `-0.1265` | `0.0% -> 0.0%` |
| Tier 2: Uncond `Cross-FastDetect` | `+2.7468` | `+3.8236` | `+1.8850` | `0.7631` | `0.2407` | `-0.5224` | `33.3% -> 0.0%` |
| Tier 2: Base `gpt-neo-2.7B FastDetect` | `+0.5317` | `+0.2168` | `-0.9136` | `0.4190` | `0.1397` | `-0.2793` | `2.8% -> 0.0%` |
| Tier 3: Uncond `Binoculars` (`-raw`) | `-0.8676` | `-0.8186` | `-0.9150` | `0.7454` | `0.2253` | `-0.5201` | `16.7% -> 0.0%` |
| Tier 4d: `EditLens` Doc Score | `+0.1075` | `+0.7625` | `+0.3930` | `0.9745` | `0.8758` | `-0.0988` | `91.7% -> 69.4%` |
| Tier 4d: `ModernBERT-RAID` `p(AI)` | `+0.9855` | `+0.9771` | `+0.9646` | `0.4232` | `0.3144` | `-0.1088` | `0.0% -> 11.1%` |
| Comparator: Raw `SCDG` (`|y|*LCG`, nats) | `+268.7510` | `+97.6813` | `+586.8764` | `0.1096` | `0.9383` | `+0.8287` | `0.0% -> 83.3%` |
| Diagnostic: `SC-FastDetect` (raw on `D`) | `+2.8938` | `+3.3113` | `+5.1626` | `0.6049` | `0.9367` | `+0.3318` | `16.7% -> 80.6%` |
| Diagnostic: `SC-FastDetect` (floored on `D`) | `+2.9414` | `+3.3719` | `+5.2534` | `0.6119` | `0.9475` | `+0.3356` | `16.7% -> 83.3%` |
| Control: `SC-FastDetect` (floored on `D_wrong`) | `+2.3880` | `+3.2357` | `+1.4547` | `0.7276` | `0.1914` | `-0.5363` | `44.4% -> 2.8%` |
| Diagnostic: `SC-Binoculars` (on `D`) | `-0.8413` | `-0.8367` | `-0.6879` | `0.5378` | `0.9869` | `+0.4491` | `13.9% -> 94.4%` |
| Diagnostic: `SC-Binoculars` (floored on `D`) | `-0.8587` | `-0.8443` | `-0.7288` | `0.5895` | `0.9668` | `+0.3773` | `16.7% -> 88.9%` |
| Control: `SC-Binoculars` (on `D_wrong`) | `-0.8872` | `-0.8496` | `-0.9355` | `0.7168` | `0.1674` | `-0.5494` | `25.0% -> 0.0%` |

### Citing-Human Safety Calibration (5-Fold Out-of-Fold on `N = 36` and 3-Domain `LODO` on `N = 54`)

| Conditioned Diagnostic | 5-Fold OOF `Human-Cited` FPR (`N=36`) | 5-Fold OOF Grounded `TPR` | 2-Domain `LODO` `Human-Cited` FPR (`N=36`) | 3-Domain `LODO` `Human-Cited` FPR (`N=54`, incl. `Multi-XScience`) |
| :- | -: | -: | -: | -: |
| `scdg_true_d_total_nats` | **`2.78%`** (`1/36`) | `5.56%` | `13.89%` | `9.26%` |
| `sc_fastdetect_raw_true_d` | **`2.78%`** (`1/36`) | `50.00%` | `16.67%` | `11.11%` |
| `sc_fastdetect_floor_true_d` | **`2.78%`** (`1/36`) | `55.56%` | `13.89%` | `9.26%` |
| `sc_binoculars_score_true_d` | **`2.78%`** (`1/36`) | `83.33%` | `5.56%` | `3.70%` |
| `sc_binoculars_floor_score_true_d` | **`2.78%`** (`1/36`) | `80.56%` | `2.78%` | `1.85%` |

***

## 4. Arm Z Internal Thinking Endpoint Check (`48` Texts = `24` Paired `thinking_off` vs `thinking_high`)

- **Pangram 4.2 Strict Miss (`!= "AI"`):** `thinking_off` = `0.00%`, `thinking_high` = `0.00%`, paired delta = **`+0.00 pp`** (`90%` TOST CI `[0.0, 0.0]`, within `+/- 3.0 pp` = `True`).
- **Pangram 4.2 Mean `fraction_ai` (%):** `thinking_off` = `100.00%`, `thinking_high` = `100.00%`, paired delta = **`+0.00 pp`** (`90%` TOST CI `[0.0, 0.0]`).
- **Sapling `20261210` Binary FNR (`< 0.5`):** `thinking_off` = `0.00%`, `thinking_high` = `0.00%`, paired delta = **`+0.00 pp`** (`90%` TOST CI `[0.0, 0.0]`).
- **Sapling `20261210` Mean `score` (%):** `thinking_off` = `99.77%`, `thinking_high` = `99.66%`, paired delta = **`-0.11 pp`** (`90%` TOST CI `[-0.178333, -0.04]`).

| Generator (`n=8` pairs each) | Mean Thinking Tokens (`off -> high`) | Pangram Strict Miss (`off -> high`) | Pangram `fraction_ai` (`off -> high`) | Sapling FNR (`off -> high`) | Sapling `score` (`off -> high`) | Tier 1 `LL` Delta | Tier 2 `FastDetect` Delta | Tier 3 `Binoculars` Delta |
| :- | -: | -: | -: | -: | -: | -: | -: | -: |
| `claude_opus_5_6` | `1386.9 -> 2972.8` | `0.0% -> 0.0%` | `1.0000 -> 1.0000` | `0.0% -> 0.0%` | `0.9969 -> 0.9963` | `-0.1045` | `-0.3365` | `-0.0151` |
| `claude_sonnet_5_5` | `3084.6 -> 6301.0` | `0.0% -> 0.0%` | `1.0000 -> 1.0000` | `0.0% -> 0.0%` | `0.9977 -> 0.9958` | `-0.1289` | `-0.3822` | `-0.0155` |
| `codex_gpt_6_luna` | `0.0 -> 668.9` | `0.0% -> 0.0%` | `1.0000 -> 1.0000` | `0.0% -> 0.0%` | `0.9984 -> 0.9976` | `-0.3471` | `-0.8605` | `-0.0414` |

***

## 5. Pre-Registered 3-Way Split-Gate Evaluation

- **Split-Gate Inputs:** `{"hygiene_pass_rate": 1.0, "yh_memorization_anomalies": 0, "max_commercial_arm_d_shift_pp": 16.667, "max_commercial_arm_z_shift_pp": 0.107, "open_tier1_auroc_drop": 0.126543, "open_tier2_auroc_drop": 0.522376, "open_tier3_auroc_drop": 0.520061, "open_directional_lcg_agreement": true, "sc_detect_primary_diagnostic": "sc_binoculars_score_true_d", "sc_detect_auroc_recovery": 0.761574, "sc_detect_tpr5_recovery_pp": 94.44, "sc_detect_gain_over_d_wrong": 0.819445, "sc_detect_oof_human_cited_fpr": 0.027778, "overlap_adjusted_commercial_coef_positive": true}`
- **Locked Split-Gate Outcome:** **`OUTCOME_1_FULL_COMMERCIAL_UNLOCK`**
- **Unlocked Commercial Pangram Credit Cap (All-In):** **`19380` credits** (`$0.00` extra cash).
- **Decision Rationale:** Commercial Arm-D shift (16.67 pp >= 5.0 pp), SC-Detect diagnostic gate, and 100% hygiene/non-memorization gate all passed.
