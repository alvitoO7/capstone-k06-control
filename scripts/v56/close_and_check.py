# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys
sys.path.insert(0, r"E:\Dev\capstone-k06-control\scripts56")
sys.stdout.reconfigure(encoding="utf-8")
from t6com import get_doc  # noqa
from t6com import _collect_open_word_docs
docs, _, _ = _collect_open_word_docs()
print(type(docs), [type(x) for x in docs][:2])
for d in docs:
    d = d[-1] if isinstance(d, tuple) else d
    if str(d.Name).lower() == "stage_d.docx":
        d.Close(False); print("closed stage_D")
doc = get_doc()
print("T6 revisions:", doc.Revisions.Count, "saved:", doc.Saved, "track:", doc.TrackRevisions, "paras:", doc.Paragraphs.Count, "omaths:", doc.OMaths.Count)
open(sys.argv[1], "w", encoding="utf-8").write(doc.Content.Text)
