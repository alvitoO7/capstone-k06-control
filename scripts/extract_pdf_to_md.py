#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pymupdf4llm>=0.0.17"]
# ///
"""Extract any PDF (KAK, Buku Panduan, Petunjuk Tugas, papers) to clean Markdown."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import pymupdf
import pymupdf4llm


def clean_stem(stem: str) -> str:
    return re.sub(r"\s+", "_", stem.strip())


def extract_fast(pdf_path: Path) -> list[str]:
    doc = pymupdf.open(str(pdf_path))
    pages = [page.get_text("text").strip() for page in doc]
    doc.close()
    return pages


def extract_rich(pdf_path: Path) -> list[str]:
    try:
        chunks = pymupdf4llm.to_markdown(str(pdf_path), page_chunks=True, show_progress=False)
    except TypeError:
        chunks = pymupdf4llm.to_markdown(str(pdf_path), page_chunks=True)
    return [(c.get("text") or "").strip() if isinstance(c, dict) else str(c).strip() for c in chunks]


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract a PDF to clean Markdown.")
    parser.add_argument("pdf_path", type=Path, help="Path to the source PDF file")
    parser.add_argument("-o", "--out", type=Path, default=None, help="Output .md path (defaults to references/<stem>.md)")
    parser.add_argument("--fast", action="store_true", help="Force fast native text extraction (auto for >25 pages)")
    parser.add_argument("--rich", action="store_true", help="Force rich pymupdf4llm table/layout extraction")
    args = parser.parse_args()

    pdf_path = args.pdf_path.expanduser().resolve()
    if not pdf_path.exists():
        print(f"[ERROR] PDF not found: {pdf_path}", file=sys.stderr)
        return 2

    repo_root = Path(__file__).resolve().parent.parent
    out_path = (
        args.out.expanduser().resolve()
        if args.out is not None
        else (repo_root / "references" / f"{clean_stem(pdf_path.stem)}.md")
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(str(pdf_path))
    page_count = len(doc)
    doc.close()

    use_fast = args.fast or (not args.rich and page_count > 25)
    pages = extract_fast(pdf_path) if use_fast else extract_rich(pdf_path)

    total_pages = len(pages)
    low_text_pages: list[int] = []
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = [
        f"# {pdf_path.name}",
        "",
        f"- **Source:** `{pdf_path}`",
        f"- **Pages:** {total_pages}",
        f"- **Mode:** {'fast' if use_fast else 'rich'}",
        f"- **Extracted:** {stamp}",
        "",
        "---",
        "",
    ]

    for idx, text in enumerate(pages, 1):
        if len(text) < 20:
            low_text_pages.append(idx)
        lines.append(f"## Page {idx} / {total_pages}")
        lines.append("")
        lines.append(text if text else "_(No selectable text on this page)_")
        lines.append("")

    content = "\n".join(lines).rstrip() + "\n"
    out_path.write_text(content, encoding="utf-8", newline="\n")

    if low_text_pages:
        print(f"[WARN] Low/no selectable text (<20 chars) on page(s): {low_text_pages}")
    print(f"[OK] Extracted {total_pages} pages ({len(content.encode('utf-8'))} bytes, {'fast' if use_fast else 'rich'}) -> {out_path}")
    return 0


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
