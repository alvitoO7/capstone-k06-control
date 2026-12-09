# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Splice staged v56 §D and Lampiran into T6 with tracked changes (live Word COM).

usage: splice_t6.py <stage_dir> --dryrun <copy.docx> [--pdf out.pdf]
       splice_t6.py <stage_dir> --live            (T6 master open in Word)
Tracked: InsertFile + delete of old ranges. Untracked (try/finally): unlink SEQ fields of the
captions inside the ranges being deleted, so DAFTAR TABEL/GAMBAR do not count deleted captions.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t6com import get_doc, ptext, style  # noqa: E402
import win32com.client as w  # noqa: E402

WD_FIELD_SEQ = 12


def find_para(doc, pred, start=1):
    for i, p in enumerate(doc.Paragraphs, 1):
        if i >= start and pred(p):
            return i, p
    raise SystemExit("[ERROR] anchor paragraph not found")


def unlink_seq(doc, rng) -> int:
    n = 0
    fields = [f for f in rng.Fields if int(f.Type) == WD_FIELD_SEQ]
    for f in fields:
        f.Unlink()
        n += 1
    return n


def splice(doc, start: int, end: int, stage: Path, label: str):
    old = doc.Range(start, end)
    tail = str(doc.Range(end, min(end + 30, doc.Content.End)).Text)
    pre_unlink = doc.Content.End
    try:
        doc.TrackRevisions = False
        nseq = unlink_seq(doc, old)
    finally:
        doc.TrackRevisions = True
    end -= pre_unlink - doc.Content.End  # unlinked field codes shrink the range
    assert str(doc.Range(end, min(end + 30, doc.Content.End)).Text) == tail, "range end drifted after SEQ unlink"
    before = doc.Content.End
    ins = doc.Range(start, start)
    ins.InsertFile(str(stage))
    delta = doc.Content.End - before
    old = doc.Range(start + delta, end + delta)
    head = str(doc.Range(start + delta, start + delta + 40).Text)
    s0, e0 = start + delta, end + delta
    tbls = [(int(t.Range.Start), int(t.Range.End), t) for t in old.Tables]
    pieces, cur = [], s0
    for ts, te, t in sorted(tbls, key=lambda x: x[0]):
        if ts > cur:
            pieces.append(("text", cur, ts, None))
        pieces.append(("table", ts, te, t))
        cur = max(cur, te)
    if cur < e0:
        pieces.append(("text", cur, e0, None))
    for kind, a_, b_, t in reversed(pieces):
        if kind == "table":
            t.Range.Rows.Delete()
        else:
            doc.Range(a_, b_).Delete()
    print(f"[{label}] deleted {len(tbls)} tables + {sum(1 for p in pieces if p[0]=='text')} text runs")
    print(f"[{label}] SEQ unlinked {nseq}; inserted {delta} chars; deleted old range starting {head!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage_dir")
    ap.add_argument("--dryrun")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--pdf")
    a = ap.parse_args()
    S = Path(a.stage_dir)
    if a.live:
        doc = get_doc()
    else:
        app = w.DispatchEx("Word.Application")  # isolated instance: a crash cannot touch user docs
        app.DisplayAlerts = 0
        app.Visible = True
        app.WindowState = 2  # minimized; Selection/PasteFormat need a visible app
        doc = app.Documents.Open(str(Path(a.dryrun)), AddToRecentFiles=False, Visible=True)
    try:
        print("start revisions:", doc.Revisions.Count, "paras:", doc.Paragraphs.Count)
        doc.TrackRevisions = True
        # ---- Lampiran first (later in document)
        iL, _ = find_para(doc, lambda p: ptext(p).strip().upper() == "LAMPIRAN" and style(p).startswith("Heading 1"))
        iR, pR = find_para(doc, lambda p: ptext(p).strip().upper().startswith("LEMBAR PERHITUNGAN RINCI"), iL)
        lstart = pR.Range.End
        lend = doc.Content.End - 1
        splice(doc, lstart, lend, S / "stage_L.docx", "LAMPIRAN")
        # ---- §D
        iD, pD = find_para(doc, lambda p: style(p).startswith("Heading 1") and "PERHITUNGAN UMUM" in ptext(p).upper())
        iE, pE = find_para(doc, lambda p: style(p).startswith("Heading 1") and "EVALUASI" in ptext(p).upper(), iD + 1)
        splice(doc, pD.Range.End, pE.Range.Start, S / "stage_D.docx", "SECTION D")
        # ---- list fixes on inserted headings (formatting only, tracked)
        iD, pD = find_para(doc, lambda p: style(p).startswith("Heading 1") and "PERHITUNGAN UMUM" in ptext(p).upper())
        iE, pE = find_para(doc, lambda p: style(p).startswith("Heading 1") and "EVALUASI" in ptext(p).upper(), iD + 1)
        new_h2, old_h2, nh3 = [], None, 0
        for i, p in enumerate(doc.Paragraphs, 1):
            if i <= iD or i >= iE or style(p) not in ("Heading 2", "Heading 3"):
                continue
            deleted = any(int(r.Type) == 2 for r in p.Range.Revisions)
            if style(p) == "Heading 3":
                if not deleted:  # match T6's existing H3 direct formatting
                    f = p.Range.Font
                    f.Name = "Times New Roman"; f.Size = 12; f.Bold = True; f.Italic = False; f.Color = 0
                    p.LeftIndent = 0; p.FirstLineIndent = 0; p.SpaceBefore = 8; p.SpaceAfter = 4
                    nh3 += 1
                continue
            if deleted:
                if old_h2 is None:
                    old_h2 = p
            else:
                new_h2.append(p)
        print("[H3] formatted", nh3, flush=True)
        print("[LIST] old first H2:", repr(ptext(old_h2)), old_h2.Range.ListFormat.ListString)
        doc.Activate()
        sel = doc.ActiveWindow.Selection
        for p in new_h2:
            old_h2.Range.Select()
            sel.CopyFormat()
            p.Range.Select()
            sel.PasteFormat()
        sel.Collapse(1)
        print("[LIST] §D H2:", [(ptext(p)[:18], str(p.Range.ListFormat.ListString)) for p in new_h2])
        iL, pLh = find_para(doc, lambda p: ptext(p).strip().upper() == "LAMPIRAN" and style(p).startswith("Heading 1"))
        nl = 0
        for i, p in enumerate(doc.Paragraphs, 1):
            if i > iL and style(p) == "Heading 2" and ptext(p).startswith("L.") and str(p.Range.ListFormat.ListString):
                p.Range.ListFormat.RemoveNumbers()
                p.LeftIndent = 0
                p.FirstLineIndent = 0
                nl += 1
        print("[LIST] Lampiran H2 numbers removed:", nl)
        print("end revisions:", doc.Revisions.Count, "track:", doc.TrackRevisions)
        if not a.live:
            doc.Save()
            if a.pdf:
                doc.ActiveWindow.View.RevisionsFilter.Markup = 0  # no markup
                doc.ActiveWindow.View.RevisionsFilter.View = 0  # final
                doc.ExportAsFixedFormat(str(Path(a.pdf)), 17)
                print("[PDF]", a.pdf)
    finally:
        if not a.live:
            doc.Close(False)
            app.Quit()


if __name__ == "__main__":
    main()
