#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0", "pillow>=10.0"]
# ///
"""Deterministic OOXML Drift Gate, Snapshot Exporter, DPI Checker & Audit Bundler for Capstone K06."""

from __future__ import annotations

import argparse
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
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CP_NS = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC_NS = "http://purl.org/dc/elements/1.1/"
DCTERMS_NS = "http://purl.org/dc/terms/"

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


def collect_para_text(elem: ET.Element) -> str:
    """Extract visible text from a paragraph while skipping <w:del>, <w:moveFrom>, and <w:instrText>."""
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        tag = node.tag
        if tag in (w_tag("del"), w_tag("moveFrom"), w_tag("instrText"), w_tag("delText")):
            return
        if tag == w_tag("t"):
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


def extract_docx_snapshot(docx_path: Path) -> tuple[str, dict]:
    with zipfile.ZipFile(docx_path) as zf:
        names = set(zf.namelist())
        sections: list[str] = []

        headers = sorted(n for n in names if re.fullmatch(r"word/header\d*\.xml", n))
        footers = sorted(n for n in names if re.fullmatch(r"word/footer\d*\.xml", n))

        for h in headers:
            h_lines = extract_xml_blocks(zf.read(h))
            if h_lines:
                sections.append(f"--- [{h}] ---")
                sections.extend(h_lines)

        doc_xml = zf.read("word/document.xml")
        sections.append("--- [word/document.xml] ---")
        sections.extend(extract_xml_blocks(doc_xml))

        for ftr in footers:
            f_lines = extract_xml_blocks(zf.read(ftr))
            if f_lines:
                sections.append(f"--- [{ftr}] ---")
                sections.extend(f_lines)

        last_mod_by, modified_at = "unknown", "unknown"
        if "docProps/core.xml" in names:
            core = ET.fromstring(zf.read("docProps/core.xml"))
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
            c_root = ET.fromstring(zf.read("word/comments.xml"))
            comments_count = len(c_root.findall(f".//{w_tag('comment')}"))

        doc_str = doc_xml.decode("utf-8", errors="ignore")
        csl_count = len(re.findall(r"CSL_CITATION", doc_str))
        mendeley_cite_count = len(re.findall(r"MENDELEY_CITATION", doc_str))

        low_dpi_warnings: list[str] = []
        rels_map: dict[str, str] = {}
        if "word/_rels/document.xml.rels" in names:
            rels_root = ET.fromstring(zf.read("word/_rels/document.xml.rels"))
            for rel in rels_root.findall(f"{{{REL_NS}}}Relationship"):
                rid = rel.attrib.get("Id", "")
                target = rel.attrib.get("Target", "")
                if rid and target:
                    rels_map[rid] = f"word/{target.lstrip('/')}" if not target.startswith("word/") else target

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
                    with Image.open(io.BytesIO(zf.read(media_path))) as img:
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
        }
        return snapshot_text, info


def audit_text(text: str, stem: str, params: dict, info: dict | None) -> tuple[list[str], list[str]]:
    blockers: list[str] = []
    warnings: list[str] = []
    lower_text = text.lower()

    for bad in params.get("legacy_forbidden_titles", []):
        if bad.lower() in lower_text:
            blockers.append(f"{stem}: Forbidden legacy title '{bad}'")

    for bad in params.get("typo_and_drift_blacklist", []):
        if bad in text:
            blockers.append(f"{stem}: Blacklisted string '{bad}'")

    for err in BROKEN_FIELD_STRINGS:
        if err in text:
            blockers.append(f"{stem}: Broken Word field '{err}'")

    if info is not None:
        if info["open_ins"] or info["open_del"]:
            warnings.append(f"{stem}: Unaccepted tracked changes (ins={info['open_ins']}, del={info['open_del']})")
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Capstone K06 OOXML Gate & Drift Checker")
    parser.add_argument("--preflight", action="store_true", help="Beat 1 Drift Gate without modifying snapshots")
    parser.add_argument("--baseline", action="store_true", help="Force-update snapshots from current OneDrive .docx")
    parser.add_argument("--strict", action="store_true", help="Promote warnings to fatal blockers (exit 1)")
    parser.add_argument("--ci-snapshots-only", action="store_true", help="Headless CI audit on committed snapshots/")
    parser.add_argument("--bundle-for-audit", action="store_true", help="Generate single .md bundle for Lane 3 web audit")
    parser.add_argument("--onedrive-dir", type=str, default=None, help="Override CAPSTONE_ONEDRIVE_DIR")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    load_dotenv(repo_root)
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
            snap_text, info = extract_docx_snapshot(docx)
            digest = sha256_file(docx)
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
                "last_modified_by": info["last_modified_by"],
                "modified_at": info["modified_at"],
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

    for w in all_warnings:
        print(f"[WARN] {w}")
    for b in all_blockers:
        print(f"[BLOCKER] {b}")

    if all_blockers or (args.strict and all_warnings):
        print(f"\n[FAIL] blockers={len(all_blockers)}, warnings={len(all_warnings)}, strict={args.strict}")
        return 1

    print(f"\n[PASS] blockers=0, warnings={len(all_warnings)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
