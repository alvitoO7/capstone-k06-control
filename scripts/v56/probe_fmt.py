# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys
import win32com.client as w
sys.stdout.reconfigure(encoding="utf-8")
app = w.Dispatch("Word.Application")
doc = app.Documents.Open(sys.argv[1], AddToRecentFiles=False, Visible=False, ReadOnly=True)
try:
    for i, p in enumerate(doc.Paragraphs, 1):
        sn = str(p.Style.NameLocal)
        if sn in ("Heading 2", "Heading 3") and i > 170:
            r = p.Range; f = r.Font; lf = r.ListFormat
            print(i, sn, repr(lf.ListString), "lvl", lf.ListLevelNumber, "tmpl", bool(lf.ListTemplate), "| font", f.Name, f.Size, "b", f.Bold, "i", f.Italic, "col", f.Color, "| indL", p.LeftIndent, "first", p.FirstLineIndent, "sb", p.SpaceBefore, "sa", p.SpaceAfter, "|", str(r.Text)[:40])
finally:
    doc.Close(False)
