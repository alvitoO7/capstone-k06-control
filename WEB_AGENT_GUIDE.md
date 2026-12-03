# WEB AGENT GUIDE — CAPSTONE K06 (GEMINI APP / NOTEBOOKLM / CHATGPT / CLAUDE WEB)

This folder (`_AI_CONTEXT/`) is a **read-only plain-text mirror** of the Capstone K06 Control Tower (`E:\Dev\capstone-k06-control\`) so any web or mobile AI chat can work on the project without CLI, Git, or Python access.

---

## 1. Which Files to Attach (Google Drive Picker)
* **Standard Tasks (Drafting, Auditing, Concept/RAB Checks):** Attach `00` + `01` + `02` (+ `03` if checking KAK/Petunjuk Tugas).
* **Deep Formatting / Admin Rules:** Also attach `04_BUKU_PANDUAN_UNS_2025.md`.

| File | Contents |
| :--- | :--- |
| `00_WEB_AGENT_GUIDE.md` | This instruction sheet |
| `01_PROJECT_STATE_AND_AUDIT.md` | `AGENTS.md` + `DASHBOARD.md` + `design_params.yaml` + `AUDIT_REPORT_PRE_WAVE0.md` + `TOOLS_GUIDE.md` |
| `02_SNAPSHOTS_T1_TO_T6.txt` | `manifest.json` (OOXML/citation/DPI X-rays) + full text/table snapshots of `01_T1`–`06_T6` |
| `03_KAK_AND_PETUNJUK_T1_T6.md` | Extracted `KAK Capstone Design 2025B` + `PETUNJUK TUGAS 1–6` |
| `04_BUKU_PANDUAN_UNS_2025.md` | Extracted `Buku Panduan Capstone Design 2025` (173 pages) |

---

## 2. Golden Rules for Chat-Only Agents
1. **Sole Parameter Authority:** Strictly obey `config/design_params.yaml` inside `01_PROJECT_STATE_AND_AUDIT.md` (official title `PERANCANGAN ALAT PENGUPAS KACANG METE (KACIP) DENGAN SISTEM PRESS`, DRO targets, UNS format `A4`, `Times New Roman 12pt`, `1.15` spacing, `4-4-3-3 cm` margins, `IEEE` citations, and Wave 0 locks).
2. **Surgical Edits ONLY (Never Rewrite Whole `.docx` Chapters):**
   Because you cannot call `word_live_*` COM tools, **output every proposed edit as a surgical Find/Replace block**:
   * **Document:** e.g., `04_T4_Perencanaan.docx`
   * **Section / Heading:** e.g., `B. TIMELINE DAN JADWAL PELAKSANAAN`
   * **Find Exact Text:** `<exact verbatim text from 02_SNAPSHOTS_T1_TO_T6.txt>`
   * **Replace With:** `<exact corrected text>`
   * **Reason:** `<1-line justification>`
   *Never* tell the user to paste an entire regenerated chapter over Word—that destroys live Mendeley `CSL_CITATION` XML fields.
3. **Anti-Hallucination (Gate D):** Never invent numbers, formulas, or references not present in `02_SNAPSHOTS_T1_TO_T6.txt`, `03_KAK_AND_PETUNJUK_T1_T6.md`, or verified team sources.
4. **End-of-Session Reminder:** Remind the user to:
   * Keep **Tracked Changes ON** when applying edits in Word,
   * Never store `TTD*.png` signatures in `_AI_CONTEXT/` or working `.docx` drafts, and
   * Ask Alvito (or Antigravity/Claude Code) to run `--from-open-word --baseline` + `--sync-drive` after saving Word so Git and Google Drive stay in sync.
