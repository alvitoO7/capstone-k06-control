# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-08 10:09 WIB
- **Last Operator & Agent:** Alvito / Claude Code — Pre-consolidation cleanup wave: fixed `scripts/tidy_t6_format.py` (CAPTION_RE caption-style/length guard + body-paragraph repair) → T6 DAFTAR TABEL back to Tabel 1–20, DAFTAR GAMBAR Gambar 1–23; tracked content fixes in T6 (SS 304 → AISI 304L ×10), T5 (dup phrase, 452 → 438), T4 (§A.3 ergonomi, §A.5 ruang lingkup ×2, Tabel 1 T6, Tabel 2 M-07); wrote `Revision Input\T1_T3_Mendeley_Cleanup_Checklist.md` + `T3_Missing_Refs.ris`; compacted 2 TRACE files
- **Active Document:** `04_T4`–`06_T6` — saved, re-baselined 12-08 10:05 WIB (0 blockers each). Snapshot checks: T6 `SS 304 `=0, no `Tabel 21`, "Tabel 3 merangkum" only as body text; T5 `452`=0, `4,38sebesar`=0; T4 old strings = 0. T6 now `MENDELEY_CITATION=14`, CSL=0 (migrated). AutoSave switched OFF on T4/T5.
- **Open Redlines in Word:** T4: 6 ins / 6 del; T5: 2/2; T6: 10/10 — awaiting human review (agents never accept/reject). T1–T3 redline state not re-checked this wave.
- **Next Exact Action:** (1) Team reviews/accepts the 12-08 redlines in T4–T6. (2) Human runs `T1_T3_Mendeley_Cleanup_Checklist.md` in Word + Mendeley Cite (T1 [6] → Matitu 2025; T3 merges, garbled records, 6 mis-cites). (3) Adib: CAD v3.1 dimensions/renders → fill `[TBD — Konfirmasi CAD v3.1 Adib]` (T6 Tabel 1). (4) Punta/Adib: Model v3 BOM prices → `[Konfirmasi RAB v3]` (T6 Tabel 3) + lock `rab_total_idr`. (5) Scrub Pengesahan signatures.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=22`, CSL=0 — migrated). Applied T1-01..05 (AISI 304L, motor 0.5–1 HP → ≤450 VA/pedal, pulley-belt → rantai-sproket) as tracked changes. Remaining: ref [6] Bukuromo blocker (2), bib now full journal names (check IEEE style variant) (Card 01) |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=3`, CSL=0 — migrated; uncited ref Gebiso dropped from bib). Applied T2-01..06 (AISI 304L ×2, ≤450 VA ×2, "putaran motor" DRO removed, fleksibel) as tracked changes. 0 blockers (Card 02) |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=69`, CSL=0, 0 blockers). Applied T3-01..04/06/07 (dup para, fleksibel x2, period, gambar teknik, WKR biji utuh); 12-05 v3 drain T3-05, 09–19c tracked (semi-otomatis/motor → press terkontrol, Tabel 1 + LAMPIRAN). Remaining: 6 mis-cited refs + 10 garbled bib records, 10 figs <300 DPI, motor/semi-otomatis vs concept lock (Card 03) |
| `04_T4` | Perencanaan & RAB | `IN_REVIEW` | Optional (`mendeley_cite`) | Re-baselined 12-08 (`MENDELEY_CITATION=5`, CSL=0, 0 blockers). Earlier T4-01..15d redlines resolved by team (0 open revisions before this wave). 12-08 tracked: §A.3 feeding 65–100 cm + postur kerja duduk ergonomis, §A.5 adaptive V-rail 90° (v-guide) + grading out-of-scope, Tabel 1 T6 scope (material awal + perhitungan teknik dasar), Tabel 2 M-07 "Laporan T1–T6". Remaining: `rab_total_idr` lock, 3 other "65-100" hyphens (WBS/§A.3 lists), 11 figs <300 DPI |
| `05_T5` | Seleksi Konsep | `IN_REVIEW` | Optional | Re-baselined 12-08 (0 blockers, no refs). 12-07 drain (PATCH_T5_v3, 102 cards) realigned T5 to Model v3 (A 438 / 4,38 vs B 408 vs C 390; concept LOCKED in `design_params.yaml` 12-07). 12-08 tracked: duplicated "sebesar 438…4,38" removed, §C.7 452 → 438; DAFTAR ISI/TABEL/GAMBAR refreshed. `WAVE0_DECISIONS_T5_v3.json` still pending in queue |
| `06_T6` | Embodiment Design | `IN_REVIEW` | Required (`mendeley_cite`) | Re-baselined 12-08 (`MENDELEY_CITATION=14`, CSL=0 — migrated, 0 blockers). 12-07 drain (PATCH_T6_v3, 112 cards) = Model v3 embodiment. 12-08: caption/SEQ numbering repaired (Tabel 1–20, Gambar 1–23, Lampiran L1–L4/Tabel L1), SS 304 → AISI 304L ×10 tracked (Tabel 18, Tabel L1, §D.11.b, §E). Remaining: `[TBD — Konfirmasi CAD v3.1 Adib]` ×3 (Tabel 1), `[Konfirmasi RAB v3]` ×9 (Tabel 3), 23 figs <300 DPI |

## Active Blockers
- [x] Wave 0: Lock `citation_config.plugin_lock` -> `mendeley_cite` (T1–T4 + T6 migrated, `CSL=0`).
- [x] Wave 0: Lock `selected_concept_t5` → `KONSEP_A_PEDAL_CHAIN_CONVEYOR_V3` (locked 2026-12-07 in `design_params.yaml`).
- [ ] Wave 0: Lock `rab_total_idr` (waiting on Model v3 BOM prices from Punta/Adib; T6 Tabel 3 has 9 `[Konfirmasi RAB v3]` cells).
- [ ] CAD v3.1 dimensions + renders from Adib (T6 Tabel 1, 3 `[TBD — Konfirmasi CAD v3.1 Adib]` cells).
- [ ] T1/T3 Mendeley Cite cleanup by a human (`Revision Input\T1_T3_Mendeley_Cleanup_Checklist.md`): T1 [6] Bukuromo → Matitu 2025; T3 8 merges, 9 garbled records, 6 mis-cites, 4 new refs from `T3_Missing_Refs.ris`.
- [ ] Team accepts/rejects open redlines (T4 6/6, T5 2/2, T6 10/10).
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
