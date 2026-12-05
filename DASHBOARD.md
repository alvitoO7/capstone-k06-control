# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-05 09:42 WIB
- **Last Operator & Agent:** Alvito / Antigravity — Governance synced to v3.3-JSON + mendeley_cite lock
- **Active Document:** Governance Sync Only (no .docx edited) — 6/6 pre-Wave-0 audit complete
- **Open Redlines in Word:** T1: 1 pre-existing tracked deletion (ins=0, del=1), awaiting human review
- **Next Exact Action:** Review git diff, commit & push v3.3-JSON governance sync, have peer agent confirm sync, then drain APPROVED Wave 0 JSON cards from _CLOUD_QUEUE\ and migrate T1/T2/T3/T4/T6 to modern Mendeley Cite.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-03. Ref [6] blocker + Tabel 2 motor/VA/RAB & AISI 304L conflicts (Card 01); migrate CSL -> Mendeley Cite |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional (`mendeley_cite`) | Baselined 12-03 (0 blockers). Typo already fixed. DRO lacks `450 VA` & `AISI 304L`; "putaran motor" DRO vs concept lock (Card 02); migrate CSL -> Mendeley Cite |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-03 (CSL=69). 6 mis-cited refs + 10 garbled bib records; duplicate para/table; 72–124 DPI figs; motor/semi-otomatis vs concept lock (Card 03); migrate CSL -> Mendeley Cite |
| `04_T4` | Perencanaan & RAB | `BLOCKED_WAVE0` | Optional (`mendeley_cite`) | Baselined 12-03 (CSL=5, 1 typo blocker: JADWAL PELAKSAAN). Pengesahan fixed! Dual RAB: Rp1.427M Manual vs Rp7.1435M Semi-Otomatis (old Rp10.67M gone); fix Tabel 1 T7/T9 scramble & missing Ketiga (Card 04); migrate CSL -> Mendeley Cite |
| `05_T5` | Seleksi Konsep | `BLOCKED_WAVE0` | Optional | Baselined 12-03 (0 blockers, no refs). MADM math verified (A 452 / B 408 / C 390); T5 selects A but §A–B argue for B. Tabel 4/5 ratings vs Tabel 9 scores conflict; no capacity calc for A; trade-off lines 283/288 wrong (Card 05) |
| `06_T6` | Embodiment Design | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-03 (CSL=6, 0 script blockers). Embodies Konsep A! CRITICAL: missing Daftar Pustaka, ω=r·V bug, 220 N vs 390.5/830 N force gap (MA_actual=1.92), unfinished D.6/D.7, Plat penekan carbon steel, 16 figs <300 DPI (Card 06); migrate CSL -> Mendeley Cite |

## Active Blockers
- [x] Wave 0: Lock `citation_config.plugin_lock` -> `mendeley_cite` (migration of T1/T2/T3/T4/T6 from legacy `csl_citation` pending in Word during Wave 0).
- [ ] Wave 0: Lock `selected_concept_t5` and `rab_total_idr` in `config/design_params.yaml` (via `WAVE0_DECISIONS_QUEUE.json`).
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
