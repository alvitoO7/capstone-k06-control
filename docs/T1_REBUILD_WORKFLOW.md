# T1 rebuild from a formatting revision (keep Word/Mendeley automation)

Use this when a teammate sends a re-formatted copy of a chapter in which all automation was flattened to plain text (typed DAFTAR ISI, captions in Normal style, typed `[n]` citations, 0 fields) and Word's Compare is unusable. Example: `Revision Input\1 Revisi (1).docx` (T1, 2026-12-10).

The revision is the **format source** (it already follows *Buku Panduan Capstone Design 2025*; rules mirrored in `config/design_params.yaml → uns_format_rules_verified`). The OneDrive master is the **automation source** (Mendeley Cite controls + bibliography).


## Universal tool for any chapter (T1–T6): `scripts/chapter_rebuild.py`

Same phases for every Tugas, run by the human from PowerShell (no agent needed). `N` = 1..6.
Work folder `Revision Input\_tN_rebuild\`, log `tN_rebuild.log` (paste only the tail if something fails).

```powershell
cd E:\Dev\capstone-k06-control; uv run scripts/chapter_rebuild.py N build --rev "E:\Kuliah\Capstone Mete\Revision Input\<revisi file>.docx"
cd E:\Dev\capstone-k06-control; uv run scripts/chapter_rebuild.py N cite
cd E:\Dev\capstone-k06-control; uv run scripts/chapter_rebuild.py N pdf
cd E:\Dev\capstone-k06-control; uv run scripts/chapter_rebuild.py N merge
cd E:\Dev\capstone-k06-control; uv run scripts/check_docx_gate.py --from-open-word --as <stem> --baseline
```

1. **build** (`--rev` only the first time; remembered in `source.json`). Also clears the reviewer's yellow highlights ("this is new") and saves their text to `TN_highlighted_new.txt`; add `--keep-highlight` to keep them. Duplicate caption numbers in the revision (e.g. two "Gambar 1") are renumbered automatically by the SEQ fields — check the PDF.
2. **cite** — master N open in Word. Matching Mendeley citations are copied; the rest become yellow `[INSERT CITATION: …]` markers. Writes `TN_new_refs.ris` (import into Mendeley) and `TN_maybe_in_library.ris` (refs that appear in the master's bibliography text — import only if Mendeley search cannot find them). The .ris is parsed from the IEEE text: check author names/types after import; if Mendeley merges near-identical ISO entries, re-import them separately.
3. Human: open `TN_rebuild.docx`, insert citations at each marker with Mendeley Cite, Refresh, save, close.
4. **pdf** — review `TN_rebuild.pdf`.
5. **merge** — master open, AutoSave OFF, `TN_rebuild.docx` closed. One tracked whole-body replacement + the rebuild's styles/page setup. If formatting still looks old, run `chapter_rebuild.py N styles` (unsaved master). Then Ctrl+S and the baseline command (stems: `01_T1_Identifikasi`, `02_T2_Kebutuhan_DRO`, `03_T3_Literatur`, `04_T4_Perencanaan`, `05_T5_Seleksi_Konsep`, `06_T6_Embodiment`).
6. Commit the snapshot (`git add snapshots && git commit && git push`), or ask the agent for Gate C.

## Script: `scripts/t1_rebuild.py` (run from PowerShell in the repo root)

Work folder: `E:\Kuliah\Capstone Mete\Revision Input\_t1_rebuild\`. Log: `t1_rebuild.log`. Paste only the last ~12 log lines to the agent.

| Phase | Needs | Does |
|---|---|---|
| `build` | `T1_rebuild.docx` closed | Copies the revision → `T1_rebuild.docx`; records which Heading 1s start a new page (`page_breaks.json`); captions → Caption style + `SEQ` fields; in-text `Tabel n`/`Gambar n` → cross-reference fields; typed DAFTAR ISI / DAFTAR TABEL / DAFTAR GAMBAR → TOC / Table-of-Figures fields; writes `rev_bib.json`. |
| `cite` | T1 master open in Word; `T1_rebuild.docx` closed | Reads the master (never writes it). Each revision `[n]` group whose reference titles match a master citation gets a Word-level copy of that Mendeley Cite control (font matched to body text). Typed Daftar Pustaka → copy of the master's Mendeley bibliography control (TNR 12). Unmatched groups → yellow `[INSERT CITATION: …]`; list in `T1_new_refs_to_add.txt`. |
| `pdf` | `T1_rebuild.docx` closed | Restores missing page breaks, refreshes TOC/TOF, exports `T1_rebuild.pdf`. |

Every phase re-applies the revision's new-page headings (Ctrl+Enter pattern) as *page break before*, because replacing a section can swallow the break character.

```powershell
cd E:\Dev\capstone-k06-control; uv run scripts/t1_rebuild.py build
cd E:\Dev\capstone-k06-control; uv run scripts/t1_rebuild.py cite
cd E:\Dev\capstone-k06-control; uv run scripts/t1_rebuild.py pdf
Get-Content "E:\Kuliah\Capstone Mete\Revision Input\_t1_rebuild\t1_rebuild.log" -Tail 12
```

## Human steps after `cite`

1. Add the references in `T1_new_refs_to_add.txt` to Mendeley, then insert them via Mendeley Cite at each yellow marker.
2. Mendeley Cite → **Refresh** (renumbers IEEE citations and rebuilds Daftar Pustaka). Never edit citation XML or type numbers (BUG-06).
3. Check `T1_rebuild.pdf` against the revision.

## Getting it into the OneDrive master

Preferred (AGENTS rule 6): tracked whole-body replacement inside the open master (same method as `scripts/v56/splice_t6.py`: `InsertFile` with `TrackRevisions=True`, then tracked delete of the old body), then Ctrl+S → `check_docx_gate.py --from-open-word --as 01_T1_Identifikasi --baseline`. Overwriting the master file directly is possible but untracked; only with the human's explicit OK (OneDrive Version History is the rollback).

## Known pitfalls

- `T1_rebuild.docx` must be closed in Word before `build`/`pdf` (`PermissionError: WinError 32`).
- Scripts use an isolated, minimized Word (`DispatchEx`); hidden-window `Selection` use crashed Word on 2026-12-10 — avoid `Selection` on hidden documents.
- A content control's `.Range` is its inside; copy `Range(cc.Start-1, cc.End+1)` to carry the control itself.
- Word wildcard `{n,m}` fails under some list-separator locales; Python heredocs that write `\b` into regexes produce a literal backspace — check generated scripts for `\x08`.
- `cite` only sees documents open **before** it starts; "[cite][ERROR] open the T1 master" means the master was not open in Word yet.
- If an isolated Word crashes it can keep `T1_rebuild.docx` locked (later opens become read-only, "This command is not available"). `pdf` therefore exports from a temporary copy; close stray `WINWORD.EXE` processes (no visible window) via Task Manager when this happens.

## Merge step (implemented)

`uv run scripts/t1_merge.py` — T1 master open (AutoSave off), `T1_rebuild.docx` closed. One tracked whole-body replacement via `splice_t6.splice`, then TOC/TOF refresh in Final view. Then Ctrl+S → `check_docx_gate.py --from-open-word --as 01_T1_Identifikasi --baseline`. Until the team accepts the redline, Mendeley Cite may still see the old (deleted) citations; accept, then Refresh.
- After InsertFile the master's own style definitions win; `t1_merge.py --styles` copies the rebuild's styles + page setup into the master (also run automatically after a full merge).
