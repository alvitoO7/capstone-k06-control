# Handover Log — Claude Code session, 2026-12-03

**Operator:** Alvito · **Agent:** Claude Code (Opus 5.5) · **Repo:** `capstone-k06-control` @ `main` (HEAD `3ead2e9`)
**Purpose:** Independent assessment by the next agent. Verify each claim below; don't take it on trust.

---

## 1. What was done (chronological)

| # | Action | Result | Evidence |
| :- | :--- | :--- | :--- |
| 1 | Loaded `AGENTS.md` via `CLAUDE.md`; read `config/design_params.yaml` | OK. 3 items still `PENDING_LOCK` (`selected_concept_t5`, `rab_total_idr`, `citation_config.plugin_lock`) | file contents |
| 2 | Checked `.mcp.json` (`word` → `uvx word-mcp-live`) and `.claude/settings.json` | `word` MCP connected, with `word_live_*` tools exposed. Settings JSON is valid; it allows `word_live_*` and the gate script, and denies disk-level write tools plus `word_live_accept/reject_revisions` | tool list in session |
| 3 | Updated DASHBOARD `Last Operator & Agent` → `Alvito / Claude Code — Handshake #2 verified`, `Last Updated` → `2026-12-03 12:25 WIB` | Done. A later commit `3ead2e9` (not made by this agent) includes it, plus a new `Next Exact Action` | `git show 3ead2e9 -- DASHBOARD.md` |
| 4 | `check_docx_gate.py --list-open-word` (1st try) | `0 documents open`: the T1 doc wasn't open yet | — |
| 5 | Re-ran it after the user opened T1 | Still 0. Diagnosed **two `WINWORD.exe` processes**: COM attached to a stale windowless instance (PID 42472, started 2026-11-23), while T1 was in another one. The user closed the stale one manually; the agent killed no process | `Get-Process WINWORD` output |
| 6 | Re-ran `--list-open-word` | Doc detected, but the script crashed with `UnicodeEncodeError` (cp1252 console vs `ドキュメント` in the OneDrive path) | traceback |
| 7 | `--from-open-word --as 01_T1_Identifikasi --baseline` (with `PYTHONIOENCODING=utf-8`) | Snapshot saved. Exit 1: **2 blockers, 13 warnings** (see §3) | `snapshots/01_T1_Identifikasi.txt`, `snapshots/manifest.json` |
| 8 | Fixed the script encoding (user approved) | `--list-open-word` exits 0 without the env var | diff in §2 |
| 9 | Investigated the blockers | Both come from reference **[6]** (see §3) | snapshot lines 60, 99 |
| 10 | Wrote Chapter Audit Card 01 (new file `AUDIT_REPORT_PRE_WAVE0.md`, format defined by this agent because no template existed) | Done; adds a locked-param check, a scope check (grading absent from T1) and an owner action table | `AUDIT_REPORT_PRE_WAVE0.md` |
| 11 | Synced DASHBOARD `Live Handoff State` + T1 row | Done (13:32 WIB). Next action → T2 baseline | `git diff DASHBOARD.md` |

**No Word document was edited.** No `word_live_*` write tool was called, tracked changes were neither accepted nor rejected, and the `.docx` was only read via COM.

## 2. Uncommitted changes (need review before commit)

```
 M scripts/check_docx_gate.py     # +4 lines at __main__: reconfigure stdout/stderr to UTF-8, errors="replace"
 M snapshots/manifest.json        # new entry 01_T1_Identifikasi.docx, sha256 1953ea0a…e1ee371
?? snapshots/01_T1_Identifikasi.txt   # 19,576-byte plain-text baseline of T1
?? HANDOVER_2026-12-03_ClaudeCode.md  # this file
?? AUDIT_REPORT_PRE_WAVE0.md          # Card 01 (T1)
 M DASHBOARD.md                       # Live Handoff State + T1 milestone row
```

Script diff (`scripts/check_docx_gate.py`, end of file):
```python
if __name__ == "__main__":
    # Windows consoles default to cp1252; OneDrive paths/titles may contain non-ASCII (e.g. ドキュメント).
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
```

Gate C: DASHBOARD is synced (step 11). The commit and push are still pending.

## 3. T1 baseline findings (`01_T1_Identifikasi`)

**Source:** `Kelompok 06_Nahlayla Punta_Tugas 1.docx`, in the personal OneDrive `ドキュメント` folder (d.docs.live.net). **The user confirmed this is the master copy**, even though AGENTS.md says working .docx files live in UNS OneDrive `Capstone_K06/`.
Layout: 14 pages, 4 tables, saved, Track Changes OFF, lastModifiedBy Muhammad Alvito, 2026-12-03T06:24Z.

**Blockers (2), both from one root cause:**
- `Blacklisted string 'Bukuromo'`
- `Blacklisted string 'Terrestrial Laser Scanning'`
- Root cause: reference **[6]** A. Bukuromo, *"Investigating the Sensitivity of Terrestrial Laser Scanning Model to Control Coordinates in Deformation Monitoring,"* IJRSI 2025. It is a surveying paper that has nothing to do with cashew shelling, cited for: *"Teknologi pengupasan berbasis gaya tekan (press) dinilai lebih sesuai … sehingga berpotensi meningkatkan efisiensi kerja [6]"*. Both strings are listed in `typo_and_drift_blacklist` on purpose, to force this fix (DASHBOARD: "fix ref [6]").

**Warnings (13):**
- 3 × `PENDING_LOCK` in design_params.yaml
- 1 unaccepted tracked deletion (ins=0, del=1)
- An embedded image in Lembar Pengesahan (possible signature; violates privacy rule 7 if it is a real signature)
- 8 images < 300 DPI: image5.png 164, image9.jpeg 254, the rest 219–220

**Citations:** `CSL_CITATION=22`, `MENDELEY_CITATION=0`. T1 uses the legacy Mendeley Desktop/Zotero format, which supports `plugin_lock: csl_citation`.

## 4. Open items for the next agent / team

1. **Ref [6] replacement:** the team must supply a real source on press/compression cashew shelling. Candidate already in the list: [7] Jain & Kumar 1997, *Development of a Cashew Nut Sheller*, J. Food Eng. Someone must check that it actually supports the press-vs-impact claim. **`config/references_master.bib` has 0 entries**, so under Gate D no agent may introduce a source until one is added there. Swap the citation through the Mendeley plugin in Word, not by text edit.
2. **Unaccepted deletion (1):** a human must decide whether to accept it. Agents must not (AGENTS.md rule 5).
3. **Pengesahan image:** determine whether it is a signature. If yes, move it out per the Wave 0 blocker.
4. **Low-DPI figures:** 8 images to re-export at ≥ 300 DPI.
5. **Wave 0 locks:** `selected_concept_t5`, `rab_total_idr`, `plugin_lock` (the evidence favours `csl_citation`).
6. **Environment gotcha:** if `--list-open-word` reports 0 docs while Word visibly has one open, check for multiple `WINWORD.exe` processes. COM binds to the first-registered instance.
7. **Procedure step (AGENTS.md rule 4, revised in `3ead2e9`):** this agent first missed it because it read AGENTS.md before that commit landed. It was then done in steps 10–11. Assess whether the card format in `AUDIT_REPORT_PRE_WAVE0.md` should become the template for T2–T6.
8. **Scope note:** T1 never mentions grading, so the DASHBOARD item "Align scope with T4 grading exclusion" looks already satisfied. A human should confirm.
9. **Housekeeping:** `_audit_bundle_20261203_1239.md` is in the repo root (gitignored; this agent didn't create or read it). The commit and push are still pending.

## 5. Suggested assessment checklist

- [ ] `git diff` matches §2 exactly; no other files touched
- [ ] `uv run scripts/check_docx_gate.py --list-open-word` exits 0 on a cp1252 console
- [ ] `sha256sum snapshots/01_T1_Identifikasi.txt` = manifest `snapshot_sha256`
- [ ] Ref [6] analysis is correct (open the DOI `10.51244/ijrsi.2025.12020082`)
- [ ] No `.docx`, `TTD*.png`, or `.env` staged
- [ ] Card 01 claims in `AUDIT_REPORT_PRE_WAVE0.md` match the snapshot (title, NIP, no grading, citation counts)
- [ ] DASHBOARD `Live Handoff State` reflects this session accurately

**Verified at write time:** snapshot sha256 = manifest value (`1953ea0a…e1ee371`) ✔
