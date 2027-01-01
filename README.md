<p align="center">
  <img src="assets/poster-1600x900.png" alt="Reverie Mode RM-AI-DET-004: Source-Conditioned Detection of Grounded AI Summaries" width="100%" />
</p>

<p align="center">
  <strong>Reverie Mode Technical Report <code>RM-AI-DET-004</code></strong><br />
  <a href="https://reveriemode.org/research/ai-detection/004-hidden-context-ai-detection"><strong>Research Page</strong></a> &middot;
  <a href="https://reveriemode.org/research/ai-detection/004-hidden-context-ai-detection/course"><strong>Interactive Course</strong></a> &middot;
  <a href="paper/main.pdf"><strong>Paper (PDF)</strong></a> &middot;
  <a href="docs/ARCHITECTURE.md"><strong>Code Docs</strong></a> &middot;
  <a href="docs/REPRODUCTION.md"><strong>Reproduction</strong></a> &middot;
  <a href="#citation"><strong>BibTeX</strong></a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-6E1423.svg" alt="License: MIT" /></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.10%2B-1C1113.svg" alt="Python 3.10+" /></a>
  <a href="https://reveriemode.org"><img src="https://img.shields.io/badge/Reverie%20Mode-reveriemode.org-100306.svg" alt="Reverie Mode" /></a>
</p>

---

## Overview

AI text benchmarks usually test short passages written cold from a one-line prompt. This study tests two different hidden-context workflows: logged provider thinking settings with traces unavailable to the detector, and exact human-source packets supplied during generation and scoring. On this constructed benchmark, source conditioning changes open scores and commercial classifications. These are descriptive score observations, not universal invariance, proven authorship, or evidence that source facts caused detector behavior.

> **New to AI text detection?** Read the plain-English overview and interactive course on [reveriemode.org/research/ai-detection/004-hidden-context-ai-detection](https://reveriemode.org/research/ai-detection/004-hidden-context-ai-detection).

---

## Key Findings

1. **Commercial labels did not change under the tested thinking-settings comparison (`Arm Z`).** Scaling server-stripped thinking up to a `31,075.0`-token commercial extended mean (`31,565.2` open mean, `66,894` commercial max) yields `0 of 1,045` misses on `Pangram 4.2` (exact one-sided 95% Clopper-Pearson upper bound `0.29%`) and `0 of 1,045` misses on `Sapling`, while within-prompt open `Qwen Binoculars` scores dip modestly (`-0.60 SD`, `z = -12.00`).
2. **Commercial detectors stay sensitive on grounded summaries while shifting phrase-heavy prose into `Mixed` (`Arm D`).** On `600` length-trimmed pre-2022 human summaries, `Pangram 4.2` flags `0 of 600` (`0.00%`, UB `0.50%`) and `Sapling` flags `1 of 600` (`0.17%`). Across `2,079` grounded AI summaries, `Pangram 4.2` keeps a top-level `AI Generated` or `AI Detected` headline on `1,958 of 2,079` (`94.18%`) and catches `2,068 of 2,079` (`99.47%`) under `AI-or-Mixed`, while shifting `472 of 2,079` (`22.70%`) into its internal three-way `Mixed` tier (`42.56%` `Mix+Hum` on `k = 1` wire news and `26.67%` on `4-to-6-source` legal summaries).
3. **Phrase overlap is associated with commercial `Mixed` shifts; open scores move with source conditioning.** The design does not distinguish factual surprise from vocabulary, entities, copied phrasing, discourse, or prompt packaging. Within-cluster fixed-effects regressions link `Pangram 4.2`'s three-way `Mixed` shift to 3-gram and 5-gram source phrase overlap (`r = 0.9108`, single-predictor FE `t = 10.33` and `t = 7.77`). By contrast, unconditioned factual token surprise collapses open zero-shot `Qwen` curvature (`0.7854` to `0.2670` AUROC) and `Qwen Binoculars` (`0.7803` to `0.2593` AUROC) below random chance even when all quotes are stripped (`NoQuote`, `t = -28.72`).
4. **Exact-packet conditioning recovers discrimination, but a punctuation baseline nearly matches it.** Conditioning `SC-Binoculars` on the full `k in {4, 5, 6}` input packet lifts AUROC from `0.2593` to `0.9707` on the `600` commercial pairs (`0.9785` across `749` three-domain pairs), catching `526 of 600` (`87.67%`, 95% CI `[83.8%, 91.8%]`) summaries at `30 of 600` (`5.00%`) five-fold out-of-fold citing-human false alarms. Under superset packet mismatch (`k = 1` summaries scored against full truncated packets retaining `26%` of legal source-1 tokens), legal AUROC drops to `0.4019`.

---

## Results at a Glance

<p align="center">
  <img src="assets/fig_hidden_context_headline.svg" alt="Pangram 4.2 three-way Mix+Hum shifts and SC-Detect partial-packet AUROC recovery" width="96%" />
</p>

Selected full-packet (`k in {4, 5, 6}`) Study 3 (`Arm S`) results across `600` commercial cluster pairs (`Multi-LexSum` + `Multi-News`) and `750` three-domain leave-one-domain-out (`LODO`) humans. Full Tables 1 to 8 appear in [`paper/main.pdf`](paper/main.pdf) and [`results/`](results/).

| Scorer & Condition (`N` pairs) | Matched AUROC | TPR @ 1% OOF | TPR @ 5% OOF | Uncalib. Cold FPR | 5-Fold OOF FPR | 3-Dom LODO FPR (`k/750`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5-Mark Punctuation (`-count`, `600`) | `0.9679` | `235 (39.2%)` | `509 (84.8%)` | `4 (0.7%)` | `26 (4.3%)` | `183 (24.4% / 20.3%)` |
| Tier 2 `Qwen` Curvature, uncond. (`600`) | `0.2670` | `1 (0.2%)` | `5 (0.8%)` | `31 (5.2%)` | `27 (4.5%)` | n/a |
| Tier 3 `Qwen Binoculars`, uncond. (`600`) | `0.2593` | `0 (0.0%)` | `1 (0.2%)` | `31 (5.2%)` | `30 (5.0%)` | n/a |
| Raw `SCDG`, true `D` (`600`) | `0.9291` | `2 (0.3%)` | `158 (26.3%)` | `598 (99.7%)` | `30 (5.0%)` | `147 (19.6% / 16.3%)` |
| `SC-Binoculars`, `D_wrong` (`120`) | `0.2376` | `0 (0.0%)` | `0 (0.0%)` | `0 (0.0%)` | `5 (4.2%)` | n/a |
| `SC-FastDetect` floored, true `D` (`600`) | `0.9401` | `298 (49.7%)` | `458 (76.3%)` | `31 (5.2%)` | `30 (5.0%)` | `80 (10.7% / 8.9%)` |
| **`SC-Binoculars`, true `D` (`600`)** | **`0.9707`** | **`420 (70.0%)`** | **`526 (87.7%)`** | `71 (11.8%)` | `30 (5.0%)` | `44 (5.9% / 4.9%)` |
| `SC-Binoculars` floored, true `D` (`600`) | `0.9444` | `342 (57.0%)` | `468 (78.0%)` | `50 (8.3%)` | `29 (4.8%)` | `43 (5.7% / 4.8%)` |

---

## Quickstart

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).

```bash
# 1. Install pinned environment
uv sync --extra dev

# 2. Run unit tests and lint
uv run pytest -q
uv run ruff check src scripts tests

# 3. Verify 841 formatted numeric tokens in the paper
uv run python scripts/audit_tex_numbers_004.py

# 4. Run the offline prose, packet, LCG, and conformal sanity check (~1s)
uv run python scripts/00_sanity.py
```

Raw `Multi-LexSum` court dockets contain third-party attorney and party contact strings. The release excludes raw text and row-level commercial responses. Source identifiers and hashes can verify packet construction against upstream data, but do not reconstruct the generation, joint source-attribution, row-level scoring, or fold-level calibration analyses. See [`docs/REPRODUCTION.md`](docs/REPRODUCTION.md) and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Repository Structure

```text
├── assets/                   # 1600x900 brand poster, headline figure SVG, and interactive JSON
├── configs/                  # Pre-specified study configs (kill_test.json, main_study.json)
├── docs/                     # Codebase architecture and full reproduction guide
├── paper/                    # LaTeX source (main.tex, references.bib, main.pdf, arXiv tarball)
├── results/                  # Locked aggregate JSONs, oof_folds_600.json, manifests, summaries
├── scripts/                  # Sanity check, table-number auditor, asset builder, LaTeX verifier
├── src/hidden_context/       # Core package (prose hygiene, packets, LCG/SC-Detect, statistics)
└── tests/                    # Pytest suite verifying math, OOF folds, table numbers, and firewall
```

---

## Citation

```bibtex
@misc{khan2026hiddencontext,
  title         = {Source-Conditioned Detection of Grounded AI Summaries: A Packet-Matched Evaluation with Citing-Human Calibration},
  author        = {Khan, Mohammed Sameer},
  year          = {2026},
  howpublished  = {Reverie Mode Technical Report RM-AI-DET-004},
  url           = {https://reveriemode.org/research/ai-detection/004-hidden-context-ai-detection}
}
```

## License

MIT License. See [`LICENSE`](LICENSE).
