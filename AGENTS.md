# AGENTS.md — Universal Multi-AI Contract (Capstone K06 v3.2)

1. CONTEXT BOOTSTRAP & ROLE SPLIT: Before ANY task, read `DASHBOARD.md` (especially `Live Handoff State`) and `config/design_params.yaml`.
   - **Claude Project / Cowork (or Claude Code):** Read-only cross-chapter auditing (`AUDIT_REPORT_PRE_WAVE0.md`) and surgical `.md` edit specifications (`handoffs/TX_edits.md`) — NEVER rebuild `.docx` from `.md`.
   - **Antigravity (or Claude Code via `word_live_*`):** Snapshot extraction (`--from-open-word --baseline`), in-place `word_live_*` edits (`track_changes=True`, preserving Mendeley XML), UNS layout/formatting, and `check_docx_gate.py --strict` verification.
2. WORKSPACE BOUNDARY: Control files live in this private Git repo (`main` branch). Living `.docx` reports live in UNS OneDrive (`Capstone_K06/`). Never initialize Git inside OneDrive/Google Drive.
3. SOLE PARAMETER AUTHORITY: All DRO targets, official title, selected concept, RAB totals, citation plugin lock, and UNS format rules MUST follow `config/design_params.yaml`.
4. LIVE-WORD ONEDRIVE MODE (`--from-open-word`) & BEAT 1 DRIFT GATE:
   - When `.docx` files stay on cloud OneDrive and are opened 1-by-1 in Desktop Word, NEVER paginate manually with `word_live_get_text` (which truncates after 3 pages) or guess XML state. Instead, run:
     - List open docs: `uv run scripts/check_docx_gate.py --list-open-word`
     - Pre-Wave-0 Audit / Initial Snapshot: `uv run scripts/check_docx_gate.py --from-open-word --as <0X_TX_Stem> --baseline` (extracts full OOXML text, tables, headers, citation XML, DPI, and revisions into `snapshots/<0X_TX_Stem>.txt` and `snapshots/manifest.json` in 1 call). After each file, append a Chapter Audit Card to `AUDIT_REPORT_PRE_WAVE0.md` and update `DASHBOARD.md`.
     - Beat 1 Preflight (before live edits): `uv run scripts/check_docx_gate.py --from-open-word --as <0X_TX_Stem> --preflight` (or `uv run scripts/check_docx_gate.py --preflight` when using local OneDrive sync).
     - If `[DRIFT DETECTED]`, STOP, report author + unified diff, and wait for human direction (`--baseline` vs OneDrive Version History).
5. LIVE COM ONLY & MANDATORY TRACKED CHANGES:
   - Lane 1 MUST use `word_live_*` COM tools exclusively. All disk-level `python-docx` write tools and cloud/Graph overwrites are strictly BANNED.
   - Verify 0 other co-authors in Word and toggle AutoSave OFF before editing.
   - ALWAYS call `word_live_toggle_track_changes(enable=True)` AND explicitly pass `track_changes=True` on EVERY `word_live_*` write call (`word_live_replace_text`, `word_live_insert_text`, `word_live_insert_paragraphs`, `word_live_delete_text`, `word_live_add_table`, `word_live_modify_table`).
   - NEVER pass `accept_revisions=True` or call `word_live_accept_revisions` / `word_live_reject_revisions`.
6. STOP-GATES (A–D):
   - Gate A (4-Line Spec): Output Goal, Locked Data/Sources, Edge-Case Risks, Done Check and wait for `"Go"` before structural, numerical, or conceptual edits.
   - Gate B (Verification): After the human presses Ctrl+S (and closes Word if using local sync), run `uv run scripts/check_docx_gate.py --from-open-word --as <0X_TX_Stem> --strict` (or `--strict` on local OneDrive) until `exit 0`.
   - Gate C (Handoff Sync): Update `Live Handoff State` in `DASHBOARD.md` before `git commit && git push`.
   - Gate D (Anti-Hallucination): Never fabricate data or citations outside `config/references_master.bib` and verified assets.
7. PRIVACY & SIGNATURES: Never commit or upload `TTD*.png` signatures, `.env`, or personal documents to Git, OneDrive, or external AI chats.
