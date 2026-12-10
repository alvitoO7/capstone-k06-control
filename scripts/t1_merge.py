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


def log(msg: str) -> None:
    print(msg, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"[merge] {msg}\n")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    docs, _, _ = _collect_open_word_docs()
    if any(str(d.Name).lower() == SRC.name.lower() for d in docs):
        log("ERROR close T1_rebuild.docx in Word first")
        return 2
    doc = _find_matching_open_doc(docs, "01_T1_Identifikasi", "Kelompok 06_Nahlayla Punta_Tugas 1.docx")
    if doc is None:
        log("ERROR open the T1 OneDrive master in Word first")
        return 2
    try:
        if bool(doc.AutoSaveOn):
            log("ERROR turn AutoSave OFF on the T1 master first")
            return 2
    except Exception:
        pass
    stage = WORK / "T1_merge_stage.docx"
    shutil.copy2(SRC, stage)  # insert from a copy so no lock can interfere
    log(f"master revisions before: {doc.Revisions.Count} | paragraphs: {doc.Paragraphs.Count}")
    doc.TrackRevisions = True
    splice(doc, 0, doc.Content.End - 1, stage, "T1 BODY")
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
    log(f"DONE revisions after: {doc.Revisions.Count} | track={doc.TrackRevisions} | "
        f"content controls={doc.ContentControls.Count} -> now press Ctrl+S in Word")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
