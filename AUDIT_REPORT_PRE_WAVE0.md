# AUDIT REPORT — PRE-WAVE-0 (Read-Only)

Each chapter gets one card, appended after its `--from-open-word --as <0X_TX_Stem> --baseline` run (AGENTS.md rule 4).
Cards are **read-only findings**: no `.docx` is edited during this audit. Source of truth for findings: `snapshots/<stem>.txt` + gate output.

**Card fields:** Source · Snapshot · Gate result · Locked-param check · Blockers · Warnings · Citations · Scope check · Engineering consistency · Required actions (owner) · Status.

---

## Card 01 — `01_T1_Identifikasi` (Identifikasi Masalah)

| Field | Value |
| :--- | :--- |
| **Audited** | 2026-12-03 13:24 WIB · Alvito / Claude Code (cross-checked by Antigravity 15:55 WIB) |
| **Source** | `Kelompok 06_Nahlayla Punta_Tugas 1.docx`, personal OneDrive `ドキュメント` folder (d.docs.live.net). **The user confirmed it is the master copy** |
| **Doc state** | 14 pages · 4 tables · saved · Track Changes OFF · lastModifiedBy Muhammad Alvito · 2026-12-03T06:24Z |
| **Snapshot** | `snapshots/01_T1_Identifikasi.txt` · sha256 `1953ea0aaad03338e24aa58713773b68ab4fb784f7a04ca0554dc0da8e1ee371` |
| **Gate result** | `--baseline` → **FAIL**: blockers=2, warnings=13 (exit 1, strict=False) |

**Locked-param check (vs `config/design_params.yaml`)**
- ✅ Title matches `project_title` exactly (cover + Lembar Pengesahan). No `legacy_forbidden_titles` were found.
- ✅ Supervisor name and NIP match (`197101192000121006`). All 3 team members and NIMs match.
- ✅ None of the other blacklist items (`JADWAL PELAKSAAN`, `meDnggunakan`, `Tugas 3 Capstone Design 1`) are present.
- ⚠️ Numerical DRO values (450 VA, 70 %, 8 kg/4 h, AISI 304L) are absent as explicit DRO entries, **but** `Kelayakan Ekonomi` & `Tabel 2` introduce conflicting motor/material/budget specs (see Engineering consistency below).

**Blockers (2), with a single root cause**
- `Bukuromo` and `Terrestrial Laser Scanning`: both are in reference **[6]**: A. Bukuromo, *"Investigating the Sensitivity of Terrestrial Laser Scanning Model to Control Coordinates in Deformation Monitoring,"* IJRSI 2025, doi:10.51244/ijrsi.2025.12020082. It is a surveying/geodesy paper, unrelated to the claim it supports. It is cited once, in Latar Belakang: *"Teknologi pengupasan berbasis gaya tekan (press) dinilai lebih sesuai … mekanisme benturan (impak), sehingga berpotensi meningkatkan efisiensi kerja [6]."*

**Warnings (13)**
- 3 × `PENDING_LOCK` (`selected_concept_t5`, `rab_total_idr`, `plugin_lock`): global, not T1-specific.
- 1 unaccepted tracked change: **ins=0, del=1**. Its content is not captured in the snapshot, so it must be inspected in Word.
- An embedded image in Lembar Pengesahan: **possible signature** (privacy rule 7 / Wave 0 blocker).
- 8 images below 300 DPI: image5.png **164**, image9.jpeg 254, image1/2/3/6/7/8 at 219–220.

**Citations**
- `CSL_CITATION=22`, `MENDELEY_CITATION=0`: legacy Mendeley Desktop/Zotero fields. **Evidence for `plugin_lock: csl_citation`.**
- 10 references; every one ([1]–[10]) is cited in the body at least once.
- `config/references_master.bib` has **0 entries**, so no reference can be verified against it yet (Gate D).

**Scope check**
- ✅ **Grading is not mentioned anywhere in T1**: not in the Tujuan & Ruang Lingkup, the Rumusan Masalah (3 questions: efficiency, operator–blade safety/CNSL, kernel damage) or the Kesimpulan. T1 is already consistent with the T4 exclusion (`grading_scope: EXCLUDED_IN_PROTOTYPE`). The DASHBOARD note "Align scope with T4 grading exclusion" appears to be **already satisfied**; a human should confirm.
- ℹ️ Rumusan Masalah #2 mentions "pisau pembelah" (a splitting blade) in a press system. Check it against the concept chosen in T5 once that is locked.

**Engineering & cross-chapter consistency (Antigravity cross-check)**
- ⚠️ **Power limit conflict (`0.5–1 HP` vs. `450 VA`):** `Tabel 2 Rencana Anggaran Biaya` (`01_T1_Identifikasi.txt` lines 65–74) budgets `Motor listrik (0.5–1 HP)` (`373–746 W` mechanical output -> `~600–1,100+ VA` electrical draw), exceeding `locked_dro.power_max_va: 450`.
- ⚠️ **Concept & RAB origin conflict (`Rp 5.500.000`):** `Kelayakan Ekonomi` & `Tabel 2` specify a motorized pulley/V-belt transmission totaling `Rp 5.500.000` (explaining the `~Rp5.5M` Gantt figure). This conflicts with T5 Concept A (Manual Lever) if locked, or with T4's `Rp10.671.500` RAB if Concept B wins.
- ⚠️ **Blade material conflict:** Lines 61 & 63 specify *"baja yang dikeraskan"* / *"baja tahan aus"* for *mata kacip*, conflicting with `locked_dro.contact_material: "Stainless Steel AISI 304L"` (austenitic 304L cannot be hardened by heat treatment).
- ⚠️ **OneDrive tier warning:** `source_path` is Personal OneDrive (`d.docs.live.net`, 25-version rolling limit)—migrate working masters to UNS `@student.uns.ac.id` OneDrive (500 versions) before Wave 1 editing.

**Required actions**
| # | Action | Owner | Agent-doable? |
| :- | :--- | :--- | :--- |
| 1 | Replace ref [6] with a real source on press/compression cashew shelling, swapped through the Mendeley plugin (candidate to check: [7] Jain & Kumar 1997) | Adib (literature) | No: needs a human-chosen source added to `references_master.bib` first |
| 2 | Inspect the single tracked deletion and accept or reject it | Human in Word | No: agents may not accept or reject (rule 5) |
| 3 | Check whether the Pengesahan image is a signature; if so, remove it from the working doc and store it in `E:\Private\Capstone_TTD\` | Alvito | No |
| 4 | Re-export 8 figures at ≥ 300 DPI | Figure owner | No |
| 5 | Populate `references_master.bib` with T1's references [1]–[5], [7]–[10] once they have been verified | Adib | Partly: an agent can transcribe once a human verifies |
| 6 | Reconcile T1 `Tabel 2` motor rating (`0.5–1 HP` vs `450 VA`) & `Rp 5.500.000` RAB with Wave 0 Concept + T4 RAB lock | Team (Wave 0) | No: requires Wave 0 team lock |
| 7 | Harmonize *mata kacip* material in T1 with `AISI 304L` DRO | Adib / Nahlayla | Partly: via `word_live_*` after Wave 0 lock |

**Status:** `IN_REVIEW`. Blocked from `--strict` PASS by action 1.

---

## Card 02 — `02_T2_Kebutuhan_DRO` (Kebutuhan & DRO)

| Field | Value |
| :--- | :--- |
| **Audited** | 2026-12-03 16:03 WIB · Alvito / Claude Code |
| **Source** | `Kelompok 06_Nahlayla Punta_Tugas 2.docx`, personal OneDrive `ドキュメント` folder (d.docs.live.net), the same location as the T1 master |
| **Doc state** | 21 pages · 10 tables · saved · Track Changes OFF · lastModifiedBy Muhammad Alvito · 2026-12-03T09:01Z · Pengesahan dated 10 April 2026 |
| **Snapshot** | `snapshots/02_T2_Kebutuhan_DRO.txt` · sha256 `734cd31d7e5c39498680ef0d0ca3ad29d324b5a735ed3576cfa4d21bce66185f` |
| **Gate result** | `--baseline` → **PASS on blockers**: blockers=0, warnings=18 (exit 0) |

**Locked-param check (vs `config/design_params.yaml`)**
- ✅ Title matches `project_title` exactly (cover + Lembar Pengesahan). No `legacy_forbidden_titles` were found. "Semi-otomatis" appears only as the name of an *existing* competitor tool (Tabel 3), not as our title.
- ✅ Supervisor name and NIP match (`197101192000121006`). All 3 team members and NIMs match.
- ✅ No blacklist strings. **The typo `meDnggunakan` is gone**, so the DASHBOARD note "Fix typo" is already resolved.
- DRO (Tabel 4) and Target Spesifikasi (Tabel 6) vs `locked_dro`:

| Locked DRO | T2 text | Match |
| :--- | :--- | :--- |
| `wkr_min_percent: 70` | "biji … utuh … minimal ≥70%" (D) | ✅ |
| `capacity_min_kg_per_4h: 8` | "≥8 kg/4jam" (D) | ✅ (the "6–8 kg/4 jam" figure elsewhere is the *manual baseline* from the interview, which is fine) |
| `hand_blade_distance_min_cm: 15` | "jarak … tangan operator dengan pisau … minimal 15 cm" (D) | ✅ |
| `feeding_height_cm: "65-100"` | "65 cm - 100 cm dari lantai" (D) | ✅ |
| `dimensions_cm: "80 x 60 x 100"` | "kurang lebih 80 cm x 60 cm x 100 cm" (D) | ✅ |
| `max_mass_kg: 60` | "Massa total alat tidak melebihi 60 kg" (D) | ✅ |
| `power_max_va: 450` | Tabel 4: "bekerja pada kondisi listrik yang terbatas" (D). Tabel 6: "beroperasi baik **tanpa atau dengan sedikit** daya listrik" | ⚠️ **No number.** 450 VA is never stated |
| `contact_material: "Stainless Steel AISI 304L"` | "pisau pembelah … Stainless Steel" (D). Tabel 6: "Area kontak … Stainless Steel" | ⚠️ **Grade missing**: 304L is not specified |

**Blockers (0)**

**Warnings (18)**
- 3 × `PENDING_LOCK` (global).
- An embedded image in Lembar Pengesahan: **possible signature** (privacy rule 7 / Wave 0 blocker), same as T1.
- 14 images below 300 DPI: image14.png **150**, image8.jpeg 278, and 12 others at 220 (image1/2/3/9–13/15–18).
- No open tracked changes or comments (ins=0, del=0, comments=0).

**Citations**
- `CSL_CITATION=3`, `MENDELEY_CITATION=0`: the same legacy format as T1, so it **also supports `plugin_lock: csl_citation`**.
- 6 references. [1]–[5] are each cited in the body. **[6] Gebiso et al. 2024 appears only in the Daftar Pustaka, with no in-text citation found**: either it is dead or its citation is rendered as a range. Check in Word.
- Only 3 live CSL fields cover 5 cited references. Some citations may be plain typed text rather than live fields (if so, they won't renumber). Check in Word.
- 🔎 **Lead for T1 ref [6]:** T2 [1] is J. B. Matitu et al., *"Design and Fabrication of Cashew Nut De-Shelling Machine,"* IJRSI vol. XII no. II pp. 1010–1024, doi `10.51244/ijrsi.2025.120200**80**`. T1's off-topic [6] (Bukuromo) is in the **same journal issue**, pp. 1029–1047, doi `…120200**82**`. T1 [6] was very likely meant to be Matitu, and the wrong DOI was probably picked up in Mendeley. **Hypothesis only**: a human must confirm that Matitu supports T1's press-vs-impact sentence before swapping (Gate D).

**Scope check**
- ✅ **No grading requirement in the DRO.** The interview records "Kebutuhan grading: belum terlalu membutuhkan karena ukuran mete … relatif sama", and Tabel 4 has no grading Wish. This agrees with `grading_scope: EXCLUDED_IN_PROTOTYPE`. ℹ️ The `design_params.yaml` note ("Wish di T2") does **not** match the current T2 text, so update that note.
- ℹ️ Latar Belakang (line 43) still mentions "belum adanya sistem penyortiran yang optimal" as a problem factor. This is harmless context, but it should not be presented as a goal.

**Engineering & cross-chapter consistency**
- ⚠️ **Motor assumed in a Demand item:** Tabel 4 Rangka/Struktur (D): *"Rangka utama mampu menahan getaran dari **putaran motor**"*. This presumes a motorized concept (Concept B, crank-slider). It conflicts with Concept A (manual lever, MADM winner 4.52) if that is locked, and with Tabel 6's *"tanpa atau dengan sedikit daya listrik"*. It has the same root as T1's `0.5–1 HP` motor line (Card 01). Resolve through the Wave 0 concept lock.
- ⚠️ **Energy target is self-inconsistent:** Tabel 4 says "works on limited electricity", while Tabel 6 says "works well **without** or with little electricity". Pick one after the concept lock and add `≤450 VA` if a motor stays.
- ⚠️ **Hopper is a Wish, safety guard is a Demand:** check that T5/T6 keep this D/W split.
- ℹ️ **Privacy:** Lampiran contains public Google Forms / Sheets links to questionnaire results. Confirm the Sheet holds no respondent personal data, or restrict its sharing before submission.

**Required actions**
| # | Action | Owner | Agent-doable? |
| :- | :--- | :--- | :--- |
| 1 | Add the explicit `≤450 VA` limit (if a motor is kept) and reconcile the Tabel 4 vs Tabel 6 energy wording | Team (Wave 0) → Nahlayla | Partly: via `word_live_*` with Track Changes after the concept lock |
| 2 | Specify `Stainless Steel AISI 304L` in Tabel 4 (pisau) and Tabel 6 (area kontak) | Nahlayla / Adib | Yes: a tracked `word_live_replace_text` after Gate A "Go" |
| 3 | Resolve "putaran motor" in the Rangka DRO against the locked concept (remove it, or keep it and add the VA limit) | Team (Wave 0) | No: needs the `selected_concept_t5` lock |
| 4 | Verify the in-text use of ref [6] (Gebiso) and that all citations are live CSL fields | Adib | No: inspect in Word / Mendeley |
| 5 | Confirm Matitu (T2 [1]) as the replacement for T1 [6] | Adib | No: a human must read the paper |
| 6 | Check whether the Pengesahan image is a signature (same as T1 action 3) | Alvito | No |
| 7 | Re-export 14 figures at ≥ 300 DPI (HoQ Gambar 1 is the priority if it is image14 at 150 DPI) | Figure owner | No |
| 8 | Update the `design_params.yaml` `grading_scope.note` to reflect that T2 has no grading Wish | Alvito | Yes: after human OK (rule 3, sole parameter authority) |

**Status:** `IN_REVIEW`. No gate blockers; content fixes 1–3 wait on the Wave 0 concept lock.

---
