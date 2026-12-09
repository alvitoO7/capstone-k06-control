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
    prev = None
    for i, p in enumerate(doc.Paragraphs, 1):
        sn = str(p.Style.NameLocal)
        if sn.startswith("Heading 1"):
            revs = [(int(x.Type), int(x.Range.Start), int(x.Range.End), p.Range.Start, p.Range.End) for x in p.Range.Revisions]
            print(i, p.Range.Start, repr(str(p.Range.Text)[:45]), "revs", revs[:4])
            if "EVALUASI" in str(p.Range.Text) and prev is not None:
                print("   prev:", repr(str(prev.Range.Text)[:60]), [int(x.Type) for x in prev.Range.Revisions][:4], "intable", prev.Range.Information(12))
        prev = p
    if len(sys.argv) > 2:
        doc.ActiveWindow.View.RevisionsFilter.Markup = 0
        doc.ActiveWindow.View.RevisionsFilter.View = 0
        doc.ExportAsFixedFormat(sys.argv[2], 17)
finally:
    doc.Close(False)
