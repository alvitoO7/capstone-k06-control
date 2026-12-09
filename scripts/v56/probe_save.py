# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys
sys.path.insert(0, r"E:\Dev\capstone-k06-control\scripts\v56")
from t6com import get_doc
d = get_doc()
p = d.BuiltInDocumentProperties
print("Saved:", d.Saved, "| last save:", p("Last save time").Value, "| last author:", p("Last author").Value, "| revisions:", d.Revisions.Count)
