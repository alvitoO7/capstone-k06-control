# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-03 16:23 WIB
- **Last Operator & Agent:** Alvito / Antigravity — T4 baseline + Audit Card 04 done (4/6)
- **Active Document:** `04_T4_Perencanaan` (done, 4/6) — Ready for T5–T6 snapshots
- **Open Redlines in Word:** T1: 1 pre-existing tracked deletion (ins=0, del=1), awaiting human review
- **Next Exact Action:** Open Tugas 5 in Desktop Word, run: uv run "E:\Dev\capstone-k06-control\scripts\check_docx_gate.py" --from-open-word --as 05_T5_Seleksi_Konsep --baseline, then append Card 05 to AUDIT_REPORT_PRE_WAVE0.md.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required | Baselined 12-03. Ref [6] blocker + Tabel 2 motor/VA/RAB & AISI 304L conflicts (Card 01) |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional | Baselined 12-03 (0 blockers). Typo already fixed. DRO lacks `450 VA` & `AISI 304L`; "putaran motor" DRO vs concept lock (Card 02) |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required | Baselined 12-03 (CSL=69). 6 mis-cited refs + 10 garbled bib records; duplicate para/table; 72–124 DPI figs; motor/semi-otomatis vs concept lock (Card 03) |
| `04_T4` | Perencanaan & RAB | `BLOCKED_WAVE0` | Optional | Baselined 12-03 (CSL=5, 1 typo blocker: JADWAL PELAKSAAN). Pengesahan fixed! Dual RAB: Rp1.427M Manual vs Rp7.1435M Semi-Otomatis (old Rp10.67M gone); fix Tabel 1 T7/T9 scramble & missing Ketiga (Card 04) |
| `05_T5` | Seleksi Konsep | `BLOCKED_WAVE0` | Optional | Resolve Concept A (4.52) vs Concept B narrative |
| `06_T6` | Embodiment Design | `IN_PROGRESS` | Required | Recover `.docx` master; verify >= 300 DPI CAD figures |

## Active Blockers
- [ ] Wave 0: Lock `selected_concept_t5`, `rab_total_idr`, and `citation_config.plugin_lock` in `config/design_params.yaml`.
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
