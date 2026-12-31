"""Exact scoring equations and statistical utilities for RM-AI-DET-004."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from scipy.special import log_softmax as scipy_log_softmax
from scipy.stats import beta as beta_dist
from sklearn.metrics import roc_auc_score

LN2 = math.log(2.0)


def safe_auroc(y_true: Sequence[int], scores: Sequence[float]) -> float | None:
    """Compute ROC-AUC safely when both classes and finite scores are present."""
    if len(set(y_true)) < 2:
        return None
    arr = np.asarray(scores, dtype=np.float64)
    if not np.all(np.isfinite(arr)):
        return None
    return round(float(roc_auc_score(y_true, arr)), 6)


def clopper_pearson_upper_bound(k: int, n: int, confidence: float = 0.95) -> float:
    """Exact one-sided Clopper-Pearson binomial upper bound for k events in n trials."""
    if n <= 0 or k < 0 or k > n:
        raise ValueError(f"Invalid binomial counts: k={k}, n={n}")
    if k == n:
        return 1.0
    if k == 0:
        return float(1.0 - (1.0 - confidence) ** (1.0 / n))
    return float(beta_dist.ppf(confidence, k + 1, n - k))


def conformal_quantile_threshold(scores: Sequence[float], alpha: float = 0.05) -> float:
    """Exact split-conformal order statistic s_{(ceil((N + 1) * (1 - alpha)))}."""
    arr = np.sort(np.asarray(scores, dtype=np.float64))
    n = len(arr)
    if n == 0:
        raise ValueError("Calibration score array cannot be empty")
    rank_1idx = min(n, max(1, math.ceil((n + 1) * (1.0 - alpha))))
    return float(arr[rank_1idx - 1])


def assign_oof_folds(
    rows: Sequence[tuple[str, float, str]],
    n_folds: int = 5,
) -> dict[str, int]:
    """Deterministic domain-and-overlap-stratified OOF fold assignment matching oof_folds_600.json.

    Each input tuple is (domain, overlap_5gram_d, row_id). Rows are sorted ascending
    by (domain, round(overlap_5gram_d, 6), row_id) and assigned fold = index % n_folds.
    """
    ordered = sorted(rows, key=lambda r: (r[0], round(float(r[1]), 6), r[2]))
    return {row_id: idx % n_folds for idx, (_, _, row_id) in enumerate(ordered)}


def paired_tost_check(
    deltas: Sequence[float],
    margin: float = 3.0,
    *,
    n_boot: int = 10_000,
    seed: int = 2026004,
) -> dict[str, float | bool]:
    """Paired Two One-Sided Tests (90% bootstrap CI vs [-margin, +margin])."""
    arr = np.asarray(deltas, dtype=np.float64)
    if arr.size == 0:
        raise ValueError("Paired deltas cannot be empty")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, arr.size, size=(n_boot, arr.size))
    means = arr[idx].mean(axis=1)
    ci_low, ci_high = float(np.quantile(means, 0.05)), float(np.quantile(means, 0.95))
    return {
        "mean_delta": float(arr.mean()),
        "ci90_low": ci_low,
        "ci90_high": ci_high,
        "margin": float(margin),
        "equivalent": bool((ci_low > -margin) and (ci_high < margin)),
    }


def compute_lcg_scdg(
    mean_ll_cond: float,
    mean_ll_uncond: float,
    n_tokens: int,
) -> dict[str, float]:
    """Exact document-level LCG (nats/token) and SCDG (nats and bits) identities."""
    if n_tokens <= 0:
        raise ValueError("n_tokens must be positive")
    lcg_nats_per_tok = float(mean_ll_cond - mean_ll_uncond)
    scdg_nats = lcg_nats_per_tok * n_tokens
    scdg_bits = scdg_nats / LN2
    return {
        "lcg_nats_per_token": lcg_nats_per_tok,
        "scdg_nats": scdg_nats,
        "scdg_bits": scdg_bits,
    }


def single_model_fastdetect_np(logits: np.ndarray, target_ids: np.ndarray) -> float:
    """Single-model analytical Fast-DetectGPT conditional probability curvature."""
    logits_f = np.asarray(logits, dtype=np.float64)
    targets = np.asarray(target_ids, dtype=np.int64)
    lprobs = scipy_log_softmax(logits_f, axis=-1)
    probs = np.exp(lprobs)
    tok_ll = lprobs[np.arange(len(targets)), targets]
    mu = (probs * lprobs).sum(axis=-1)
    var = np.maximum(0.0, (probs * np.square(lprobs)).sum(axis=-1) - np.square(mu))
    return float((tok_ll - mu).sum() / math.sqrt(max(1e-12, float(var.sum()))))


def compute_joint_context_metrics_np(
    p_logits: np.ndarray,
    o_logits: np.ndarray,
    target_ids: np.ndarray,
    *,
    tau_h: float = 0.25,
    var_floor: float = 0.05,
) -> dict[str, float | int]:
    """Compute Tier 1-3, SC-FastDetect (raw and floored), and SC-Binoculars (raw and floored).

    Matches Appendix A Equations (6) and (7) exactly:
      - Entropy-floored SC-FastDetect masks on observer entropy H_t^(1)(C) >= tau_h
        and clamps per-token cross-variance at var_floor.
      - Entropy-floored SC-Binoculars masks on performer entropy H_t^(2)(C) >= tau_h.
    """
    p_arr = np.asarray(p_logits, dtype=np.float64)
    o_arr = np.asarray(o_logits, dtype=np.float64)
    targets = np.asarray(target_ids, dtype=np.int64)
    t_len = len(targets)
    if t_len == 0:
        raise ValueError("target_ids cannot be empty")

    p_lprobs = scipy_log_softmax(p_arr, axis=-1)
    p_probs = np.exp(p_lprobs)
    o_lprobs = scipy_log_softmax(o_arr, axis=-1)
    o_probs = np.exp(o_lprobs)

    idx = np.arange(t_len)
    tok_ll = p_lprobs[idx, targets]
    t_vals = p_arr[idx, targets][:, None]
    ranks = 1 + (p_arr > t_vals).sum(axis=-1)
    neg_logrank = float(-np.log(ranks.astype(np.float64)).mean())

    mu_self = (p_probs * p_lprobs).sum(axis=-1)
    ent_perf = -mu_self
    var_self = np.maximum(0.0, (p_probs * np.square(p_lprobs)).sum(axis=-1) - np.square(mu_self))
    fd_self_raw = float((tok_ll - mu_self).sum() / math.sqrt(max(1e-12, float(var_self.sum()))))

    active_self = ent_perf >= tau_h
    n_act_self = int(active_self.sum())
    if n_act_self >= 4:
        fd_self_floor = float(
            (tok_ll[active_self] - mu_self[active_self]).sum()
            / math.sqrt(float(np.maximum(var_self[active_self], var_floor).sum()))
        )
    else:
        fd_self_floor = float(
            (tok_ll - mu_self).sum() / math.sqrt(float(np.maximum(var_self, var_floor).sum()))
        )

    ent_obs = -(o_probs * o_lprobs).sum(axis=-1)
    mu_cross = (o_probs * p_lprobs).sum(axis=-1)
    var_cross = np.maximum(
        0.0,
        (o_probs * np.square(p_lprobs)).sum(axis=-1) - np.square(mu_cross),
    )
    fd_cross_raw = float((tok_ll - mu_cross).sum() / math.sqrt(max(1e-12, float(var_cross.sum()))))

    active_obs = ent_obs >= tau_h
    n_act_obs = int(active_obs.sum())
    if n_act_obs >= 4:
        fd_cross_floor = float(
            (tok_ll[active_obs] - mu_cross[active_obs]).sum()
            / math.sqrt(float(np.maximum(var_cross[active_obs], var_floor).sum()))
        )
    else:
        fd_cross_floor = float(
            (tok_ll - mu_cross).sum() / math.sqrt(float(np.maximum(var_cross, var_floor).sum()))
        )

    tok_nll_perf = -tok_ll
    tok_xce = -mu_cross
    log_ppl = float(tok_nll_perf.mean())
    log_xppl = float(tok_xce.mean())
    binoc_raw = log_ppl / max(1e-12, log_xppl)
    binoc_score = -binoc_raw

    if n_act_self >= 4:
        binoc_floor_raw = float(tok_nll_perf[active_self].mean()) / max(
            1e-12, float(tok_xce[active_self].mean())
        )
    else:
        binoc_floor_raw = binoc_raw
    binoc_floor_score = -binoc_floor_raw

    return {
        "n_tokens": t_len,
        "mean_ll": float(tok_ll.mean()),
        "neg_logrank": neg_logrank,
        "mean_entropy_perf_nats": float(ent_perf.mean()),
        "mean_entropy_obs_nats": float(ent_obs.mean()),
        "fastdetect_self_raw": fd_self_raw,
        "fastdetect_self_floor": fd_self_floor,
        "fastdetect_cross_raw": fd_cross_raw,
        "fastdetect_cross_floor": fd_cross_floor,
        "active_syn_fraction_perf": n_act_self / max(1, t_len),
        "active_syn_fraction_obs": n_act_obs / max(1, t_len),
        "binoculars_raw": binoc_raw,
        "binoculars_score": binoc_score,
        "binoculars_floor_raw": binoc_floor_raw,
        "binoculars_floor_score": binoc_floor_score,
    }
