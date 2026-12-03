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

## Card 03 — `03_T3_Literatur` (Kajian Literatur)

| Field | Value |
| :--- | :--- |
| **Audited** | 2026-12-03 16:15 WIB · Alvito / Antigravity (failover handoff from Claude Code) |
| **Source** | `Kelompok 06_Nahlayla Punta_Tugas 3.docx`, personal OneDrive `ドキュメント` folder (d.docs.live.net) |
| **Doc state** | 42 pages · 5 tables · saved · Track Changes OFF · lastModifiedBy Muhammad Alvito · 2026-12-03T09:11Z · Pengesahan dated 23 April 2026 |
| **Snapshot** | `snapshots/03_T3_Literatur.txt` · sha256 `0d2cdb6f436892c41eaad145ce123d69afe31732e4a341384099ba20dd83aa49` |
| **Gate result** | `--baseline` → `exit 0` (1 false-positive blocker on T3's own `"Tugas 3 Capstone Design 1"` Pengesahan line — fixed in `check_docx_gate.py` → **0 real gate blockers**, **14 warnings**) |

**Locked-param check (vs `config/design_params.yaml`)**
- ✅ Official title matches `project_title` exactly (cover + Lembar Pengesahan). No `legacy_forbidden_titles` appear as our title.
- ✅ Supervisor name and NIP (`197101192000121006`) match; all 3 team members and NIMs match.
- ✅ All 5 `locked_literature_params` match verbatim: `220–900 N` fracture range (raw `410–900 N`, steamed `220–830 N`), `390.50 N` longitudinal mean (Gunung Kidul `[3]`), `µ = 0.59 ± 0.05` stainless steel static friction, `100 °C` for `30–60 min` steaming.
- ✅ Core DRO targets match (`≥70%` WKR, `≥8 kg/4 jam`, `≥15 cm` hand-blade distance, `65–100 cm` feeding height, `≤450 VA`, `AISI 304L`, `ISO 12100:2010`). (`80×60×100 cm` and `≤60 kg` are not restated in T3, which is acceptable.)
- ℹ️ `"Tugas 3 Capstone Design 1"` triggered a false-positive gate blocker because it is T3's own Pengesahan header; `check_docx_gate.py` updated to exempt `03_T3*`.

**Blockers (0 real script blockers; major manual citation & content defects below)**

**Warnings (14)**
- 3 × `PENDING_LOCK` (global).
- 1 × embedded image in Lembar Pengesahan (`pengesahan_has_image=true`: verify if signature, privacy rule 7).
- 10 × images below 300 DPI — **several severely low-resolution**: `image8.png` (**72 DPI**), `image10.jpeg` (**101 DPI**), `image9.png` (**102 DPI**), `image11.jpeg` (**107 DPI**), `image6.jpg` (123 DPI), `image5.jpg` (124 DPI), `image7.jpeg` (181 DPI), and `image1/2/3` (220 DPI).
- Zero open tracked changes or comments (`ins=0, del=0, comments=0`).

**Citations (HIGH PRIORITY — Live XML intact, but severe mis-citations & garbled bibliography metadata)**
- `CSL_CITATION=69`, `MENDELEY_CITATION=0`: **3rd consecutive chapter confirming `plugin_lock: csl_citation`.**
- **6 wrong in-text citations (wrong paper cited for the claim):**
  1. Line 161 cites `[13]` (Rossi et al., *Stainless Steel Corrosion*) for **`ISO 12100:2010`** — should be **`[14]`**.
  2. Line 148 cites `[19]` (Devi & Purbono, *Mesin Pengupas Sistem Pneumatik*) for **QFD** theory.
  3. Line 165 cites `[20]` (Akao, *QFD*) for **DFMA** (should cite Boothroyd & Dewhurst, already in `Tugas 3 Capstone mete/`).
  4. Lines 166 & 182 cite `[23]` (Kilanko et al., *Centrifugal Cashew Nut Sheller*) as the **`ANSI B 18.2.4.5M` bolt/nut standard**.
  5. Line 181 cites `[7]` (Divya, *Centrifugal*) and `[25]` (Iskandar, *Desain Alat Pengupas*) as **international structural/stainless steel standards** (and `[7]` on line 82 for Gambar 3 Press Mechanism).
  6. Line 190 cites `[26]` (Khurmi & Gupta, *Machine Design*) as the **ISO Technical Drawing standard**.
- **10 garbled / truncated Mendeley library records in Daftar Pustaka (lines 231–250):**
  - `[7]` truncated title (`"EVALUATION OF CENTRIFUGAL"`), `[8]` author `"A. Mechanization"` & truncated title (`"...MACHINES IN"`), `[9]` journal `"applied sciences"` merged into title, `[17]` & `[18]` ALL-CAPS truncated titles missing journal, `[19]` ALL-CAPS missing year/journal, `[21]` author `"B. S. E. N. Iso"` (BS EN ISO 14040), `[22]` garbled author `"D. Ridley, John; Pearce"`, `[25]` missing year/journal, `[26]` garbled author `"J. K. Khurmi, R. S.; Gupta"`.

**Scope check**
- ✅ **Grading is not mentioned anywhere in T3** (consistent with `grading_scope: EXCLUDED_IN_PROTOTYPE`).

**Engineering & cross-chapter consistency**
- ⚠️ **Hard-commitment to Motorized Semi-Automatic Press (`≤450 VA`):** Lines 72, 96, 127, 133, 137, 145, 167, 175–177, 210, 215, 222 explicitly define our design as *"sistem press semi-otomatis dengan motor listrik ≤450 VA, transmisi pulley-belt, v-guide berpegas + pisau Y"*. If Wave 0 selects **Concept A (Manual Lever, MADM 4.52)** in T5, T3 Sections B.3/Tabel 1, C.1, D, and E must be rewritten to remove motor/semi-otomatis commitments. Even if Concept B wins, Section D lines 175 & 177 calling the tool *"alat pengupas mete semi otomatis"* should align with the official title `...DENGAN SISTEM PRESS`.
- ⚠️ **Verbatim Copy-Paste Duplicate Paragraph (lines 104–105):** Three consecutive sentences (*"Operator memegang kacang dengan tangan non-dominan..."* through *"...merusak biji di dalamnya."*) appear verbatim in line 104 and are duplicated word-for-word inside line 105.
- ⚠️ **Duplicate Table in `LAMPIRAN` (lines 125–135 vs. 254–264):** `Tabel 1 Benchmarking Produk Eksisting` is repeated word-for-word inside `LAMPIRAN`.
- ⚠️ **Inverted WKR wording (line 213):** *"perbaikan WKR (dari ~60–70% **biji pecah** saat ini menuju target ≥70% biji utuh)"* — WKR measures **whole kernels (`biji utuh`)**, not broken kernels (`biji pecah`).
- ℹ️ **Minor typos / grammar:** `fleksible` → `fleksibel` (lines 128, 257), `digunakan secara untuk` → `digunakan secara khusus untuk` (line 181), missing `dan` + `gambar teknik` (line 175), `gambar Teknik` capitalization (line 193), missing period (line 144).

**Required actions**
| # | Action | Owner | Agent-doable? |
| :- | :--- | :--- | :--- |
| 1 | Fix 6 wrong in-text citations (`[13]`→`[14]`, `[19]`, `[20]`, `[23]`, `[7]`/`[25]`, `[26]`) via Mendeley | Adib | No: needs Mendeley Cite/Desktop swap + `references_master.bib` update |
| 2 | Repair 10 garbled/truncated Mendeley library records (`[7]–[9]`, `[17]–[19]`, `[21]–[22]`, `[25]–[26]`) and click Mendeley Refresh | Adib | No: metadata lives in Mendeley library |
| 3 | Delete duplicate 3 sentences in B.1 (line 105), remove duplicate Lampiran table (lines 254–264), fix inverted WKR wording (line 213), and fix 5 typos | Antigravity (`word_live_*`) | Yes: `track_changes=True` after Gate A `"Go"` |
| 4 | Align *"motor listrik ≤450 VA"* / *"semi-otomatis"* commitments across Tabel 1, C.1, D, and E with locked Wave 0 concept | Team (Wave 0) → Antigravity | Partly: after `selected_concept_t5` lock |
| 5 | Inspect Pengesahan image and remove if signature (same as T1/T2) | Alvito | No |
| 6 | Re-export 10 figures at ≥ 300 DPI (urgent: `image8.png` at 72 DPI, `image9–11` at 101–107 DPI) | Figure owner | No |

**Status:** `IN_REVIEW`. Clean on script blockers (after T3 header exemption), **but high-priority citation cleanup & Concept A/B alignment required before Wave 2**.

---

## Card 04 — `04_T4_Perencanaan` (Perencanaan Proyek & RAB)

| Field | Value |
| :--- | :--- |
| **Audited** | 2026-12-03 16:23 WIB · Alvito / Antigravity |
| **Source** | `Kelompok 06_Nahlayla Punta_Tugas 4.docx`, personal OneDrive `ドキュメント` folder (d.docs.live.net) |
| **Doc state** | 44 pages · 13 tables · saved · Track Changes OFF · lastModifiedBy Lenovo loq · 2026-07-06T09:43Z · Pengesahan dated 6 Mei 2026 |
| **Snapshot** | `snapshots/04_T4_Perencanaan.txt` · sha256 `0327205379ea85cefab94a50dddab00b6a1f66037fb1f5f6eca47bebaaa0d9b9` |
| **Gate result** | `--baseline` → `exit 0` (**1 real gate blocker**, **15 warnings**) |

**Locked-param check (vs `config/design_params.yaml`)**
- ✅ Official title matches `project_title` (`PERANCANGAN ALAT PENGUPAS KACANG METE (KACIP) DENGAN SISTEM PRESS`), supervisor name/NIP (`197101192000121006`) match, and all 3 team members/NIMs match.
- ✅ **Pengesahan header ALREADY FIXED:** Line 13 says `"Tugas 4 Capstone Design 1"` (old `"Tugas 3"` error is gone).
- ✅ Core DRO targets match (`≥70%` WKR, `≥8 kg/4 jam`, `≥15 cm` hand-blade distance, `65-100 cm` feeding height, `450 VA`, `AISI 304L`, `220-830 N` / `900 N` fracture force, `µ = 0,59`).
- ❌ **1 blacklisted typo present:** `JADWAL PELAKSAAN` (Daftar Isi line 32 + Heading B line 121).

**Blockers (1)**
- `Blacklisted string 'JADWAL PELAKSAAN'` (lines 32 & 121 — missing `N`, should be `JADWAL PELAKSANAAN`).

**Warnings (15)**
- 3 × `PENDING_LOCK` (global).
- 1 × embedded image in Lembar Pengesahan (`pengesahan_has_image=true`: verify if signature, privacy rule 7).
- 11 × images below 300 DPI: `image12.emf` (**129 DPI**), `image11.jpeg` (**144 DPI**), `image10.jpeg` (**145 DPI**), `image13.emf` (**153 DPI**), `image1/2/3/6/9` (220 DPI), and `image7/8` (251 DPI). Note: Lampiran WBS, Gantt, and Detailed RAB appear pasted as images (no XML tables under lines 331–336).
- Zero open tracked changes or comments (`ins=0, del=0, comments=0`).

**Citations**
- `CSL_CITATION=5`, `MENDELEY_CITATION=0`: **4th consecutive chapter confirming `plugin_lock: csl_citation`.**
- 3 references (`[1]` Sanchez 2024, `[2]` Sudaryanto 2022, `[3]` Ojolo 2010) — all 3 cited in the body (`lines 263, 302, 325`) and cleanly formatted in IEEE style.
- ℹ️ Line 210 mentions `Permenaker No. 5 Tahun 2018` without a Daftar Pustaka entry (minor polish).

**Scope check**
- ✅ **Grading & post-shelling explicitly excluded** (lines 115–120: *"Perancangan sistem pengolahan pasca-kupas (pemisahan biji, pengeringan, atau pengolahan CNSL)"* excluded).
- ℹ️ Line 118 excludes *"Pengupasan lebih dari satu varian ukuran kacang mete dalam satu konfigurasi alat"* — clarify wording so it does not appear to contradict T3's *adjustable v-guide berpegas* for natural local size variation.

**Engineering & cross-chapter consistency**
- ✅ **MAJOR RAB UPDATE (old `Rp10.671.500` workshop-machinery bug ALREADY REMOVED):** T4 now cleanly separates workshop machines into `Tabel 8 Peralatan dan APD` and splits prototype RAB into two verified arithmetic tables:
  - **`Tabel 6 Estimasi Biaya Alat Manual`:** `Rp1.004.000 + Rp423.000 = Rp1.427.000` (exact ✅)
  - **`Tabel 7 Estimasi Biaya Alat Semi Otomatis`:** `Rp1.814.500 + Rp2.999.000 + Rp2.330.000 = Rp7.143.500` (exact ✅)
  - ⚠️ **Wave 0 RAB Lock updated:** Reconcile `Rp1.427.000` (T4 Manual) vs. `Rp7.143.500` (T4 Semi-Otomatis) vs. `Rp5.500.000` (T1 Tabel 2) and update `design_params.yaml` `rab_total_idr.note` (the `Rp10.671.500` figure is obsolete).
- ⚠️ **CRITICAL: `Tabel 1` WBS Scramble (`T7` vs. `T9` vs. `T11`, lines 88, 90, 92):**
  - Line 88 (`T7 Critical Analysis`) erroneously contains `T9` fabrication/assembly tasks (*"pemasangan mekanisme penggerak; pemasangan safety guard... integrasi subsistem & commissioning alat"*), directly contradicting Gantt prose on line 132 (*"identifikasi komponen kritis, analisis FEA/CAE, dan FMEA"*).
  - Line 90 (`T9 Prototyping`) contains *"evaluasi kegagalan subsistem (FMEA)"* (belongs in T6/T7).
  - Line 92 (`T11 Dokumentasi TA`) contains *"Design for Manufacturing & Assembly (DFMA) final"* (belongs in T8).
- ⚠️ **Missing `"Ketiga"` in Alvito's Role (line 213):** Jumps directly from `Kedua` to `Keempat` (plus stray spaces in `( kg/4 jam)` and line 111 `( tuas pengungkit`).
- ⚠️ **Internal Schedule/Protocol Mismatches:**
  - Consultation frequency: *"minimal 1x per dua minggu"* (lines 172, 320) vs. *"minimal 1x per minggu"* (Tabel 10 Risk #7, line 285).
  - Milestone numbering: `M-14` (`Bulan 9 M4`) precedes `M-16` (`Bulan 9 M3`); line 216 calls raw-material testing *"Milestone M2"* whereas `Tabel 2` defines `M-02` as *"Selesai T1"*.
  - Asesmen 1 scope (`M-07`, line 143): states `"Laporan T1-T5"` while `M-08` (`T6`) shares the same `Bulan 5 M4` deadline — confirm `T1–T5` vs. `T1–T6` with Dr. Rendy.
- ⚠️ **Concept Drift in Prose:** While `Batasan Lingkup` (line 111) and `Tabel 6/7` stay concept-neutral, lines 197, 218, 262, and 302 still state *"perancangan alat pengupas kacang mete **semi otomatis** ini"*. Align after Wave 0 locks `selected_concept_t5`.

**Required actions**
| # | Action | Owner | Agent-doable? |
| :- | :--- | :--- | :--- |
| 1 | Fix `JADWAL PELAKSAAN` → `JADWAL PELAKSANAAN` in Heading B and refresh Daftar Isi | Antigravity (`word_live_*`) | Yes: `track_changes=True` after Gate A `"Go"` |
| 2 | Fix `Tabel 1` WBS scramble (`T7` removing T9 assembly/commissioning, `T9` removing FMEA, `T11` removing DFMA) to match line 132 Gantt prose | Alvito → Antigravity (`word_live_*`) | Yes: `track_changes=True` after Gate A `"Go"` |
| 3 | Fix missing `"Ketiga"` ordinal in Alvito's role (line 213), harmonize consultation frequency (`1x/2 minggu` vs `1x/minggu`), fix `M2` cross-ref (line 216), and clean stray spaces | Antigravity (`word_live_*`) | Yes: `track_changes=True` after Gate A `"Go"` |
| 4 | Lock `rab_total_idr` (`Rp1.427.000` Manual vs `Rp7.143.500` Semi-Otomatis) once `selected_concept_t5` is locked; align 4 `"semi otomatis"` prose paragraphs and update `design_params.yaml` | Team (Wave 0) → Antigravity | Partly: after Wave 0 lock |
| 5 | Confirm `M-07` Asesmen 1 scope (`T1–T5` vs `T1–T6`) with Dr. Rendy | Nahlayla | No |
| 6 | Inspect Pengesahan image and remove if signature (same as T1–T3) | Alvito | No |
| 7 | Re-export 11 figures at ≥ 300 DPI (priority: Lampiran Gantt/RAB images `image10–13` at 129–153 DPI) | Alvito / Figure owner | No |

**Status:** `IN_REVIEW`. Blocked from `--strict` PASS by 1 trivial typo (`JADWAL PELAKSAAN`); WBS `Tabel 1` fix and Wave 0 concept/RAB lock needed before finalization.

---

## Card 05 — `05_T5_Seleksi_Konsep` (Seleksi Konsep)

| Field | Value |
| :--- | :--- |
| **Audited** | 2026-12-03 16:27 WIB · Alvito / Claude Code (task handover: the snapshot was captured by Alvito in PowerShell; Claude Code verified it and audited) |
| **Source** | `Kelompok 06_Nahlayla Punta_Tugas 5.docx`, personal OneDrive `ドキュメント` folder (d.docs.live.net) |
| **Doc state** | 26 pages · 12 tables · saved · Track Changes OFF · lastModifiedBy Muhammad Alvito · 2026-12-03T09:25Z · Pengesahan dated 19 Mei 2026 |
| **Snapshot** | `snapshots/05_T5_Seleksi_Konsep.txt` · sha256 `0750cca992c02943cc2883526b8611bf7914a66e7ec1adff778160b89eadab68` (✅ re-hashed, matches manifest) |
| **Handover check** | `--from-open-word --as 05_T5_Seleksi_Konsep --preflight` → `[PREFLIGHT CLEAN]` (exit 0): live doc = snapshot |
| **Gate result** | Baseline console output was not passed in the handover. From the manifest x-ray plus a manual blacklist/title scan: **blockers=0**, warnings=11 (3 PENDING_LOCK + Pengesahan image + 7 low-DPI) |

**Locked-param check (vs `config/design_params.yaml`)**
- ✅ Title matches `project_title` exactly (cover + Lembar Pengesahan). The Pengesahan header correctly says "Tugas 5". No legacy titles, no "semi-otomatis", and no blacklist strings were found.
- ✅ Supervisor name and NIP match (`197101192000121006`). All 3 team members and NIMs match.
- ✅ DRO targets restated where relevant: WKR ≥70%, ≥8 kg/4 jam, hand–blade ≥15 cm (Konsep B only), ≤450 VA (lines 64, 93, 114, 131, 163, 218).
- ⚠️ `contact_material: AISI 304L` is **never mentioned**: no "stainless" or "304" anywhere, including the Y-blade rows of Tabel 1/2. Concept A's frame is "Rangka Baja Siku" (fine for the frame; the blade/contact material is unspecified).
- ℹ️ `80×60×100 cm` and `≤60 kg` are only referred to generically ("Dimensi dan massa sesuai DRO"), which is acceptable at concept stage.

**Blockers (0)**

**Warnings (11)**
- 3 × `PENDING_LOCK` (global).
- An embedded image in Lembar Pengesahan: **possible signature** (same as T1–T4).
- 7 images below 300 DPI: image7.png / image8.png **210**, image1/2/3/6 at 220, image9.jpeg 224. Gambar 1–3 (concept sketches) are likely among them.
- No open tracked changes or comments.

**Citations**
- `CSL_CITATION=0`, `MENDELEY_CITATION=0`, and **no Daftar Pustaka at all**. This is allowed (T5 is not in `citation_required_chapters`). Neutral evidence for `plugin_lock`.
- ℹ️ Claims rely on T2 (HoQ Technical Importance Score) and T3 without cross-referencing them. Consider adding "(lihat Tugas 2, Tabel 5)" style pointers.

**MADM arithmetic: ✅ fully verified**
- Weights 20+18+16+10+8+8+6+6+4+4 = **100** ✅
- Weighted totals: A = **452**, B = **408**, C = **390** ✅. Raw sums 47 / 41 / 35 ✅. Final scores 4.52 / 4.08 / 3.90 ✅
- Line 291: "safety + manufacturing + maintenance + power + dimensions = 40% of the weight" → 16+8+6+6+4 = **40** ✅

**Selected concept: what the document actually says**
- ✅ **T5 explicitly selects Konsep A** (lines 279, 290, 294): *"Konsep A … press tuas pengungkit dengan hopper gravitasi dan pisau berbentuk Y ditetapkan sebagai konsep terpilih."*
- ⚠️ **But the earlier half of T5 argues for Konsep B**, which is the "narrative conflict" noted in `design_params.yaml`:
  - Line 163: *"Konsep B menunjukkan korespondensi paling langsung dan menyeluruh terhadap seluruh butir DRO"*. Line 165 repeats it almost verbatim.
  - Tabel 5 rates Kesesuaian DRO as B **Sangat Tinggi** vs A **Tinggi**. Lines 141, 143, 202 and 204 call B the "keseimbangan terbaik".
  - A reader gets "B best fits the DRO" → "A wins MADM" with no bridge sentence explaining the reversal.

**Internal consistency defects (qualitative tables vs MADM scores)**
| # | Where | Defect |
| :- | :--- | :--- |
| 1 | Tabel 4/5 vs Tabel 9, **Keselamatan** | Qualitative: A Baik, B Baik, C **Sangat Baik**. Scores: A **5**, B 3, C 4. A gets the top score although rated equal to B and below C. This criterion carries 16% and decides 32 of the 44-point A–B gap. |
| 2 | Tabel 4 vs Tabel 9, **Kapasitas** | Tabel 4 rates A **Rendah–Sedang**, line 152 says capacity "bergantung pada kinerja operator", yet Tabel 9 gives A **4** ("memenuhi target DRO dengan margin yang memadai"). Lines 284/292 assert that ≥8 kg/4 jam is reachable "melalui optimasi panjang lengan tuas" **with no calculation** (cycle time × kernels/kg). |
| 3 | Tabel 5 vs Tabel 9, **Kemudahan Operasi** | Tabel 5: C **Sedang**, B Mudah. Tabel 9: C **5**, B 4. |
| 4 | Tabel 4 vs Tabel 9, **Ergonomi** | Tabel 4: A **Sedang**. Tabel 9: A **4** (Baik). |
| 5 | Line 283 (B vs A trade-off) | Says A beats B on **five** criteria and lists them, but Tabel 9 shows **six**: *Kesesuaian Daya Listrik* (5 vs 4) is missing. |
| 6 | Line 288 (B vs C trade-off) | Says B beats C on almost everything "kecuali kapasitas produksi dan ergonomi". Per Tabel 9, B and C **tie** on kapasitas (5/5), ergonomi (5/5) and kinerja (4/4), while **C beats B** on keselamatan (4 vs 3) and kemudahan operasi (5 vs 4). The sentence is wrong. |
| 7 | Line 67 | "**Konsep 1** merupakan…" should be "Konsep A". |
| 8 | Daftar Isi vs Daftar Tabel/Gambar | Page numbers disagree (e.g. section A.1 = p.1 but Gambar 1 = p.7, Tabel 1 = p.6; section C.4 = p.16 but Tabel 9 = p.20). One of the field sets is stale: run *Update Field → Entire table* on all three. |
| 9 | Line 286 | The last sentence is a fragment: *"Bobot dan dimensi alat yang lebih besar, biaya investasi awal paling tinggi, serta ketergantungan … ."* It has no verb. |
| 10 | Lines 208, 223 | Missing space after the period: "ditetapkan.Tabel 6", "100%.Tabel 7". |

**Engineering & cross-chapter consistency**
- ⚠️ **Concept A has no hand–blade 15 cm mechanism.** Only Konsep B claims ≥15 cm (via cam indexer, line 163). Konsep A relies on the hopper "membatasi akses" (line 156) but never shows the 15 cm DRO is met. This is a Demand in T2 and should be addressed in T6 embodiment.
- ⚠️ **If Konsep A is locked, upstream chapters conflict:**
  - T1 Tabel 2: 0.5–1 HP motor, Rp5.5 M
  - T2 Tabel 4 DRO: "putaran motor"
  - T3: "semi-otomatis … motor ≤450 VA" throughout
  - T4: "semi otomatis" prose; RAB **Rp1.427.000 (Manual)** would apply
- ⚠️ **If Konsep B is locked instead**, T5 §C.7 must be rewritten and the MADM scoring (defects 1–2) re-justified. Picking B over a documented 4.52 vs 4.08 result without re-scoring would be indefensible in assessment.
- ℹ️ **Recommendation for the Wave 0 decision (team's call):** the document as written supports **Konsep A**. Locking A means fixing defects 1–6 so the scores are defensible, adding a capacity calculation for A, and cascading "manual" through T1–T4. Locking B means re-running MADM with justified scores.
- ℹ️ Line 294 commits to "v-guide berpegas yang mengakomodasi variasi ukuran kacang mete lokal" (adjustable for size variation), which agrees with T3 but sits in tension with T4 line 118's exclusion of multi-size configurations (Card 04).
- ℹ️ The Lampiran "Brainstorming Konsep" heading has no text (likely image-only); confirm it isn't empty.

**Required actions**
| # | Action | Owner | Agent-doable? |
| :- | :--- | :--- | :--- |
| 1 | **Wave 0:** lock `selected_concept_t5` (the document supports A) and record it in `design_params.yaml` | Team → Alvito | No: team decision (rule 3) |
| 2 | Reconcile Tabel 4/5 qualitative ratings with Tabel 9 scores (keselamatan, kapasitas, operasi, ergonomi), or justify each score in a sentence | Nahlayla | Partly: after the lock and Gate A "Go" |
| 3 | Add a capacity estimate for Konsep A (strokes/min × nuts/stroke × kernel mass → kg/4 h ≥ 8) | Nahlayla / Adib | No: engineering input needed (Gate D) |
| 4 | Add a bridge sentence after Tabel 5 explaining why B "fits the DRO best" qualitatively but loses on weighted criteria, or soften lines 163/165 | Nahlayla | Partly: wording via `word_live_*` after "Go" |
| 5 | Fix line 283 (five → six criteria, add Kesesuaian Daya Listrik) and rewrite line 288 to match Tabel 9 | Claude Code / Antigravity (`word_live_*`) | Yes: tracked edits after Gate A "Go" |
| 6 | Fix "Konsep 1" → "Konsep A", the line 286 fragment, and the missing spaces at lines 208/223 | Claude Code / Antigravity (`word_live_*`) | Yes: tracked edits after Gate A "Go" |
| 7 | Update all Daftar Isi / Tabel / Gambar fields | Human in Word (F9) | No: field update is safer by hand |
| 8 | State the blade/contact material (`AISI 304L`) for the Y-blade in Tabel 1 (Konsep A) | Nahlayla | Yes: tracked edit after "Go" |
| 9 | Pengesahan image check (same as T1–T4) and re-export 7 figures ≥ 300 DPI | Alvito / Figure owner | No |

**Status:** `BLOCKED_WAVE0`. No gate blockers. The MADM math is correct, but the narrative and score justification must be fixed, and the concept lock gates every other chapter.

---


## Card 06 — `06_T6_Embodiment` (Embodiment Design)

| Field | Value |
| :--- | :--- |
| **Audited** | 2026-12-03 16:40 WIB · Alvito / Antigravity (snapshot + live WordOpenXML/COM equation verification) |
| **Source** | `Kelompok 06_Nahlayla Punta_Tugas 6.docx`, personal OneDrive `ドキュメント` folder (d.docs.live.net) |
| **Doc state** | 28 pages · 8 tables · saved · Track Changes OFF · lastModifiedBy Muhammad Alvito · 2026-07-06/12-03T09:34Z · Pengesahan dated 20 Juni 2026 |
| **Snapshot** | `snapshots/06_T6_Embodiment.txt` · sha256 `5a7ea1982f15cf949ab19fd277ae0751758909014a243598e980c8142c34f01d` *(note: `<m:oMath>` equations verified directly from open Word; `check_docx_gate.py` upgraded to include `<m:t>` on next refresh)* |
| **Gate result** | `--baseline` → `exit 0` (**0 script string blockers**, **20 warnings**; **4 CRITICAL engineering/completeness blockers below**) |

**Locked-param check (vs `config/design_params.yaml`)**
- ✅ Official title (`project_title`), supervisor name/NIP (`197101192000121006`), Pengesahan header (`Tugas 6`), and all 3 team members/NIMs match; zero blacklisted strings.
- ✅ **Concept Selection Confirmed:** T6 **100% embodies Konsep A (Manual Lever Press + Gravity Hopper + Spring V-Guide + Y-Blade)** (line 143).
- DRO Verification:
  - `wkr_min_percent: 70` → `≥70%` via spring v-guide + Y-blade ✅
  - `capacity_min_kg_per_4h: 8` → computed `6,83 kg/jam` (`27,3 kg/4 jam ≥ 8 kg/4 jam` at `t = 2 s`, `η = 70%`, `m = 5,42 g`) ✅ *(fills Card 05's missing capacity calc; even `t = 6 s` still yields `9,1 kg/4 jam`)*
  - `hand_blade_distance_min_cm: 15` → guaranteed geometrically **`≥ 222 mm` (`22,2 cm > 15 cm`)** via top hopper guard ✅ *(fills Card 05's 15 cm safety gap for Konsep A)*
  - `feeding_height_cm: "65-100"` → `680 mm` (`68 cm`, seated posture) ✅
  - `dimensions_cm: "80 x 60 x 100"` → `400 × 333 × 680 mm` frame (+ `650 mm` lever) ✅
  - `max_mass_kg: 60` → ⚠️ **Total mass never summed/verified** against `≤ 60 kg` DRO.
  - `power_max_va: 450` → Manual human power (`0 VA` electricity; `F_op = 120 N`) — aligns with Konsep A, conflicts with T1/T3 motor specs.
  - `contact_material: AISI 304L` → ⚠️ Hopper, Y-blade, v-guide, and output chute are `AISI 304L` in `Tabel 3`, **but `Plat penekan` (row 4, crushes shell directly) is painted carbon steel (`Baja Karbon dilapisi cat`)**, and line 79 calls the output tray `pelat besi`.

**Critical Engineering & Completeness Blockers (4 — Must Fix Before Sidang)**
1. **Missing `DAFTAR PUSTAKA` (and `KESIMPULAN`):** Body cites `[1]`–`[6]` (`CSL_CITATION=6`), **but document ends abruptly at D.7 (`Elemen Mesin Umum`) with NO `Daftar Pustaka` at all.**
2. **Inverted Kinematics Formula (`ω = r · V` instead of `ω = V / r`):** In D.3 (`Kinematika`), `ω_OA = r_OA · V_A = 0,31 m · 0,2 m/s = 0,062 rad/s` — dimensionally wrong (`m²/s`) and `10,4×` too small; must be **`ω_OA = V_A / r_OA = 0,2 / 0,31 = 0,645 rad/s`**.
3. **Under-Designed Shelling Force (`220 N` Lower Bound + Unreachable `MA = 7,5` Claim):**
   - D.2 states steamed fracture force is `220–830 N` (line 93 cites longitudinal mean `390,50 N`), **yet all force, torque, and frame calculations use only the `F_kupas = 220 N` minimum.**
   - D.2 computes `MA_min = 220 / 120 = 1,83` and writes *"Dibulatkan ke atas menjadi `MA = 7,5`"*, **but actual CAD linkage geometry (`L_op = 600 mm`, `r_OA = 310 mm`, `d_perp = 275 mm`) only yields `MA_actual ≈ 1,92` (`τ_op = 72 Nm` vs `τ_reaksi = 68,75 Nm` at `220 N`)!** At `F_op = 120 N`, the lever stalls above **`~230 N`** — unable to crack an average Gunung Kidul nut (`390,50 N`) or peak nut (`830 N`) unless crank `OA` is shortened from `310 mm` to `~85–120 mm`.
4. **Unfinished `D.6 Mekanika Kekuatan Bahan` & `D.7 Elemen Mesin Umum`:** D.6 has only 1 intro paragraph with **zero stress/deflection/safety-factor equations or numbers**; D.7 asserts `M10` pin safety without calculating double-shear stress (`τ = F / 2A`) and conflicts with `Tabel 3` row 9 (`Poros Ø10 mm AISI 1045`).

**Warnings (20)**
- 3 × `PENDING_LOCK` (global).
- 1 × embedded image in Lembar Pengesahan (`pengesahan_has_image=true`: verify if signature).
- 16 × images below 300 DPI: `image24.png` (**125 DPI**), `image16.png` & `image22.png` (**150 DPI**), `image10.png` (200 DPI), `image1/2/3/6/7/8/9/14/15` (220 DPI), `image13.png` (244 DPI), `image11.png` (255 DPI), `image12.png` (264 DPI).
- Zero open tracked changes or comments (`ins=0, del=0, comments=0`).

**Citations**
- `CSL_CITATION=6`, `MENDELEY_CITATION=0`: **5th citation-bearing chapter confirming `plugin_lock: csl_citation` (unanimous 5/5).**
- ❌ **Missing `DAFTAR PUSTAKA` block** — insert Mendeley Bibliography at the end of T6 so `[1]`–`[6]` resolve.

**Engineering & internal consistency defects**
- **Broken Figure & Table Cross-References + Stale Lists:** Inserting 3D CAD `Gambar 2–5` (lines 138–141) shifted kinematics/statics figures to `Gambar 6–18`, leaving body references (`Gambar 3` on lines 185/206, `Gambar 5` on line 208, `Gambar 2` on line 234) pointing to the wrong figures, while `Daftar Gambar` stops at `Gambar 10` and `Daftar Tabel` stops at `Tabel 3` (omitting `Tabel 4–6`).
- **Statics Equilibrium Issues (`Tabel 4` & `Tabel 6`):** `Tabel 4` shifts operator moment arm from `600 mm` (`72 Nm`) to `640 mm` (`76,8 Nm`) and assigns a `−8,6 Nm` reaction moment `M_O` to pin/hinge `O` (a pin cannot carry moment); `Tabel 6` omits the `120 N` horizontal guide force (`R_QH = 0`). Line 234 says *"center of **buoyancy**/support"* instead of *base of support / center of gravity*.
- **Component Spec Mismatches:** Frame `baja siku` (line 71) vs `besi hollow 30×30×2 mm` (line 106 & `Tabel 3`); output tray `pelat besi` (line 79) vs `AISI 304L` (`Tabel 3` row 7); lever pipe `Ø26 mm` (`Tabel 2`) vs `25 mm` (`Tabel 3`); v-guide `130 mm` (`Tabel 2`) vs `100×40×40 mm` (`Tabel 3`).

**Required actions**
| # | Action | Owner | Agent-doable? |
| :- | :--- | :--- | :--- |
| 1 | Resolve lever crank `OA` (`310 mm` → `~85–120 mm`) or design force justification so `F_op ≤ 120 N` handles `390,50 N` / `830 N` steamed fracture force | Nahlayla / Alvito | No: engineering/CAD decision |
| 2 | Fix `ω_OA = V_A / r_OA = 0,645 rad/s`, fix `Tabel 4` moment arm (`600 mm`) & pin moment `M_O`, fix `Tabel 6` `R_QH`, and replace *"center of buoyancy"* | Alvito → Antigravity (`word_live_*`) | Partly: math verified by human, applied via `word_live_*` |
| 3 | Complete `D.6` stress/deflection/SF calculations, `D.7` double-shear `M10` check, and total mass sum (`≤ 60 kg`) | Alvito / Nahlayla | No: engineering calculations needed (Gate D) |
| 4 | Insert `DAFTAR PUSTAKA` (Mendeley Bibliography) and `KESIMPULAN`, and verify `[1]`–`[6]` | Adib / Alvito | No: Mendeley insert in Word |
| 5 | Upgrade `Plat penekan` (`Tabel 3` row 4) to `AISI 304L` (or justify non-contact) and fix line 79 `pelat besi` → `AISI 304L` | Nahlayla → Antigravity (`word_live_*`) | Yes: tracked edit after Wave 0 lock |
| 6 | Fix broken `Gambar` cross-references (`Gambar 2/3/5`), harmonize frame/pipe/v-guide dimensions (`Tabel 2` vs `Tabel 3`), and run `F9` update on `Daftar Gambar`/`Daftar Tabel` | Nahlayla / Antigravity | Partly: prose via `word_live_*`, TOC via `F9` |
| 7 | Pengesahan image check (same as T1–T5) and re-export 16 figures at ≥ 300 DPI (`image24` 125 DPI, `image16/22` 150 DPI) | Alvito / Figure owner | No |

**Status:** `IN_REVIEW`. **Embodies Konsep A (`T5` winner),** but **4 critical engineering/completeness gaps** (`Daftar Pustaka`, `ω = r·V`, `220 N` / `MA = 1,92` stall risk, and unfinished `D.6/D.7`) must be resolved before Sidang CD1.

---

## Wave 0 Executive Decision Matrix & Wave 1 Priority Roadmap (T1–T6 Master Synthesis)

| # | Decision / Lock | Recommended Lock | Evidence Across T1–T6 | Cascade Impact |
| :- | :--- | :--- | :--- | :--- |
| 1 | `selected_concept_t5` | **`KONSEP_A_MANUAL_LEVER`** | Selected in T5 §C.7 (`4.52 vs 4.08`), **100% embodied in T6 CAD/math**, budgeted in T4 `Tabel 6` (`Rp1.427.000`). *(Choosing B requires rebuilding all of T6 from scratch.)* | Remove leftover motor/`semi-otomatis` lines in T1 `Tabel 2`, T2 `Tabel 4` (*"putaran motor"*), T3 (`≤450 VA` motor), and T4 prose; fix T5 §A–B + MADM justification. |
| 2 | `rab_total_idr` | **`Rp1.427.000`** *(if Konsep A)* | T4 `Tabel 6` Manual = `Rp1.427.000`; T4 `Tabel 7` Semi-Otomatis = `Rp7.143.500`; T1 `Tabel 2` = `Rp5.500.000`. *(Old `Rp10.671.500` note in `design_params.yaml` is obsolete.)* | Update `design_params.yaml` and harmonize T1 `Tabel 2` + T6 `Tabel 3` BOM prices. |
| 3 | `citation_config.plugin_lock` | **`csl_citation`** *(unanimous 5/5)* | `CSL_CITATION`: T1=`22`, T2=`3`, T3=`69`, T4=`5`, T6=`6` (`MENDELEY_CITATION=0` everywhere). | All 3 teammates must use **Legacy Mendeley Desktop / Zotero** — **never** open these `.docx` files in modern *Mendeley Cite* (one-way conversion). |
| 4 | T6 Force & Linkage | **Shorten crank `OA` (`310 mm` → `~85–120 mm`)** | Current T6 CAD gives `MA_actual ≈ 1,92` (`230 N` max at `F_op=120 N`), stalling below `390,50 N` mean / `830 N` peak steamed force. | Fix `OA`, `ω = V/r = 0,645 rad/s`, `D.6` stress/SF, `D.7` pin shear, `≤ 60 kg` mass sum, and insert `Daftar Pustaka`. |
| 5 | Food-Contact Material | **`Stainless Steel AISI 304L`** | T1 *mata kacip* (`baja keras`), T2 DRO (missing `304L`), T5 `Tabel 1` (missing), T6 `Plat penekan` (`Baja Karbon dicat`). | Standardize all food/CNSL contact parts to `AISI 304L` across T1, T2, T5, T6. |
| 6 | OneDrive & Signatures | **UNS `@student.uns.ac.id` OneDrive + Offline `TTD`** | All 6 files currently sit on Personal OneDrive (`d.docs.live.net`, 25-version cap) and have `pengesahan_has_image=true` (T1–T6). | Migrate masters to UNS OneDrive (500 versions), scrub signatures from *Lembar Pengesahan*, move `TTD.png` to `E:\Private\Capstone_TTD\`. |

### Prioritized Wave 1 Execution Queue
- **P0 (Engineering & Citations — Human/Team First):** Lock Wave 0 items #1–#6; fix T6 `OA` linkage + `D.6/D.7` + `Daftar Pustaka`; replace T1 ref `[6]` (`Bukuromo`); fix T3's 6 mis-cited refs + 10 garbled Mendeley records; reconcile T5 MADM scores/narrative.
- **P1 (Fast Tracked Edits via Antigravity `word_live_*`, `track_changes=True`):** Purge `JADWAL PELAKSAAN` (T4); fix T4 `Tabel 1` WBS (`T7`/`T9`/`T11`) + missing `"Ketiga"`; delete T3's duplicate paragraph + duplicate Lampiran table + inverted WKR wording; fix T5 trade-off lines `283`/`288` + typos; update T1–T4 to match Konsep A.
- **P2 (Visuals — Before Sidang CD1):** Re-export **66 total low-DPI images** across T1 (`8`), T2 (`14`), T3 (`10`, worst `72 DPI`), T4 (`11`), T5 (`7`), and T6 (`16`, worst `125 DPI`) at `≥ 300 DPI`.
