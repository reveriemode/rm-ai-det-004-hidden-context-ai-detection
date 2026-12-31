"""Hidden Context in AI Text Detection (Reverie Mode RM-AI-DET-004).

Core library implementing symmetric prose normalization and linting,
bounded multi-source packet packing, lexical overlap and memorization audits,
Latent Conditioning Gap (LCG) / SCDG identities, entropy-floored SC-FastDetect
and SC-Binoculars scoring, Clopper-Pearson bounds, Paired TOST checks, and
split-conformal OOF/LODO calibration.
"""

from .metrics import (
    LN2,
    assign_oof_folds,
    clopper_pearson_upper_bound,
    compute_joint_context_metrics_np,
    compute_lcg_scdg,
    conformal_quantile_threshold,
    paired_tost_check,
    safe_auroc,
    single_model_fastdetect_np,
)
from .prose import (
    BILLING_WORD_MAX,
    EXPECTED_PANGRAM_CREDITS,
    MAX_PACKET_TOKENS_DEFAULT,
    WORD_MAX,
    WORD_MIN,
    LintReport,
    billing_words,
    build_source_packet_004,
    clean_source_document_004,
    compute_source_overlap_004,
    compute_yh_memorization_004,
    deduplicate_sources_004,
    lint_prose_004,
    longest_contiguous_span,
    normalize_prose_004,
    pangram_credits,
    rouge_l_f1,
    sha256_hex,
    words_regex,
    words_whitespace,
)

__all__ = [
    "BILLING_WORD_MAX",
    "EXPECTED_PANGRAM_CREDITS",
    "LN2",
    "MAX_PACKET_TOKENS_DEFAULT",
    "WORD_MAX",
    "WORD_MIN",
    "LintReport",
    "assign_oof_folds",
    "billing_words",
    "build_source_packet_004",
    "clean_source_document_004",
    "clopper_pearson_upper_bound",
    "compute_joint_context_metrics_np",
    "compute_lcg_scdg",
    "compute_source_overlap_004",
    "compute_yh_memorization_004",
    "conformal_quantile_threshold",
    "deduplicate_sources_004",
    "lint_prose_004",
    "longest_contiguous_span",
    "normalize_prose_004",
    "paired_tost_check",
    "pangram_credits",
    "rouge_l_f1",
    "safe_auroc",
    "sha256_hex",
    "single_model_fastdetect_np",
    "words_regex",
    "words_whitespace",
]
