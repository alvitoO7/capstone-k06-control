# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Apply Tabel 3 placeholder cells ("[Konfirmasi RAB v3]") via drain_cloud_queue.apply_table_cell_live (TrackRevisions=True)."""
import json
import sys
sys.path.insert(0, r"E:\Dev\capstone-k06-control\scripts\v56")
from t6com import get_doc
from drain_cloud_queue import apply_table_cell_live
doc = get_doc()
cells = json.load(open(sys.argv[1], encoding="utf-8"))
ok = 0
for c in cells:
    card = {"table_caption": c["caption"], "row_header": c["row"], "col_header": c["col"],
            "find_text": c["find"], "replace_text": c["replace"], "italic_terms": [], "match_case": True}
    n, err = apply_table_cell_live(doc, card)
    print(("[OK] " if n else "[FAIL] ") + f"{c['caption'][:8]} row {c['row']} | {c['col']} -> {c['replace'][:50]} {err}")
    ok += n
print(f"applied {ok}/{len(cells)} | track={doc.TrackRevisions} revisions={doc.Revisions.Count}")
