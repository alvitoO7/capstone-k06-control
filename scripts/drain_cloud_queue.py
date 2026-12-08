#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pywin32>=306; sys_platform == 'win32'",
# ]
# ///
"""Deterministic Live-Word COM Cloud Queue Drainer & Snapshot Validator (v3.4-json)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_QUEUE_DIR = Path(
    os.environ.get("CAPSTONE_QUEUE_DIR", r"E:\Kuliah\Capstone Mete\_CLOUD_QUEUE")
)

STEM_TO_DOC_HINT: dict[str, str] = {
    "01_T1_Identifikasi": "Tugas 1",
    "02_T2_Kebutuhan_DRO": "Tugas 2",
    "03_T3_Literatur": "Tugas 3",
    "04_T4_Perencanaan": "Tugas 4",
    "05_T5_Seleksi_Konsep": "Tugas 5",
    "06_T6_Embodiment": "Tugas 6",
}

COMMON_FOREIGN_STARTERS: tuple[str, ...] = (
    "stainless",
    "v-guide",
    "lead time",
    "press",
    "bearing",
    "custom",
    "safety",
    "hopper",
    "crank",
    "pulley",
    "belt",
    "slider",
    "by design",
    "whole kernel",
    "embodiment",
)

WD_FIND_STOP = 0
WD_REPLACE_ONE = 1
WD_REVISION_DELETE = 2


def _collect_open_word_docs() -> tuple[list, list[str], str]:
    """Scan GetActiveObject AND Windows Running Object Table (ROT) across all WINWORD instances."""
    if sys.platform != "win32":
        print(
            "[ERROR] Live Word COM draining is only supported on Windows.",
            file=sys.stderr,
        )
        sys.exit(2)
    import pythoncom
    import win32com.client

    docs_by_full: dict[str, object] = {}
    protected_views: list[str] = []
    active_full = ""
    apps_seen = 0

    def harvest_app(app) -> None:
        nonlocal active_full, apps_seen
        apps_seen += 1
        try:
            if not active_full and int(app.Documents.Count) > 0:
                active_full = str(app.ActiveDocument.FullName)
        except Exception:
            pass
        try:
            for i in range(1, int(app.Documents.Count) + 1):
                doc = app.Documents.Item(i)
                docs_by_full.setdefault(str(doc.FullName), doc)
        except Exception:
            pass
        try:
            for i in range(1, int(app.ProtectedViewWindows.Count) + 1):
                pv = app.ProtectedViewWindows.Item(i)
                label = str(
                    getattr(pv, "SourceName", "") or getattr(pv, "Caption", "Unknown")
                )
                if label not in protected_views:
                    protected_views.append(label)
        except Exception:
            pass

    try:
        harvest_app(win32com.client.GetActiveObject("Word.Application"))
    except Exception:
        pass

    try:
        rot = pythoncom.GetRunningObjectTable()
        ctx = pythoncom.CreateBindCtx(0)
        for moniker in rot:
            try:
                disp_name = moniker.GetDisplayName(ctx, None)
                if not any(
                    k in disp_name.lower()
                    for k in (".doc", "word", "docs.live.net", "sharepoint")
                ):
                    continue
                unk = rot.GetObject(moniker)
                disp = win32com.client.Dispatch(
                    unk.QueryInterface(pythoncom.IID_IDispatch)
                )
                app = getattr(disp, "Application", None)
                if app is not None and "word" in str(getattr(app, "Name", "")).lower():
                    harvest_app(app)
            except Exception:
                continue
    except Exception:
        pass

    if apps_seen == 0:
        print(
            "[ERROR] No running Microsoft Word instance found. "
            "Open Desktop Word with target documents loaded (and close any modal dialog) first.",
            file=sys.stderr,
        )
        sys.exit(2)

    return list(docs_by_full.values()), protected_views, active_full


def _find_matching_open_doc(docs: list, canonical_stem: str, target_doc: str):
    """Find the open Word Document matching canonical_stem or target_doc."""
    hint = STEM_TO_DOC_HINT.get(canonical_stem, "").lower()
    target_stem = Path(target_doc).stem.lower() if target_doc else ""
    for doc in docs:
        name_l = str(getattr(doc, "Name", "")).lower()
        if hint and hint in name_l:
            return doc
        if target_stem and target_stem in name_l:
            return doc
    return None


def _clean_cell_text(raw: str) -> str:
    """Strip Word cell markers/non-breaking spaces and collapse whitespace."""
    return " ".join(raw.replace("\x07", "").replace("\xa0", " ").split())


def _col_header_matches(actual: str, expected: str) -> bool:
    """Match table column headers exactly or by prefix before '('."""
    a = _clean_cell_text(actual).lower()
    e = _clean_cell_text(expected).lower()
    if a == e:
        return True
    if "(" in a and "(" in e:
        pa = a.split("(", 1)[0].strip()
        pe = e.split("(", 1)[0].strip()
        if pa and pa == pe:
            return True
    return False


def validate_card(card: dict) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for a single patch card."""
    errors: list[str] = []
    warnings: list[str] = []

    card_id = str(card.get("card_id", "<unknown>"))
    op = str(card.get("operation", ""))
    if op not in ("replace_text", "replace_table_cell"):
        return errors, warnings

    if op == "replace_table_cell":
        for req_key in ("table_caption", "row_header", "col_header"):
            val = card.get(req_key)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{card_id}: {req_key} must be a non-empty string")

    find_text = card.get("find_text")
    replace_text = card.get("replace_text")
    if not isinstance(find_text, str) or not find_text:
        errors.append(f"{card_id}: find_text must be a non-empty string")
        return errors, warnings
    if not isinstance(replace_text, str):
        errors.append(f"{card_id}: replace_text must be a string")
        return errors, warnings

    if len(find_text) >= 240:
        errors.append(
            f"{card_id}: find_text length {len(find_text)} >= 240 (Word COM 255-char limit)"
        )
    if len(replace_text) >= 240:
        errors.append(
            f"{card_id}: replace_text length {len(replace_text)} >= 240 (Word COM 255-char limit)"
        )
    if "[" in find_text or "]" in find_text:
        errors.append(
            f"{card_id}: find_text contains '[' or ']' (crosses Mendeley citation boundary)"
        )

    italic_terms = card.get("italic_terms")
    if italic_terms is not None:
        if not isinstance(italic_terms, list):
            errors.append(f"{card_id}: italic_terms must be a list of strings")
        else:
            for term in italic_terms:
                if not isinstance(term, str) or not term:
                    errors.append(f"{card_id}: italic_terms contains empty/non-string item")
                elif term not in replace_text:
                    errors.append(
                        f"{card_id}: italic_terms item {term!r} is not a substring of replace_text"
                    )

    if op == "replace_text" and find_text.lstrip().lower().startswith(COMMON_FOREIGN_STARTERS):
        warnings.append(
            f"[WARN][BUG-08] {card_id}: find_text starts with a likely italicized foreign term; "
            "anchor 1 upright Indonesian word before it or ensure italic_terms is set."
        )

    return errors, warnings


def check_table_cell_snapshot(snap_text: str, card: dict) -> tuple[bool, str]:
    """Verify a replace_table_cell card against snapshots/<canonical_stem>.txt."""
    table_caption = str(card["table_caption"]).strip()
    row_header = str(card["row_header"]).strip()
    col_header = str(card["col_header"]).strip()
    find_text = str(card["find_text"])

    lines = snap_text.splitlines()
    cap_idx = None
    for idx, line in enumerate(lines):
        if line.strip().lower() == table_caption.lower():
            cap_idx = idx
            break
    if cap_idx is None:
        return False, f"table_caption {table_caption!r} not found in snapshot"
    if cap_idx + 1 >= len(lines) or "|" not in lines[cap_idx + 1]:
        return False, f"header row not found after {table_caption!r}"

    headers = [c.strip() for c in lines[cap_idx + 1].split("|")]
    col_idx = None
    for c_i, h in enumerate(headers):
        if _col_header_matches(h, col_header):
            col_idx = c_i
            break
    if col_idx is None:
        return False, f"col_header {col_header!r} not found in {table_caption!r} ({headers})"

    for row_line in lines[cap_idx + 2 :]:
        if "|" not in row_line:
            break
        cols = [c.strip() for c in row_line.split("|")]
        if not cols or cols[0].lower() != row_header.lower():
            continue
        if col_idx >= len(cols):
            return False, f"row {row_header!r} has only {len(cols)} columns (need idx {col_idx})"
        actual = cols[col_idx]
        if actual == find_text or (len(find_text) >= 6 and find_text in actual):
            return True, f"{table_caption} | {row_header} | {col_header}"
        return False, f"cell ({row_header!r}, {col_header!r}) has {actual!r}, expected {find_text!r}"

    return False, f"row_header {row_header!r} not found in {table_caption!r}"


def _is_pure_delete_revision(rng) -> bool:
    """Return True if the range lies entirely inside unaccepted <w:del> revision(s)."""
    try:
        revs = rng.Revisions
        count = int(revs.Count)
        if count == 0:
            return False
        for i in range(1, count + 1):
            if int(revs.Item(i).Type) != WD_REVISION_DELETE:
                return False
        return True
    except Exception:
        return False


def apply_card_live(doc, card: dict, dry_run: bool = False) -> tuple[int, str]:
    """Execute one replace_text card via live Word COM with TrackRevisions=True + italic_terms repair."""
    find_text = str(card["find_text"])
    replace_text = str(card["replace_text"])
    match_case = bool(card.get("match_case", False))
    replace_all = bool(card.get("replace_all", True))
    italic_terms = [t for t in (card.get("italic_terms") or []) if isinstance(t, str) and t]

    hits = 0
    search_start = 0
    max_hits = 25

    try:
        for _ in range(max_hits):
            story_end = int(doc.Content.End)
            if search_start >= story_end:
                break
            rng = doc.Range(search_start, story_end)
            f = rng.Find
            f.ClearFormatting()
            f.Replacement.ClearFormatting()
            f.Text = find_text
            f.Forward = True
            f.Wrap = WD_FIND_STOP
            f.Format = False
            f.MatchCase = match_case
            f.MatchWholeWord = False
            f.MatchWildcards = False

            if not f.Execute():
                break

            hit_start = int(rng.Start)
            hit_end = int(rng.End)
            if hit_end <= search_start or hit_start < search_start:
                break

            if _is_pure_delete_revision(rng):
                search_start = hit_end
                continue

            if dry_run:
                hits += 1
                search_start = hit_end
                if not replace_all:
                    break
                continue

            doc.TrackRevisions = True
            target_rng = doc.Range(hit_start, hit_end)
            target_rng.Text = replace_text

            scan_pos = hit_start
            scan_end = min(
                int(doc.Content.End),
                hit_start + len(find_text) + len(replace_text) + 64,
            )
            found_ins = False
            for _ in range(5):
                if scan_pos >= scan_end:
                    break
                ins_rng = doc.Range(scan_pos, scan_end)
                inf = ins_rng.Find
                inf.ClearFormatting()
                inf.Replacement.ClearFormatting()
                inf.Text = replace_text
                inf.Forward = True
                inf.Wrap = WD_FIND_STOP
                inf.Format = False
                inf.MatchCase = True
                inf.MatchWholeWord = False
                inf.MatchWildcards = False
                if not inf.Execute():
                    break
                ins_start = int(ins_rng.Start)
                ins_end = int(ins_rng.End)
                if ins_end <= scan_pos or ins_start < scan_pos:
                    break
                if _is_pure_delete_revision(ins_rng):
                    scan_pos = ins_end
                    continue
                found_ins = True
                try:
                    doc.TrackRevisions = False
                    ins_rng.Font.Italic = False
                    for term in italic_terms:
                        pos = 0
                        while True:
                            idx = replace_text.find(term, pos)
                            if idx == -1:
                                break
                            doc.Range(
                                ins_start + idx, ins_start + idx + len(term)
                            ).Font.Italic = True
                            pos = idx + len(term)
                finally:
                    doc.TrackRevisions = True
                search_start = ins_end
                break

            if not found_ins:
                search_start = min(
                    int(doc.Content.End),
                    hit_start + len(find_text) + len(replace_text),
                )

            hits += 1
            if not replace_all:
                break
    finally:
        if not dry_run:
            try:
                doc.TrackRevisions = True
            except Exception:
                pass

    return hits, ""


def apply_table_cell_live(doc, card: dict, dry_run: bool = False) -> tuple[int, str]:
    """Execute one replace_table_cell card via live Word COM with TrackRevisions=True."""
    table_caption = str(card["table_caption"]).strip()
    row_header = str(card["row_header"]).strip()
    col_header = str(card["col_header"]).strip()
    find_text = str(card["find_text"])
    replace_text = str(card["replace_text"])
    italic_terms = [t for t in (card.get("italic_terms") or []) if isinstance(t, str) and t]
    match_case = bool(card.get("match_case", True))

    short_label = " ".join(table_caption.split()[:2]).lower()
    tbl_count = int(doc.Tables.Count)

    for i in range(1, tbl_count + 1):
        tbl = doc.Tables.Item(i)
        tbl_start = int(tbl.Range.Start)
        prev_start = max(0, tbl_start - 300)
        prev_text = _clean_cell_text(str(doc.Range(prev_start, tbl_start).Text)).lower()
        if table_caption.lower() not in prev_text and not re.search(
            rf"\b{re.escape(short_label)}\b", prev_text
        ):
            continue

        try:
            header_cells = tbl.Rows.Item(1).Cells
            header_count = int(header_cells.Count)
        except Exception:
            continue

        col_idx = None
        for c_i in range(1, header_count + 1):
            if _col_header_matches(str(header_cells.Item(c_i).Range.Text), col_header):
                col_idx = c_i
                break
        if col_idx is None:
            continue

        row_count = int(tbl.Rows.Count)
        for r in range(2, row_count + 1):
            try:
                r_text = _clean_cell_text(str(tbl.Cell(r, 1).Range.Text))
            except Exception:
                continue
            if r_text.lower() != row_header.lower():
                continue

            cell = tbl.Cell(r, col_idx)
            cell_start = int(cell.Range.Start)
            cell_end = max(cell_start, int(cell.Range.End) - 1)
            cell_rng = doc.Range(cell_start, cell_end)
            actual_text = _clean_cell_text(str(cell_rng.Text))
            if not (
                actual_text == find_text
                or (len(find_text) >= 6 and find_text in actual_text)
            ):
                return (
                    0,
                    f"Cell ({r},{col_idx}) in {table_caption!r} has {actual_text!r}, expected {find_text!r}",
                )

            if dry_run:
                return 1, ""

            try:
                doc.TrackRevisions = True
                if actual_text == find_text:
                    cell_rng.Text = replace_text
                else:
                    raw_cell = str(cell_rng.Text)
                    idx = (
                        raw_cell.find(find_text)
                        if match_case
                        else raw_cell.lower().find(find_text.lower())
                    )
                    if idx == -1:
                        return 0, f"Substring {find_text!r} not found in cell ({r},{col_idx})"
                    doc.Range(
                        cell_start + idx, cell_start + idx + len(find_text)
                    ).Text = replace_text

                scan_pos = int(cell.Range.Start)
                cell_end_now = max(scan_pos, int(cell.Range.End) - 1)
                for _ in range(5):
                    if scan_pos >= cell_end_now:
                        break
                    ins_rng = doc.Range(scan_pos, cell_end_now)
                    inf = ins_rng.Find
                    inf.ClearFormatting()
                    inf.Replacement.ClearFormatting()
                    inf.Text = replace_text
                    inf.Forward = True
                    inf.Wrap = WD_FIND_STOP
                    inf.Format = False
                    inf.MatchCase = True
                    inf.MatchWholeWord = False
                    inf.MatchWildcards = False
                    if not inf.Execute():
                        break
                    ins_start = int(ins_rng.Start)
                    ins_end = int(ins_rng.End)
                    if ins_end <= scan_pos or ins_start < scan_pos:
                        break
                    if _is_pure_delete_revision(ins_rng):
                        scan_pos = ins_end
                        continue
                    try:
                        doc.TrackRevisions = False
                        ins_rng.Font.Italic = False
                        for term in italic_terms:
                            pos = 0
                            while True:
                                idx = replace_text.find(term, pos)
                                if idx == -1:
                                    break
                                doc.Range(
                                    ins_start + idx, ins_start + idx + len(term)
                                ).Font.Italic = True
                                pos = idx + len(term)
                    finally:
                        doc.TrackRevisions = True
                    break
            finally:
                try:
                    doc.TrackRevisions = True
                except Exception:
                    pass

            return 1, ""

    return 0, f"Matching table cell not found ({table_caption} | {row_header} | {col_header})"


def append_wal_entry(queue_dir: Path, target: str, summary: str) -> None:
    """Append a single WAL summary record to AGENT_ACTIVITY.jsonl."""
    wal_path = queue_dir / "AGENT_ACTIVITY.jsonl"
    entry = {
        "ts": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "agent": "drain-cloud-queue",
        "tool": "scripts/drain_cloud_queue.py",
        "target": target,
        "summary": summary,
    }
    with wal_path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Deterministic Live-Word COM Cloud Queue Drainer & Snapshot Validator (v3.4-json)."
    )
    parser.add_argument(
        "--queue-dir",
        type=Path,
        default=DEFAULT_QUEUE_DIR,
        help="Path to _CLOUD_QUEUE directory (default: CAPSTONE_QUEUE_DIR or E:\\Kuliah\\Capstone Mete\\_CLOUD_QUEUE).",
    )
    parser.add_argument(
        "--file",
        action="append",
        dest="files",
        default=[],
        help="Specific PATCH_*.json filename(s) inside --queue-dir to process (repeatable).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate cards and count live Word matches without modifying Word, JSON, or archiving.",
    )
    parser.add_argument(
        "--check-snapshots",
        action="store_true",
        help="Offline validation against snapshots/<canonical_stem>.txt (does not touch Word COM).",
    )
    parser.add_argument(
        "--include-draft",
        action="store_true",
        help="Include DRAFT cards during --check-snapshots or --dry-run (never allowed in live mode).",
    )
    parser.add_argument(
        "--no-archive",
        action="store_true",
        help="Keep fully drained JSON files in --queue-dir instead of moving to _APPLIED/.",
    )
    args = parser.parse_args()

    if args.include_draft and not (args.check_snapshots or args.dry_run):
        print(
            "[ERROR] --include-draft is only allowed with --check-snapshots or --dry-run.",
            file=sys.stderr,
        )
        return 2

    queue_dir: Path = args.queue_dir
    if not queue_dir.exists():
        print(f"[ERROR] Queue directory not found: {queue_dir}", file=sys.stderr)
        return 2

    # BUG-01 Hard Halt
    gdoc_stubs = sorted(p.name for p in queue_dir.glob("*.gdoc"))
    if gdoc_stubs:
        print(
            f"[HALT][BUG-01] .gdoc stub(s) detected in {queue_dir}: {gdoc_stubs} — "
            "replace with explicit application/json (*.json) before draining!",
            file=sys.stderr,
        )
        return 2

    if args.files:
        patch_files = [queue_dir / f for f in args.files]
        missing = [str(p) for p in patch_files if not p.exists()]
        if missing:
            print(f"[ERROR] Specified patch file(s) not found: {missing}", file=sys.stderr)
            return 2
    else:
        patch_files = sorted(queue_dir.glob("PATCH_*.json"))

    if not patch_files:
        print(f"[OK] No PATCH_*.json files pending in {queue_dir}.")
        return 0

    open_docs: list = []
    if not args.check_snapshots:
        open_docs, protected_views, _ = _collect_open_word_docs()
        for pv_name in protected_views:
            print(f"[PROTECTED VIEW] Click 'Enable Editing' in Word for: {pv_name}")

    allowed_statuses = {"APPROVED"}
    if args.include_draft:
        allowed_statuses.add("DRAFT")

    total_errors = 0
    total_applied = 0
    modified_docs: list[str] = []

    for patch_path in patch_files:
        try:
            data = json.loads(patch_path.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"[ERROR] Failed to parse {patch_path.name}: {exc}", file=sys.stderr)
            total_errors += 1
            continue

        canonical_stem = str(data.get("canonical_stem", ""))
        target_doc = str(data.get("target_doc", ""))
        cards = data.get("cards", [])
        if not isinstance(cards, list):
            print(f"[ERROR] {patch_path.name}: 'cards' must be a list", file=sys.stderr)
            total_errors += 1
            continue

        selected = [
            c for c in cards if str(c.get("status", "")).upper() in allowed_statuses
        ]
        print(
            f"\n=== [{patch_path.name}] stem={canonical_stem} | total={len(cards)} | selected={len(selected)} ==="
        )

        if args.check_snapshots:
            snap_path = REPO_ROOT / "snapshots" / f"{canonical_stem}.txt"
            if not snap_path.exists():
                print(
                    f"[ERROR] Snapshot not found: {snap_path}",
                    file=sys.stderr,
                )
                total_errors += 1
                continue
            snap_text = snap_path.read_text(encoding="utf-8")
            for card in selected:
                cid = str(card.get("card_id", "<unknown>"))
                errs, warns = validate_card(card)
                for w in warns:
                    print(w)
                if errs:
                    for e in errs:
                        print(f"[FAIL] {e}", file=sys.stderr)
                    total_errors += len(errs)
                    continue
                op = str(card.get("operation", ""))
                if op == "replace_table_cell":
                    ok, detail = check_table_cell_snapshot(snap_text, card)
                    if not ok:
                        print(f"[FAIL] {cid}: {detail}", file=sys.stderr)
                        total_errors += 1
                    else:
                        print(
                            f"[OK] {cid} ({card.get('status')}): table_cell match ({detail}), "
                            f"italic_terms={card.get('italic_terms', [])}"
                        )
                    continue
                if op != "replace_text":
                    print(
                        f"[SKIP][MANUAL] {cid}: operation={card.get('operation')!r} (use word_live_* MCP)"
                    )
                    continue
                ft = str(card["find_text"])
                occ = snap_text.count(ft)
                if occ == 0:
                    print(
                        f"[FAIL] {cid}: find_text not found in {snap_path.name}",
                        file=sys.stderr,
                    )
                    total_errors += 1
                else:
                    print(
                        f"[OK] {cid} ({card.get('status')}): {occ} snapshot match(es), "
                        f"len={len(ft)}/{len(card['replace_text'])}, italic_terms={card.get('italic_terms', [])}"
                    )
            continue

        # Live Word / --dry-run mode
        if not selected:
            print("[INFO] 0 matching cards to process in this file.")
            continue

        doc = _find_matching_open_doc(open_docs, canonical_stem, target_doc)
        if doc is None:
            print(
                f"[ERROR] Open Word document not found for {canonical_stem} ({target_doc}). "
                "Open it in Desktop Word first.",
                file=sys.stderr,
            )
            total_errors += 1
            continue

        doc_name = str(getattr(doc, "Name", target_doc or canonical_stem))
        file_applied = 0
        file_manual = 0

        for card in selected:
            cid = str(card.get("card_id", "<unknown>"))
            op = str(card.get("operation", ""))
            errs, warns = validate_card(card)
            for w in warns:
                print(w)
            if errs:
                for e in errs:
                    print(f"[FAIL] {e}", file=sys.stderr)
                total_errors += len(errs)
                continue
            if op == "replace_table_cell":
                hits, err_msg = apply_table_cell_live(doc, card, dry_run=args.dry_run)
            elif op == "replace_text":
                hits, err_msg = apply_card_live(doc, card, dry_run=args.dry_run)
            else:
                print(
                    f"[SKIP][MANUAL] {cid}: unsupported operation {op!r} — use word_live_* MCP"
                )
                file_manual += 1
                continue
            if err_msg:
                print(f"[FAIL] {cid}: {err_msg}", file=sys.stderr)
                total_errors += 1
                continue
            if hits == 0:
                print(f"[WARN] {cid}: 0 live hits in {doc_name} (left {card.get('status')})")
                continue

            if args.dry_run:
                print(f"[DRY-RUN] {cid}: would replace {hits} occurrence(s) in {doc_name}")
            else:
                card["status"] = "APPLIED"
                file_applied += 1
                total_applied += 1
                print(
                    f"[APPLIED] {cid}: {hits} occurrence(s) in {doc_name} "
                    f"(italic_terms={card.get('italic_terms', [])})"
                )

        if not args.dry_run and file_applied > 0:
            if doc_name not in modified_docs:
                modified_docs.append(doc_name)
            patch_path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            append_wal_entry(
                queue_dir,
                doc_name,
                f"drain_cloud_queue.py | file={patch_path.name} | applied={file_applied} | manual_skipped={file_manual}",
            )

        if not args.dry_run and not args.no_archive:
            done_statuses = {"APPLIED", "REJECT", "SUPERSEDED"}
            if all(str(c.get("status", "")).upper() in done_statuses for c in cards):
                applied_dir = queue_dir / "_APPLIED"
                applied_dir.mkdir(parents=True, exist_ok=True)
                dest = applied_dir / patch_path.name
                shutil.move(str(patch_path), str(dest))
                print(f"[ARCHIVED] {patch_path.name} -> _APPLIED/{patch_path.name}")

    if not args.check_snapshots and not args.dry_run and modified_docs:
        print("\n[NEXT] Press Ctrl+S in Desktop Word on:")
        for dn in modified_docs:
            print(f"  - {dn}")
        print(
            "Then run: uv run scripts/check_docx_gate.py --from-open-word --as <0X_TX_Stem> --baseline"
        )

    if total_errors > 0:
        print(f"\n[FAIL] Completed with {total_errors} error(s).", file=sys.stderr)
        return 1

    print(f"\n[PASS] Queue run complete (applied={total_applied}, errors=0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
