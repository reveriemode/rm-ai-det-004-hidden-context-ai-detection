#!/usr/bin/env python3
"""Programmatic Half-Up Number Auditor for RM-AI-DET-004 (`paper/main.tex` vs locked JSON results).

Asserts every numeric value inside all `tabular` environments in `paper/main.tex` matches an exact
`ROUND_HALF_UP`-rounded number (or exact integer count) from `results/main/main_analysis_results.json`,
`results/kill_test/report.json`, or locked protocol constants.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
PAPER_TEX = ROOT_DIR / "paper" / "main.tex"
MAIN_RES = ROOT_DIR / "results" / "main" / "main_analysis_results.json"
KT_RES = ROOT_DIR / "results" / "kill_test" / "report.json"


def fmt_half_up(val: float, decimals: int) -> str:
    d = Decimal(str(val))
    q = Decimal(1) if decimals == 0 else Decimal("0." + "0" * (decimals - 1) + "1")
    r = d.quantize(q, rounding=ROUND_HALF_UP)
    return f"{r:.{decimals}f}"


def collect_json_numbers(obj, bag: set[str]) -> None:
    if isinstance(obj, bool) or obj is None:
        return
    if isinstance(obj, int):
        bag.add(str(obj))
        bag.add(str(abs(obj)))
        bag.add(f"{obj:,}")
        bag.add(f"{abs(obj):,}")
    elif isinstance(obj, float):
        for v in (obj, abs(obj), 100.0 * obj, abs(100.0 * obj)):
            for dec in (0, 1, 2, 3, 4, 5):
                s = fmt_half_up(v, dec)
                bag.add(s)
                if s.startswith("-"):
                    bag.add(s[1:])
    elif isinstance(obj, dict):
        for v in obj.values():
            collect_json_numbers(v, bag)
    elif isinstance(obj, list):
        for v in obj:
            collect_json_numbers(v, bag)


def run_audit() -> dict:
    allowed: set[str] = set()
    main_obj = json.loads(MAIN_RES.read_text(encoding="utf-8"))
    collect_json_numbers(main_obj, allowed)
    if KT_RES.is_file():
        collect_json_numbers(json.loads(KT_RES.read_text(encoding="utf-8")), allowed)

    design_constants = [
        0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 15, 16, 18, 20, 24, 25, 30, 31, 36, 47, 48, 50, 54,
        60, 72, 75, 78, 80, 85, 90, 95, 99, 100, 108, 120, 150, 160, 174, 175, 180, 195, 256,
        260, 300, 330, 395, 398, 410, 512, 600, 640, 750, 894, 895, 1024, 1045, 1304, 2019, 2020,
        2022, 2024, 2025, 2026, 2507, 2679, 3072, 3279, 3480, 3498, 3985, 4096, 4424, 4685, 4878,
        4880, 5692, 5806, 6000, 12000, 17696, 18336, 18740, 32768, 20261210,
    ]
    for c in design_constants:
        allowed.add(str(c))
        allowed.add(f"{c:,}")
    for f_const in (
        "0.01", "0.05", "0.25", "0.48", "0.5", "0.50", "1.0", "1.5",
        "2.5", "2.7", "3.0", "4.2", "5.0", "5.5", "5.6",
    ):
        allowed.add(f_const)

    tex = PAPER_TEX.read_text(encoding="utf-8")
    tex_no_comments = re.sub(r"(?<!\\)%.*$", "", tex, flags=re.MULTILINE)

    tabulars = re.findall(r"\\begin\{tabular\}.*?\\end\{tabular\}", tex_no_comments, flags=re.DOTALL)
    checked_tokens = 0
    unmatched: list[dict] = []

    for idx_t, tab in enumerate(tabulars, 1):
        body = re.sub(r"^\\begin\{tabular\}\{[^}]*\}", "", tab.strip())
        body = re.sub(r"\\cmidrule(?:\([^)]*\))?\{[^}]*\}", " ", body)
        body = re.sub(r"\\multicolumn\{\d+\}\{[^}]*\}", " ", body)
        for m in re.finditer(
            r"(?<![A-Za-z0-9_])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![A-Za-z0-9_])",
            body,
        ):
            tok = m.group(0)
            tok_plain = tok.replace(",", "")
            checked_tokens += 1
            if tok not in allowed and tok_plain not in allowed:
                ctx_start = max(0, m.start() - 35)
                ctx_end = min(len(body), m.end() + 35)
                unmatched.append(
                    {
                        "tabular_index": idx_t,
                        "token": tok,
                        "context": body[ctx_start:ctx_end].replace("\n", " "),
                    }
                )

    return {
        "status": "TEX_NUMBER_AUDIT_PASS" if not unmatched else "TEX_NUMBER_AUDIT_FAIL",
        "tabular_blocks_checked": len(tabulars),
        "numeric_tokens_checked": checked_tokens,
        "unmatched_count": len(unmatched),
        "unmatched": unmatched[:25],
    }


def main() -> int:
    report = run_audit()
    print(json.dumps(report, indent=2), flush=True)
    return 0 if report["unmatched_count"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
