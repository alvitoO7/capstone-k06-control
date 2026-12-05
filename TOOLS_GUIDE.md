# CAPSTONE K06 — TOOLS & COMMANDS GUIDE

Quick reference for every script, Word MCP tool, AI surface, and Git/OneDrive workflow used in `E:\Dev\capstone-k06-control\`.

---

## 1. Local Python Gate & Snapshot Tool (`scripts/check_docx_gate.py`)

Runs via `uv run` (auto-provisions Python >= 3.10, `pyyaml`, `pillow`, and `pywin32` on Windows—no manual `venv` needed).

### A. Cloud OneDrive Live-Word Mode (Open 1-by-1 in Desktop Word)
Use this when `.docx` files stay on OneDrive and are opened in **Desktop Word** (ensure **Enable Editing** is clicked if Protected View appears).
*(Note: Run `--list-open-word` / `--from-open-word` from your normal PowerShell terminal or Claude Code; Antigravity's terminal runner is COM-isolated from Desktop Word.)*

| Task | Exact Command |
| :--- | :--- |
| **List open Word docs** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --list-open-word` |
| **Capture snapshot + OOXML X-ray (Audit / Baseline)** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --from-open-word --as 01_T1_Identifikasi --baseline` |
| **Target a specific open doc (when multiple are open)** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --from-open-word --doc "Tugas 4" --as 04_T4_Perencanaan --baseline` |
| **Beat 1 Drift Check (before editing)** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --from-open-word --as 04_T4_Perencanaan --preflight` |
| **Gate B Strict Check (after `Ctrl+S`)** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --from-open-word --as 04_T4_Perencanaan --strict` |

### B. Local Synced OneDrive Folder Mode (After Migrating to UNS OneDrive)
When `Capstone_K06/` is synced locally with **"Always keep on this device"** and `.env` sets `CAPSTONE_ONEDRIVE_DIR`:

| Task | Exact Command |
| :--- | :--- |
| **Beat 1 Drift Gate (all `.docx`)** | `uv run scripts/check_docx_gate.py --preflight` |
| **Baseline all `.docx` files** | `uv run scripts/check_docx_gate.py --baseline` |
| **Gate B Strict Check (after closing Word)** | `uv run scripts/check_docx_gate.py --strict` |
| **Override OneDrive path once** | `uv run scripts/check_docx_gate.py --onedrive-dir "C:\Path\To\Capstone_K06" --preflight` |

### C. Audit Bundler & CI Mode

| Task | Exact Command |
| :--- | :--- |
| **Generate 1-file bundle for Gemini / NotebookLM / Claude Web** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --bundle-for-audit` |
| **Sync 5-file AI mirror to Google Drive (`_AI_CONTEXT\`)** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --sync-drive` *(also runs automatically on every `git commit` via `githooks/post-commit` and every snapshot save)* |
| **Run headless CI check on committed `snapshots/*.txt`** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --ci-snapshots-only` |
| **Strict CI check (fails on `PENDING_LOCK` warnings too)** | `uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --ci-snapshots-only --strict` |

**What `check_docx_gate.py` inspects automatically:**
* Full body text, Office Math (`<m:t>`), tables, headers, and footers (skipping `<w:del>` and raw `<w:instrText>`).
* Live citation XML (`CSL_CITATION` vs `MENDELEY_CITATION` `<w:sdt>`) and broken Word fields (`Error! Reference source not found.`).
* `config/design_params.yaml` compliance (forbidden titles, typos/blacklist, `PENDING_LOCK` items).
* Unaccepted `<w:ins>`/`<w:del>` revisions, comments, `< 300 DPI` images, and embedded images in *Lembar Pengesahan*.

---

## 2. PDF-to-Markdown Extractor (`scripts/extract_pdf_to_md.py`)

Extracts rulebooks (`KAK`, `Buku Panduan`, `PETUNJUK TUGAS 1–6`) or journal PDFs into clean, page-chunked Markdown inside `references/`.

| Task | Exact Command |
| :--- | :--- |
| **Extract to `references/<Name>.md`** | `uv run "E:\Dev\capstone-k06-control\scripts\extract_pdf_to_md.py" "e:\Kuliah\Capstone Mete\Buku Panduan Capstone Design 2025.pdf"` |
| **Force fast text mode (auto for >25 pages)** | `uv run "E:\Dev\capstone-k06-control\scripts\extract_pdf_to_md.py" "<file>.pdf" --fast` |
| **Extract to custom output path** | `uv run "E:\Dev\capstone-k06-control\scripts\extract_pdf_to_md.py" "e:\Kuliah\Capstone Mete\PETUNJUK TUGAS 1.pdf" -o "E:\Dev\capstone-k06-control\references\PETUNJUK_TUGAS_1.md"` |
| **Quick standalone alternative** | `uvx "markitdown[pdf]" "<file>.pdf" > output.md` |

---

## 3. Live Word MCP Tools (`uvx word-mcp-live`)

Configured automatically in `.mcp.json` (Claude Code) and Antigravity's global `word` MCP server.

### Safe Read & Diagnostics Tools
* `word_live_list_open` — list open documents, saved state, and page counts.
* `word_live_get_info` — document stats (pages, tables, sections).
* `word_live_get_page_text(page=1, end_page=N)` — read specific page ranges (use this instead of `word_live_get_text`, which truncates after 3 pages on large docs).
* `word_live_diagnose_layout` — detects `keep_with_next` chains, heading styles on body text, and manual page breaks (`^m`).
* `word_live_get_comments` / `word_live_list_revisions` — inspect open comments and tracked changes.

### Allowed Live Write & Formatting Tools (Mandatory Rules)
* **Before editing:** Confirm `0` other co-authors in Word, toggle **AutoSave OFF**, and call `word_live_toggle_track_changes(enable=True)`.
* **Mandatory parameter:** Pass **`track_changes=True`** on **every** write call (`word_live_replace_text`, `word_live_insert_text`, `word_live_insert_paragraphs`, `word_live_delete_text`, `word_live_add_table`, `word_live_modify_table`).
* **Formatting:** `word_live_format_text`, `word_live_format_table`, `word_live_set_page_layout`, `word_live_set_paragraph_spacing`, `word_live_save`.
* **Strictly BANNED (enforced in `.claude/settings.json` & `AGENTS.md`):** All disk-level `python-docx` tools (`create_document`, `add_paragraph`, `search_and_replace`, etc.) and `word_live_accept_revisions` / `word_live_reject_revisions`.

---

## 4. AI Providers & Roles

| AI Tool | Best Role | How It Connects | Notes |
| :--- | :--- | :--- | :--- |
| **Claude Code** | **Lane 1 Primary** (Live Word edits + repo scripting) | Auto-loads `CLAUDE.md` → `AGENTS.md`, `.mcp.json`, `.claude/settings.json` | Included in Claude Pro/Max sub; hard-blocks unsafe Word tools. |
| **Antigravity** | **General Manager (GM) & Lane 1 Local Operator** (Live Word edits, queue drain, UNS formatting, repo ops) | Auto-loads `AGENTS.md`, `.agents/hooks.json` WAL + global `word` MCP | Opens sessions with 5-line Live Project Brief; drains `APPROVED` JSON cards. |
| **Claude Project / Cowork** | **Lane 3 Auditor & `.md` Planner** | Reads `_audit_bundle_*.md` + PDFs + `.xlsx` | Writes audit reports & `.md` edit specs; never rebuilds `.docx`. |
| **Gemini Web / Gems** | **Lane 3 Auditor & Drafter** | Reads `_audit_bundle_*.md` + `.pdf` + `.xlsx` natively | 1M+ context window; great for full T1–T6 cross-checks & Indonesian prose. |
| **NotebookLM** | **Lane 3 Grounded Q&A & Citation Check** | Reads `_audit_bundle_*.md` + `.pdf` + `.txt` | Best for Sidang prep & verifying claims against source PDFs. *(Export `.xlsx` to `.pdf`/`.csv` first.)* |
| **Gemini CLI / Codex CLI** | **Optional Lane 1 CLI** | `.gemini/settings.json` / native `AGENTS.md` | Always verify `track_changes=True` manually when used. |

---

## 5. Git, GitHub & OneDrive Hygiene

* **Sync before/after work:** `git -C "E:\Dev\capstone-k06-control" pull` and `git -C "E:\Dev\capstone-k06-control" push`
* **CI Gate:** Every push triggers `.github/workflows/gate.yml` (`uv run scripts/check_docx_gate.py --ci-snapshots-only`).
* **Daily History:** Host `Capstone_K06/` on **UNS Microsoft 365 (`@student.uns.ac.id`) OneDrive** (500 versions) instead of Personal OneDrive (25 versions).
* **Milestone Archive (2–3x/semester):** Zip final `.docx` + signed `.pdf` files (`CD1_Sidang_Final.zip`) and attach to a **GitHub Release** tag (`cd1-sidang`).
* **Privacy:** Keep `TTD*.png` strictly in `E:\Private\Capstone_TTD\` (never in Git, OneDrive, or AI chats) and keep model training opted-out on consumer web AI accounts.

---

## 6. Known Platform Bugs & Verified Workarounds (`BUG-01`..`BUG-07`)

| ID | Platform Bug | Verified Workaround |
| :--- | :--- | :--- |
| **`BUG-01`** | **Google Drive `.gdoc` Stub Auto-Conversion:** Uploading `text/plain` or `text/markdown` files into Google Drive via web connectors silently converts them into unreadable `.gdoc` stubs on Windows. | All queue files in `E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\` MUST be uploaded as explicit **`application/json`** (`*.json`). Local agents **HALT** and warn if any `.gdoc` stub appears in `_CLOUD_QUEUE\`. |
| **`BUG-02`** | **Multi-Account Cloud Drive Ownership & Picker `.yaml`/`.json` Filter:** Gemini App / NotebookLM Drive pickers hide `.yaml`/`.json` in context folders, and secondary Google accounts cannot overwrite/delete `_CLOUD_QUEUE\` files owned by another account. | Mirror read-only context as 5 `.md`/`.txt` files in `_AI_CONTEXT\` via `--sync-drive`. **Multi-Account Append-Only Rule:** Cloud agents on any Google account create new suffixed/timestamped `.json` files (`PATCH_TX_p2.json`, `WAVE0_DECISIONS_p2.json`, `TRACE_YYYYMMDD_HHMM_<agent>.json`) in `_CLOUD_QUEUE\`; the local PC compacts and archives all files. |
| **`BUG-03`** | **Antigravity Shell COM Isolation:** Antigravity's `run_command` shell cannot see desktop `Word.Application` COM (`No running Microsoft Word instance found`), even though Antigravity's `word` MCP (`word_live_*`) connects normally. | Run `--list-open-word` / `--from-open-word` from normal (non-Admin) Windows PowerShell or Claude Code; use Antigravity for reading `snapshots/*.txt` and executing live `word_live_*` edits/formatting. |
| **`BUG-04`** | **`word_live_get_text` 3-Page Truncation & `track_changes: false` Default:** `word_live_get_text` truncates 200+ paragraph docs to the first 3 pages, and all 6 `word_live_*` write tools default to `track_changes: false`. | Read full docs via `--from-open-word` (or `word_live_get_page_text` + `word_live_modify_table(get_info)`), and explicitly pass `track_changes=True` on every `word_live_*` write call. |
| **`BUG-05`** | **OneDrive AutoSave / Co-Authoring Race & Personal 25-Version Cap:** Rapid COM edits with AutoSave ON or active Word Web co-authors trigger *"Upload Blocked / Merge Conflict"* dialogs; Personal OneDrive (`d.docs.live.net`) caps history at 25 versions. | Confirm 0 active co-authors, toggle AutoSave OFF during MCP windows, save manually via `Ctrl+S`, and migrate masters to UNS `@student.uns.ac.id` OneDrive (500 versions). |
| **`BUG-06`** | **Mendeley Cite `mendeley_cite` Lock (No Mixing With Legacy Desktop):** Modern **Mendeley Cite** (`<w:sdt>` `MENDELEY_CITATION`) performs a one-way XML conversion of Legacy Mendeley Desktop (`ADDIN CSL_CITATION`) fields. | Team locked `citation_config.plugin_lock: mendeley_cite` in Wave 0; migrate all 5 citation-bearing chapters (`T1`, `T2`, `T3`, `T4`, `T6`) to modern Mendeley Cite and never reopen migrated files in Legacy Mendeley Desktop. |
| **`BUG-07`** | **Zombie `WINWORD.exe`, Protected View & Windows `cp1252` Console Crash:** Stale background `WINWORD.exe` processes hijack `GetActiveObject`, Protected View banners report `Documents.Count == 0`, and non-ASCII OneDrive paths (`ドキュメント`) crash `cp1252` stdout. | `check_docx_gate.py` scans the Windows Running Object Table (ROT), detects `ProtectedViewWindows`, and reconfigures `stdout`/`stderr` to UTF-8 (`errors="replace"`). |

---

## 7. Automatic WAL Tracing & Lifecycle Hooks (`AGENT_ACTIVITY.jsonl`)

Every local file edit, command, and Word MCP call is automatically traced to `E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\AGENT_ACTIVITY.jsonl` (fallback: `logs/agent_activity.jsonl`) via `scripts/log_agent_action.py` (stdlib-only, always exits `0`):
* **Antigravity (`.agents/hooks.json`):** `PostToolUse` logs file/command/MCP actions (`timeout: 10`); `SessionStart` injects the last 15 WAL lines, `git status`, and pending `_CLOUD_QUEUE\` files.
* **Claude Code (`.claude/settings.json`):** `PostToolUse` (`Edit|Write|Bash|mcp__.*`) and `SessionStart` invoke `scripts/log_agent_action.py --agent claude-code`.
* **Trace Compaction (Gate C):** Run `uv run scripts/log_agent_action.py --compact-traces` to merge cloud `TRACE_*.json` checkpoints into `AGENT_ACTIVITY.jsonl` and move them to `_CLOUD_QUEUE\_APPLIED\`.
