"""Shared COM helpers for the T6 v56 sync (live Word only, never disk writes on masters)."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from drain_cloud_queue import _collect_open_word_docs, _find_matching_open_doc  # noqa: E402

TARGET_STEM = "06_T6_Embodiment"
TARGET_DOC = "Kelompok 06_Nahlayla Punta_Tugas 6.docx"

def get_doc():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    docs, _, _ = _collect_open_word_docs()
    doc = _find_matching_open_doc(docs, TARGET_STEM, TARGET_DOC)
    if doc is None:
        raise SystemExit("[ERROR] T6 not open in Word")
    return doc

def ptext(p) -> str:
    return str(p.Range.Text).rstrip("\r\x07")

def style(p) -> str:
    try:
        return str(p.Style.NameLocal)
    except Exception:
        return "?"
