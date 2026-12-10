# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Universal chapter rebuild: flattened formatting revision -> OneDrive master, keeping Word/Mendeley automation.

Run from PowerShell in the repo root (N = 1..6). Full guide: docs/T1_REBUILD_WORKFLOW.md
  uv run scripts/chapter_rebuild.py N build --rev "E:\\...\\revisi tugas N.docx"   # first time; path is remembered
  uv run scripts/chapter_rebuild.py N cite     # master N open in Word; copies Mendeley citations, writes .ris files
  uv run scripts/chapter_rebuild.py N pdf      # review PDF
  uv run scripts/chapter_rebuild.py N merge    # master open, AutoSave OFF, rebuild CLOSED: one tracked replacement
  uv run scripts/chapter_rebuild.py N styles   # formatting-only re-apply on an already merged (unsaved) master
Options: --keep-highlight (build: keep the reviewer's yellow highlights instead of clearing them).
Work folder: E:\\Kuliah\\Capstone Mete\\Revision Input\\_tN_rebuild\\ ; log: tN_rebuild.log (paste only the tail).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
BASE = Path(r"E:\Kuliah\Capstone Mete\Revision Input")
STEMS = {1: "01_T1_Identifikasi", 2: "02_T2_Kebutuhan_DRO", 3: "03_T3_Literatur", 4: "04_T4_Perencanaan",
         5: "05_T5_Seleksi_Konsep", 6: "06_T6_Embodiment"}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if len(args) < 2 or not args[0].isdigit() or int(args[0]) not in STEMS:
        print(__doc__)
        return 1
    n, phase = int(args[0]), args[1].lower()
    tag = f"T{n}"
    work = BASE / f"_t{n}_rebuild"
    work.mkdir(exist_ok=True)
    cfg_f = work / "source.json"
    cfg = json.loads(cfg_f.read_text(encoding="utf-8")) if cfg_f.exists() else {}
    if "--rev" in args:
        cfg["rev"] = args[args.index("--rev") + 1]
        cfg_f.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    if n == 1 and "rev" not in cfg:
        cfg["rev"] = str(BASE / "1 Revisi (1).docx")
    out = work / f"{tag}_rebuild.docx"
    log = work / f"t{n}_rebuild.log"
    stem, docname = STEMS[n], f"Kelompok 06_Nahlayla Punta_Tugas {n}.docx"

    if phase in ("build", "cite", "pdf"):
        import t1_rebuild as r
        if phase == "build" and "rev" not in cfg:
            print('ERROR first build needs --rev "<path to revision .docx>"')
            return 2
        r.REV = Path(cfg.get("rev", ""))
        r.WORK, r.OUT, r.LOG, r.TAG = work, out, log, tag
        r.MASTER_STEM, r.MASTER_DOC = stem, docname
        r.KEEP_HIGHLIGHT = "--keep-highlight" in args
        {"build": r.build, "cite": r.cite, "pdf": r.pdf}[phase]()
        return 0
    if phase in ("merge", "styles"):
        import t1_merge as m
        m.WORK, m.SRC, m.LOG, m.TAG = work, out, log, tag
        m.MASTER_STEM, m.MASTER_DOC = stem, docname
        if phase == "styles" and "--styles" not in sys.argv:
            sys.argv.append("--styles")
        rc = m.main()
        if rc == 0:
            print(f"Next: Ctrl+S in Word, then: uv run scripts/check_docx_gate.py --from-open-word --as {stem} --baseline")
        return rc
    print(__doc__)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
