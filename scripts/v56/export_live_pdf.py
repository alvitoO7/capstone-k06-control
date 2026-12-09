# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys
sys.path.insert(0, r"E:\Dev\capstone-k06-control\scripts\v56")
from t6com import get_doc
d = get_doc()
v = d.ActiveWindow.View
pm, pv = int(v.RevisionsFilter.Markup), int(v.RevisionsFilter.View)
try:
    v.RevisionsFilter.Markup = 0; v.RevisionsFilter.View = 0
    d.ExportAsFixedFormat(sys.argv[1], 17)
finally:
    v.RevisionsFilter.Markup = pm; v.RevisionsFilter.View = pv
print("exported; revisions", d.Revisions.Count, "track", d.TrackRevisions)
