# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-03 16:03 WIB
- **Last Operator & Agent:** Alvito / Claude Code — T2 baseline + Audit Card 02 done
- **Active Document:** `02_T2_Kebutuhan_DRO` (done, 2/6) — Ready to capture T3–T6 snapshots
- **Open Redlines in Word:** T1: 1 pre-existing tracked deletion (ins=0, del=1), awaiting human review
- **Next Exact Action:** Open T3–T6 one-by-one in Desktop Word, run --from-open-word --as 0X_TX --baseline, then run --bundle-for-audit for Claude Project full audit.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required | Baselined 12-03. Ref [6] blocker + Tabel 2 motor/VA/RAB & AISI 304L conflicts (Card 01) |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional | Baselined 12-03 (0 blockers). Typo already fixed. DRO lacks `450 VA` & `AISI 304L`; "putaran motor" DRO vs concept lock (Card 02) |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required | Recover editable `.docx` master with live citations |
| `04_T4` | Perencanaan & RAB | `BLOCKED_WAVE0` | Optional | Fix Pengesahan header (`Tugas 3`) & lock RAB total |
| `05_T5` | Seleksi Konsep | `BLOCKED_WAVE0` | Optional | Resolve Concept A (4.52) vs Concept B narrative |
| `06_T6` | Embodiment Design | `IN_PROGRESS` | Required | Recover `.docx` master; verify >= 300 DPI CAD figures |

## Active Blockers
- [ ] Wave 0: Lock `selected_concept_t5`, `rab_total_idr`, and `citation_config.plugin_lock` in `config/design_params.yaml`.
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
