#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Crash-proof local WAL activity logger, SessionStart brief & TRACE compactor (stdlib only)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

WIB = dt.timezone(dt.timedelta(hours=7))
DEFAULT_QUEUE_DIR = r"E:\Kuliah\Capstone Mete\_CLOUD_QUEUE"
SECRET_RE = re.compile(
    r"(?i)\b(bearer\s+[a-z0-9._\-]+|(?:api[_-]?key|token|secret|password)\s*[:=]\s*\S+|ghp_[a-z0-9]+|AIza[0-9A-Za-z\-_]+)\b"
)
SAFE_MCP_SCALARS = (
    "operation",
    "table_index",
    "row",
    "col",
    "enable",
    "track_changes",
    "replace_all",
    "position",
    "match_case",
    "use_wildcards",
)


def now_wib_iso() -> str:
    return dt.datetime.now(WIB).isoformat(timespec="seconds")


def clean_str(val: Any, limit: int = 180) -> str:
    if val is None:
        return ""
    s = re.sub(r"[\r\n\t]+", " ", str(val)).strip()
    s = SECRET_RE.sub("[REDACTED]", s)
    if len(s) > limit:
        return s[: limit - 3] + "..."
    return s


def resolve_paths() -> tuple[Path, Path, Path]:
    repo_root = Path(__file__).resolve().parent.parent
    raw_q = os.environ.get("CAPSTONE_CLOUD_QUEUE_DIR", DEFAULT_QUEUE_DIR)
    queue_dir = Path(raw_q).expanduser()
    if queue_dir.exists() or queue_dir.parent.exists():
        try:
            queue_dir.mkdir(parents=True, exist_ok=True)
            return repo_root, queue_dir, queue_dir / "AGENT_ACTIVITY.jsonl"
        except OSError:
            pass
    fallback = repo_root / "logs" / "agent_activity.jsonl"
    fallback.parent.mkdir(parents=True, exist_ok=True)
    return repo_root, queue_dir, fallback


def append_wal(wal_path: Path, entry: dict[str, Any]) -> None:
    wal_path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry, ensure_ascii=False)
    with wal_path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")


def extract_tool_and_args(payload: dict[str, Any]) -> tuple[str, dict[str, Any], str]:
    err = clean_str(payload.get("error"), 80)
    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict):
        name = str(tool_call.get("name") or "unknown")
        args = tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {}
        return name, args, err

    if "toolName" in payload or "toolInput" in payload:
        name = str(payload.get("toolName") or "unknown")
        args = payload.get("toolInput") if isinstance(payload.get("toolInput"), dict) else {}
        return name, args, err

    if "tool_name" in payload or "tool_input" in payload:
        name = str(payload.get("tool_name") or "unknown")
        args = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
        return name, args, err

    # Fallback: direct top-level args
    return str(payload.get("ToolName") or payload.get("name") or "unknown"), payload, err


def format_tool_target_summary(raw_tool: str, args: dict[str, Any], err: str) -> tuple[str, str]:
    tool = raw_tool
    server = args.get("ServerName")
    mcp_tool = args.get("ToolName")
    if tool == "call_mcp_tool" or (server and mcp_tool):
        tool = f"mcp:{server or 'unknown'}/{mcp_tool or 'unknown'}"
        inner = args.get("Arguments")
        if isinstance(inner, dict):
            args = inner

    target_raw = (
        args.get("filename")
        or args.get("Path")
        or args.get("TargetFile")
        or args.get("file_path")
        or args.get("path")
        or args.get("CommandLine")
        or args.get("command")
        or mcp_tool
        or "-"
    )
    target = clean_str(target_raw, 160) or "-"

    parts: list[str] = []
    if "CommandLine" in args or "command" in args:
        cmd = clean_str(args.get("CommandLine") or args.get("command"), 140)
        parts.append(f"cmd: {cmd}")
    elif tool.startswith("mcp:") or tool.startswith("mcp__"):
        parts.append(tool)
        for k in SAFE_MCP_SCALARS:
            if k in args and args[k] is not None:
                parts.append(f"{k}={args[k]}")
        for k in ("find_text", "search_text"):
            if args.get(k):
                parts.append(f"{k}='{clean_str(args[k], 50)}'")
    else:
        base = Path(str(target_raw)).name if target_raw and target_raw != "-" else "-"
        edits = args.get("Edits") or args.get("edits")
        if isinstance(edits, list):
            parts.append(f"{tool} -> {base} ({len(edits)} edit(s))")
        else:
            parts.append(f"{tool} -> {base}")

    if err:
        parts.append(f"[err: {err}]")

    summary = clean_str(" | ".join(parts), 200)
    return tool, target, summary


def handle_post_tool_use(agent: str, wal_path: Path) -> None:
    raw = ""
    try:
        raw = sys.stdin.read()
    except Exception:
        raw = ""

    payload: dict[str, Any] = {}
    if raw.strip():
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                payload = parsed
        except Exception:
            payload = {"raw": clean_str(raw, 120)}

    raw_tool, args, err = extract_tool_and_args(payload)
    tool, target, summary = format_tool_target_summary(raw_tool, args, err)
    entry = {
        "ts": now_wib_iso(),
        "agent": agent,
        "tool": tool,
        "target": target,
        "summary": summary,
    }
    append_wal(wal_path, entry)
    if agent == "antigravity":
        print("{}")


def read_last_wal_lines(wal_path: Path, count: int = 15) -> list[str]:
    if not wal_path.exists():
        return []
    lines = [ln.strip() for ln in wal_path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    out: list[str] = []
    for ln in lines[-count:]:
        try:
            obj = json.loads(ln)
            out.append(
                f"- {obj.get('ts', '?')} | {obj.get('agent', '?')} | "
                f"{obj.get('tool', '?')} | {obj.get('target', '-')} | {obj.get('summary', '')}"
            )
        except Exception:
            out.append(f"- {clean_str(ln, 180)}")
    return out


def handle_session_start(agent: str, repo_root: Path, queue_dir: Path, wal_path: Path) -> None:
    git_lines: list[str] = []
    try:
        res = subprocess.run(
            ["git", "-C", str(repo_root), "status", "--short"],
            capture_output=True,
            text=True,
            timeout=4,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode == 0 and res.stdout.strip():
            git_lines = [ln.rstrip() for ln in res.stdout.splitlines()[:15]]
    except Exception:
        pass

    pending_json: list[str] = []
    trace_json: list[str] = []
    gdoc_stubs: list[str] = []
    if queue_dir.exists():
        pending_json = sorted(p.name for p in queue_dir.glob("*.json"))
        trace_json = sorted(p.name for p in queue_dir.glob("TRACE_*.json"))
        gdoc_stubs = sorted(p.name for p in queue_dir.glob("*.gdoc"))

    recent = read_last_wal_lines(wal_path, 15)

    sections = [
        f"[CAPSTONE K06 SESSION BRIEF @ {now_wib_iso()}]",
        f"WAL: {wal_path}",
        f"Queue ({queue_dir}): pending_json={pending_json} | trace_json={trace_json} | gdoc_stubs={gdoc_stubs}",
        "Git status: " + (", ".join(git_lines) if git_lines else "clean"),
        "Recent WAL (last 15):",
        *(recent if recent else ["- (none yet)"]),
    ]
    if gdoc_stubs:
        sections.append(f"[BUG-01 ALERT] .gdoc stubs detected in _CLOUD_QUEUE/: {gdoc_stubs} — HALT before draining!")
    brief = "\n".join(sections)

    if agent == "antigravity":
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": brief}}]}, ensure_ascii=False))
    else:
        print(brief)


def summarize_trace_record(rec: dict[str, Any], filename: str) -> dict[str, Any]:
    ts = str(rec.get("timestamp") or now_wib_iso())
    agent = str(rec.get("agent") or "web-agent")
    acct = clean_str(rec.get("account_hint"), 40)
    if acct:
        agent = f"{agent} ({acct})"
    completed = rec.get("completed") or []
    findings = rec.get("decisions_or_findings") or []
    created = rec.get("files_created") or []
    next_step = clean_str(rec.get("next_step"), 80)
    parts: list[str] = []
    if completed:
        parts.append(f"completed={clean_str(completed, 70)}")
    if findings:
        parts.append(f"findings={clean_str(findings, 70)}")
    if created:
        parts.append(f"created={clean_str(created, 50)}")
    if next_step:
        parts.append(f"next={next_step}")
    return {
        "ts": ts,
        "agent": agent,
        "tool": "trace_checkpoint",
        "target": filename,
        "summary": clean_str(" | ".join(parts) or "checkpoint", 200),
    }


def handle_compact_traces(queue_dir: Path, wal_path: Path) -> None:
    if not queue_dir.exists():
        print(f"[COMPACT] Queue dir not found: {queue_dir}")
        return
    applied_dir = queue_dir / "_APPLIED"
    applied_dir.mkdir(parents=True, exist_ok=True)
    trace_files = sorted(queue_dir.glob("TRACE_*.json"))
    processed = 0
    for tf in trace_files:
        data = json.loads(tf.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("entries"), list):
            for item in data["entries"]:
                if isinstance(item, dict):
                    append_wal(wal_path, summarize_trace_record(item, tf.name))
        elif isinstance(data, dict):
            append_wal(wal_path, summarize_trace_record(data, tf.name))
        shutil.move(str(tf), str(applied_dir / tf.name))
        processed += 1
    print(f"[COMPACT] Processed {processed} TRACE_*.json file(s) -> {wal_path}")


def main() -> int:
    for _stream in (sys.stdout, sys.stderr, sys.stdin):
        if hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

    parser = argparse.ArgumentParser(description="Capstone K06 WAL Logger & Trace Compactor")
    parser.add_argument("--agent", choices=("antigravity", "claude-code"), default="antigravity")
    parser.add_argument("--event", choices=("PostToolUse", "SessionStart"), default=None)
    parser.add_argument("--compact-traces", action="store_true", help="Merge TRACE_*.json into WAL and archive to _APPLIED/")
    args = parser.parse_args()

    repo_root, queue_dir, wal_path = resolve_paths()

    if args.compact_traces:
        handle_compact_traces(queue_dir, wal_path)
    elif args.event == "PostToolUse":
        handle_post_tool_use(args.agent, wal_path)
    elif args.event == "SessionStart":
        handle_session_start(args.agent, repo_root, queue_dir, wal_path)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        # Never block tool execution on logger errors
        raise SystemExit(0)
