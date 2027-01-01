"""Unit tests for hidden_context math, prose hygiene, calibration, and release integrity."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import numpy as np
import pytest

from hidden_context import (
    LN2,
    assign_oof_folds,
    billing_words,
    build_source_packet_004,
    clopper_pearson_upper_bound,
    compute_joint_context_metrics_np,
    compute_lcg_scdg,
    compute_source_overlap_004,
    compute_yh_memorization_004,
    conformal_quantile_threshold,
    deduplicate_sources_004,
    lint_prose_004,
    longest_contiguous_span,
    normalize_prose_004,
    paired_tost_check,
    pangram_credits,
    rouge_l_f1,
    safe_auroc,
    single_model_fastdetect_np,
)

ROOT = pathlib.Path(__file__).resolve().parent.parent


class _WordTokenizer:
    def encode(self, text: str, add_special_tokens: bool = False) -> list[int]:
        _ = add_special_tokens
        return list(range(len(text.split())))

    def decode(self, ids: list[int], skip_special_tokens: bool = True) -> str:
        _ = skip_special_tokens
        return " ".join(f"w{i}" for i in ids)


def test_prose_normalizer_and_linter_word_band_and_bans() -> None:
    sent = (
        "In 2016, civil rights plaintiffs filed an action in federal district court under 42 U.S.C. "
        "\u00a7 1983 challenging municipal detention fees\u2014arguing that wealth-based bail schedules "
        "violated constitutional due process protections."
    )
    raw = (
        "\u2013 "
        + " ".join([sent] * 14)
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
    cleaned = normalize_prose_004(raw, domain="multi_news", trim_to_band=True, allow_sentence_trim=True)
    rep = lint_prose_004(cleaned)
    assert rep.ok, rep.reasons
    assert 330 <= rep.words_ws <= 395
    assert rep.billing_words <= 398
    assert rep.pangram_credits == 4
    assert "\u2014" not in cleaned and "\u2013" not in cleaned and "\u00a7" not in cleaned

    bad = lint_prose_004("Here is your summary: **short** text with https://example.com/a.")
    assert not bad.ok
    assert any("under_min_words" in r for r in bad.reasons)
    assert "contains_markdown" in bad.reasons
    assert "contains_url_or_doi" in bad.reasons


def test_billing_words_and_pangram_credits() -> None:
    txt_395 = " ".join(["word"] * 395)
    assert billing_words(txt_395) == 395
    assert pangram_credits(txt_395) == 4
    txt_401 = " ".join(["word"] * 401)
    assert pangram_credits(txt_401) == 5


def test_deduplicate_and_bounded_packet_builder() -> None:
    s1 = " ".join(["Municipal court filing one describing consent decree terms in detail."] * 15)
    s2 = s1  # exact duplicate
    s3 = " ".join(["Appellate panel order reviewing district court evidentiary record thoroughly."] * 15)
    s4 = " ".join(["Supplemental compliance monitor report tracking county detention hearings."] * 15)
    dedup = deduplicate_sources_004([s1, s2, s3, s4], domain="multi_lexsum")
    assert len(dedup) == 3

    pkt = build_source_packet_004(dedup, _WordTokenizer(), k_max=3, max_packet_tokens=320)
    assert pkt["k_sources"] == 3
    assert pkt["packet_tokens"] <= 320
    assert len(pkt["packet_sha256"]) == 64


def test_overlap_longest_span_and_yh_memorization() -> None:
    pkt = "The district court entered a preliminary injunction halting wealth based bail schedules."
    ai = "The district court entered a preliminary injunction halting municipal detention practices."
    ov = compute_source_overlap_004(ai, pkt)
    assert ov["longest_span_d"] == 8
    assert ov["overlap_5gram_d"] > 0.3

    assert longest_contiguous_span(["a", "b", "c", "d"], ["x", "b", "c", "y"]) == 2
    assert rouge_l_f1(["a", "b", "c"], ["a", "b", "c"]) == pytest.approx(1.0)

    mem_clean = compute_yh_memorization_004(
        "The district court entered a preliminary injunction halting municipal fees.",
        "Completely independent wording covering separate factual findings on appeal.",
        pkt,
    )
    assert mem_clean["yh_memorization_flag"] is False
    mem_leak = compute_yh_memorization_004(ai, ai, "")
    assert mem_leak["yh_memorization_flag"] is True


def test_lcg_scdg_and_joint_sc_detect_equations() -> None:
    out = compute_lcg_scdg(mean_ll_cond=-1.25, mean_ll_uncond=-2.50, n_tokens=400)
    assert out["lcg_nats_per_token"] == pytest.approx(1.25)
    assert out["scdg_nats"] == pytest.approx(500.0)
    assert out["scdg_bits"] == pytest.approx(500.0 / LN2)
    assert out["scdg_bits"] * LN2 / 400 == pytest.approx(out["lcg_nats_per_token"])

    rng = np.random.default_rng(1234)
    p_logits = rng.normal(size=(20, 32))
    o_logits = p_logits.copy()
    targets = np.argmax(p_logits, axis=-1)

    # Identical observer and performer: log_ppl == log_xppl -> Binoculars raw = 1.0 -> negated score = -1.0
    m_same = compute_joint_context_metrics_np(p_logits, o_logits, targets, tau_h=0.25, var_floor=0.05)
    assert m_same["fastdetect_self_raw"] == pytest.approx(m_same["fastdetect_cross_raw"], rel=1e-10)
    assert m_same["fastdetect_self_raw"] == pytest.approx(
        single_model_fastdetect_np(p_logits, targets), rel=1e-10
    )
    assert m_same["binoculars_raw"] == pytest.approx(
        -m_same["mean_ll"] / m_same["mean_entropy_perf_nats"], rel=1e-10
    )
    assert m_same["binoculars_score"] == pytest.approx(-m_same["binoculars_raw"], rel=1e-12)

    # Force 6 tokens to deterministic near-zero entropy (< 0.25 nats) so flooring drops them
    p_floor = p_logits.copy()
    o_floor = o_logits.copy()
    p_floor[:6, :] = -40.0
    p_floor[np.arange(6), targets[:6]] = 0.0
    o_floor[:6, :] = -40.0
    o_floor[np.arange(6), targets[:6]] = 0.0
    m_flr = compute_joint_context_metrics_np(p_floor, o_floor, targets, tau_h=0.25, var_floor=0.05)
    assert m_flr["active_syn_fraction_perf"] == pytest.approx(14 / 20)
    assert m_flr["active_syn_fraction_obs"] == pytest.approx(14 / 20)


def test_exact_clopper_pearson_tost_and_conformal_oof() -> None:
    assert round(clopper_pearson_upper_bound(0, 1045, 0.95) * 100.0, 2) == 0.29
    assert round(clopper_pearson_upper_bound(0, 600, 0.95) * 100.0, 2) == 0.50
    assert round(clopper_pearson_upper_bound(0, 300, 0.95) * 100.0, 2) == 0.99
    assert round(clopper_pearson_upper_bound(0, 184, 0.95) * 100.0, 2) == 1.61
    assert round(clopper_pearson_upper_bound(0, 88, 0.95) * 100.0, 2) == 3.35
    assert round(clopper_pearson_upper_bound(0, 85, 0.95) * 100.0, 2) == 3.46

    assert conformal_quantile_threshold(list(range(1, 601)), alpha=0.05) == 571.0
    assert conformal_quantile_threshold(list(range(1, 121)), alpha=0.05) == 115.0

    tost = paired_tost_check([0.03] * 300, margin=3.0, n_boot=500, seed=7)
    assert tost["equivalent"] is True
    assert safe_auroc([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]) == 1.0


def test_oof_folds_deterministic_match_manifest() -> None:
    manifest = json.loads(
        (ROOT / "results" / "manifests" / "gate2_clusters_750_manifest.json").read_text(encoding="utf-8")
    )
    oof = json.loads((ROOT / "results" / "oof_folds_600.json").read_text(encoding="utf-8"))
    comm_rows = [
        (c["domain"], c["human_overlap_5gram_d"], c["cluster_id"])
        for c in manifest["cluster_index"]
        if c["commercial_scored"]
    ]
    assert len(comm_rows) == 600
    recomputed = assign_oof_folds(comm_rows, n_folds=5)
    assert recomputed == oof["commercial_600_oof_fold_by_cluster_id"]


def test_tex_number_audit_and_privacy_firewall() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "audit_tex_numbers_004.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(proc.stdout)
    assert report["status"] == "TEX_NUMBER_AUDIT_PASS"
    assert report["unmatched_count"] == 0
    # Three explicit comparator values were added during causal-claim review.
    assert report["numeric_tokens_checked"] == 841

    # Ensure zero raw corpus JSONL files exist outside internal/
    public_jsonls = [
        p for p in ROOT.rglob("*.jsonl")
        if "internal" not in p.parts and ".venv" not in p.parts
    ]
    assert public_jsonls == [], f"Raw JSONL files must never exist in public tree: {public_jsonls}"

    # Verify paper affiliation has zero Georgia Tech or internal ID strings
    tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
    assert "Reverie Mode" in tex and "sameer@reveriemode.org" in tex
    for bad in ("Georgia Institute of Technology", "gatech", "mkhan714", "RML-"):
        assert bad not in tex
