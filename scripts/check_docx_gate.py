#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pyyaml>=6.0",
#   "pillow>=10.0",
#   "pywin32>=306; sys_platform == 'win32'",
# ]
# ///
"""Deterministic OOXML Drift Gate, Live WordOpenXML X-Ray, Snapshot Exporter & Audit Bundler."""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import difflib
import hashlib
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import yaml
from PIL import Image

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CP_NS = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DCTERMS_NS = "http://purl.org/dc/terms/"
PKG_NS = "http://schemas.microsoft.com/office/2006/xmlPackage"

BROKEN_FIELD_STRINGS = (
    "Error! Reference source not found.",
    "Error! Bookmark not defined.",
)


def w_tag(name: str) -> str:
    return f"{{{W_NS}}}{name}"


def load_dotenv(repo_root: Path) -> None:
    env_file = repo_root / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def resolve_onedrive_dir(repo_root: Path, cli_dir: str | None) -> Path:
    raw = cli_dir or os.environ.get("CAPSTONE_ONEDRIVE_DIR", "")
    if not raw:
        print("[ERROR] CAPSTONE_ONEDRIVE_DIR not set in .env or --onedrive-dir.", file=sys.stderr)
        sys.exit(2)
    path = Path(raw).expanduser()
    if not path.exists():
        print(f"[ERROR] OneDrive directory not found: {path}", file=sys.stderr)
        sys.exit(2)
    return path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def collect_para_text(elem: ET.Element) -> str:
    """Extract visible text from a paragraph while skipping <w:del>, <w:moveFrom>, and <w:instrText>."""
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        tag = node.tag
        if tag in (w_tag("del"), w_tag("moveFrom"), w_tag("instrText"), w_tag("delText")):
            return
        if tag in (w_tag("t"), f"{{{M_NS}}}t"):
            if node.text:
                parts.append(node.text)
            return
        if tag == w_tag("tab"):
            parts.append("\t")
            return
        if tag in (w_tag("br"), w_tag("cr")):
            parts.append("\n")
            return
        for child in node:
            walk(child)

    walk(elem)
    return "".join(parts).strip()


def extract_xml_blocks(xml_bytes: bytes) -> list[str]:
    root = ET.fromstring(xml_bytes)
    lines: list[str] = []

    def walk_container(container: ET.Element) -> None:
        for child in container:
            if child.tag == w_tag("p"):
                txt = collect_para_text(child)
                if txt:
                    lines.append(txt)
            elif child.tag == w_tag("tbl"):
                for tr in child.findall(f"./{w_tag('tr')}"):
                    cells = []
                    for tc in tr.findall(f"./{w_tag('tc')}"):
                        cell_txt = " ".join(
                            t for p in tc.findall(f".//{w_tag('p')}") if (t := collect_para_text(p))
                        )
                        cells.append(cell_txt)
                    if any(cells):
                        lines.append(" | ".join(cells))
            elif child.tag == w_tag("sdt"):
                sdt_content = child.find(w_tag("sdtContent"))
                if sdt_content is not None:
                    walk_container(sdt_content)
            else:
                walk_container(child)

    body = root.find(w_tag("body"))
    walk_container(body if body is not None else root)
    return lines


def detect_pengesahan_image(doc_root: ET.Element) -> bool:
    """Detect embedded images inside the Lembar Pengesahan section prior to final export."""
    body = doc_root.find(w_tag("body"))
    if body is None:
        return False
    in_pengesahan = False
    for child in body:
        if child.tag == w_tag("p"):
            txt = collect_para_text(child).upper()
            if "PENGESAHAN" in txt:
                in_pengesahan = True
            elif in_pengesahan and (
                txt.startswith("BAB ") or txt.startswith("DAFTAR ") or txt.startswith("KATA PENGANTAR")
            ):
                break
            if in_pengesahan:
                if child.findall(f".//{{{A_NS}}}blip"):
                    return True
                for br in child.findall(f".//{w_tag('br')}"):
                    if br.attrib.get(w_tag("type")) == "page":
                        return False
                if child.find(f"./{w_tag('pPr')}/{w_tag('sectPr')}") is not None:
                    return False
        elif child.tag == w_tag("tbl") and in_pengesahan:
            if child.findall(f".//{{{A_NS}}}blip"):
                return True
        elif child.tag == w_tag("sectPr") and in_pengesahan:
            break
    return False


def load_parts_from_zip(docx_path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(docx_path) as zf:
        return {name: zf.read(name) for name in zf.namelist()}


def _collect_open_word_docs() -> tuple[list, list[str], str]:
    """Scan GetActiveObject AND Windows Running Object Table (ROT) across all WINWORD instances."""
    if sys.platform != "win32":
        print("[ERROR] --from-open-word and --list-open-word are only supported on Windows.", file=sys.stderr)
        sys.exit(2)
    import pythoncom  # lazy import so Linux CI never imports pywin32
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
                label = str(getattr(pv, "SourceName", "") or getattr(pv, "Caption", "Unknown"))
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
                if not any(k in disp_name.lower() for k in (".doc", "word", "docs.live.net", "sharepoint")):
                    continue
                unk = rot.GetObject(moniker)
                disp = win32com.client.Dispatch(unk.QueryInterface(pythoncom.IID_IDispatch))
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
            "Open Desktop Word with a document loaded (and close any modal dialog) first.",
            file=sys.stderr,
        )
        sys.exit(2)

    return list(docs_by_full.values()), protected_views, active_full


def list_open_word_docs() -> int:
    docs, protected_views, active_full = _collect_open_word_docs()
    for pv_name in protected_views:
        print(f"[PROTECTED VIEW] Click 'Enable Editing' in Word for: {pv_name}")
    if not docs:
        print("[OPEN WORD] Word is running, but 0 editable documents are open.")
        return 0
    print(f"[OPEN WORD] {len(docs)} open document(s):")
    for idx, doc in enumerate(docs, 1):
        full_name = str(doc.FullName)
        marker = " (ACTIVE)" if full_name == active_full else ""
        try:
            pages = int(doc.ComputeStatistics(2))
        except Exception:
            pages = -1
        tables = int(doc.Tables.Count)
        print(
            f"  [{idx}]{marker} {doc.Name} | pages={pages} | tables={tables} | "
            f"saved={bool(doc.Saved)} | track_changes={bool(doc.TrackRevisions)} | {full_name}"
        )
    return 0


def extract_from_open_word(doc_query: str | None) -> tuple[str, str, dict[str, bytes], dict]:
    docs, protected_views, active_full = _collect_open_word_docs()
    for pv_name in protected_views:
        print(f"[PROTECTED VIEW] Click 'Enable Editing' in Word for: {pv_name}")
    if not docs:
        print("[ERROR] Word is running, but 0 editable documents are open.", file=sys.stderr)
        sys.exit(2)

    target_doc = None
    if doc_query:
        q = doc_query.lower()
        for cand in docs:
            if q in str(cand.Name).lower() or q in str(cand.FullName).lower():
                target_doc = cand
                break
        if target_doc is None:
            print(f"[ERROR] No open Word document matching '{doc_query}'. Run --list-open-word.", file=sys.stderr)
            sys.exit(2)
    else:
        for cand in docs:
            if str(cand.FullName) == active_full:
                target_doc = cand
                break
        if target_doc is None:
            target_doc = docs[0]

    doc_name = str(target_doc.Name)
    source_path = str(target_doc.FullName)
    try:
        pages = int(target_doc.ComputeStatistics(2))
    except Exception:
        pages = -1

    com_meta = {
        "source_path": source_path,
        "pages": pages,
        "tables": int(target_doc.Tables.Count),
        "saved": bool(target_doc.Saved),
        "track_revisions": bool(target_doc.TrackRevisions),
        "com_revisions": int(target_doc.Revisions.Count),
        "com_comments": int(target_doc.Comments.Count),
    }

    flat_xml = target_doc.WordOpenXML
    pkg_root = ET.fromstring(flat_xml)
    parts: dict[str, bytes] = {}
    for part in pkg_root.findall(f"{{{PKG_NS}}}part"):
        pname = (part.attrib.get(f"{{{PKG_NS}}}name") or part.attrib.get("name") or "").lstrip("/")
        if not pname:
            continue
        xml_data = part.find(f"{{{PKG_NS}}}xmlData")
        if xml_data is not None and len(xml_data) > 0:
            parts[pname] = ET.tostring(xml_data[0], encoding="utf-8")
            continue
        bin_data = part.find(f"{{{PKG_NS}}}binaryData")
        if bin_data is not None and bin_data.text:
            parts[pname] = base64.b64decode("".join(bin_data.text.split()))

    return doc_name, source_path, parts, com_meta


def analyze_ooxml_parts(parts: dict[str, bytes], extra_meta: dict | None = None) -> tuple[str, dict]:
    names = set(parts.keys())
    sections: list[str] = []

    headers = sorted(n for n in names if re.fullmatch(r"word/header\d*\.xml", n))
    footers = sorted(n for n in names if re.fullmatch(r"word/footer\d*\.xml", n))

    for h in headers:
        h_lines = extract_xml_blocks(parts[h])
        if h_lines:
            sections.append(f"--- [{h}] ---")
            sections.extend(h_lines)

    doc_xml = parts["word/document.xml"]
    sections.append("--- [word/document.xml] ---")
    sections.extend(extract_xml_blocks(doc_xml))

    for ftr in footers:
        f_lines = extract_xml_blocks(parts[ftr])
        if f_lines:
            sections.append(f"--- [{ftr}] ---")
            sections.extend(f_lines)

    last_mod_by, modified_at = "unknown", "unknown"
    if "docProps/core.xml" in names:
        core = ET.fromstring(parts["docProps/core.xml"])
        by_el = core.find(f"{{{CP_NS}}}lastModifiedBy")
        mod_el = core.find(f"{{{DCTERMS_NS}}}modified")
        if by_el is not None and by_el.text:
            last_mod_by = by_el.text
        if mod_el is not None and mod_el.text:
            modified_at = mod_el.text

    doc_root = ET.fromstring(doc_xml)
    ins_count = len(doc_root.findall(f".//{w_tag('ins')}"))
    del_count = len(doc_root.findall(f".//{w_tag('del')}"))
    comments_count = 0
    if "word/comments.xml" in names:
        c_root = ET.fromstring(parts["word/comments.xml"])
        comments_count = len(c_root.findall(f".//{w_tag('comment')}"))

    doc_str = doc_xml.decode("utf-8", errors="ignore")
    csl_count = len(re.findall(r"CSL_CITATION", doc_str))
    mendeley_cite_count = len(re.findall(r"MENDELEY_CITATION", doc_str))

    low_dpi_warnings: list[str] = []
    rels_map: dict[str, str] = {}
    if "word/_rels/document.xml.rels" in names:
        rels_root = ET.fromstring(parts["word/_rels/document.xml.rels"])
        for rel in rels_root.findall(f"{{{REL_NS}}}Relationship"):
            rid = rel.attrib.get("Id", "")
            target = rel.attrib.get("Target", "").lstrip("/")
            if rid and target:
                rels_map[rid] = target if target.startswith("word/") else f"word/{target}"

    for inline in doc_root.findall(f".//{{{WP_NS}}}inline") + doc_root.findall(f".//{{{WP_NS}}}anchor"):
        extent = inline.find(f"{{{WP_NS}}}extent")
        blip = inline.find(f".//{{{A_NS}}}blip")
        if extent is None or blip is None:
            continue
        cx = int(extent.attrib.get("cx", "0"))
        rid = blip.attrib.get(f"{{{R_NS}}}embed", "")
        media_path = rels_map.get(rid, "")
        if cx > 0 and media_path in names:
            width_in = cx / 914400.0
            if width_in < 0.8:
                continue
            try:
                with Image.open(io.BytesIO(parts[media_path])) as img:
                    eff_dpi = img.width / width_in
                    if eff_dpi < 295.0:
                        low_dpi_warnings.append(f"{Path(media_path).name}: {eff_dpi:.0f} DPI (<300)")
            except Exception:
                pass

    snapshot_text = "\n".join(sections).rstrip() + "\n"
    info = {
        "last_modified_by": last_mod_by,
        "modified_at": modified_at,
        "open_ins": ins_count,
        "open_del": del_count,
        "comments": comments_count,
        "csl_citation_count": csl_count,
        "mendeley_cite_count": mendeley_cite_count,
        "low_dpi": low_dpi_warnings,
        "pengesahan_has_image": detect_pengesahan_image(doc_root),
    }
    if extra_meta:
        info.update(extra_meta)
    return snapshot_text, info


def build_xray_dict(info: dict) -> dict:
    return {
        "pages": info.get("pages"),
        "tables": info.get("tables"),
        "csl_citation_count": info["csl_citation_count"],
        "mendeley_cite_count": info["mendeley_cite_count"],
        "open_ins": info["open_ins"],
        "open_del": info["open_del"],
        "comments": info["comments"],
        "pengesahan_has_image": info["pengesahan_has_image"],
        "low_dpi": info["low_dpi"],
    }


def audit_text(text: str, stem: str, params: dict, info: dict | None) -> tuple[list[str], list[str]]:
    blockers: list[str] = []
    warnings: list[str] = []
    lower_text = text.lower()

    for bad in params.get("legacy_forbidden_titles", []):
        if bad.lower() in lower_text:
            blockers.append(f"{stem}: Forbidden legacy title '{bad}'")

    for bad in params.get("typo_and_drift_blacklist", []):
        if bad == "Tugas 3 Capstone Design 1" and stem.startswith("03_T3"):
            continue
        if bad in text:
            blockers.append(f"{stem}: Blacklisted string '{bad}'")

    for err in BROKEN_FIELD_STRINGS:
        if err in text:
            blockers.append(f"{stem}: Broken Word field '{err}'")

    if info is not None:
        if info["open_ins"] or info["open_del"]:
            warnings.append(f"{stem}: Unaccepted tracked changes (ins={info['open_ins']}, del={info['open_del']})")
        if info.get("pengesahan_has_image"):
            warnings.append(f"{stem}: Embedded image detected in Lembar Pengesahan (possible signature in working doc)")
        for dpi_msg in info["low_dpi"]:
            warnings.append(f"{stem}: Low image resolution {dpi_msg}")

        cit_cfg = params.get("citation_config", {})
        req_prefixes = tuple(cit_cfg.get("citation_required_chapters", []))
        plugin_lock = cit_cfg.get("plugin_lock", "PENDING_LOCK")
        if stem.startswith(req_prefixes):
            total_cit = info["csl_citation_count"] + info["mendeley_cite_count"]
            if total_cit == 0:
                warnings.append(f"{stem}: 0 live citation fields detected")
            elif plugin_lock == "csl_citation" and info["mendeley_cite_count"] > 0:
                blockers.append(f"{stem}: Uses Mendeley Cite SDT, but plugin_lock is csl_citation")
            elif plugin_lock == "mendeley_cite" and info["csl_citation_count"] > 0:
                blockers.append(f"{stem}: Uses CSL_CITATION, but plugin_lock is mendeley_cite")

    return blockers, warnings


def check_pending_locks(params: dict) -> list[str]:
    warnings: list[str] = []
    for k, v in params.get("pending_team_locks", {}).items():
        if isinstance(v, dict) and v.get("status") == "PENDING_LOCK":
            warnings.append(f"design_params.yaml: pending_team_locks.{k} is PENDING_LOCK")
    if params.get("citation_config", {}).get("plugin_lock") == "PENDING_LOCK":
        warnings.append("design_params.yaml: citation_config.plugin_lock is PENDING_LOCK")
    return warnings


def print_open_word_xray(doc_name: str, canonical_stem: str, info: dict) -> None:
    print("[OPEN WORD X-RAY]")
    print(f"  Document       : {doc_name} (canonical: {canonical_stem})")
    print(f"  Source         : {info.get('source_path', 'unknown')}")
    print(
        f"  Layout         : pages={info.get('pages', '?')} | tables={info.get('tables', '?')} | "
        f"saved={info.get('saved', '?')} | track_changes_on={info.get('track_revisions', '?')}"
    )
    print(f"  Metadata       : lastModifiedBy={info['last_modified_by']} | modified={info['modified_at']}")
    print(
        f"  Citations XML  : CSL_CITATION={info['csl_citation_count']} | "
        f"MENDELEY_CITATION={info['mendeley_cite_count']}"
    )
    print(
        f"  Open Redlines  : ins={info['open_ins']} | del={info['open_del']} | "
        f"comments={info['comments']} | pengesahan_img={info['pengesahan_has_image']} | "
        f"low_dpi={len(info['low_dpi'])}"
    )


def sync_drive_mirror(repo_root: Path, cli_drive_dir: str | None, if_exists: bool = False) -> int:
    """Sync 5-file plain-text AI context mirror into Google Drive _AI_CONTEXT folder."""
    env_dir = os.environ.get("CAPSTONE_DRIVE_CONTEXT_DIR", "")
    raw = cli_drive_dir or env_dir or r"e:\Kuliah\Capstone Mete\_AI_CONTEXT"
    drive_dir = Path(raw).expanduser()
    if if_exists and not cli_drive_dir and not env_dir and not drive_dir.parent.exists():
        return 0
    drive_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M WIB")

    def read_opt(rel: str) -> str:
        p = repo_root / rel
        return p.read_text(encoding="utf-8").strip() if p.exists() else f"_(Missing: {rel})_"

    # 1. 00_WEB_AGENT_GUIDE.md
    (drive_dir / "00_WEB_AGENT_GUIDE.md").write_text(
        f"_Synced: {stamp} | Protocol: v3.4-json (Lean GM + 1-Shot Web Factory + Live-COM Drain) | Citation Lock: mendeley_cite_\n\n"
        + read_opt("WEB_AGENT_GUIDE.md")
        + "\n",
        encoding="utf-8",
        newline="\n",
    )

    # 2. 01_PROJECT_STATE_AND_AUDIT.md
    state_parts = [
        f"# CAPSTONE K06 — PROJECT STATE, RULES & AUDIT REPORT\n_Synced: {stamp}_\n",
        "---\n\n# 1. AGENTS.md\n\n" + read_opt("AGENTS.md"),
        "---\n\n# 2. DASHBOARD.md\n\n" + read_opt("DASHBOARD.md"),
        "---\n\n# 3. config/design_params.yaml\n\n```yaml\n" + read_opt("config/design_params.yaml") + "\n```",
        "---\n\n# 4. AUDIT_REPORT_PRE_WAVE0.md\n\n" + read_opt("AUDIT_REPORT_PRE_WAVE0.md"),
        "---\n\n# 5. TOOLS_GUIDE.md\n\n" + read_opt("TOOLS_GUIDE.md"),
    ]
    (drive_dir / "01_PROJECT_STATE_AND_AUDIT.md").write_text(
        "\n\n".join(state_parts).rstrip() + "\n", encoding="utf-8", newline="\n"
    )

    # 3. 02_SNAPSHOTS_T1_TO_T6.txt
    snap_parts = [
        f"CAPSTONE K06 — LATEST SNAPSHOTS & OOXML X-RAY\nSynced: {stamp}\n",
        "=== [snapshots/manifest.json] ===\n" + read_opt("snapshots/manifest.json"),
    ]
    for snap in sorted((repo_root / "snapshots").glob("*.txt")):
        snap_parts.append(f"=== [snapshots/{snap.name}] ===\n" + snap.read_text(encoding="utf-8").strip())
    (drive_dir / "02_SNAPSHOTS_T1_TO_T6.txt").write_text(
        "\n\n".join(snap_parts).rstrip() + "\n", encoding="utf-8", newline="\n"
    )

    # 4. 03_KAK_AND_PETUNJUK_T1_T6.md
    refs_dir = repo_root / "references"
    kak_parts = [f"# CAPSTONE K06 — KAK & PETUNJUK TUGAS 1–6\n_Synced: {stamp}_"]
    for name in [
        "KAK_Capstone_Design_2025B.md",
        *[f"PETUNJUK_TUGAS_{i}.md" for i in range(1, 7)],
    ]:
        p = refs_dir / name
        if p.exists():
            kak_parts.append(p.read_text(encoding="utf-8").strip())
    (drive_dir / "03_KAK_AND_PETUNJUK_T1_T6.md").write_text(
        "\n\n---\n\n".join(kak_parts).rstrip() + "\n", encoding="utf-8", newline="\n"
    )

    # 5. 04_BUKU_PANDUAN_UNS_2025.md
    bp = refs_dir / "Buku_Panduan_Capstone_Design_2025.md"
    bp_text = bp.read_text(encoding="utf-8").strip() if bp.exists() else "_(Buku Panduan not extracted yet)_"
    (drive_dir / "04_BUKU_PANDUAN_UNS_2025.md").write_text(
        bp_text + "\n", encoding="utf-8", newline="\n"
    )

    print(f"[OK] Synced 5 AI context files -> {drive_dir}")
    queue_dir = drive_dir.parent / "_CLOUD_QUEUE"
    if queue_dir.exists():
        gdoc_stubs = sorted(p.name for p in queue_dir.glob("*.gdoc"))
        json_items = sorted(p.name for p in queue_dir.glob("*.json"))
        trace_items = sorted(p.name for p in queue_dir.glob("TRACE_*.json"))
        if gdoc_stubs:
            print(f"[WARN][BUG-01] .gdoc stub(s) in {queue_dir}: {gdoc_stubs} — replace with application/json!")
        print(f"[QUEUE] {queue_dir}: pending_json={len(json_items)} ({json_items}) | traces={len(trace_items)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Capstone K06 OOXML Gate & Live WordOpenXML X-Ray")
    parser.add_argument("--preflight", action="store_true", help="Beat 1 Drift Gate without modifying snapshots")
    parser.add_argument("--baseline", action="store_true", help="Save snapshots and exit 0 after printing findings")
    parser.add_argument("--strict", action="store_true", help="Promote warnings to fatal blockers (exit 1)")
    parser.add_argument("--ci-snapshots-only", action="store_true", help="Headless CI audit on committed snapshots/")
    parser.add_argument("--bundle-for-audit", action="store_true", help="Generate single .md bundle for Lane 3 web audit")
    parser.add_argument("--sync-drive", action="store_true", help="Sync 5-file plain-text AI mirror into Google Drive _AI_CONTEXT folder")
    parser.add_argument("--if-exists", action="store_true", help="Skip --sync-drive silently if target Drive folder does not exist")
    parser.add_argument("--drive-dir", type=str, default=None, help="Override CAPSTONE_DRIVE_CONTEXT_DIR")
    parser.add_argument("--list-open-word", action="store_true", help="List all documents currently open in Desktop Word")
    parser.add_argument("--from-open-word", action="store_true", help="Read live WordOpenXML directly from open Desktop Word")
    parser.add_argument("--doc", type=str, default=None, help="Document name/URL substring for --from-open-word")
    parser.add_argument("--as", dest="as_stem", type=str, default=None, help="Canonical snapshot stem (e.g. 01_T1_Identifikasi)")
    parser.add_argument("--onedrive-dir", type=str, default=None, help="Override CAPSTONE_ONEDRIVE_DIR")
    args = parser.parse_args()

    if args.list_open_word:
        return list_open_word_docs()

    repo_root = Path(__file__).resolve().parent.parent
    load_dotenv(repo_root)
    if args.sync_drive:
        return sync_drive_mirror(repo_root, args.drive_dir, if_exists=args.if_exists)
    params = yaml.safe_load((repo_root / "config" / "design_params.yaml").read_text(encoding="utf-8"))
    snapshots_dir = repo_root / "snapshots"
    snapshots_dir.mkdir(exist_ok=True)
    manifest_path = snapshots_dir / "manifest.json"

    if args.bundle_for_audit:
        stamp = dt.datetime.now().strftime("%Y%m%d_%H%M")
        out_path = repo_root / f"_audit_bundle_{stamp}.md"
        parts = [
            f"# CAPSTONE K06 AUDIT BUNDLE ({stamp})\n",
            "## DASHBOARD.md\n```markdown\n" + (repo_root / "DASHBOARD.md").read_text(encoding="utf-8") + "\n```\n",
            "## config/design_params.yaml\n```yaml\n" + (repo_root / "config" / "design_params.yaml").read_text(encoding="utf-8") + "\n```\n",
        ]
        if manifest_path.exists():
            parts.append("## snapshots/manifest.json (OOXML X-Ray)\n```json\n" + manifest_path.read_text(encoding="utf-8") + "\n```\n")
        audit_report = repo_root / "AUDIT_REPORT_PRE_WAVE0.md"
        if audit_report.exists():
            parts.append("## AUDIT_REPORT_PRE_WAVE0.md\n```markdown\n" + audit_report.read_text(encoding="utf-8") + "\n```\n")
        for snap in sorted(snapshots_dir.glob("*.txt")):
            parts.append(f"## {snap.name}\n```text\n{snap.read_text(encoding='utf-8')}\n```\n")
        out_path.write_text("\n".join(parts), encoding="utf-8")
        print(f"[OK] Audit bundle written to {out_path}")
        return 0

    all_blockers: list[str] = []
    all_warnings: list[str] = check_pending_locks(params)

    if args.ci_snapshots_only:
        snaps = sorted(snapshots_dir.glob("*.txt"))
        if not snaps:
            all_warnings.append("snapshots/: No .txt snapshots committed yet")
        for snap in snaps:
            b, w = audit_text(snap.read_text(encoding="utf-8"), snap.stem, params, None)
            all_blockers.extend(b)
            all_warnings.extend(w)

    elif args.from_open_word:
        doc_name, source_path, parts, com_meta = extract_from_open_word(args.doc)
        canonical_stem = args.as_stem or Path(doc_name).stem
        manifest_key = f"{canonical_stem}.docx"
        snap_text, info = analyze_ooxml_parts(parts, com_meta)
        print_open_word_xray(doc_name, canonical_stem, info)

        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        snap_file = snapshots_dir / f"{canonical_stem}.txt"
        text_digest = sha256_text(snap_text)

        if args.preflight:
            prev_entry = manifest.get(manifest_key, {})
            prev_digest = prev_entry.get("snapshot_sha256")
            if prev_digest != text_digest:
                print(f"\n[DRIFT DETECTED] {manifest_key} | lastModifiedBy={info['last_modified_by']}")
                if snap_file.exists():
                    diff = list(
                        difflib.unified_diff(
                            snap_file.read_text(encoding="utf-8").splitlines(),
                            snap_text.splitlines(),
                            fromfile=f"snapshots/{snap_file.name}",
                            tofile=doc_name,
                            lineterm="",
                            n=2,
                        )
                    )
                    for line in diff[:40]:
                        print(f"  {line}")
                    if len(diff) > 40:
                        print(f"  ... ({len(diff) - 40} more diff lines)")
                else:
                    print("  (No prior snapshot; run --from-open-word --baseline to initialize.)")
                return 1
            print("\n[PREFLIGHT CLEAN] Open Word document text matches snapshots/manifest.json.")
            return 0

        b, w = audit_text(snap_text, canonical_stem, params, info)
        all_blockers.extend(b)
        all_warnings.extend(w)

        if args.baseline or not all_blockers:
            snap_file.write_text(snap_text, encoding="utf-8", newline="\n")
            manifest[manifest_key] = {
                "snapshot_sha256": text_digest,
                "original_name": doc_name,
                "source_path": source_path,
                "last_modified_by": info["last_modified_by"],
                "modified_at": info["modified_at"],
                "xray": build_xray_dict(info),
            }
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            print(f"[SNAPSHOT SAVED] {snap_file}")
            sync_drive_mirror(repo_root, args.drive_dir, if_exists=True)

    else:
        onedrive_dir = resolve_onedrive_dir(repo_root, args.onedrive_dir)
        docx_files = sorted(
            p for p in onedrive_dir.glob("*.docx") if not p.name.startswith("~$")
        )
        if not docx_files:
            print(f"[ERROR] No .docx files found in {onedrive_dir}", file=sys.stderr)
            return 2

        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        drift_detected = False
        new_manifest: dict[str, dict] = {}

        for docx in docx_files:
            snap_text, info = analyze_ooxml_parts(load_parts_from_zip(docx))
            digest = sha256_file(docx)
            text_digest = sha256_text(snap_text)
            snap_file = snapshots_dir / f"{docx.stem}.txt"

            if args.preflight:
                prev_hash = manifest.get(docx.name, {}).get("sha256")
                if prev_hash != digest:
                    drift_detected = True
                    print(f"[DRIFT DETECTED] {docx.name} | lastModifiedBy={info['last_modified_by']} | modified={info['modified_at']}")
                    print(f"  Open redlines: ins={info['open_ins']}, del={info['open_del']}, comments={info['comments']}")
                    if snap_file.exists():
                        diff = list(
                            difflib.unified_diff(
                                snap_file.read_text(encoding="utf-8").splitlines(),
                                snap_text.splitlines(),
                                fromfile=f"snapshots/{snap_file.name}",
                                tofile=docx.name,
                                lineterm="",
                                n=2,
                            )
                        )
                        for line in diff[:40]:
                            print(f"  {line}")
                        if len(diff) > 40:
                            print(f"  ... ({len(diff) - 40} more diff lines)")
                    else:
                        print("  (No prior snapshot; run --baseline to initialize.)")
                continue

            b, w = audit_text(snap_text, docx.stem, params, info)
            all_blockers.extend(b)
            all_warnings.extend(w)
            new_manifest[docx.name] = {
                "sha256": digest,
                "snapshot_sha256": text_digest,
                "last_modified_by": info["last_modified_by"],
                "modified_at": info["modified_at"],
                "xray": build_xray_dict(info),
            }
            if args.baseline or not all_blockers:
                snap_file.write_text(snap_text, encoding="utf-8", newline="\n")

        if args.preflight:
            if drift_detected:
                print("\n[HALT] Resolve drift via --baseline or OneDrive Version History before editing.")
                return 1
            print("[PREFLIGHT CLEAN] All OneDrive .docx files match snapshots/manifest.json.")
            return 0

        if args.baseline or not all_blockers:
            manifest_path.write_text(json.dumps(new_manifest, indent=2) + "\n", encoding="utf-8")
            sync_drive_mirror(repo_root, args.drive_dir, if_exists=True)

    for w in all_warnings:
        print(f"[WARN] {w}")
    for b in all_blockers:
        print(f"[BLOCKER] {b}")

    if args.baseline:
        print(f"\n[BASELINE SAVED] audit_blockers={len(all_blockers)}, audit_warnings={len(all_warnings)} (exit 0 for baseline)")
        return 0

    if all_blockers or (args.strict and all_warnings):
        print(f"\n[FAIL] blockers={len(all_blockers)}, warnings={len(all_warnings)}, strict={args.strict}")
        return 1

    print(f"\n[PASS] blockers=0, warnings={len(all_warnings)}")
    return 0


if __name__ == "__main__":
    # Windows consoles default to cp1252; OneDrive paths/titles may contain non-ASCII (e.g. ドキュメント).
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
