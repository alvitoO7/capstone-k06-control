# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys
sys.path.insert(0, r"E:\Dev\capstone-k06-control\scripts\v56")
from t6com import get_doc
d = get_doc()
try:
    ca = d.CoAuthoring.Authors
    names = [str(ca.Item(i).Name) for i in range(1, ca.Count + 1)]
except Exception as e:
    names = f"n/a ({e})"
try:
    autosave = d.AutoSaveOn
except Exception as e:
    autosave = f"n/a ({e})"
print("AutoSave:", autosave, "| co-authors:", names, "| revisions:", d.Revisions.Count, "| track:", d.TrackRevisions, "| paras:", d.Paragraphs.Count)
