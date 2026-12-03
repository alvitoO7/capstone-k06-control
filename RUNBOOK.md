# RUNBOOK.md — Emergency & Teammate Takeover Guide (Capstone K06)

## Path A: Full Live AI Takeover via Claude Code (5 Minutes)
Use this if Alvito is unavailable and you have a Claude Pro/Max subscription:
1. Install `uv` (PowerShell: `irm https://astral.sh/uv/install.ps1 | iex`) and Claude Code (`npm i -g @anthropic-ai/claude-code` or VS Code Claude Code extension), then run `claude login`.
2. Clone `capstone-k06-control` into `E:\Dev\capstone-k06-control\` (NEVER inside OneDrive).
3. Copy `.env.example` to `.env` and set `CAPSTONE_ONEDRIVE_DIR` to your local synced `OneDrive - Universitas Sebelas Maret\Capstone_K06` path (set folder to "Always keep on this device").
4. Run `uv run scripts/check_docx_gate.py --preflight`.
5. Open `claude` in `E:\Dev\capstone-k06-control\` and paste the Lane 1 Starter Prompt. `.mcp.json` and `.claude/settings.json` automatically load `word-mcp-live` with safe `word_live_*` permissions.

## Path B: Zero-Install Emergency Submission (Word Desktop + Browser)
Use this if you do not have Git, Python, or Claude Code installed:
1. Open `OneDrive - Universitas Sebelas Maret\Capstone_K06\` on your PC.
2. For already-approved PDFs, grab the latest files directly from `_FOR_REVIEW/`.
3. If edits are required, open `0X_TX.docx` in Microsoft Word Desktop with Tracked Changes ON. (Optionally upload the latest `_audit_bundle_*.md` or `.docx` to `claude.ai` for review).
4. Refresh citations, update TOC, insert team/supervisor signatures onto a separate export copy, save the signed PDF into `_FOR_REVIEW/`, and upload to the UNS submission portal.
