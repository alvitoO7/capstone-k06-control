# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
import sys
sys.path.insert(0, r"E:\Dev\capstone-k06-control\scripts\v56")
sys.stdout.reconfigure(encoding="utf-8")
from t6com import _collect_open_word_docs
docs, _, _ = _collect_open_word_docs()
for d in docs:
    print(d.Name, "| full:", d.FullName, "| revs:", d.Revisions.Count, "| paras:", d.Paragraphs.Count, "| omaths:", d.OMaths.Count, "| track:", d.TrackRevisions)
    print("   first text:", repr(str(d.Range(0, 120).Text)))
