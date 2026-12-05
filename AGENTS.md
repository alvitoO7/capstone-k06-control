# AGENTS.md — Universal Multi-AI Contract (Capstone K06 v3.3-JSON)

1. CONTEXT BOOTSTRAP & ROLE SPLIT: Before ANY task, read `DASHBOARD.md` (especially `Live Handoff State`) and `config/design_params.yaml`.
   - **Web / Cloud Agents (Gemini App, NotebookLM, Claude Project/Cowork):** Read-only context from `E:\Kuliah\Capstone Mete\_AI_CONTEXT\`. Output structured `3.3-json` Decision/Patch Cards ONLY as explicit `application/json` (`*.json`) inside `E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\` (`"status": "DRAFT"`). NEVER rebuild `.docx` from `.md`.
   - **Local Agents (Claude Code, Antigravity):** Drain ONLY `"APPROVED"` JSON cards from `_CLOUD_QUEUE\`, extract snapshots (`--from-open-word --baseline`), apply in-place `word_live_*` edits (`track_changes=True`, preserving Mendeley XML), enforce UNS formatting, and verify via `check_docx_gate.py --strict`.
2. WORKSPACE BOUNDARY: Control files live in this private Git repo (`main` branch). Living `.docx` reports live in UNS OneDrive (`Capstone_K06/`). Never initialize Git inside OneDrive/Google Drive.
3. SOLE PARAMETER AUTHORITY & CITATION STANDARD: All DRO targets, official title, selected concept, RAB totals, UNS format rules, and `citation_config.plugin_lock: mendeley_cite` MUST follow `config/design_params.yaml`.
   - **Mendeley Cite Standard (`mendeley_cite`):** All 5 citation-bearing chapters (`01_T1`, `02_T2`, `03_T3`, `04_T4`, `06_T6`) migrate to modern **Mendeley Cite** (`<w:sdt>` `MENDELEY_CITATION`) in Wave 0. NEVER reopen migrated `.docx` files in Legacy Mendeley Desktop (BUG-06), and NEVER edit citation XML directly by text replacement.
4. CLOUD QUEUE CONTRACT (`E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\`):
   - Local agents drain **ONLY `*.json`** files (`WAVE0_DECISIONS_QUEUE*.json`, `PATCH_TX*.json`, `TRACE_*.json`) in `E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\`.
   - **Multi-Account Append-Only Rule:** Cloud/web agents on any Google account MUST create new suffixed or timestamped `.json` files (e.g., `PATCH_TX_p2.json`, `WAVE0_DECISIONS_p2.json`, `TRACE_YYYYMMDD_HHMM_<agent>.json`) instead of overwriting or deleting files owned by another account.
   - Execute **ONLY** cards/items with `"status": "APPROVED"` (skip `"DRAFT"`, `"PENDING"`, `"APPLIED"`, or `"REJECT"`).
   - **BUG-01 HARD HALT:** If ANY `.gdoc` stub (or converted Google Docs/Sheets file) appears inside `_CLOUD_QUEUE\`, **HALT immediately** and warn the human operator (cloud agents MUST upload explicit `application/json`).
   - Keep partially drained `.json` files with remaining `"DRAFT"` cards in `_CLOUD_QUEUE\` (marking executed cards `"APPLIED"` so they are never re-applied); move fully drained `.json` files to `E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\_APPLIED\`.
5. LIVE-WORD ONEDRIVE MODE (`--from-open-word`) & BEAT 1 DRIFT GATE:
   - When `.docx` files stay on cloud OneDrive and are opened 1-by-1 in Desktop Word, NEVER paginate manually with `word_live_get_text` (truncates after 3 pages, BUG-04) or guess XML state. Instead, run:
     - List open docs: `uv run scripts/check_docx_gate.py --list-open-word` (from normal PowerShell or Claude Code; Antigravity shell is COM-isolated, BUG-03).
     - Snapshot / Baseline: `uv run scripts/check_docx_gate.py --from-open-word --as <0X_TX_Stem> --baseline`.
     - Beat 1 Preflight (before live edits): `uv run scripts/check_docx_gate.py --from-open-word --as <0X_TX_Stem> --preflight` (or `--preflight` for local OneDrive sync).
     - If `[DRIFT DETECTED]`, STOP, report author + unified diff, and wait for human direction (`--baseline` vs OneDrive Version History).
6. LIVE COM ONLY & MANDATORY TRACKED CHANGES:
   - Lane 1 MUST use `word_live_*` COM tools exclusively. All disk-level `python-docx` write tools and cloud/Graph overwrites are strictly BANNED.
   - Verify 0 other co-authors in Word and toggle AutoSave OFF before editing (BUG-05).
   - ALWAYS call `word_live_toggle_track_changes(enable=True)` AND explicitly pass `track_changes=True` on EVERY `word_live_*` write call (`word_live_replace_text`, `word_live_insert_text`, `word_live_insert_paragraphs`, `word_live_delete_text`, `word_live_add_table`, `word_live_modify_table`).
   - NEVER pass `accept_revisions=True` or call `word_live_accept_revisions` / `word_live_reject_revisions`.
7. STOP-GATES (A–D):
   - Gate A (4-Line Spec): Output Goal, Locked Data/Sources, Edge-Case Risks, Done Check and wait for `"Go"` before structural, numerical, or conceptual edits.
   - Gate B (Verification): After the human presses Ctrl+S (and closes Word if using local sync), run `uv run scripts/check_docx_gate.py --from-open-word --as <0X_TX_Stem> --strict` (or `--strict` on local OneDrive) until `exit 0`.
   - Gate C (Handoff Sync): Run `uv run scripts/log_agent_action.py --compact-traces` to merge `TRACE_*.json` into `AGENT_ACTIVITY.jsonl` and archive them to `_APPLIED\`, update `Live Handoff State` in `DASHBOARD.md`, and run `git commit && git push` (which auto-triggers `--sync-drive` via `githooks/post-commit`).
   - Gate D (Anti-Hallucination): Never fabricate data or citations outside `config/references_master.bib` and verified assets.
8. PRIVACY & SIGNATURES: Never commit or upload `TTD*.png` signatures, `.env`, or personal documents to Git, OneDrive, `_AI_CONTEXT\`, `_CLOUD_QUEUE\`, or external AI chats.
9. GENERAL MANAGER MODE (ANTIGRAVITY):
   - Antigravity acts as the **General Manager (GM)** and primary local Word operator.
   - Open every new session with a **5-line Live Project Brief**: (1) Active Wave, (2) Active Blockers, (3) Pending `_CLOUD_QUEUE\` cards (`*.json` / `TRACE_*.json`), (4) Recent `AGENT_ACTIVITY.jsonl` / `TRACE_*.json` activity, and (5) Next Recommended Action.
   - Always print exact Windows PowerShell commands for `--from-open-word` (`BUG-03`), keep `DASHBOARD.md` synced on every Gate C, and rely on `.agents/hooks.json` + `.claude/settings.json` WAL tracing (`AGENT_ACTIVITY.jsonl`).
