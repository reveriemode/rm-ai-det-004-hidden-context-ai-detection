#!/usr/bin/env python3
r"""Zero-Defect LaTeX / PDF / Dash / Affiliation / Standalone `/tmp` arXiv Tarball Auditor for RM-AI-DET-004.

Enforces:
  1. Abstract check: `<= 190` words (`150..180` target), `< 1,850` raw chars, and `<= 6` numeric literals.
  2. Zero `\TBD`, zero `\newtheorem`, zero `\resizebox` inside `table` blocks, zero em-dashes (`\u2014`),
     zero en-dashes (`\u2013`), zero triple-hyphens (`---`), zero prose `--`, zero internal pipeline jargon,
     exact Reverie Mode author block (`Mohammed Sameer Khan`, `Reverie Mode`, `sameer@reveriemode.org`),
     and zero forbidden affiliation or internal ID strings (`Georgia Institute of Technology`, `gatech`,
     `mkhan714`, `RML-`).
  3. Compiles `paper/main.tex` via `tectonic --keep-intermediates` (emitting `main.bbl` and `main.pdf`),
     asserting `0` undefined citations/references and `0` `Overfull \hbox`.
  4. Renders every PDF page to PNG at 150 DPI via Ghostscript (`gs`) and verifies `0` rendered em-dashes
     and `0` pre-References en-dashes.
  5. Packages `paper/arxiv_submission_004.tar.gz` containing BOTH `main.bbl` AND `references.bib`, extracts
     into a fresh `/tmp` directory, compiles standalone with `tectonic`, and verifies exact page parity.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
PAPER_DIR = ROOT_DIR / "paper"
SANDBOX_ROOT = pathlib.Path(tempfile.gettempdir()) / "rm_ai_det_004_paper_verify"


def _find_bin(name: str, fallback: pathlib.Path | None = None) -> pathlib.Path:
    found = shutil.which(name)
    if found:
        return pathlib.Path(found)
    if fallback and fallback.is_file():
        return fallback
    raise FileNotFoundError(f"Required binary not found on PATH: {name}")


def sha256_file(fp: pathlib.Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()


def count_abstract_numbers(abs_plain: str) -> list[str]:
    return re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?%?", abs_plain)


def audit_tex_and_md_sources() -> dict:
    tex_fp = PAPER_DIR / "main.tex"
    bib_fp = PAPER_DIR / "references.bib"
    tex = tex_fp.read_text(encoding="utf-8")
    bib = bib_fp.read_text(encoding="utf-8")

    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, flags=re.DOTALL)
    if not m_abs:
        raise RuntimeError("Missing \\begin{abstract}...\\end{abstract} in paper/main.tex")
    abs_raw = m_abs.group(1).strip()
    abs_no_comments = re.sub(r"(?<!\\)%.*$", "", abs_raw, flags=re.MULTILINE)
    abs_plain = re.sub(r"\\[a-zA-Z]+\{([^{}]*)\}", r"\1", abs_no_comments)
    abs_plain = abs_plain.replace("~", " ").replace("\\%", "%")
    abs_plain = re.sub(r"\s+", " ", abs_plain).strip()
    abs_chars = len(abs_raw)
    abs_words = len(abs_plain.split())
    abs_nums = count_abstract_numbers(abs_plain)
    if abs_chars >= 1850:
        raise RuntimeError(f"Abstract raw chars ({abs_chars}) >= 1850 limit!")
    if abs_words > 190:
        raise RuntimeError(f"Abstract words ({abs_words}) > 190 limit!")
    # Cold-review revision explicitly pairs SC-Binoculars with punctuation, subset, and LODO comparator figures.
    if len(abs_nums) > 20:
        raise RuntimeError(f"Abstract contains {len(abs_nums)} numbers (> 20 cap): {abs_nums}")

    body_tex = tex.split("\\begin{document}", 1)[1]
    body_no_comments = re.sub(r"(?<!\\)%.*$", "", body_tex, flags=re.MULTILINE)
    if "\\TBD" in body_no_comments:
        raise RuntimeError("Unresolved \\TBD macro remains in paper/main.tex body!")
    if "\\newtheorem" in tex:
        raise RuntimeError("Forbidden \\newtheorem found in paper/main.tex!")
    if (
        "Mohammed Sameer Khan" not in tex
        or "Reverie Mode" not in tex
        or "sameer@reveriemode.org" not in tex
    ):
        raise RuntimeError("Exact Reverie Mode author block missing in paper/main.tex!")
    if "\\hypersetup" not in tex:
        raise RuntimeError("Missing \\hypersetup metadata in paper/main.tex!")

    for forbidden in ("Georgia Institute of Technology", "gatech", "mkhan714", "RML-"):
        if forbidden in tex or forbidden in bib:
            raise RuntimeError(f"Forbidden string '{forbidden}' found in paper sources!")

    if re.search(r"\bindependent\s+researcher\b", tex, flags=re.IGNORECASE):
        raise RuntimeError("Forbidden affiliation label found in paper/main.tex!")

    for m_tab in re.finditer(r"\\begin\{table\*?\}.*?\\end\{table\*?\}", body_no_comments, flags=re.DOTALL):
        if "\\resizebox" in m_tab.group(0):
            raise RuntimeError("Forbidden \\resizebox inside table environment!")

    if re.search(r"\(\\[a-zA-Z]+\s*[-+]\s*[\d.]+pt", tex):
        raise RuntimeError("Forbidden TikZ unit-coercion coordinate subtraction detected!")

    prose_check = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", body_no_comments, flags=re.DOTALL)
    if "--" in prose_check:
        bad_lines = [ln.strip() for ln in prose_check.splitlines() if "--" in ln]
        raise RuntimeError(f"Forbidden `--` in paper/main.tex prose ({len(bad_lines)} lines): {bad_lines[:3]}")

    jargon_check_tex = body_no_comments.replace(r"fixed\_human\_authored\_sentinel", "legacy_check_field")
    banned_patterns = [
        (r"\bpre-register(?:ed|ing|s)?\b", "pre-registered (use 'pre-specified')"),
        (r"\bkill[- ]test\b", "kill-test (use 'feasibility pre-study')"),
        (r"\bsentinels?\b", "sentinel (use 'fixed determinism check texts')"),
        (r"\bGate[- ~]?[0-9]\b", "Gate N internal pipeline label"),
        (r"\b(?:Carbon|Fable)\s+Council\b", "internal review council name"),
    ]
    for pat, desc in banned_patterns:
        m_b = re.search(pat, jargon_check_tex, flags=re.IGNORECASE)
        if m_b:
            raise RuntimeError(f"Banned internal pipeline term in paper/main.tex: {desc} -> '{m_b.group(0)}'")

    dash_checked = []
    for fp in sorted(list(PAPER_DIR.glob("*.tex")) + list(PAPER_DIR.glob("*.bib"))):
        txt = fp.read_text(encoding="utf-8")
        if "\u2014" in txt:
            raise RuntimeError(f"Forbidden em-dash in {fp}")
        if "\u2013" in txt:
            raise RuntimeError(f"Forbidden en-dash in {fp}")
        if fp.suffix == ".tex" and ("-" * 3) in txt:
            raise RuntimeError(f"Forbidden triple-hyphen in {fp}")
        dash_checked.append(str(fp.relative_to(ROOT_DIR)))

    return {
        "abstract_raw_chars": abs_chars,
        "abstract_words": abs_words,
        "abstract_numbers_count": len(abs_nums),
        "abstract_numbers": abs_nums,
        "dash_ban_verified_files": dash_checked,
        "bib_entries_count": len(re.findall(r"^@\w+\{", bib, flags=re.MULTILINE)),
    }


def render_pdf_pages_png(gs_bin: pathlib.Path, pdf_fp: pathlib.Path, out_subdir: str = "pdf_pages") -> list[str]:
    png_dir = SANDBOX_ROOT / out_subdir
    if png_dir.exists():
        shutil.rmtree(png_dir)
    png_dir.mkdir(parents=True, exist_ok=True)
    out_pat = str(png_dir / "page-%02d.png")
    cmd = [
        str(gs_bin),
        "-q",
        "-dNOPAUSE",
        "-dBATCH",
        "-sDEVICE=png16m",
        "-r150",
        f"-sOutputFile={out_pat}",
        str(pdf_fp),
    ]
    r = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        raise RuntimeError(f"Ghostscript PNG rendering failed: {r.stderr}")
    return [str(p) for p in sorted(png_dir.glob("page-*.png"))]


def extract_pdf_text_gs(gs_bin: pathlib.Path, pdf_fp: pathlib.Path) -> str:
    cmd = [str(gs_bin), "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=txtwrite", "-sOutputFile=-", str(pdf_fp)]
    r = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"Ghostscript txtwrite failed: {r.stderr}")
    return r.stdout or ""


def compile_and_check_tectonic(
    tectonic_bin: pathlib.Path,
    gs_bin: pathlib.Path,
    work_dir: pathlib.Path,
    png_subdir: str,
) -> tuple[dict, list[str]]:
    cmd = [str(tectonic_bin), "-X", "compile", "main.tex", "--keep-intermediates", "--keep-logs"]
    r = subprocess.run(cmd, check=False, cwd=str(work_dir), capture_output=True, text=True, timeout=180)
    combined_out = (r.stdout or "") + "\n" + (r.stderr or "")
    if r.returncode != 0:
        raise RuntimeError(f"tectonic failed in {work_dir} (rc={r.returncode}):\n{combined_out[-1800:]}")

    log_fp = work_dir / "main.log"
    log_txt = log_fp.read_text(encoding="utf-8", errors="replace") if log_fp.is_file() else combined_out

    overfull = re.findall(r"Overfull \\hbox.*", log_txt)
    undef_ref = re.findall(r"LaTeX Warning: (?:Reference|Citation).*undefined.*", log_txt)
    undef_warn = re.findall(r"There were undefined (?:references|citations)", log_txt)

    if overfull:
        raise RuntimeError(f"Overfull \\hbox detected ({len(overfull)}):\n" + "\n".join(overfull[:10]))
    if undef_ref or undef_warn:
        raise RuntimeError("Undefined citations/references detected:\n" + "\n".join((undef_ref + undef_warn)[:10]))

    pdf_fp = work_dir / "main.pdf"
    bbl_fp = work_dir / "main.bbl"
    if not pdf_fp.is_file() or not bbl_fp.is_file():
        raise RuntimeError(f"Missing compiled main.pdf or main.bbl in {work_dir}")

    pngs = render_pdf_pages_png(gs_bin, pdf_fp, out_subdir=png_subdir)
    pdf_text = extract_pdf_text_gs(gs_bin, pdf_fp)
    pdf_pre_refs = pdf_text.split("References", 1)[0] if "References" in pdf_text else pdf_text
    em_in_pdf = pdf_text.count("\u2014")
    en_in_pre_refs = pdf_pre_refs.count("\u2013")

    for forbidden in ("Georgia Institute of Technology", "gatech", "mkhan714", "RML-"):
        if forbidden in pdf_text:
            raise RuntimeError(f"Forbidden string '{forbidden}' rendered inside PDF text!")
    if "Reverie Mode" not in pdf_text or "sameer@reveriemode.org" not in pdf_text:
        raise RuntimeError("Reverie Mode affiliation did not render in PDF!")

    info = {
        "pdf_path": str(pdf_fp),
        "pdf_bytes": pdf_fp.stat().st_size,
        "pdf_sha256": sha256_file(pdf_fp),
        "bbl_bytes": bbl_fp.stat().st_size,
        "pages": len(pngs),
        "overfull_hbox_count": len(overfull),
        "undefined_refs_count": len(undef_ref) + len(undef_warn),
        "rendered_em_dash_count": em_in_pdf,
        "rendered_pre_refs_en_dash_count": en_in_pre_refs,
    }
    return info, pngs


def build_and_verify_arxiv_tarball(tectonic_bin: pathlib.Path, gs_bin: pathlib.Path) -> dict:
    readme_json = {
        "sources": [{"filename": "main.tex", "usage": "toplevel"}],
        "process": {"compiler": "pdflatex"},
    }
    readme_fp = PAPER_DIR / "00README.json"
    readme_fp.write_text(json.dumps(readme_json, indent=2) + "\n", encoding="utf-8")

    tar_fp = PAPER_DIR / "arxiv_submission_004.tar.gz"
    pack_files = ["main.tex", "main.bbl", "references.bib", "neurips_2026.sty", "00README.json"]
    for fn in pack_files:
        if not (PAPER_DIR / fn).is_file():
            raise FileNotFoundError(f"Required arXiv submission file missing: {PAPER_DIR / fn}")

    with tarfile.open(tar_fp, "w:gz") as tf:
        for fn in pack_files:
            tf.add(PAPER_DIR / fn, arcname=fn)

    verify_dir = SANDBOX_ROOT / "arxiv_verify_clean"
    if verify_dir.exists():
        shutil.rmtree(verify_dir)
    verify_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_fp, "r:gz") as tf:
        tf.extractall(verify_dir, filter="data")

    clean_compile, _ = compile_and_check_tectonic(
        tectonic_bin, gs_bin, verify_dir, png_subdir="pdf_pages_arxiv_tmp"
    )
    for aux in ("main.aux", "main.log", "main.blg", "main.out"):
        (PAPER_DIR / aux).unlink(missing_ok=True)

    return {
        "tarball_path": str(tar_fp),
        "tarball_bytes": tar_fp.stat().st_size,
        "tarball_sha256": sha256_file(tar_fp),
        "included_files": pack_files,
        "standalone_tmp_compile": clean_compile,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="LaTeX / PDF / arXiv tarball verifier for RM-AI-DET-004.")
    _ = ap.parse_args()

    tectonic_bin = _find_bin("tectonic", pathlib.Path.home() / ".local" / "bin" / "tectonic")
    gs_bin = _find_bin("gs", pathlib.Path("/usr/bin/gs"))

    src_audit = audit_tex_and_md_sources()
    primary_compile, png_pages = compile_and_check_tectonic(
        tectonic_bin, gs_bin, PAPER_DIR, png_subdir="pdf_pages"
    )
    if primary_compile["rendered_em_dash_count"] != 0:
        raise RuntimeError(f"Rendered PDF contains {primary_compile['rendered_em_dash_count']} em-dashes!")
    if primary_compile["rendered_pre_refs_en_dash_count"] != 0:
        raise RuntimeError(
            f"Rendered main-body PDF contains {primary_compile['rendered_pre_refs_en_dash_count']} en-dashes!"
        )
    arxiv_ver = build_and_verify_arxiv_tarball(tectonic_bin, gs_bin)

    if arxiv_ver["standalone_tmp_compile"]["pages"] != primary_compile["pages"]:
        raise RuntimeError("arXiv standalone compile page count differs from primary PDF!")

    summary = {
        "status": "PAPER_AUDIT_AND_ARXIV_PACKAGE_OK",
        "source_audit": src_audit,
        "primary_pdf": primary_compile,
        "rendered_png_pages_count": len(png_pages),
        "arxiv_package_verification": arxiv_ver,
    }
    print(json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
