# Verification and Evidence Limits

`RM-AI-DET-004` studies returned detector scores under logged thinking settings and exact source-packet conditioning. Its source-conditioned comparison is not a universal claim about hidden thinking, authorship, causal factual surprise, or detector superiority.

## 1. Offline checks

From this repository's root, with the existing pinned `uv` environment:

```bash
uv run --offline pytest -q
uv run --offline ruff check src scripts tests
uv run --offline python scripts/audit_tex_numbers_004.py
uv run --offline python scripts/00_sanity.py
```

These commands spend no money and make no commercial detector calls. If this environment is absent, `uv sync --extra dev` installs dependencies first; installation may require public package downloads. No detector credentials are required for aggregate checks.

- `pytest` checks prose normalization, bounded packet construction, `LCG`/`SCDG`/`SC-Detect` formulas, conformal quantile choices, exact zero-event bounds, fold assignments, and artifact hygiene.
- `audit_tex_numbers_004.py` issues 841 formatted-number assertions across all 9 tabular blocks against `results/main/main_analysis_results.json` and `results/kill_test/report.json`. The three additional assertions explicitly distinguish `SC-Binoculars` AUROC 0.9707, punctuation AUROC 0.9679, and their unvalidated 0.0028 difference.
- `00_sanity.py` checks selected math, packet, and calibration behavior against retained aggregates.

These checks prove consistency of the supplied formulas and aggregate release; they do not validate raw generation or prove an empirical premise. A model registry or frozen score is not a calibrated authorship probability.

## 2. Retained evidence and missing inputs

| Artifact | What it can support | What it cannot regenerate alone |
|---|---|---|
| `results/main/main_analysis_results.json` and table summary | Reported aggregate counts, AUROCs, operating points, intervals, contrasts | Raw text scoring or new paired cluster comparisons |
| `results/oof_folds_600.json` | Check of the deterministic final OOF fold assignment for the 600 commercial-domain source clusters | Independent, untouched selection of the method or realized per-fold scores |
| `results/manifests/gate2_clusters_750_manifest.json` | Packet identity, source/domain metadata, human-summary SHA-256 values | Missing raw generator run, prompt-response linkage, or commercial log reconstruction |
| `results/manifests/gate3_lock_manifest.json` | Frozen scorer/registry locking | Proof about hidden commercial model internals |
| `results/main/plain_check_raw_recomputation.json` and `stage3_t4_parity_report.json` | Specific stored aggregate recomputations and CPU/T4 parity checks | Full raw-score export or generation reproduction |
| `src/hidden_context/metrics.py` | Formula-level definition of final scores | New scores without the required row observations/logprobs |

This release excludes raw generated/human text, exact source packets, reasoning traces, raw reasoning telemetry, complete commercial calls and row score distributions, per-row local scoring outputs, fold-specific realizations, and the complete generation-to-statistics runner. Human identifiers/cluster IDs and source hashes remain, but those do not reconstruct missing responses.

The supplied aggregates cannot currently generate the requested prompt-cluster-uncertainty comparison of `0.9707` versus `0.9679` AUROC, all domain-and-fold threshold/realized FPR/PR tables, additional joint source-token comparisons, or revised marginal-reasoning estimates. Those analyses are pending, not zero or unsupported negative findings. A lawful restoration must carry the full paired source/target records, source/prompt cluster, generator arm, fold, and model outputs, and its results must be recomputed. Retained aggregates cannot be used as invented substitutes.

The final OOF fold IDs are reproducible from cluster manifests. However, they do not undo prior method development and repair using the same overall conditions. News LODO FPR of `9.33%` against a nominal 5% target is failed calibration transfer at the reported operating point, not generalized safety. The three-fold `AUROC 0.9679` versus `0.9707` comparison has no reported paired, cluster-resampled uncertainty interval. The five-mark punctuation baseline nearly matches the source-conditioned scorer on pooled AUROC and wins the reported Multi-News comparison (`0.9932` versus `0.9723`), while `EditLens` retains substantial unconditioned style information (`0.8877` on the full-packet grounded slice). These are construction-specific results, not evidence of universal method dominance.

The raw corpora and source packets are excluded for upstream license and privacy reasons, including third-party contact strings in court dockets. Lawful public source access does not itself authorize redistribution of every observation or derivative.

## 3. What a full reconstruction still requires

With lawful source access, a new run would need to reconstruct the `750` packet clusters from `Multi-LexSum`, `Multi-News`, and `Multi-XScience`, verify source and target hashes, execute the complete generation and scoring pipelines, retain paired generator and detector observations, and resample all target arms of a source cluster together.

Necessary comparisons absent from this verification-only correction include matched source-conditioned versus prompt-conditioned/retrieval-conditioned detectors; source and response token overlap, copied spans, entities, numbers, and semantic overlap; controlled factual versus style interventions; inference-cost controls; intended versus realized thinking within the same provider model; matched-style and natural-style human summaries; and fully untouched external validation. None is claimed as completed here.

The supplied scoring reference remains:

- Bounded packets, at most 6,000 Qwen tokens, verified using `hidden_context.prose.build_source_packet_004` and the frozen tokenizer identified by the manifest.
- Two commercial classifiers, `Pangram 4.2` and `Sapling 20261210`; no new calls to either are made by these checks.
- `Qwen/Qwen2.5-1.5B-Instruct` observer and `Qwen/Qwen3-4B-Instruct-2507` performer for `SC-Detect` with 32,768-token windows.
- Deterministic final OOF fold IDs from `results/oof_folds_600.json`, alongside leave-one-domain-out analyses in the aggregate release.

This is a description of the study, not a falsely claimed one-command full rerun.

## 4. Assets and PDF

```bash
uv run --offline python scripts/make_assets.py
tectonic --keep-logs --keep-intermediates main.tex
pdftotext -layout main.pdf main.txt
```

Run Tectonic from `paper/`. If its dependency cache is empty, it may fetch public font packages. `pdftotext` comes from Poppler. `verify_and_package_gate6_004.py` is the repository's separate PDF/archive gate; it checks the historical 17-page, zero-overfull-box layout and bundles an arXiv archive, so it is not a substitute for visual inspection after manuscript changes. No archive is published by these commands.

Before any venue submission, finalize the AI-assistance disclosure to match that venue's authorship policy. The revision records assistance with language editing and offline analysis code; that does not make any tool an author or replace responsibility for scientific review.
