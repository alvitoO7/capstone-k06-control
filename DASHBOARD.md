# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-05 12:03 WIB
- **Last Operator & Agent:** Alvito / Antigravity — Drained 14 APPROVED cards (T3: 6, T4: 8) + verified T3/T4 Mendeley Cite migration
- **Active Document:** `03_T3_Literatur` (0 blockers, `MENDELEY_CITATION=69`) & `04_T4_Perencanaan` (0 blockers, `MENDELEY_CITATION=5`) — both baselined & saved
- **Open Redlines in Word:** T1: 1 pre-existing del (ins=0, del=1); T3: 0 (ins=0, del=0); T4: 0 (ins=0, del=0)
- **Next Exact Action:** Review retained DRAFT cards (`PATCH_T2.json`, `T3-05`); migrate T1/T2/T6 to modern Mendeley Cite; lock Wave 0 concept/RAB (`WAVE0_DECISIONS_QUEUE.json`); scrub Pengesahan signatures.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-03. Ref [6] blocker + Tabel 2 motor/VA/RAB & AISI 304L conflicts (Card 01); migrate CSL -> Mendeley Cite |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional (`mendeley_cite`) | Baselined 12-03 (0 blockers). Typo already fixed. DRO lacks `450 VA` & `AISI 304L`; "putaran motor" DRO vs concept lock (Card 02); migrate CSL -> Mendeley Cite |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=69`, CSL=0, 0 blockers). Applied T3-01..04/06/07 (dup para, fleksibel x2, period, gambar teknik, WKR biji utuh). Remaining: T3-05 DRAFT, 6 mis-cited refs + 10 garbled bib records, 10 figs <300 DPI, motor/semi-otomatis vs concept lock (Card 03) |
| `04_T4` | Perencanaan & RAB | `BLOCKED_WAVE0` | Optional (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=5`, CSL=0, 0 blockers). Applied T4-01..08 (Heading B + DAFTAR ISI F9, Tabel 1 WBS T7/T9/T11, Ketiga, Milestone M2, Risk #7). Remaining: dual RAB/concept lock, 11 figs <300 DPI (Card 04) |
| `05_T5` | Seleksi Konsep | `BLOCKED_WAVE0` | Optional | Baselined 12-03 (0 blockers, no refs). MADM math verified (A 452 / B 408 / C 390); T5 selects A but §A–B argue for B. Tabel 4/5 ratings vs Tabel 9 scores conflict; no capacity calc for A; trade-off lines 283/288 wrong (Card 05) |
| `06_T6` | Embodiment Design | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-03 (CSL=6, 0 script blockers). Embodies Konsep A! CRITICAL: missing Daftar Pustaka, ω=r·V bug, 220 N vs 390.5/830 N force gap (MA_actual=1.92), unfinished D.6/D.7, Plat penekan carbon steel, 16 figs <300 DPI (Card 06); migrate CSL -> Mendeley Cite |

## Active Blockers
- [x] Wave 0: Lock `citation_config.plugin_lock` -> `mendeley_cite` (T3 & T4 migrated, `CSL=0`; T1/T2/T6 migration pending in Word during Wave 0).
- [ ] Wave 0: Lock `selected_concept_t5` and `rab_total_idr` in `config/design_params.yaml` (via `WAVE0_DECISIONS_QUEUE.json`).
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
