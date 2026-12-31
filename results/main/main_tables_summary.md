# Paper 004 Main Study Statistical Summary (`N = 4,685` Commercial + `1,045` Local + `80` White-Box)

**Generated (UTC):** `2026-12-31T11:35:02Z`

## 1. Study 1 (`Arm Z`): Internal Thinking Sweep Across All 5 Tiers & Paired TOST (`+/- 3.0 pp`)

| Thinking Tier | `N` (Comm / Open) | Mean Think Toks | Tier 1 `-LogRank` AUROC | Tier 2 `FastDetect` AUROC | Tier 3 `Binoculars` AUROC | `Pangram 4.2` Strict Miss (%) | `Sapling` FNR (%) | `EditLens` FNR (%) | `ModernBERT` FNR (%) |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| `thinking_off` | `300 / 300` | `2119.2` | `0.3354` | `0.9927` | `0.9770` | `0.00%` | `0.00%` | `15.00%` | `89.33%` |
| `thinking_low` | `180 / 300` | `1320.3` | `0.3345` | `0.9909` | `0.9756` | `0.00%` | `0.00%` | `12.00%` | `88.00%` |
| `thinking_medium` | `180 / 300` | `2092.9` | `0.3291` | `0.9894` | `0.9747` | `0.00%` | `0.00%` | `14.67%` | `88.33%` |
| `thinking_high` | `300 / 300` | `3455.2` | `0.3163` | `0.9909` | `0.9738` | `0.00%` | `0.00%` | `18.00%` | `86.67%` |
| `thinking_extended` | `85 / 180` | `31565.2` | `0.2851` | `0.9894` | `0.9570` | `0.00%` | `0.00%` | `18.33%` | `95.00%` |

- **Paired TOST (`High vs. Off`, `N = 300` pairs, `90%` CI vs `[-3.0, +3.0]` pp):**
  - `Pangram 4.2` strict miss delta = `+0.00 pp` (`90%` CI `[0.0, 0.0]`, equivalent = `True`).
  - `Pangram 4.2` `1 - fraction_ai` delta = `-0.00 pp` (`90%` CI `[-3e-06, 0.0]`, equivalent = `True`).
  - `Sapling 20261210` FNR delta = `+0.00 pp` (`90%` CI `[0.0, 0.0]`, equivalent = `True`).
  - `Sapling 20261210` `1 - score` delta = `+0.03 pp` (`90%` CI `[-0.0546, 0.129468]`, equivalent = `True`).

## 2. Study 2 (`Arm D`): Source-Grounded Synthesis Across `Multi-LexSum` and `Multi-News` (`3,500` Commercial Texts)

| Condition | `N` | 5-Gram Overlap (%) | Proxy `LCG` (nats/tok) | `Pangram` Strict Miss / Non-AI (%) | `Pangram` `AI-Assist` (`Mixed`, %) | `Pangram` Mean `fraction_ai` | `Sapling` `<0.5` (%) | `Sapling` Mean `score` | `EditLens` / `ModernBERT` | Tier 1 / Tier 2 / Tier 3 AUROC |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| `cold_k0` | `600` | `2.46%` | `+0.2208` | `0.17%` | `0.17%` | `0.9981` | `0.17%` | `0.9880` | `0.9760 / 0.4383` | `0.5002 / 0.7854 / 0.7803` |
| `grounded_k1` | `390` | `8.22%` | `+0.8806` | `25.38%` | `23.85%` | `0.8266` | `3.08%` | `0.9280` | `0.8686 / 0.3457` | `0.3911 / 0.3658 / 0.3555` |
| `grounded_k3` | `390` | `8.18%` | `+1.0727` | `30.00%` | `29.74%` | `0.8106` | `2.82%` | `0.9341` | `0.8923 / 0.3040` | `0.3726 / 0.2807 / 0.2710` |
| `grounded_k46` | `600` | `8.52%` | `+1.2487` | `23.50%` | `23.00%` | `0.8312` | `2.17%` | `0.9384` | `0.8877 / 0.2942` | `0.3830 / 0.2670 / 0.2593` |
| `agentic3_k46` | `349` | `8.80%` | `+1.1732` | `26.07%` | `25.79%` | `0.8238` | `3.15%` | `0.9317` | `0.8597 / 0.2948` | `0.4057 / 0.3406 / 0.3337` |
| `noquote_k6` | `350` | `4.18%` | `+1.0720` | `10.00%` | `10.00%` | `0.9295` | `0.00%` | `0.9796` | `0.9403 / 0.3394` | `0.2906 / 0.2096 / 0.1951` |
| `human_cited` | `600` | `11.65%` | `+0.5670` | Strict-AI FPR: `0.00%` | `0.00%` | `0.0000` | FPR(>=0.5): `0.17%` | `0.0198` | FPR@5%Cold: `5.17% / 5.50%` | FPR@5%Cold: `3.33% / 5.17% / 5.17%` |

## 3. Study 3 (`Arm S`): `SC-Detect` Context Restoration & Citing-Human Calibration (`N = 600` OOF + `N = 750` 3-Domain `LODO`)

| Diagnostic Scorer | `AUROC` (`95%` CI) | `TPR @ 1%` OOF Cond. FPR | `TPR @ 5%` OOF Cond. FPR | `Human-Cited` FPR @ 5% Cold Thresh | `Human-Cited` FPR @ 5% OOF Cond. | 3-Domain `LODO` FPR (`N = 750`) |
| :- | -: | -: | -: | -: | -: | -: |
| `five_mark_punct_baseline` | `0.9679` (`[0.958999, 0.975732]`) | `39.17%` | `84.83%` | `0.67%` | `4.33%` | n/a |
| `tier1_logrank_uncond` | `0.3830` (`[0.35856, 0.406861]`) | `0.00%` | `0.00%` | `3.33%` | `5.00%` | n/a |
| `tier2_fastdetect_uncond` | `0.2670` (`[0.239768, 0.2928]`) | `0.17%` | `0.83%` | `5.17%` | `4.50%` | n/a |
| `tier3_binoculars_uncond` | `0.2593` (`[0.232999, 0.285603]`) | `0.00%` | `0.17%` | `5.17%` | `5.00%` | n/a |
| `scdg_true_d` | `0.9291` (`[0.911142, 0.945651]`) | `0.33%` | `26.33%` | `99.67%` | `5.00%` | `19.60%` |
| `sc_fastdetect_unfloored_true_d` | `0.9359` (`[0.922456, 0.948329]`) | `48.83%` | `74.33%` | `7.00%` | `5.00%` | `11.60%` |
| `sc_fastdetect_floored_wrong_d` | `0.2414` (`[0.189583, 0.294898]`) | `0.00%` | `0.00%` | `0.00%` | `3.33%` | n/a |
| `sc_binoculars_wrong_d` | `0.2376` (`[0.185347, 0.291148]`) | `0.00%` | `0.00%` | `0.00%` | `4.17%` | n/a |
| `sc_fastdetect_floored_true_d` | `0.9401` (`[0.927146, 0.951924]`) | `49.67%` | `76.33%` | `5.17%` | `5.00%` | `10.67%` |
| `sc_binoculars_true_d` | `0.9707` (`[0.961862, 0.978731]`) | `70.00%` | `87.67%` | `11.83%` | `5.00%` | `5.87%` |
| `sc_binoculars_floored_true_d` | `0.9444` (`[0.931358, 0.956286]`) | `57.00%` | `78.00%` | `8.33%` | `4.83%` | `5.73%` |
