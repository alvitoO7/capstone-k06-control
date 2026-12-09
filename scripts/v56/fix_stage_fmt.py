# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Direct heading formatting in stage_D.docx to match T6 (scratch staging file only)."""
import sys
import win32com.client as w
sys.stdout.reconfigure(encoding="utf-8")
app = w.Dispatch("Word.Application")
doc = app.Documents.Open(sys.argv[1], AddToRecentFiles=False, Visible=False)
try:
    doc.TrackRevisions = False
    n = 0
    for p in doc.Paragraphs:
        if str(p.Style.NameLocal) == "Heading 3":
            f = p.Range.Font
            f.Name = "Times New Roman"; f.Size = 12; f.Bold = True; f.Italic = False; f.Color = 0
            p.LeftIndent = 0; p.FirstLineIndent = 0; p.SpaceBefore = 8; p.SpaceAfter = 4
            n += 1
    # cross-reference wording for T6 (v56 "Bagian N" = T6 Subbagian N under section D)
    import re
    for old, new in (("Bagian 2.4,", "Subbagian 2.d,"), ("asumsi 1.3d", "asumsi 1.c butir d")):
        r = doc.Content
        ok = r.Find.Execute(FindText=old, MatchCase=True, ReplaceWith=new, Replace=2, Wrap=0)
        print("[XREF]", old, ok)
    hits = []
    for para in doc.Paragraphs:
        pr = para.Range
        for m in re.finditer(r"(?<![Ss]ub)(?<![Ss]ub-)\bBagian (?=\d)", str(pr.Text)):
            hits.append(pr.Start + m.start())
    for st in sorted(hits, reverse=True):
        rg = doc.Range(st, st + 6)
        assert str(rg.Text) == "Bagian", rg.Text
        rg.Text = "Subbagian"
    print("[XREF] Bagian N -> Subbagian N:", len(hits))
    doc.Save()
    print("[OK] H3 formatted:", n)
finally:
    doc.Close(False)
