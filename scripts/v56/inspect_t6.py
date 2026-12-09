# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306", "pyyaml>=6.0", "pillow>=10.0"]
# ///
import sys
from t6com import get_doc, ptext, style
doc = get_doc()
lo, hi = int(sys.argv[1]), int(sys.argv[2])
n = doc.Paragraphs.Count
for i in range(lo, min(hi, n) + 1):
    p = doc.Paragraphs(i)
    r = p.Range
    intab = bool(r.Information(12))
    print(f"{i:5d} {r.Start:7d} {style(p)[:22]:22s} T{int(intab)} M{r.OMaths.Count} S{r.InlineShapes.Count} F{r.Fields.Count} | {ptext(p)[:90]}")
