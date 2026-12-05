# CAPSTONE K06 — CONTROL TOWER DASHBOARD

## Live Handoff State (Update Every Beat 4)
- **Last Updated:** 2026-12-05 14:10 WIB
- **Last Operator & Agent:** Alvito / Claude Code — Drained 40 APPROVED v3 cards (T1: 5, T2: 6, T3: 14, T4: 15; 6 cards applied ×2) as tracked changes; archived `PATCH_T1..T4_v3.json` + superseded `PATCH_T2.json`/`PATCH_T3.json`; compacted 2 TRACE files
- **Active Document:** `01_T1`–`04_T4` — saved, re-baselined 12-05 14:05 WIB; Mendeley Cite intact (`MENDELEY_CITATION` 22 / 3 / 69 / 5, CSL=0). Gate B `--strict` on T2–T4: **FAIL** (0 blockers; warnings = unaccepted tracked changes, 2 PENDING_LOCK, Pengesahan images, low-DPI figures)
- **Open Redlines in Word:** T1: ins=5 / del=6 (incl. 1 pre-existing del); T2: 6/6; T3: 18/18; T4: 17/17 — all awaiting human review (agents never accept/reject)
- **Next Exact Action:** (1) Team reviews and accepts/rejects the tracked v3 redlines in T1–T4. ⚠️ They introduce "Model v3" (pedal + rantai-sproket) while `selected_concept_t5` is still `PENDING_LOCK` and T5 selects Konsep A (lever) — lock the concept in `design_params.yaml` and align T5/T6. (2) Fix T1 ref [6] (Bukuromo) via Mendeley Cite. (3) Migrate T6 to Mendeley Cite. (4) Scrub Pengesahan signatures.

## Milestone Status (CD1 -> CD2 -> TA)
| Doc | Topic | Status | Citation Fields | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `01_T1` | Identifikasi Masalah | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=22`, CSL=0 — migrated). Applied T1-01..05 (AISI 304L, motor 0.5–1 HP → ≤450 VA/pedal, pulley-belt → rantai-sproket) as tracked changes. Remaining: ref [6] Bukuromo blocker (2), bib now full journal names (check IEEE style variant) (Card 01) |
| `02_T2` | Kebutuhan & DRO | `IN_REVIEW` | Optional (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=3`, CSL=0 — migrated; uncited ref Gebiso dropped from bib). Applied T2-01..06 (AISI 304L ×2, ≤450 VA ×2, "putaran motor" DRO removed, fleksibel) as tracked changes. 0 blockers (Card 02) |
| `03_T3` | Kajian Literatur | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=69`, CSL=0, 0 blockers). Applied T3-01..04/06/07 (dup para, fleksibel x2, period, gambar teknik, WKR biji utuh); 12-05 v3 drain T3-05, 09–19c tracked (semi-otomatis/motor → press terkontrol, Tabel 1 + LAMPIRAN). Remaining: 6 mis-cited refs + 10 garbled bib records, 10 figs <300 DPI, motor/semi-otomatis vs concept lock (Card 03) |
| `04_T4` | Perencanaan & RAB | `BLOCKED_WAVE0` | Optional (`mendeley_cite`) | Baselined 12-05 (`MENDELEY_CITATION=5`, CSL=0, 0 blockers). Applied T4-01..08 (Heading B + DAFTAR ISI F9, Tabel 1 WBS T7/T9/T11, Ketiga, Milestone M2, Risk #7); 12-05 v3 drain T4-09..15d tracked (semi otomatis prose, pisau Y, Risk #1/#2/#4 Tabel 9 + 10). Remaining: dual RAB/concept lock, 11 figs <300 DPI (Card 04) |
| `05_T5` | Seleksi Konsep | `BLOCKED_WAVE0` | Optional | Baselined 12-03 (0 blockers, no refs). MADM math verified (A 452 / B 408 / C 390); T5 selects A but §A–B argue for B. Tabel 4/5 ratings vs Tabel 9 scores conflict; no capacity calc for A; trade-off lines 283/288 wrong (Card 05) |
| `06_T6` | Embodiment Design | `IN_REVIEW` | Required (`mendeley_cite`) | Baselined 12-03 (CSL=6, 0 script blockers). Embodies Konsep A! CRITICAL: missing Daftar Pustaka, ω=r·V bug, 220 N vs 390.5/830 N force gap (MA_actual=1.92), unfinished D.6/D.7, Plat penekan carbon steel, 16 figs <300 DPI (Card 06); migrate CSL -> Mendeley Cite |

## Active Blockers
- [x] Wave 0: Lock `citation_config.plugin_lock` -> `mendeley_cite` (T1–T4 migrated, `CSL=0`; T6 migration pending in Word during Wave 0).
- [ ] Wave 0: Lock `selected_concept_t5` and `rab_total_idr` in `config/design_params.yaml` (via `WAVE0_DECISIONS_QUEUE.json`).
- [ ] Wave 0: Scrub embedded signatures from drafts and move `TTD.png` to `E:\Private\Capstone_TTD\`.
