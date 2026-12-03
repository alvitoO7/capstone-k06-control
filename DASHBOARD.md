# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-03 13:32 WIB
- **Last Operator & Agent:** Alvito / Claude Code — T1 baseline + Audit Card 01 done
- **Active Document:** `01_T1_Identifikasi` (read-only audit done; no edits made) — Step 2 Pre-Wave-0 Read-Only Audit in progress (1/6)
- **Open Redlines in Word:** T1: 1 pre-existing tracked deletion (ins=0, del=1), not made by an agent; awaiting a human decision
- **Next Exact Action:** Open Tugas 2 in Desktop Word and run: uv run scripts/check_docx_gate.py --from-open-word --as 02_T2_Kebutuhan --baseline (confirm the stem name first), then append Card 02 to `AUDIT_REPORT_PRE_WAVE0.md`.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required | Baselined 12-03 (gate FAIL: 2 blockers). Fix ref [6] (off-topic, blacklisted); grading absent from T1 (scope looks aligned, confirm). See Audit Card 01 |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional | Fix typo `meDnggunakan` |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required | Recover editable `.docx` master with live citations |
| `04_T4` | Perencanaan & RAB | `BLOCKED_WAVE0` | Optional | Fix Pengesahan header (`Tugas 3`) & lock RAB total |
| `05_T5` | Seleksi Konsep | `BLOCKED_WAVE0` | Optional | Resolve Concept A (4.52) vs Concept B narrative |
| `06_T6` | Embodiment Design | `IN_PROGRESS` | Required | Recover `.docx` master; verify >= 300 DPI CAD figures |

## Active Blockers
- [ ] Wave 0: Lock `selected_concept_t5`, `rab_total_idr`, and `citation_config.plugin_lock` in `config/design_params.yaml`.
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
