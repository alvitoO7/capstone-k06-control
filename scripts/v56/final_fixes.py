# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Three residual tracked fixes in T6 body (TOC/TOF entries are skipped; tidy regenerates them)."""
import sys
sys.path.insert(0, r"E:\Dev\capstone-k06-control\scripts\v56")
sys.stdout.reconfigure(encoding="utf-8")
from t6com import get_doc, style
from drain_cloud_queue import apply_table_cell_live
doc = get_doc()
doc.TrackRevisions = True

def body_replace(old, new, want_style=None):
    for p in doc.Paragraphs:
        sn = style(p)
        if sn.startswith(("TOC", "Table of Figures")):
            continue
        if want_style and sn != want_style:
            continue
        t = str(p.Range.Text)
        i = t.find(old)
        if i < 0:
            continue
        r = doc.Range(p.Range.Start + i, p.Range.Start + i + len(old))
        if str(r.Text) != old:  # field codes shift offsets; fall back to Find within paragraph
            r = p.Range.Duplicate
            if not r.Find.Execute(FindText=old, MatchCase=True, Forward=True, Wrap=0):
                continue
        r.Text = new
        print("[OK]", repr(old), "->", repr(new), "| style", sn)
        return True
    print("[FAIL]", repr(old))
    return False

body_replace("disajikan pada Tabel 20.", "disajikan pada Tabel 14.")
body_replace("pada desain awal (Model v3)", "pada desain awal (Model CAD v56)", want_style="Caption")
n, err = apply_table_cell_live(doc, {"table_caption": "Tabel 1 Dimensi Envelope", "row_header": "Jarak aman tangan–pisau",
                                     "col_header": "Nilai Awal", "find_text": ">264 mm",
                                     "replace_text": "TBD — Konfirmasi CAD v56 Adib", "italic_terms": [], "match_case": True})
print("[OK] Tabel 1 jarak aman" if n else f"[FAIL] Tabel 1 {err}")
print("track", doc.TrackRevisions, "revisions", doc.Revisions.Count)
