#!/usr/bin/env python3
"""Fast $0.00 local sanity verification of RM-AI-DET-004 math, prose lint, and locked manifests."""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from hidden_context import (
    LN2,
    build_source_packet_004,
    clopper_pearson_upper_bound,
    compute_joint_context_metrics_np,
    compute_lcg_scdg,
    compute_source_overlap_004,
    compute_yh_memorization_004,
    conformal_quantile_threshold,
    deduplicate_sources_004,
    lint_prose_004,
    normalize_prose_004,
)

ROOT = pathlib.Path(__file__).resolve().parent.parent


class _WhitespaceTokenizer:
    """Deterministic lightweight tokenizer for offline packet-budget verification."""

    def encode(self, text: str, add_special_tokens: bool = False) -> list[int]:
        _ = add_special_tokens
        return [idx for idx, _ in enumerate(text.split())]

    def decode(self, ids: list[int], skip_special_tokens: bool = True) -> str:
        _ = skip_special_tokens
        return " ".join(f"tok{i}" for i in ids)


def main() -> int:
    # 1. Verify symmetric prose normalization & 4-credit lint band
    base_sent = (
        "In 2016, civil rights plaintiffs filed an action in federal district court under 42 U.S.C. "
        "\u00a7 1983 challenging municipal detention fees\u2014arguing that wealth-based bail schedules "
        "violated constitutional due process protections."
    )
    raw_doc = (
        "\u2013 "
        + " ".join([base_sent] * 14)
        + "\n\n"
        + " ".join(
            [
                ("The district judge reviewed four evidentiary filings and entered a consent decree "
                "requiring individualized hearings within forty-eight hours of arrest.")
            ]
            * 6
        )
        + " (Read more about the settlement at CourtNews.com.)"
    )
    norm = normalize_prose_004(raw_doc, domain="multi_news", trim_to_band=True, allow_sentence_trim=True)
    rep = lint_prose_004(norm)
    assert rep.ok, f"Prose lint failed: {rep}"
    assert rep.pangram_credits == 4, f"Expected 4 credits, got {rep.pangram_credits}"

    # 2. Verify bounded packet builder and lexical overlap/memorization check
    fake_sources = [
        f"Article {i}: "
        + " ".join([f"Distinct report {i} covering the 2016 federal consent decree hearing."] * 90)
        for i in range(1, 8)
    ]
    clean_s = deduplicate_sources_004(fake_sources, "multi_news")
    pkt = build_source_packet_004(clean_s, _WhitespaceTokenizer(), k_max=6, max_packet_tokens=600)
    assert pkt["k_sources"] == 6 and pkt["packet_tokens"] <= 600
    ov = compute_source_overlap_004(norm, pkt["packet_text"])
    mem = compute_yh_memorization_004(norm, norm, pkt["packet_text"])
    assert mem["yh_memorization_flag"] is True

    # 3. Verify exact LCG/SCDG, entropy-floored SC-FastDetect/SC-Binoculars, and exact binomial UBs
    rng = np.random.default_rng(42)
    p_logits = rng.normal(size=(32, 64))
    o_logits = p_logits + rng.normal(scale=0.25, size=(32, 64))
    targets = np.argmax(p_logits, axis=-1)
    # Force first 8 tokens to near-zero entropy (copied entity tokens)
    p_logits[:8, :] = -30.0
    p_logits[np.arange(8), targets[:8]] = 0.0
    o_logits[:8, :] = -30.0
    o_logits[np.arange(8), targets[:8]] = 0.0
    metrics = compute_joint_context_metrics_np(p_logits, o_logits, targets, tau_h=0.25, var_floor=0.05)
    assert metrics["active_syn_fraction_perf"] == 0.75
    assert metrics["active_syn_fraction_obs"] == 0.75
    lcg_out = compute_lcg_scdg(-1.20, -2.45, n_tokens=460)
    assert abs(lcg_out["lcg_nats_per_token"] - lcg_out["scdg_bits"] * LN2 / 460) < 1e-12

    ub_1045 = clopper_pearson_upper_bound(0, 1045, 0.95)
    ub_300 = clopper_pearson_upper_bound(0, 300, 0.95)
    assert round(ub_1045 * 100.0, 2) == 0.29
    assert round(ub_300 * 100.0, 2) == 0.99
    assert conformal_quantile_threshold(list(range(1, 601)), alpha=0.05) == 571.0

    # 4. Verify locked result artifacts are readable RFC-8259 JSON
    main_res = json.loads((ROOT / "results" / "main" / "main_analysis_results.json").read_text(encoding="utf-8"))
    oof = json.loads((ROOT / "results" / "oof_folds_600.json").read_text(encoding="utf-8"))
    assert len(oof["commercial_600_oof_fold_by_cluster_id"]) == 600
    assert main_res["study3_arm_s"]["oof_600_citing_human_table"]["sc_binoculars_true_d"]["auroc"] > 0.97

    print(
        json.dumps(
            {
                "status": "SANITY_PASS",
                "lint_words_ws": rep.words_ws,
                "packet_tokens": pkt["packet_tokens"],
                "overlap_5gram_d": ov["overlap_5gram_d"],
                "active_syn_fraction": metrics["active_syn_fraction_perf"],
                "clopper_pearson_0_1045_pct": round(ub_1045 * 100.0, 2),
                "clopper_pearson_0_300_pct": round(ub_300 * 100.0, 2),
                "oof_clusters_verified": len(oof["commercial_600_oof_fold_by_cluster_id"]),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
