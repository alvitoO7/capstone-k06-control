# AUDIT REPORT — PRE-WAVE-0 (Read-Only)

Each chapter gets one card, appended after its `--from-open-word --as <0X_TX_Stem> --baseline` run (AGENTS.md rule 4).
Cards are **read-only findings**: no `.docx` is edited during this audit. Source of truth for findings: `snapshots/<stem>.txt` + gate output.

**Card fields:** Source · Snapshot · Gate result · Locked-param check · Blockers · Warnings · Citations · Scope check · Required actions (owner) · Status.

---

## Card 01 — `01_T1_Identifikasi` (Identifikasi Masalah)

| Field | Value |
| :--- | :--- |
| **Audited** | 2026-12-03 13:24 WIB · Alvito / Claude Code |
| **Source** | `Kelompok 06_Nahlayla Punta_Tugas 1.docx`, personal OneDrive `ドキュメント` folder (d.docs.live.net). **The user confirmed it is the master copy** |
| **Doc state** | 14 pages · 4 tables · saved · Track Changes OFF · lastModifiedBy Muhammad Alvito · 2026-12-03T06:24Z |
| **Snapshot** | `snapshots/01_T1_Identifikasi.txt` · sha256 `1953ea0aaad03338e24aa58713773b68ab4fb784f7a04ca0554dc0da8e1ee371` |
| **Gate result** | `--baseline` → **FAIL**: blockers=2, warnings=13 (exit 1, strict=False) |

**Locked-param check (vs `config/design_params.yaml`)**
- ✅ Title matches `project_title` exactly (cover + Lembar Pengesahan). No `legacy_forbidden_titles` were found.
- ✅ Supervisor name and NIP match (`197101192000121006`). All 3 team members and NIMs match.
- ✅ None of the other blacklist items (`JADWAL PELAKSAAN`, `meDnggunakan`, `Tugas 3 Capstone Design 1`) are present.
- ℹ️ No DRO numbers (450 VA, 70 %, 8 kg/4 h, AISI 304L, …) appear in T1, as expected; they belong to T2.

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

**Required actions**
| # | Action | Owner | Agent-doable? |
| :- | :--- | :--- | :--- |
| 1 | Replace ref [6] with a real source on press/compression cashew shelling, swapped through the Mendeley plugin (candidate to check: [7] Jain & Kumar 1997) | Adib (literature) | No: needs a human-chosen source added to `references_master.bib` first |
| 2 | Inspect the single tracked deletion and accept or reject it | Human in Word | No: agents may not accept or reject (rule 5) |
| 3 | Check whether the Pengesahan image is a signature; if so, remove it from the working doc and store it in `E:\Private\Capstone_TTD\` | Alvito | No |
| 4 | Re-export 8 figures at ≥ 300 DPI | Figure owner | No |
| 5 | Populate `references_master.bib` with T1's references [1]–[5], [7]–[10] once they have been verified | Adib | Partly: an agent can transcribe once a human verifies |

**Status:** `IN_REVIEW`. Blocked from `--strict` PASS by action 1.

---
