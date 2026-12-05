# WEB AGENT GUIDE — CAPSTONE K06 (v3.3-JSON)

This folder (`_AI_CONTEXT/`) is a **read-only plain-text mirror** of the Capstone K06 Control Tower (`E:\Dev\capstone-k06-control\`) so any web or mobile AI chat (Gemini App, NotebookLM, ChatGPT, Claude Web) can work on the project without CLI, Git, or Python access.

---

## 1. Which Files to Attach (`_AI_CONTEXT/`)
* **Standard Tasks (Drafting, Auditing, Concept/RAB Checks):** Attach `00` + `01` + `02` (+ `03` if checking KAK/Petunjuk Tugas).
* **Deep Formatting / Admin Rules:** Also attach `04_BUKU_PANDUAN_UNS_2025.md`.

| File | Contents |
| :--- | :--- |
| `00_WEB_AGENT_GUIDE.md` | This instruction sheet (`v3.3-json` schemas & rules) |
| `01_PROJECT_STATE_AND_AUDIT.md` | `AGENTS.md` + `DASHBOARD.md` + `design_params.yaml` + `AUDIT_REPORT_PRE_WAVE0.md` + `TOOLS_GUIDE.md` |
| `02_SNAPSHOTS_T1_TO_T6.txt` | `manifest.json` (OOXML/citation/DPI X-rays) + full text/table snapshots of `01_T1`–`06_T6` |
| `03_KAK_AND_PETUNJUK_T1_T6.md` | Extracted `KAK Capstone Design 2025B` + `PETUNJUK TUGAS 1–6` |
| `04_BUKU_PANDUAN_UNS_2025.md` | Extracted `Buku Panduan Capstone Design 2025` (173 pages) |

---

## 2. `v3.3-json` Cloud Queue Protocol (`E:\Kuliah\Capstone Mete\_CLOUD_QUEUE\`)

> **CRITICAL — BUG-01 & BUG-02 MANDATORY `application/json` RULE:**
> - **NEVER** upload `.md`, `.txt`, or Google Docs/Sheets into `_CLOUD_QUEUE\`. Google Drive auto-converts `text/plain` / `text/markdown` uploads into unreadable `.gdoc` stubs on Windows, which forces local agents to **HALT**.
> - **ALWAYS** create/upload valid UTF-8 JSON files with explicit MIME type **`application/json`** and exact `.json` filenames (`WAVE0_DECISIONS_QUEUE.json` or `PATCH_TX.json`).
> - New cards MUST use `"status": "DRAFT"`. Local agents execute **ONLY** cards marked `"status": "APPROVED"` by Alvito, then move drained `.json` files to `_CLOUD_QUEUE\_APPLIED\`.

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
  "schema_version": "3.3-json",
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
      "reason": "Fix blacklisted typo JADWAL PELAKSAAN.",
      "status": "DRAFT",
      "approved_by": null
    }
  ]
}
```

---

## 3. Golden Rules for Chat-Only Agents
1. **Sole Parameter Authority:** Strictly obey `config/design_params.yaml` inside `01_PROJECT_STATE_AND_AUDIT.md` (official title `PERANCANGAN ALAT PENGUPAS KACANG METE (KACIP) DENGAN SISTEM PRESS`, DRO targets, UNS format `A4`, `Times New Roman 12pt`, `1.15` spacing, `4-4-3-3 cm` margins, `IEEE` citations).
2. **Citation Standard (`mendeley_cite`):** The team locked `citation_config.plugin_lock: mendeley_cite` (modern **Mendeley Cite** `<w:sdt>` `MENDELEY_CITATION`). NEVER tell users to edit `[1]` citations in plain text or reopen migrated docs in Legacy Mendeley Desktop (`BUG-06`), and NEVER tell the user to paste an entire rewritten chapter over Word.
3. **Anti-Hallucination (Gate D):** Never invent numbers, formulas, or references not present in `02_SNAPSHOTS_T1_TO_T6.txt`, `03_KAK_AND_PETUNJUK_T1_T6.md`, or verified team sources.
4. **End-of-Session Reminder:** Remind the user to review `"DRAFT"` JSON cards and flip approved ones to `"APPROVED"`, never store `TTD*.png` signatures in Drive or chats, and let local agents run `--from-open-word --strict` + `--sync-drive` after Word edits.
