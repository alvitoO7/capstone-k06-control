# AGENTS.md — Universal Multi-AI Contract (Capstone K06 v3.2)

1. CONTEXT BOOTSTRAP: Before ANY task, read `DASHBOARD.md` (especially `Live Handoff State`) and `config/design_params.yaml`.
2. WORKSPACE BOUNDARY: Control files live in this private Git repo (`main` branch). Living `.docx` reports live in UNS OneDrive (`Capstone_K06/`). Never initialize Git inside OneDrive/Google Drive.
3. SOLE PARAMETER AUTHORITY: All DRO targets, official title, selected concept, RAB totals, citation plugin lock, and UNS format rules MUST follow `config/design_params.yaml`.
4. BEAT 1 DRIFT GATE: Before editing any `.docx`, run `uv run scripts/check_docx_gate.py --preflight`. If `[DRIFT DETECTED]`, STOP, report author + unified diff, and wait for human direction (`--baseline` vs OneDrive Version History).
5. LIVE COM ONLY & MANDATORY TRACKED CHANGES:
   - Lane 1 MUST use `word_live_*` COM tools exclusively. All disk-level `python-docx` write tools and cloud/Graph overwrites are strictly BANNED.
   - Verify 0 other co-authors in Word and toggle AutoSave OFF before editing.
   - ALWAYS call `word_live_toggle_track_changes(enable=True)` AND explicitly pass `track_changes=True` on EVERY `word_live_*` write call (`word_live_replace_text`, `word_live_insert_text`, `word_live_insert_paragraphs`, `word_live_delete_text`, `word_live_add_table`, `word_live_modify_table`).
   - NEVER pass `accept_revisions=True` or call `word_live_accept_revisions` / `word_live_reject_revisions`.
6. STOP-GATES (A–D):
   - Gate A (4-Line Spec): Output Goal, Locked Data/Sources, Edge-Case Risks, Done Check and wait for `"Go"` before structural, numerical, or conceptual edits.
   - Gate B (Verification): After the human presses Ctrl+S, closes Word, and confirms OneDrive green checkmark, run `uv run scripts/check_docx_gate.py --strict` (`exit 0`).
   - Gate C (Handoff Sync): Update `Live Handoff State` in `DASHBOARD.md` before `git commit && git push`.
   - Gate D (Anti-Hallucination): Never fabricate data or citations outside `config/references_master.bib` and verified assets.
7. PRIVACY & SIGNATURES: Never commit or upload `TTD*.png` signatures, `.env`, or personal documents to Git, OneDrive, or external AI chats.
