#!/usr/bin/env python3
"""Generate publication headline SVG figure and website interactive JSON from locked RM-AI-DET-004 results."""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIN_RES = ROOT / "results" / "main" / "main_analysis_results.json"
PLAIN_RES = ROOT / "results" / "main" / "plain_check_raw_recomputation.json"
OUT_SVG = ROOT / "assets" / "fig_hidden_context_headline.svg"
OUT_JSON = ROOT / "assets" / "interactive_data.json"


def _fmt_pct(val: float) -> str:
    return f"{val:.1f}%"


def build_interactive_payload(main_obj: dict, plain_obj: dict) -> dict:
    armd = plain_obj["armd_within_domain"]
    m_curve = main_obj["study3_arm_s"]["partial_source_m_curve_150_clusters"]
    armz = main_obj["study1_arm_z"]["tiers_table"]

    # Extract domain-level Qwen Binoculars AUROC from main_analysis_results.json
    lex_binoc = main_obj["study2_arm_d"]["multi_lexsum_300_clusters"]["by_condition"]
    news_binoc = main_obj["study2_arm_d"]["multi_news_300_clusters"]["by_condition"]

    cond_order = [
        ("cold_k0", "Cold k=0"),
        ("grounded_k1", "Grounded k=1"),
        ("grounded_k3", "Grounded k=3"),
        ("grounded_k46", "Grounded k=4-6"),
        ("agentic3_k46", "Agentic-3"),
        ("noquote_k6", "NoQuote"),
    ]

    domains_payload = {}
    for dom_key, dom_label, binoc_src in [
        ("multi_lexsum", "Multi-LexSum (Legal Dockets)", lex_binoc),
        ("multi_news", "Multi-News (Wire Reports)", news_binoc),
    ]:
        rows = []
        for ck, clabel in cond_order:
            p_row = armd[dom_key][ck]
            b_row = binoc_src[ck]
            rows.append(
                {
                    "key": ck,
                    "label": clabel,
                    "n": p_row["n"],
                    "pangram_broad_ai_or_mixed_pct": p_row["pg_broad_ai_or_mixed_pct"],
                    "pangram_headline_ai_pct": p_row["pg_headline_ai_detected_or_generated_pct"],
                    "pangram_headline_downgraded_pct": p_row["pg_headline_downgraded_pct"],
                    "pangram_mix_hum_pct": p_row["pg_non_strict_ai_pct"],
                    "pangram_mix_hum_k": p_row["pg_non_strict_ai_k"],
                    "sapling_fnr_pct": p_row["sp_below_05_pct"],
                    "qwen_binoculars_auroc": round(float(b_row["tier3_binoculars_auroc"]), 4),
                    "overlap_5gram_pct": round(float(b_row["overlap_5gram_pct_mean"]), 2),
                    "proxy_lcg": round(float(b_row["proxy_lcg_nats_per_tok_mean"]), 4),
                }
            )
        domains_payload[dom_key] = {"label": dom_label, "conditions": rows}

    partial_points = [
        {
            "m": "m = 0",
            "label": "No sources (uncond.)",
            "sc_binoculars": round(float(m_curve["m0_uncond"]["binoculars_auroc"]), 4),
            "sc_fastdetect_floor": round(float(m_curve["m0_uncond"]["fastdetect_floor_auroc"]), 4),
            "sc_binoculars_tpr5": round(float(m_curve["m0_uncond"]["binoculars_tpr5_pct"]), 2),
            "mean_lcg": round(float(m_curve["m0_uncond"]["mean_lcg_ai"]), 4),
        },
        {
            "m": "m = 1",
            "label": "1 source in context",
            "sc_binoculars": round(float(m_curve["m1"]["sc_binoculars_auroc"]), 4),
            "sc_fastdetect_floor": round(float(m_curve["m1"]["sc_fastdetect_floor_auroc"]), 4),
            "sc_binoculars_tpr5": round(float(m_curve["m1"]["sc_binoculars_tpr5_pct"]), 2),
            "mean_lcg": round(float(m_curve["m1"]["mean_lcg_ai"]), 4),
        },
        {
            "m": "m = 2",
            "label": "2 sources in context",
            "sc_binoculars": round(float(m_curve["m2"]["sc_binoculars_auroc"]), 4),
            "sc_fastdetect_floor": round(float(m_curve["m2"]["sc_fastdetect_floor_auroc"]), 4),
            "sc_binoculars_tpr5": round(float(m_curve["m2"]["sc_binoculars_tpr5_pct"]), 2),
            "mean_lcg": round(float(m_curve["m2"]["mean_lcg_ai"]), 4),
        },
        {
            "m": "m = 4",
            "label": "4 sources in context",
            "sc_binoculars": round(float(m_curve["m4"]["sc_binoculars_auroc"]), 4),
            "sc_fastdetect_floor": round(float(m_curve["m4"]["sc_fastdetect_floor_auroc"]), 4),
            "sc_binoculars_tpr5": round(float(m_curve["m4"]["sc_binoculars_tpr5_pct"]), 2),
            "mean_lcg": round(float(m_curve["m4"]["mean_lcg_ai"]), 4),
        },
        {
            "m": "Full",
            "label": "Full packet (k in 4-6)",
            "sc_binoculars": round(float(m_curve["m_full_k46"]["sc_binoculars_auroc"]), 4),
            "sc_fastdetect_floor": round(float(m_curve["m_full_k46"]["sc_fastdetect_floor_auroc"]), 4),
            "sc_binoculars_tpr5": round(float(m_curve["m_full_k46"]["sc_binoculars_tpr5_pct"]), 2),
            "mean_lcg": round(float(m_curve["m_full_k46"]["mean_lcg_ai"]), 4),
        },
    ]

    armz_tiers = []
    for tk, tlab in [
        ("thinking_low", "Low"),
        ("thinking_medium", "Medium"),
        ("thinking_off", "Default"),
        ("thinking_high", "High"),
        ("thinking_extended", "Extended"),
    ]:
        t = armz[tk]
        armz_tiers.append(
            {
                "tier": tlab,
                "n_comm": t["n_commercial"],
                "mean_toks_comm": round(float(t["mean_reported_thinking_tokens_commercial"]), 1),
                "mean_toks_open": round(float(t["mean_reported_thinking_tokens"]), 1),
                "pangram_miss_k": t["pangram_strict_miss_count"],
                "sapling_miss_k": t["sapling_fnr_05_count"],
                "editlens_fnr_pct": round(float(t["editlens_fnr_at_5pct_fpr_pct"]), 2),
                "qwen_binoculars_auroc": round(float(t["tier3_binoculars_auroc"]), 4),
            }
        )

    return {
        "report_id": "RM-AI-DET-004",
        "arm_d_domains": domains_payload,
        "partial_packet_recovery": {
            "n_clusters": 150,
            "d_wrong_sc_binoculars": round(float(m_curve["d_wrong_150_exact"]["sc_binoculars_auroc"]), 4),
            "d_wrong_sc_fastdetect_floor": round(
                float(m_curve["d_wrong_150_exact"]["sc_fastdetect_floor_auroc"]), 4
            ),
            "points": partial_points,
        },
        "arm_z_tiers": armz_tiers,
    }


def build_headline_svg(payload: dict) -> str:
    """Render a clean 2-panel archival-ivory SVG figure matching paper Figure 3 data."""
    lex = payload["arm_d_domains"]["multi_lexsum"]["conditions"]
    news = payload["arm_d_domains"]["multi_news"]["conditions"]
    rec = payload["partial_packet_recovery"]
    pts = rec["points"]

    w, h = 1120, 460
    # Left panel: Pangram 4.2 3-way Mix+Hum (%) across source counts & standalone full-packet workflows
    p1_x0, p1_x1, p1_y0, p1_y1 = 78, 526, 78, 376
    # Right panel: SC-Detect partial-packet recovery (AUROC) across m=0..Full
    p2_x0, p2_x1, p2_y0, p2_y1 = 628, 1076, 78, 376

    def y1(pct: float) -> float:
        return p1_y1 - (pct / 48.0) * (p1_y1 - p1_y0)

    def y2(auroc: float) -> float:
        return p2_y1 - ((auroc - 0.15) / 0.88) * (p2_y1 - p2_y0)

    xs1 = [110, 184, 258, 336, 428, 496]
    labels1 = ["k=0", "k=1", "k=3", "k=4-6", "Ag-3", "NoQ"]
    xs2 = [656, 756, 856, 956, 1052]

    news_curve = " ".join(
        f"{'M' if i == 0 else 'L'}{xs1[i]:.1f},{y1(news[i]['pangram_mix_hum_pct']):.1f}" for i in range(4)
    )
    lex_curve = " ".join(
        f"{'M' if i == 0 else 'L'}{xs1[i]:.1f},{y1(lex[i]['pangram_mix_hum_pct']):.1f}" for i in range(4)
    )

    scb_curve = " ".join(
        f"{'M' if i == 0 else 'L'}{xs2[i]:.1f},{y2(pts[i]['sc_binoculars']):.1f}" for i in range(len(pts))
    )
    scf_curve = " ".join(
        f"{'M' if i == 0 else 'L'}{xs2[i]:.1f},{y2(pts[i]['sc_fastdetect_floor']):.1f}" for i in range(len(pts))
    )
    y_wrong = y2(rec["d_wrong_sc_binoculars"])

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Pangram 4.2 three-way Mix+Hum label shifts and SC-Detect partial-packet AUROC recovery">',
        "  <style>",
        "    text { font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #1C1113; }",
        "    .mono { font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace; }",
        "    .title { font-size: 14.5px; font-weight: 600; fill: #1C1113; }",
        "    .sub { font-size: 11px; fill: #56464A; }",
        "    .axis { font-size: 10.5px; fill: #56464A; }",
        "    .ann { font-size: 10.5px; font-weight: 600; }",
        "  </style>",
        f'  <rect width="{w}" height="{h}" rx="6" fill="#FAF8F5" stroke="#E5DDD6" stroke-width="1"/>',
        '  <text x="78" y="34" class="title">(a) Commercial 3-Way Mix+Hum Shift Across Source Count (%)</text>',
        '  <text x="78" y="52" class="sub">Pangram 4.2 stays 94.2% AI headline overall while shifting phrase-heavy summaries into Mixed</text>',
        '  <text x="628" y="34" class="title">(b) Open SC-Detect Recovery Across Supplied Sources (AUROC)</text>',
        '  <text x="628" y="52" class="sub">150 balanced 3-domain clusters (60 legal, 60 news, 30 science) vs. wrong-packet control</text>',
        # Shaded standalone full-packet ablation zone in Panel A
        f'  <rect x="386" y="{p1_y0}" width="{p1_x1 - 386}" height="{p1_y1 - p1_y0}" fill="#F2ECE6" opacity="0.72"/>',
        f'  <line x1="386" y1="{p1_y0}" x2="386" y2="{p1_y1}" stroke="#B8A9AD" stroke-width="1" stroke-dasharray="4 4"/>',
        '  <text x="456" y="96" text-anchor="middle" class="mono axis">FULL-PKT ABLATIONS</text>',
    ]

    # Panel A grid + ticks
    for pct in (0, 10, 20, 30, 40):
        yy = y1(pct)
        lines.append(f'  <line x1="{p1_x0}" y1="{yy:.1f}" x2="{p1_x1}" y2="{yy:.1f}" stroke="#E4DBD4" stroke-width="1"/>')
        lines.append(f'  <text x="{p1_x0 - 10}" y="{yy + 3.5:.1f}" text-anchor="end" class="mono axis">{pct}%</text>')
    lines.append(f'  <line x1="{p1_x0}" y1="{p1_y1}" x2="{p1_x1}" y2="{p1_y1}" stroke="#56464A" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{p1_x0}" y1="{p1_y0}" x2="{p1_x0}" y2="{p1_y1}" stroke="#56464A" stroke-width="1.2"/>')
    for x_pos, lbl in zip(xs1, labels1):
        lines.append(f'  <line x1="{x_pos}" y1="{p1_y1}" x2="{x_pos}" y2="{p1_y1 + 5}" stroke="#56464A" stroke-width="1"/>')
        lines.append(f'  <text x="{x_pos}" y="{p1_y1 + 20}" text-anchor="middle" class="mono axis">{lbl}</text>')
    lines.append(f'  <text x="{(p1_x0 + p1_x1) / 2:.1f}" y="{h - 24}" text-anchor="middle" class="sub">Source count k and standalone full-packet controls</text>')

    # Panel A curves (Multi-News in Royal Maroon #6E1423, Multi-LexSum in Deep Slate #264A73)
    lines.append(f'  <path d="{news_curve}" fill="none" stroke="#6E1423" stroke-width="2.6" stroke-linejoin="round"/>')
    lines.append(f'  <path d="{lex_curve}" fill="none" stroke="#264A73" stroke-width="2.6" stroke-linejoin="round"/>')
    for i in range(4):
        ny = y1(news[i]["pangram_mix_hum_pct"])
        ly = y1(lex[i]["pangram_mix_hum_pct"])
        lines.append(f'  <circle cx="{xs1[i]}" cy="{ny:.1f}" r="4.2" fill="#6E1423" stroke="#FAF8F5" stroke-width="1.2"/>')
        lines.append(f'  <circle cx="{xs1[i]}" cy="{ly:.1f}" r="4.2" fill="#264A73" stroke="#FAF8F5" stroke-width="1.2"/>')

    # Standalone stems for Agentic-3 and NoQuote
    for idx_cond, x_center in ((4, xs1[4]), (5, xs1[5])):
        ny = y1(news[idx_cond]["pangram_mix_hum_pct"])
        ly = y1(lex[idx_cond]["pangram_mix_hum_pct"])
        lines.append(f'  <line x1="{x_center - 8}" y1="{p1_y1}" x2="{x_center - 8}" y2="{ny:.1f}" stroke="#6E1423" stroke-width="1.8" stroke-dasharray="3 3"/>')
        lines.append(f'  <circle cx="{x_center - 8}" cy="{ny:.1f}" r="4.3" fill="#6E1423" stroke="#FAF8F5" stroke-width="1.2"/>')
        lines.append(f'  <line x1="{x_center + 8}" y1="{p1_y1}" x2="{x_center + 8}" y2="{ly:.1f}" stroke="#264A73" stroke-width="1.8" stroke-dasharray="3 3"/>')
        lines.append(f'  <circle cx="{x_center + 8}" cy="{ly:.1f}" r="4.3" fill="#264A73" stroke="#FAF8F5" stroke-width="1.2"/>')

    lines.append(f'  <text x="{xs1[1] + 10}" y="{y1(news[1]["pangram_mix_hum_pct"]) - 6:.1f}" class="ann" fill="#6E1423">Multi-News: {_fmt_pct(news[1]["pangram_mix_hum_pct"])} at k=1</text>')
    lines.append(f'  <text x="{xs1[2] + 4}" y="{y1(lex[2]["pangram_mix_hum_pct"]) + 42:.1f}" text-anchor="middle" class="ann" fill="#264A73">Multi-LexSum: {_fmt_pct(lex[3]["pangram_mix_hum_pct"])} at k=4-6</text>')

    # Panel B grid + ticks
    for av in (0.2, 0.4, 0.6, 0.8, 1.0):
        yy = y2(av)
        dash = ' stroke-dasharray="4 4"' if abs(av - 0.5) < 1e-6 else ""
        lines.append(f'  <line x1="{p2_x0}" y1="{yy:.1f}" x2="{p2_x1}" y2="{yy:.1f}" stroke="#E4DBD4" stroke-width="1"{dash}/>')
        lines.append(f'  <text x="{p2_x0 - 10}" y="{yy + 3.5:.1f}" text-anchor="end" class="mono axis">{av:.1f}</text>')
    # Random chance reference line at 0.50
    y_half = y2(0.50)
    lines.append(f'  <line x1="{p2_x0}" y1="{y_half:.1f}" x2="{p2_x1}" y2="{y_half:.1f}" stroke="#B8A9AD" stroke-width="1" stroke-dasharray="3 4"/>')
    lines.append(f'  <text x="{p2_x1 - 4}" y="{y_half - 5:.1f}" text-anchor="end" class="mono axis">RANDOM CHANCE (0.50)</text>')

    lines.append(f'  <line x1="{p2_x0}" y1="{p2_y1}" x2="{p2_x1}" y2="{p2_y1}" stroke="#56464A" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{p2_x0}" y1="{p2_y0}" x2="{p2_x0}" y2="{p2_y1}" stroke="#56464A" stroke-width="1.2"/>')
    for x_pos, pt in zip(xs2, pts):
        lines.append(f'  <line x1="{x_pos}" y1="{p2_y1}" x2="{x_pos}" y2="{p2_y1 + 5}" stroke="#56464A" stroke-width="1"/>')
        lines.append(f'  <text x="{x_pos}" y="{p2_y1 + 20}" text-anchor="middle" class="mono axis">{pt["m"]}</text>')
    lines.append(f'  <text x="{(p2_x0 + p2_x1) / 2:.1f}" y="{h - 24}" text-anchor="middle" class="sub">Number of true cited sources m placed into verifier context</text>')

    # Wrong packet control line
    lines.append(f'  <line x1="{p2_x0 + 8}" y1="{y_wrong:.1f}" x2="{p2_x1 - 8}" y2="{y_wrong:.1f}" stroke="#7A6A6E" stroke-width="1.6" stroke-dasharray="6 4"/>')
    lines.append(f'  <text x="{p2_x1 - 10}" y="{y_wrong + 15:.1f}" text-anchor="end" class="mono axis">Wrong packet D_wrong ({rec["d_wrong_sc_binoculars"]:.4f})</text>')

    # Panel B recovery curves
    lines.append(f'  <path d="{scf_curve}" fill="none" stroke="#8C4A63" stroke-width="2.2" stroke-dasharray="6 4" stroke-linejoin="round"/>')
    lines.append(f'  <path d="{scb_curve}" fill="none" stroke="#6E1423" stroke-width="2.8" stroke-linejoin="round"/>')
    for x_pos, pt in zip(xs2, pts):
        yb = y2(pt["sc_binoculars"])
        yf = y2(pt["sc_fastdetect_floor"])
        lines.append(f'  <circle cx="{x_pos}" cy="{yf:.1f}" r="3.8" fill="#8C4A63" stroke="#FAF8F5" stroke-width="1.1"/>')
        lines.append(f'  <circle cx="{x_pos}" cy="{yb:.1f}" r="4.4" fill="#6E1423" stroke="#FAF8F5" stroke-width="1.2"/>')

    # Legend in Panel B top-left
    lines.append('  <line x1="646" y1="100" x2="674" y2="100" stroke="#6E1423" stroke-width="2.8"/>')
    lines.append('  <circle cx="660" cy="100" r="3.8" fill="#6E1423"/>')
    lines.append(f'  <text x="682" y="104" class="ann" fill="#6E1423">SC-Binoculars ({pts[0]["sc_binoculars"]:.4f} to {pts[-1]["sc_binoculars"]:.4f})</text>')
    lines.append('  <line x1="646" y1="122" x2="674" y2="122" stroke="#8C4A63" stroke-width="2.2" stroke-dasharray="6 4"/>')
    lines.append('  <circle cx="660" cy="122" r="3.4" fill="#8C4A63"/>')
    lines.append(f'  <text x="682" y="126" class="ann" fill="#8C4A63">Floored SC-FastDetect ({pts[0]["sc_fastdetect_floor"]:.4f} to {pts[-1]["sc_fastdetect_floor"]:.4f})</text>')

    lines.append("</svg>\n")
    return "\n".join(lines)


def main() -> int:
    main_obj = json.loads(MAIN_RES.read_text(encoding="utf-8"))
    plain_obj = json.loads(PLAIN_RES.read_text(encoding="utf-8"))
    payload = build_interactive_payload(main_obj, plain_obj)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    svg_text = build_headline_svg(payload)
    OUT_SVG.write_text(svg_text, encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({len(svg_text)} B) and {OUT_JSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
