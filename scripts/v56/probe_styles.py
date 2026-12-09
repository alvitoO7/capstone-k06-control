# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys, win32com.client as w
sys.stdout.reconfigure(encoding="utf-8")
app = w.Dispatch("Word.Application")
d = app.Documents.Open(sys.argv[1], ReadOnly=True, AddToRecentFiles=False, Visible=False)
try:
    for sn in ["Normal","Body Text","First Paragraph","Caption","Image Caption","Captioned Figure","Heading 2","Heading 3","Compact"]:
        try:
            s=d.Styles(sn); pf=s.ParagraphFormat; f=s.Font
            print(f"{sn:16s} font={f.Name} {f.Size} align={pf.Alignment} li={pf.LeftIndent} fi={pf.FirstLineIndent} sb={pf.SpaceBefore} sa={pf.SpaceAfter} rule={pf.LineSpacingRule} ls={pf.LineSpacing}")
        except Exception as e: print(sn,"ERR",e)
    for i in (396,398,402,545,552,553):
        p=d.Paragraphs(i); print(i, p.Style.NameLocal, p.Alignment, p.LeftIndent, p.FirstLineIndent, p.SpaceBefore, p.SpaceAfter, p.LineSpacingRule, p.LineSpacing, p.Range.Font.Name, p.Range.Font.Size)
    n=d.Paragraphs.Count
    for i in range(1940,n+1):
        print(i, repr(str(d.Paragraphs(i).Range.Text)[:40]))
    print("sections", d.Sections.Count, [ (s.Range.Start, s.Range.End) for s in d.Sections])
finally:
    d.Close(False)
