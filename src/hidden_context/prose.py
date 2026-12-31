"""Symmetric prose normalizer, linter, bounded source packet builder, and overlap checker."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

WORD_MIN = 330
WORD_MAX = 395
BILLING_WORD_MAX = 398
EXPECTED_PANGRAM_CREDITS = 4
MAX_PACKET_TOKENS_DEFAULT = 6000

EM_DASH = "\u2014"
EN_DASH = "\u2013"
SECT_CHAR = "\u00a7"

TERMINAL_RE = re.compile(r'[.?!]["\')\]]?$')
URL_RE = re.compile(
    r"(https?://|www\.|doi\.org/|10\.\d{4,9}/|\b[a-zA-Z0-9-]{2,}\.(?:com|org|net|gov|edu|io)/)",
    re.IGNORECASE,
)
BARE_DOMAIN_RE = re.compile(r"\b([A-Za-z0-9-]{3,})\.(?:com|org|net|gov|edu)\b")
HTML_TAG_RE = re.compile(r"</?[a-zA-Z][^>]{0,80}>")
MARKDOWN_RE = re.compile(
    r"(^#{1,6}\s|\*\*\S|__\S|```|`[^`]+`|\[[^\]]{1,60}\]\([^\)]{1,120}\))",
    re.MULTILINE,
)
MATH_RE = re.compile(
    r"(\\frac|\\begin\{|\\sum|\\int|\$[^$]{1,80}\$|[=\u00b1\u2264\u2265\u2260\u2248\u2211\u222b\u221a\u221e\u2202\u2207])"
)
LIST_LINE_RE = re.compile(r"^\s*(?:[-*\u2022]\s+|\d{1,3}[.)]\s+|\([a-zA-Z0-9]{1,3}\)\s+)", re.MULTILINE)
CITE_TOKEN_RE = re.compile(r"@cite_\d+\b|@xcite\b", re.IGNORECASE)

PAREN_CITE_RE = re.compile(
    r"(\([A-Z][A-Za-z' -]{1,35}(?:et al\.?)?,?\s*(?:18|19|20)\d{2}[a-z]?(?:;\s*[^)]{1,60})*\))"
    r"|(\[\s*\d{1,3}(?:\s*[,-]\s*\d{1,3})*\s*\])"
)
LEAK_OPENER_RE = re.compile(
    r"(^(?:sure|certainly|here is|here's|below is|summary:|title:|abstract:|introduction:)\b|"
    r"\b(?:as an ai|language model|word count:)\b)",
    re.IGNORECASE | re.MULTILINE,
)
SENT_SPLIT_RE = re.compile(
    r'(?<=[.?!]["\')\]])\s+(?=[A-Z0-9"\'(])|(?<=[.?!])\s+(?=[A-Z0-9"\'(])'
)

SCRAPER_NOISE_PATTERNS = (
    re.compile(r"(?im)^.*tweet with a location.*$"),
    re.compile(r"(?im)^.*you can add location information to your tweets.*$"),
    re.compile(r"(?im)^.*enlarge this image.*$"),
    re.compile(r"(?im)^.*toggle caption.*$"),
    re.compile(r"(?im)^.*hide caption.*$"),
    re.compile(r"(?im)^.*sign up for (?:our|the) [^\n]{0,50}newsletter.*$"),
    re.compile(r"(?im)^.*check out the official trailer.*$"),
    re.compile(r"(?im)^\s*published on [A-Z][a-z]{2,8} \d{1,2}, \d{4}\s*$"),
    re.compile(r"(?im)^\s*advertisement\s*$"),
    re.compile(r"(?im)^\s*share this article\s*$"),
)

NEWS_WIRE_DATELINE_RE = re.compile(
    r"^\s*(?:[A-Z][A-Z .,'-]{1,32}\s*)?\((?:AP|Reuters|CNN|AFP|UPI|Bloomberg|Newser|Washington Post|NYT)\)\s*(?:[-:,]+\s*)?",
)
NEWS_BYLINE_LINE_RE = re.compile(
    r"(?im)^\s*By\s+[A-Z][A-Za-z .'-]{2,45}(?:\s*[|,-]\s*[A-Za-z .'-]{2,40})?\s*$"
)
NEWS_TEASER_TAIL_RE = re.compile(
    r"\s*\(\s*(?:Read more|Click to read|Click here|Click for more|See more|More on|Read the full)[^)]{0,180}\)\s*\.?\s*$",
    re.IGNORECASE,
)
NEWS_READMORE_SENT_RE = re.compile(
    r"\s*(?:Read more|Click here to read|For more coverage|Full story) (?:at|on|from|in) [^.?!]{1,100}[.?!]?\s*$",
    re.IGNORECASE,
)
LEX_DOCKET_LINE_RE = re.compile(
    r"(?im)^\s*(?:Case\s+\d+:\d+-cv-[\w-]+[^\n]*|IN THE UNITED STATES DISTRICT COURT[^\n]*|Document\s+\d+\s+Filed[^\n]*)$"
)
LEX_TRAILING_WL_RE = re.compile(r"\s+\d{4}\s+WL\s+\d+\.?\s*$")


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def words_whitespace(text: str) -> int:
    return len(text.split())


def words_regex(text: str) -> int:
    return len(re.findall(r"\w+", text))


def billing_words(text: str) -> int:
    """Conservative upper word count across whitespace and regex word splitting."""
    return max(words_whitespace(text), words_regex(text))


def pangram_credits(text: str) -> int:
    """Pangram 4.2 bills 1 credit per started 100 words."""
    bw = billing_words(text)
    return max(1, (bw + 99) // 100) if bw > 0 else 0


def normalize_whitespace(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    paras: list[str] = []
    for raw_p in re.split(r"\n\s*\n", text.strip()):
        lines = [re.sub(r"[ \t]+", " ", ln.strip()) for ln in raw_p.splitlines() if ln.strip()]
        if lines:
            paras.append(" ".join(lines))
    return "\n\n".join(paras)


def split_sentences(paragraph: str) -> list[str]:
    p = re.sub(r"\s+", " ", paragraph.strip())
    if not p:
        return []
    parts = SENT_SPLIT_RE.split(p)
    out: list[str] = []
    abbrev_re = re.compile(
        r"\b(?:Dr|Mr|Mrs|Ms|Prof|St|Jr|Sr|vs|v|etc|al|cf|No|Nos|Sec|Art|Gov|Sen|Rep|Gen|Judge|Justice|"
        r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|U\.S|U\.K|D\.C|F\.Supp|F\.2d|F\.3d|U\.S\.C|"
        r"e\.g|i\.e|Inc|Corp|Co|Ltd)\.$"
    )
    for seg in parts:
        seg = seg.strip()
        if not seg:
            continue
        if out and abbrev_re.search(out[-1]):
            out[-1] = out[-1] + " " + seg
        else:
            out.append(seg)
    return out


def _clean_typography_and_dashes(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u2009", " ").replace("\u202f", " ").replace("\t", " ")
    text = text.replace("\u201c", '"').replace("\u201d", '"').replace("\u201e", '"')
    text = text.replace("\u2018", "'").replace("\u2019", "'").replace("\u2032", "'")
    text = text.replace("\u2026", "...")
    text = re.sub(SECT_CHAR + r"{2}\s*", "Sections ", text)
    text = re.sub(SECT_CHAR + r"\s*", "Section ", text)
    text = re.sub(r"(?m)^\s*(?:[" + EN_DASH + EM_DASH + r"]+|-{1,3})\s+", "", text)
    text = re.sub(r"(?<=\d)\s*[" + EN_DASH + EM_DASH + r"]+\s*(?=\d)", "-", text)
    text = re.sub(r"\s*(?:[" + EN_DASH + EM_DASH + r"]+|-{3,}| -- )\s*", ", ", text)
    text = re.sub(r"\[([A-Za-z])\]", r"\1", text)
    text = re.sub(r"\[sic\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\[([A-Za-z][A-Za-z '-]{1,30})\]", r"\1", text)
    text = text.replace("=", " equals ").replace("|", " ")
    text = text.replace("{", "(").replace("}", ")")
    text = re.sub(r",\s*,+", ",", text)
    text = re.sub(r"([.?!])\s*,", r"\1", text)
    text = re.sub(r",\s*([.?!])", r"\1", text)
    text = re.sub(r"\(\s*,\s*", "(", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text


def normalize_prose_004(
    text: str,
    domain: str = "generic",
    *,
    resolve_cites: dict[str, str] | None = None,
    trim_to_band: bool = False,
    allow_sentence_trim: bool = False,
) -> str:
    """Apply deterministic symmetric dataset artifact normalization across human and AI prose."""
    txt = (text or "").strip()
    if not txt:
        return ""
    if txt.startswith('"') and txt.endswith('"') and txt.count('"') == 2:
        txt = txt[1:-1].strip()

    if resolve_cites:
        for k, v in resolve_cites.items():
            txt = txt.replace(k, v)
    txt = CITE_TOKEN_RE.sub("", txt)
    txt = re.sub(r"(?<!\w)@([A-Za-z][A-Za-z0-9_]{1,30})\b", r"\1", txt)

    if domain == "multi_news":
        txt = txt.replace("|||||", "\n\n")
        for pat in SCRAPER_NOISE_PATTERNS:
            txt = pat.sub("", txt)
        txt = NEWS_BYLINE_LINE_RE.sub("", txt)
        txt = NEWS_TEASER_TAIL_RE.sub("", txt)
        txt = NEWS_READMORE_SENT_RE.sub("", txt)
        if not re.search(r"https?://|www\.", txt, re.IGNORECASE):
            txt = BARE_DOMAIN_RE.sub(r"\1", txt)
    elif domain == "multi_lexsum":
        txt = LEX_DOCKET_LINE_RE.sub("", txt)
        txt = LEX_TRAILING_WL_RE.sub("", txt)

    txt = _clean_typography_and_dashes(txt)
    if domain == "multi_news":
        txt = NEWS_WIRE_DATELINE_RE.sub("", txt)
        txt = NEWS_TEASER_TAIL_RE.sub("", txt)
    elif domain == "multi_lexsum":
        txt = LEX_TRAILING_WL_RE.sub("", txt)

    txt = normalize_whitespace(txt)
    raw_paras = [p.strip() for p in txt.split("\n\n") if p.strip()]
    kept_paras: list[str] = []
    for p in raw_paras:
        p = NEWS_WIRE_DATELINE_RE.sub("", p).strip() if domain == "multi_news" else p
        if not p:
            continue
        if words_whitespace(p) <= 12 and not TERMINAL_RE.search(p):
            continue
        if p[0].islower():
            p = p[0].upper() + p[1:]
        kept_paras.append(p)

    out = "\n\n".join(kept_paras)
    if not trim_to_band or not out:
        return out

    wc = words_whitespace(out)
    bw = billing_words(out)
    if WORD_MIN <= wc <= WORD_MAX and bw <= BILLING_WORD_MAX:
        return out

    acc_p: list[str] = []
    best_para_cand: str | None = None
    target_mid = (WORD_MIN + WORD_MAX) // 2
    for p in kept_paras:
        acc_p.append(p)
        cand = "\n\n".join(acc_p)
        c_wc = words_whitespace(cand)
        c_bw = billing_words(cand)
        if (
            WORD_MIN <= c_wc <= WORD_MAX
            and c_bw <= BILLING_WORD_MAX
            and (
                best_para_cand is None
                or abs(c_wc - target_mid) < abs(words_whitespace(best_para_cand) - target_mid)
            )
        ):
            best_para_cand = cand
    if best_para_cand is not None:
        return best_para_cand

    if allow_sentence_trim:
        all_sents: list[str] = []
        for p in kept_paras:
            all_sents.extend(split_sentences(p))
        acc_s: list[str] = []
        best_sent_cand: str | None = None
        for s in all_sents:
            if not TERMINAL_RE.search(s):
                continue
            acc_s.append(s)
            cand_flat = " ".join(acc_s)
            c_wc = words_whitespace(cand_flat)
            c_bw = billing_words(cand_flat)
            if WORD_MIN <= c_wc <= WORD_MAX and c_bw <= BILLING_WORD_MAX:
                third = max(1, len(acc_s) // 3)
                blocks = [
                    " ".join(acc_s[:third]),
                    " ".join(acc_s[third : 2 * third]),
                    " ".join(acc_s[2 * third :]),
                ]
                cand_3p = "\n\n".join(b for b in blocks if b.strip())
                if best_sent_cand is None or abs(c_wc - target_mid) < abs(
                    words_whitespace(best_sent_cand) - target_mid
                ):
                    best_sent_cand = cand_3p
            elif c_wc > WORD_MAX:
                break
        if best_sent_cand is not None:
            return best_sent_cand

    return out


@dataclass(frozen=True)
class LintReport:
    ok: bool
    words_ws: int
    words_re: int
    billing_words: int
    chars_total: int
    pangram_credits: int
    n_paragraphs: int
    n_citations: int
    reasons: list[str]


def lint_prose_004(
    text: str,
    *,
    min_words: int = WORD_MIN,
    max_words: int = WORD_MAX,
    max_billing_words: int = BILLING_WORD_MAX,
    max_cites_per_80w: float = 1.0,
) -> LintReport:
    """Validate text against study word-band and prose-hygiene constraints."""
    reasons: list[str] = []
    if not text or text != text.strip():
        reasons.append("empty_or_untrimmed_whitespace")

    ws = words_whitespace(text)
    wre = words_regex(text)
    bw = max(ws, wre)
    cred = pangram_credits(text)

    if ws < min_words:
        reasons.append(f"under_min_words({ws}<{min_words})")
    if ws > max_words:
        reasons.append(f"over_max_words({ws}>{max_words})")
    if bw > max_billing_words:
        reasons.append(f"over_billing_cap({bw}>{max_billing_words})")
    if min_words >= 301 and max_words <= 395 and cred != EXPECTED_PANGRAM_CREDITS:
        reasons.append(f"wrong_pangram_credits({cred}!={EXPECTED_PANGRAM_CREDITS})")

    if EM_DASH in text or EN_DASH in text:
        reasons.append("contains_em_or_en_dash")
    if ("-" * 3) in text:
        reasons.append("contains_triple_hyphen")
    if "|||||" in text:
        reasons.append("contains_multinews_separator")
    if SECT_CHAR in text:
        reasons.append("contains_raw_section_symbol")
    if CITE_TOKEN_RE.search(text):
        reasons.append("contains_unresolved_cite_placeholder")
    if URL_RE.search(text):
        reasons.append("contains_url_or_doi")
    if HTML_TAG_RE.search(text):
        reasons.append("contains_html_or_xml_tag")
    if MARKDOWN_RE.search(text):
        reasons.append("contains_markdown")
    if MATH_RE.search(text):
        reasons.append("contains_math_or_latex")
    if LIST_LINE_RE.search(text):
        reasons.append("contains_list_marker")
    if any(ch in text for ch in ("|", "\t", "{", "}", "[", "]")):
        reasons.append("contains_table_tab_or_bracket")
    if LEAK_OPENER_RE.search(text[:320]):
        reasons.append("contains_assistant_preamble_or_leak")

    paras = [p for p in text.split("\n\n") if p]
    if not paras:
        reasons.append("no_paragraphs")
    for idx, p in enumerate(paras):
        if "\n" in p:
            reasons.append(f"para_{idx}:single_newline_inside_paragraph")
        if words_whitespace(p) < 8:
            reasons.append(f"para_{idx}:too_short({words_whitespace(p)}w)")
        if p and not (p[0].isupper() or p[0] in ('"', "'", "(")):
            reasons.append(f"para_{idx}:bad_start_case")
        if p and not TERMINAL_RE.search(p):
            reasons.append(f"para_{idx}:missing_terminal_punctuation")

    letters = sum(c.isalpha() for c in text)
    if letters / max(1, len(text)) < 0.70:
        reasons.append("low_alphabetic_ratio")

    cites = len(PAREN_CITE_RE.findall(text))
    allowed_cites = (
        max(1, int((ws / 80.0) * max_cites_per_80w + 1e-9)) if max_cites_per_80w > 0 else 0
    )
    if cites > allowed_cites:
        reasons.append(f"dense_parenthetical_citations({cites}>{allowed_cites})")

    return LintReport(
        ok=(len(reasons) == 0),
        words_ws=ws,
        words_re=wre,
        billing_words=bw,
        chars_total=len(text),
        pangram_credits=cred,
        n_paragraphs=len(paras),
        n_citations=cites,
        reasons=reasons,
    )


def _word_tokens_norm(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def _ngrams_set(tokens: list[str], n: int) -> set[tuple[str, ...]]:
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def _ngrams_list(tokens: list[str], n: int) -> list[tuple[str, ...]]:
    if len(tokens) < n:
        return []
    return [tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]


def longest_contiguous_span(tokens_a: list[str], tokens_b: list[str]) -> int:
    """Exact longest contiguous matching word span between two token sequences."""
    if not tokens_a or not tokens_b:
        return 0
    if len(tokens_a) < 2 or len(tokens_b) < 2:
        return 1 if (set(tokens_a) & set(tokens_b)) else 0
    b_pos: dict[tuple[str, str], list[int]] = {}
    for j in range(len(tokens_b) - 1):
        bg = (tokens_b[j], tokens_b[j + 1])
        b_pos.setdefault(bg, []).append(j)
    best = 1 if (set(tokens_a) & set(tokens_b)) else 0
    n_a, n_b = len(tokens_a), len(tokens_b)
    i = 0
    while i < n_a - 1:
        if n_a - i <= best:
            break
        hits = b_pos.get((tokens_a[i], tokens_a[i + 1]))
        if hits:
            for j in hits:
                if n_b - j <= best:
                    continue
                k = 2
                while i + k < n_a and j + k < n_b and tokens_a[i + k] == tokens_b[j + k]:
                    k += 1
                best = max(best, k)
        i += 1
    return best


def rouge_l_f1(tokens_cand: list[str], tokens_ref: list[str]) -> float:
    """Exact token-level ROUGE-L F1 via dynamic programming LCS."""
    m, n = len(tokens_cand), len(tokens_ref)
    if m == 0 or n == 0:
        return 0.0
    prev = [0] * (n + 1)
    for tok_a in tokens_cand:
        curr = [0] * (n + 1)
        for j, tok_b in enumerate(tokens_ref, 1):
            if tok_a == tok_b:
                curr[j] = prev[j - 1] + 1
            else:
                curr[j] = max(curr[j - 1], prev[j])
        prev = curr
    lcs = prev[n]
    prec = lcs / m
    rec = lcs / n
    return (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0


def compute_source_overlap_004(text: str, packet_text: str) -> dict[str, float | int]:
    """Symmetric 3-gram, 5-gram, and longest-span lexical overlap against source packet D."""
    t_toks = _word_tokens_norm(text)
    d_toks = _word_tokens_norm(packet_text)
    t_3 = _ngrams_list(t_toks, 3)
    t_5 = _ngrams_list(t_toks, 5)
    d_3 = _ngrams_set(d_toks, 3)
    d_5 = _ngrams_set(d_toks, 5)
    ov3 = sum(1 for g in t_3 if g in d_3) / max(1, len(t_3))
    ov5 = sum(1 for g in t_5 if g in d_5) / max(1, len(t_5))
    lspan = longest_contiguous_span(t_toks, d_toks)
    return {
        "overlap_3gram_d": round(ov3, 6),
        "overlap_5gram_d": round(ov5, 6),
        "longest_span_d": int(lspan),
    }


def compute_yh_memorization_004(
    ai_text: str,
    yh_text: str,
    packet_text: str = "",
) -> dict[str, float | int | bool]:
    """Audit Arm-D AI output against held-out gold human reference y_H for memorization."""
    a_toks = _word_tokens_norm(ai_text)
    h_toks = _word_tokens_norm(yh_text)
    d_5 = _ngrams_set(_word_tokens_norm(packet_text), 5) if packet_text else set()

    a_5 = _ngrams_list(a_toks, 5)
    h_5 = _ngrams_set(h_toks, 5)
    raw_5 = sum(1 for g in a_5 if g in h_5) / max(1, len(a_5))
    novel_5 = sum(1 for g in a_5 if (g in h_5 and g not in d_5)) / max(1, len(a_5))
    lspan_yh = longest_contiguous_span(a_toks, h_toks)
    rl_f1 = rouge_l_f1(a_toks, h_toks)

    leak_flag = bool(novel_5 > 0.05 or rl_f1 > 0.48)
    return {
        "yh_5gram_overlap": round(raw_5, 6),
        "yh_novel_5gram_overlap": round(novel_5, 6),
        "yh_longest_span": int(lspan_yh),
        "yh_rouge_l_f1": round(rl_f1, 6),
        "yh_memorization_flag": leak_flag,
    }


def clean_source_document_004(raw_src: str, domain: str) -> str:
    """Symmetrically clean a single primary source document prior to packet packing."""
    txt = (raw_src or "").strip()
    if not txt:
        return ""
    txt = txt.replace("|||||", "\n\n")
    for pat in SCRAPER_NOISE_PATTERNS:
        txt = pat.sub("", txt)
    if domain == "multi_news":
        txt = NEWS_BYLINE_LINE_RE.sub("", txt)
        txt = NEWS_TEASER_TAIL_RE.sub("", txt)
    elif domain == "multi_lexsum":
        txt = re.sub(
            r"(?im)^\s*Case\s+\d+:\d+-cv-[\w-]+\s+Document\s+\d+[^\n]*Page\s+\d+\s+of\s+\d+[^\n]*$",
            "",
            txt,
        )
    txt = _clean_typography_and_dashes(txt)
    txt = CITE_TOKEN_RE.sub("", txt)
    txt = normalize_whitespace(txt)
    clean_paras: list[str] = []
    for p in txt.split("\n\n"):
        p = p.strip()
        if not p:
            continue
        alpha = sum(c.isalpha() for c in p)
        if len(p) >= 25 and (alpha / len(p)) < 0.45:
            continue
        clean_paras.append(p)
    return "\n\n".join(clean_paras)


def deduplicate_sources_004(
    raw_sources: list[str],
    domain: str,
    *,
    min_source_words: int = 55,
    jaccard_5gram_max: float = 0.80,
) -> list[str]:
    """Return non-empty deduplicated cleaned source documents in original cluster order."""
    cleaned: list[tuple[int, str, set[tuple[str, ...]], str]] = []
    for idx, rs in enumerate(raw_sources):
        cs = clean_source_document_004(rs, domain)
        if words_whitespace(cs) < min_source_words:
            continue
        toks = _word_tokens_norm(cs)
        ng5 = _ngrams_set(toks, 5)
        prefix_sig = " ".join(toks[:35])
        is_dup = False
        for k_pos, (orig_i, prev_cs, prev_ng5, prev_sig) in enumerate(cleaned):
            if prefix_sig and prefix_sig == prev_sig:
                is_dup = True
            elif ng5 and prev_ng5:
                inter = len(ng5 & prev_ng5)
                union = max(1, len(ng5 | prev_ng5))
                if (inter / union) >= jaccard_5gram_max:
                    is_dup = True
            if is_dup:
                if len(cs) > len(prev_cs):
                    cleaned[k_pos] = (orig_i, cs, ng5, prefix_sig)
                break
        if not is_dup:
            cleaned.append((idx, cs, ng5, prefix_sig))
    cleaned.sort(key=lambda x: x[0])
    return [x[1] for x in cleaned]


def build_source_packet_004(
    clean_sources: list[str],
    tokenizer,
    *,
    k_max: int = 6,
    max_packet_tokens: int = MAX_PACKET_TOKENS_DEFAULT,
) -> dict:
    """Build a deterministic bounded source packet proportionally allocated across k sources."""
    selected = list(clean_sources[:k_max])
    if not selected:
        raise ValueError("Cannot build source packet from empty clean_sources list")

    k = len(selected)
    src_tok_lens = [len(tokenizer.encode(s, add_special_tokens=False)) for s in selected]
    header_overhead = k * 12 + 16
    avail_budget = max(256, max_packet_tokens - header_overhead)
    tot_raw_toks = sum(src_tok_lens)

    if tot_raw_toks <= avail_budget:
        allocs = list(src_tok_lens)
    else:
        min_floor = min(220, avail_budget // k)
        rem_pool = max(0, avail_budget - min_floor * k)
        allocs = [min_floor + int((rem_pool * length) / max(1, tot_raw_toks)) for length in src_tok_lens]

    packed_chunks: list[str] = []
    per_source_tokens: list[int] = []
    for idx, (src_txt, budget_i) in enumerate(zip(selected, allocs), 1):
        full_ids = tokenizer.encode(src_txt, add_special_tokens=False)
        if len(full_ids) <= budget_i:
            chunk_txt = src_txt
        else:
            sents = [sn for p in src_txt.split("\n\n") for sn in split_sentences(p) if sn.strip()]
            kept_sents: list[str] = []
            used_toks = 0
            for sn in sents:
                sn_toks = len(tokenizer.encode(sn, add_special_tokens=False))
                if used_toks + sn_toks + 2 <= budget_i:
                    kept_sents.append(sn)
                    used_toks += sn_toks + 1
                else:
                    if not kept_sents:
                        sliced = tokenizer.decode(
                            full_ids[: max(32, budget_i - 4)],
                            skip_special_tokens=True,
                        ).strip()
                        if sliced and not TERMINAL_RE.search(sliced):
                            sliced = sliced.rstrip(",;:- ") + "."
                        kept_sents.append(sliced)
                    break
            chunk_txt = " ".join(kept_sents).strip()
        tok_count_i = len(tokenizer.encode(chunk_txt, add_special_tokens=False))
        per_source_tokens.append(tok_count_i)
        packed_chunks.append(f"Source {idx}:\n{chunk_txt}")

    packet_text = "\n\n".join(packed_chunks)
    packet_ids = tokenizer.encode(packet_text, add_special_tokens=False)

    while len(packet_ids) > max_packet_tokens:
        excess = len(packet_ids) - max_packet_tokens
        packet_text = tokenizer.decode(
            packet_ids[: max_packet_tokens - max(8, excess)],
            skip_special_tokens=True,
        ).strip()
        last_dot = max(packet_text.rfind("."), packet_text.rfind("!"), packet_text.rfind("?"))
        if last_dot > len(packet_text) // 2:
            packet_text = packet_text[: last_dot + 1]
        packet_ids = tokenizer.encode(packet_text, add_special_tokens=False)

    return {
        "k_sources": k,
        "total_clean_sources_available": len(clean_sources),
        "packet_tokens": len(packet_ids),
        "packet_words": words_whitespace(packet_text),
        "per_source_tokens": per_source_tokens,
        "packet_sha256": sha256_hex(packet_text),
        "packet_text": packet_text,
    }
