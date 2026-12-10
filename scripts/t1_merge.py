# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Merge T1_rebuild.docx into the open T1 OneDrive master as ONE tracked whole-body replacement.

PowerShell (repo root), with the T1 master open in Word, AutoSave OFF, T1_rebuild.docx CLOSED:
  uv run scripts/t1_merge.py
Then press Ctrl+S in Word and run:
  uv run scripts/check_docx_gate.py --from-open-word --as 01_T1_Identifikasi --baseline
Reuses scripts/v56/splice_t6.splice (tracked InsertFile + piecewise tracked delete; SEQ fields of the
old body unlinked with tracking off so DAFTAR TABEL does not count deleted captions). Never saves.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "v56"))
from drain_cloud_queue import _collect_open_word_docs, _find_matching_open_doc  # noqa: E402
from splice_t6 import splice  # noqa: E402

WORK = Path(r"E:\Kuliah\Capstone Mete\Revision Input\_t1_rebuild")
SRC = WORK / "T1_rebuild.docx"
LOG = WORK / "t1_rebuild.log"
TAG = "T1"  # overridden by scripts/chapter_rebuild.py
MASTER_STEM, MASTER_DOC = "01_T1_Identifikasi", "Kelompok 06_Nahlayla Punta_Tugas 1.docx"


def log(msg: str) -> None:
    print(msg, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"[merge] {msg}\n")


def styles(doc) -> None:
    """Make the master use the rebuild's style definitions and page setup (formatting only)."""
    import win32com.client as w
    doc.CopyStylesFromTemplate(str(SRC))
    log(f"styles copied from {SRC.name} (Normal, Heading 1/2, List Paragraph, Caption, TOC ...)")
    app = doc.Application
    src = app.Documents.Open(str(WORK / f"{TAG}_merge_stage.docx"), ReadOnly=True, AddToRecentFiles=False, Visible=False)
    try:
        sp = src.Sections(1).PageSetup
        attrs = ("PaperSize", "Orientation", "TopMargin", "BottomMargin", "LeftMargin", "RightMargin",
                 "Gutter", "HeaderDistance", "FooterDistance")
        vals = {a: getattr(sp, a) for a in attrs}
        for sec in doc.Sections:
            for a, v in vals.items():
                try:
                    setattr(sec.PageSetup, a, v)
                except Exception as e:  # noqa: BLE001
                    log(f"WARN page setup {a}: {e}")
        log("page setup copied: " + ", ".join(f"{a}={round(float(v), 1)}" for a, v in vals.items()))
    finally:
        src.Close(False)
    for coll in (doc.TablesOfContents, doc.TablesOfFigures):
        for t in coll:
            try:
                t.Update()
            except Exception:  # noqa: BLE001
                pass


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    docs, _, _ = _collect_open_word_docs()
    if any(str(d.Name).lower() == SRC.name.lower() for d in docs):
        log(f"ERROR close {SRC.name} in Word first")
        return 2
    doc = _find_matching_open_doc(docs, MASTER_STEM, MASTER_DOC)
    if doc is None:
        log(f"ERROR open the {TAG} OneDrive master in Word first")
        return 2
    try:
        if bool(doc.AutoSaveOn):
            log(f"ERROR turn AutoSave OFF on the {TAG} master first")
            return 2
    except Exception:
        pass
    stage = WORK / f"{TAG}_merge_stage.docx"
    shutil.copy2(SRC, stage)  # insert from a copy so no lock can interfere
    if "--styles" in sys.argv:  # formatting-only fix on an already merged master
        styles(doc)
        log("DONE styles -> check the document, then press Ctrl+S in Word")
        return 0
    log(f"master revisions before: {doc.Revisions.Count} | paragraphs: {doc.Paragraphs.Count}")
    doc.TrackRevisions = True
    splice(doc, 0, doc.Content.End - 1, stage, f"{TAG} BODY")
    # refresh generated lists in Final view, tracking off only for the field refresh
    v = doc.ActiveWindow.View
    pm, pv = int(v.RevisionsFilter.Markup), int(v.RevisionsFilter.View)
    try:
        doc.TrackRevisions = False
        v.RevisionsFilter.Markup = 0
        v.RevisionsFilter.View = 0
        for coll in (doc.TablesOfContents, doc.TablesOfFigures):
            for t in coll:
                try:
                    t.Update()
                except Exception as e:  # noqa: BLE001
                    log(f"WARN list update failed: {e}")
    finally:
        v.RevisionsFilter.Markup = pm
        v.RevisionsFilter.View = pv
        doc.TrackRevisions = True
    styles(doc)
    log(f"DONE revisions after: {doc.Revisions.Count} | track={doc.TrackRevisions} | "
        f"content controls={doc.ContentControls.Count} -> now press Ctrl+S in Word")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
