# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys, win32com.client as w
sys.stdout.reconfigure(encoding="utf-8")
app = w.Dispatch("Word.Application")
d = app.Documents.Open(sys.argv[1], ReadOnly=True, AddToRecentFiles=False, Visible=False)
try:
    for i in range(1, d.Paragraphs.Count + 1):
        p = d.Paragraphs(i); r = p.Range
        t = str(r.Text).rstrip("\r\x07")
        print(f"{i:4d} {str(p.Style.NameLocal)[:16]:16s} al{p.Alignment} T{int(bool(r.Information(12)))} S{r.InlineShapes.Count} | {t[:80]}")
finally:
    d.Close(False)
