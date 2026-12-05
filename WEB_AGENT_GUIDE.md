# WEB AGENT GUIDE — CAPSTONE K06 (v3.4-JSON)

This folder (`_AI_CONTEXT/`) is a **read-only plain-text mirror** of the Capstone K06 Control Tower (`E:\Dev\capstone-k06-control\`) so any web or mobile AI chat (Gemini App, NotebookLM, ChatGPT, Claude Web) can work on the project without CLI, Git, or Python access.

> **1-Shot Factory Mode (`v3.4`):** Web Agents act as a **1-Shot Drafting Factory & PDF Fact-Checker**—execute GM-issued 1-shot drafting prompts in a single turn (outputting complete prose or `PATCH_TX*.json` cards). Do NOT run multi-turn project-state consultation or `.docx` rebuilding in web chats.

---

## 1. Which Files to Attach (`_AI_CONTEXT/`)
* **Standard Tasks (1-Shot Drafting / Auditing / Concept-RAB Checks):** Attach `00` + `01` + `02` (+ `03` if checking KAK/Petunjuk Tugas).
* **Deep Formatting / Admin Rules:** Also attach `04_BUKU_PANDUAN_UNS_2025.md`.

| File | Contents |
| :--- | :--- |
| `00_WEB_AGENT_GUIDE.md` | This instruction sheet (`v3.3-json` schemas & rules) |
| `01_PROJECT_STATE_AND_AUDIT.md` | `AGENTS.md` + `DASHBOARD.md` + `design_params.yaml` + `AUDIT_REPORT_PRE_WAVE0.md` + `TOOLS_GUIDE.md` |
| `02_SNAPSHOTS_T1_TO_T6.txt` | `manifest.json` (OOXML/citation/DPI X-rays) + full text/table snapshots of `01_T1`–`06_T6` |
| `03_KAK_AND_PETUNJUK_T1_T6.md` | Extracted `KAK Capstone Design 2025B` + `PETUNJUK TUGAS 1–6` |
| `04_BUKU_PANDUAN_UNS_2025.md` | Extracted `Buku Panduan Capstone Design 2025` (173 pages) |

---

## 2. `v3.4-json` Cloud Queue Protocol (`E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\`)

> **CRITICAL — BUG-01 & BUG-02 CRASH-PROOF MULTI-ACCOUNT RULES:**
> 1. **Session Start Read:** At the start of every session, read `_AI_CONTEXT/` (`00`–`02`), `AGENT_ACTIVITY.jsonl` (if present), and all pending `*.json` / `TRACE_*.json` files in `_CLOUD_QUEUE/`.
> 2. **Never Overwrite or Delete (Multi-Account Append-Only):** NEVER overwrite or delete existing `.json` files in `_CLOUD_QUEUE/`—always create a new suffixed or timestamped `.json` file (`PATCH_TX_p2.json`, `WAVE0_DECISIONS_p2.json`, `TRACE_YYYYMMDD_HHMM_<agent>.json`) with MIME type **`application/json`**.
> 3. **Write-As-You-Go Checkpoints:** Write a `TRACE_*.json` checkpoint on the **same turn** any audit finding, decision, or draft is completed (never wait until end-of-session).
> 4. **Zero `.gdoc` Stubs (`BUG-01`):** NEVER upload `.md`, `.txt`, or Google Docs/Sheets into `_CLOUD_QUEUE/`. Google Drive auto-converts them into unreadable `.gdoc` stubs, forcing local agents to **HALT**.
> 5. **Approval Gate:** New decision/patch cards MUST use `"status": "DRAFT"`. Local agents execute **ONLY** `"APPROVED"` cards, keep partially drained files with `"DRAFT"` cards in `_CLOUD_QUEUE/`, and move fully drained files + compacted `TRACE_*.json` files to `_CLOUD_QUEUE\_APPLIED\`.

### Schema A: `WAVE0_DECISIONS_QUEUE.json` (Parameter & Scope Locks)
```json
{
  "schema_version": "3.3-json",
  "queue_type": "wave0_decisions",
  "created_by": "Gemini Web / Team",
  "created_at": "2026-12-05T10:00:00+07:00",
  "decisions": [
    {
      "id": "W0-01",
      "target_key": "pending_team_locks.selected_concept_t5",
      "value": "KONSEP_A_MANUAL_LEVER",
      "rationale": "Selected in T5 MADM (4.52 vs 4.08) and fully embodied in T6 CAD/math.",
      "status": "DRAFT",
      "approved_by": null
    }
  ]
}
```

### Schema B: `PATCH_TX.json` (Surgical `.docx` Edit Cards, e.g. `PATCH_T4.json`)
```json
{
  "schema_version": "3.4-json",
  "queue_type": "docx_patch",
  "target_doc": "04_T4_Perencanaan.docx",
  "canonical_stem": "04_T4_Perencanaan",
  "created_by": "Gemini Web",
  "created_at": "2026-12-05T10:00:00+07:00",
  "cards": [
    {
      "card_id": "T4-01",
      "section": "B. TIMELINE DAN JADWAL PELAKSANAAN",
      "operation": "replace_text",
      "find_text": "TIMELINE DAN JADWAL PELAKSAAN",
      "replace_text": "TIMELINE DAN JADWAL PELAKSANAAN",
      "italic_terms": [],
      "reason": "Fix blacklisted typo JADWAL PELAKSAAN.",
      "status": "DRAFT",
      "approved_by": null
    }
  ]
}
```
> **3 Mandatory `PATCH_TX` Card Rules (`BUG-08`):**
> 1. Keep `find_text` and `replace_text` **strictly `< 240` characters** (Word COM `Find.Execute` 255-char limit).
> 2. **NEVER start `find_text` on an italicized foreign word** (always anchor 1 upright Indonesian word before it) — Word copies char-0 formatting across the entire `replace_text`.
> 3. **NEVER cross `[X]` citation brackets**, and list every foreign/English term inside `replace_text` in **`"italic_terms": [...]`** so `scripts/drain_cloud_queue.py` auto-restores italics cleanly.

### Schema C: `TRACE_YYYYMMDD_HHMM_<agent>.json` (Crash-Proof Write-As-You-Go Checkpoint)
```json
{
  "schema_version": "3.3-json",
  "queue_type": "trace_checkpoint",
  "timestamp": "2026-12-05T13:00:00+07:00",
  "agent": "Gemini Web",
  "account_hint": "acct-p2",
  "completed": ["Audited T5 MADM Table 9 vs Section A-B prose"],
  "decisions_or_findings": ["T5 prose favors Konsep B while MADM selects Konsep A (4.52 vs 4.08)"],
  "files_created": ["PATCH_T5_p2.json"],
  "next_step": "Review PATCH_T5_p2.json DRAFT cards and approve Wave 0 concept lock"
}
```

---

## 3. Golden Rules for Chat-Only Agents
1. **Sole Parameter Authority:** Strictly obey `config/design_params.yaml` inside `01_PROJECT_STATE_AND_AUDIT.md` (official title `PERANCANGAN ALAT PENGUPAS KACANG METE (KACIP) DENGAN SISTEM PRESS`, DRO targets, UNS format `A4`, `Times New Roman 12pt`, `1.15` spacing, `4-4-3-3 cm` margins, `IEEE` citations).
2. **Citation Standard (`mendeley_cite`):** The team locked `citation_config.plugin_lock: mendeley_cite` (modern **Mendeley Cite** `<w:sdt>` `MENDELEY_CITATION`). NEVER tell users to edit `[1]` citations in plain text or reopen migrated docs in Legacy Mendeley Desktop (`BUG-06`), and NEVER tell the user to paste an entire rewritten chapter over Word.
3. **Anti-Hallucination (Gate D):** Never invent numbers, formulas, or references not present in `02_SNAPSHOTS_T1_TO_T6.txt`, `03_KAK_AND_PETUNJUK_T1_T6.md`, or verified team sources.
4. **End-of-Session Reminder:** Remind the user to review `"DRAFT"` JSON cards and flip approved ones to `"APPROVED"`, never store `TTD*.png` signatures in Drive or chats, and let local agents run `--from-open-word --strict` + `--sync-drive` after Word edits.
