# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-03 15:55 WIB
- **Last Operator & Agent:** Alvito / Antigravity — Card 01 cross-checked + ROT & exit-0 baseline fixes committed
- **Active Document:** `01_T1_Identifikasi` (done, 1/6) — Ready to capture T2–T6 snapshots
- **Open Redlines in Word:** T1: 1 pre-existing tracked deletion (ins=0, del=1), awaiting human review
- **Next Exact Action:** Open T2–T6 one-by-one in Desktop Word, run --from-open-word --as 0X_TX --baseline, then run --bundle-for-audit for Claude Project full audit.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required | Baselined 12-03. Ref [6] blocker + Tabel 2 motor/VA/RAB & AISI 304L conflicts (Card 01) |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional | Fix typo `meDnggunakan` |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required | Recover editable `.docx` master with live citations |
| `04_T4` | Perencanaan & RAB | `BLOCKED_WAVE0` | Optional | Fix Pengesahan header (`Tugas 3`) & lock RAB total |
| `05_T5` | Seleksi Konsep | `BLOCKED_WAVE0` | Optional | Resolve Concept A (4.52) vs Concept B narrative |
| `06_T6` | Embodiment Design | `IN_PROGRESS` | Required | Recover `.docx` master; verify >= 300 DPI CAD figures |

## Active Blockers
- [ ] Wave 0: Lock `selected_concept_t5`, `rab_total_idr`, and `citation_config.plugin_lock` in `config/design_params.yaml`.
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
