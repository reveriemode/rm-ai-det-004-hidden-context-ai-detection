# Codebase Architecture

Engineering reference for `hidden_context` (`RM-AI-DET-004`). For full methodology and empirical tables, see [`paper/main.pdf`](../paper/main.pdf). For a zero-background conceptual guide, visit [reveriemode.org/research/ai-detection/004-hidden-context-ai-detection/course](https://reveriemode.org/research/ai-detection/004-hidden-context-ai-detection/course).

---

## 1. Package Map (`src/hidden_context/`)

| Module | Responsibility | Key Entry Points |
| :--- | :--- | :--- |
| `prose.py` | Symmetric dataset artifact normalizer, 330-to-395-word / 4-credit prose linter, source deduplication, proportional bounded source packet builder (`<= 6,000` tokens), 3-gram/5-gram overlap, longest contiguous span, ROUGE-L F1, and `y_H` memorization check. | `normalize_prose_004`, `lint_prose_004`, `LintReport`, `clean_source_document_004`, `deduplicate_sources_004`, `build_source_packet_004`, `compute_source_overlap_004`, `compute_yh_memorization_004` |
| `metrics.py` | Document-level `LCG` / `SCDG` identities, analytical single-model and two-model `Fast-DetectGPT` conditional curvature, negated `Binoculars` ratio, entropy-floored `SC-FastDetect` (`tau_H = 0.25` nats, `sigma_min^2 = 0.05`) and `SC-Binoculars`, exact one-sided Clopper-Pearson upper bounds, Paired TOST checks, deterministic 5-fold OOF assignment, and split-conformal quantile thresholds. | `compute_joint_context_metrics_np`, `single_model_fastdetect_np`, `compute_lcg_scdg`, `clopper_pearson_upper_bound`, `conformal_quantile_threshold`, `assign_oof_folds`, `paired_tost_check`, `safe_auroc` |

---

## 2. Core Mathematical Contracts (Appendix A of `paper/main.pdf`)

1. **Per-token Latent Conditioning Gap (`LCG`) and `SCDG` equivalence:**
   For passage $y$ of length $|y|$ scored under frozen model $M$ with and without context $C$,
   $$\mathrm{LCG}_M(y; x, c) = \frac{1}{|y|}\big[\log M(y \mid x, c) - \log M(y \mid x)\big] \quad (\text{nats/token}),$$
   and when `SCDG` is measured in bits, $\mathrm{LCG}_M(y; x, D) = \mathrm{SCDG}_M(y; x, D)\ln 2 / |y|$.
2. **Entropy-floored `SC-FastDetect` vs. `SC-Binoculars`:**
   - `SC-FastDetect` masks on active observer tokens $H_t^{(1)}(C) \ge \tau_H$ (`0.25` nats) and clamps per-token cross-variance at $\sigma_{\min}^2 = 0.05$ to stop copied names, dates, and case numbers from inflating curvature denominators.
   - `SC-Binoculars` negates performer-to-cross-perplexity so higher values always indicate AI prose, and its entropy-floored variant masks on active performer tokens $H_t^{(2)}(C) \ge \tau_H$.
3. **Like-for-like uncalibrated cold cutoffs:**
   Uncalibrated cold-threshold FPRs evaluate floored conditioned scores against the `571`st sorted score (`ceil(601 * 0.95)`) of the corresponding floored unconditioned human distribution across all `600` commercial human summaries.

---

## 3. Data Privacy Firewall & Artifact Layout (`results/`)

`Multi-LexSum` federal civil-rights dockets contain unredacted third-party attorney and party contact strings. To respect upstream dataset licenses and keep third-party personal data out of Git history, raw corpora, source packets (`*.jsonl`), and raw commercial API JSON dumps are excluded by `.gitignore`. Researchers rebuild packets deterministically from public Hugging Face archives using the cluster IDs and SHA-256 checksums in `results/manifests/`.

- `configs/kill_test.json` and `configs/main_study.json`: Frozen study grids, model versions, statistical thresholds, and SHA-256 input manifests.
- `results/oof_folds_600.json`: Deterministic 5-fold domain-and-overlap-stratified OOF fold assignments across all `600` commercial clusters (verified by `tests/test_core.py`).
- `results/manifests/gate2_clusters_750_manifest.json`: Cluster IDs, source counts, packet token counts, overlap quintiles, and SHA-256 checksums across all `750` clusters (`300` `Multi-LexSum`, `300` `Multi-News`, `150` `Multi-XScience`).
- `results/manifests/gate3_lock_manifest.json`: Realized generator mapping, memorization audit (`0/3,498` leaks), offline dry-run verification, and locked input JSONL SHA-256 digests.
- `results/main/main_analysis_results.json`: Locked main study statistical analysis output powering Tables 1 to 8 and Figures 2 to 3.
- `results/main/plain_check_raw_recomputation.json`: Independent recomputation audit verifying headline counts, three-readout Pangram splits, Clopper-Pearson upper bounds, and 3-domain `SC-Detect` AUROCs.
- `results/main/main_tables_summary.md`: Compact markdown mirror of headline Study 1, Study 2, and Study 3 tables.
- `results/main/stage3_t4_parity_report.json`: CPU vs. Tesla T4 parity verification (`r >= 0.99926` across all reported metrics, `r = 0.99990` on `SC-Binoculars`).
- `results/kill_test/report.md` and `results/kill_test/report.json`: Retired disjoint `160`-passage feasibility pre-study report.
