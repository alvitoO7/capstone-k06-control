# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Rebuild Tugas 1 from the formatting revision while keeping Word/Mendeley automation.

Run from PowerShell (repo root):
  uv run scripts/t1_rebuild.py build      # copy revision -> T1_rebuild.docx; TOC/TOF, SEQ captions, cross-refs
  uv run scripts/t1_rebuild.py cite       # needs T1 master open in Word: transplant Mendeley Cite citations + bibliography
  uv run scripts/t1_rebuild.py pdf        # export T1_rebuild.pdf for review
Never writes to the OneDrive master (read-only use of the open master in `cite`).
Every phase appends to t1_rebuild.log in the work folder; send the last lines of it to Claude.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import win32com.client as w

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
REV = Path(r"E:\Kuliah\Capstone Mete\Revision Input\1 Revisi (1).docx")
WORK = Path(r"E:\Kuliah\Capstone Mete\Revision Input\_t1_rebuild")
OUT = WORK / "T1_rebuild.docx"
LOG = WORK / "t1_rebuild.log"
MASTER_STEM, MASTER_DOC = "01_T1_Identifikasi", "Kelompok 06_Nahlayla Punta_Tugas 1.docx"
WD_YELLOW, WD_SEQ, WD_ONLY_LABEL_NUM = 7, 12, 3
CAP_RE = re.compile(r"^(Tabel|Gambar) (\d+) \S")
CITE_RE = re.compile(r"\[(\d{1,2}(?:\s*[,–-]\s*\d{1,2})*)\]")


def log(msg: str) -> None:
    line = f"{dt.datetime.now():%H:%M:%S} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def ptext(p) -> str:
    return str(p.Range.Text).rstrip("\r\x07")


def style(p) -> str:
    try:
        return str(p.Style.NameLocal).lower()
    except Exception:
        return ""


def is_h1(p) -> bool:
    return style(p) in ("heading 1", "judul 1")


def section_range(doc, title: str):
    """Range of body paragraphs after the Heading 1 `title` up to (not incl.) the next Heading 1."""
    paras = list(doc.Paragraphs)
    for i, p in enumerate(paras):
        if is_h1(p) and ptext(p).replace("\x0c", "").strip().upper() == title:
            j = i + 1
            while j < len(paras) and not is_h1(paras[j]):
                j += 1
            if j == i + 1:
                return None
            return doc.Range(paras[i + 1].Range.Start, paras[j - 1].Range.End)
    return None


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def expand(nums: str) -> list[int]:
    out: list[int] = []
    for part in re.split(r"\s*,\s*", nums):
        m = re.match(r"(\d+)\s*[–-]\s*(\d+)", part)
        out += list(range(int(m.group(1)), int(m.group(2)) + 1)) if m else [int(part)]
    return out


def bib_entries(rng) -> dict[int, str]:
    """{n: entry text} from a Daftar Pustaka range written as '[n]\\tentry'."""
    ent = {}
    for p in rng.Paragraphs:
        m = re.match(r"^\s*\[(\d+)\]\s*(.*)$", ptext(p))
        if m:
            ent[int(m.group(1))] = m.group(2)
    return ent


def title_of(entry: str) -> str:
    m = re.search(r"[“\"](.+?)[,.]?[”\"]", entry)
    return norm(m.group(1) if m else entry[:120])


def h1_new_page_titles(doc) -> list[str]:
    """Heading 1 titles that start a new page (Ctrl+Enter before them, section break, or PageBreakBefore)."""
    out, prev = [], None
    for p in doc.Paragraphs:
        if is_h1(p):
            t = ptext(p).replace("\x0c", "").strip().upper()
            prev_txt = str(prev.Range.Text) if prev is not None else ""
            if (bool(p.PageBreakBefore) or str(p.Range.Text).startswith("\x0c") or "\x0c" in prev_txt
                    or prev is None):
                out.append(t)
        prev = p
    return out


def restore_page_breaks(doc) -> int:
    f = WORK / "page_breaks.json"
    if not f.exists():
        return 0
    want = set(json.loads(f.read_text(encoding="utf-8")))
    have = set(h1_new_page_titles(doc))
    n = 0
    for p in doc.Paragraphs:
        if is_h1(p):
            t = ptext(p).replace("\x0c", "").strip().upper()
            if t in want and t not in have:
                p.PageBreakBefore = True
                n += 1
    log(f"[breaks] restored new-page before {n} heading(s); expected {len(want)}")
    return n


def match_body_font(doc, s: int, e: int) -> None:
    """Give an inserted range the font name/size of the text just before it (citations carry master fonts)."""
    ref = doc.Range(max(0, s - 1), max(1, s))
    name, size = str(ref.Font.Name), float(ref.Font.Size)
    if not name or size > 100:
        name, size = "Times New Roman", 12
    r = doc.Range(s, e)
    r.Font.Name = name
    r.Font.Size = size


def open_isolated(path: Path):
    app = w.DispatchEx("Word.Application")
    app.DisplayAlerts = 0
    app.Visible = True
    app.WindowState = 2
    return app, app.Documents.Open(str(path), AddToRecentFiles=False)


# ---------------------------------------------------------------- build
def build() -> None:
    WORK.mkdir(exist_ok=True)
    shutil.copy2(REV, OUT)
    log(f"[build] copied revision -> {OUT.name}")
    app, doc = open_isolated(OUT)
    try:
        doc.TrackRevisions = False
        breaks = h1_new_page_titles(doc)
        (WORK / "page_breaks.json").write_text(json.dumps(breaks, ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"[build] headings starting a new page in revision: {breaks}")
        # 1. captions: Caption style + SEQ number (skip typed DAFTAR TABEL lines: they end with a page number)
        lst = section_range(doc, "DAFTAR TABEL")
        lst_span = (lst.Start, lst.End) if lst else (-1, -1)
        caps = []
        for p in doc.Paragraphs:
            t = ptext(p)
            m = CAP_RE.match(t)
            if not m or len(t) > 150 or t.endswith(".") or lst_span[0] <= p.Range.Start < lst_span[1]:
                continue
            if bool(p.Range.Information(12)):  # inside a table
                continue
            caps.append((p, m.group(1), m.group(2)))
        for p, label, num in caps:
            p.Style = doc.Styles(-35)  # wdStyleCaption
            p.Alignment = 1
            p.Range.Font.Name = "Times New Roman"; p.Range.Font.Size = 12
            p.Range.Font.Bold = False; p.Range.Font.Italic = False; p.Range.Font.Color = 0
            p.LeftIndent = 0; p.FirstLineIndent = 0
            p.KeepWithNext = label == "Tabel"
            lb = doc.Range(p.Range.Start, p.Range.Start + len(label))
            lb.Font.Bold = True
            nr = doc.Range(p.Range.Start + len(label) + 1, p.Range.Start + len(label) + 1 + len(num))
            doc.Fields.Add(Range=nr, Type=-1, Text=f"SEQ {label} \\* ARABIC", PreserveFormatting=False)
            p.Range.Paragraphs(1).Range.Characters(1).Font.Bold = True
        for lab in ("Tabel", "Gambar"):
            try:
                app.CaptionLabels.Add(lab)
            except Exception:
                pass
        doc.Fields.Update()
        log(f"[build] captions -> SEQ: {len(caps)} ({', '.join(c[1] + ' ' + c[2] for c in caps)})")

        # 2. in-text "Tabel n"/"Gambar n" -> cross-reference fields (reverse order)
        cap_starts = {p.Range.Start for p, _, _ in caps}
        hits = []
        toc_like = [r for r in (section_range(doc, "DAFTAR ISI"), section_range(doc, "DAFTAR TABEL"),
                                section_range(doc, "DAFTAR GAMBAR")) if r is not None]
        for p in doc.Paragraphs:
            if p.Range.Start in cap_starts or any(r.Start <= p.Range.Start < r.End for r in toc_like):
                continue
            t = str(p.Range.Text)
            for m in re.finditer(r"\b(Tabel|Gambar) (\d{1,2})(?!\d)(?![,.]\d)", t):
                hits.append((p.Range.Start + m.start(), p.Range.Start + m.end(), m.group(1), int(m.group(2))))
        nx = 0
        for s, e, label, n in sorted(hits, reverse=True):
            items = list(doc.GetCrossReferenceItems(label))
            if n > len(items):
                log(f"[build][WARN] no caption for {label} {n}; left as text")
                continue
            r = doc.Range(s, e)
            r.Text = ""
            r.InsertCrossReference(ReferenceType=label, ReferenceKind=WD_ONLY_LABEL_NUM,
                                   ReferenceItem=str(n), InsertAsHyperlink=True)
            nx += 1
        log(f"[build] in-text references -> cross-reference fields: {nx}")

        # 3. typed DAFTAR ISI / DAFTAR TABEL / DAFTAR GAMBAR -> generated fields
        r = section_range(doc, "DAFTAR ISI")
        if r is not None:
            r.Text = ""
            doc.TablesOfContents.Add(Range=r, UseHeadingStyles=True, UpperHeadingLevel=1, LowerHeadingLevel=2,
                                     IncludePageNumbers=True, RightAlignPageNumbers=True, UseHyperlinks=True)
            log("[build] DAFTAR ISI -> TOC field (Heading 1-2)")
        for title, label in (("DAFTAR TABEL", "Tabel"), ("DAFTAR GAMBAR", "Gambar")):
            r = section_range(doc, title)
            if r is not None:
                r.Text = ""
                doc.TablesOfFigures.Add(Range=r, Caption=label, IncludeLabel=True, RightAlignPageNumbers=True,
                                        UseHyperlinks=True, IncludePageNumbers=True)
                log(f"[build] {title} -> Table of Figures ({label})")
        for t in doc.TablesOfContents:
            t.Update()
        for t in doc.TablesOfFigures:
            t.Update()

        # 4. citation inventory for the cite phase
        rev_bib = bib_entries(section_range(doc, "DAFTAR PUSTAKA"))
        n_cites = sum(len(CITE_RE.findall(str(p.Range.Text))) for p in doc.Paragraphs)
        (WORK / "rev_bib.json").write_text(json.dumps(rev_bib, ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"[build] revision Daftar Pustaka entries: {len(rev_bib)}; typed citation groups in text: {n_cites}")
        restore_page_breaks(doc)
        doc.Save()
        log("[build] DONE")
    finally:
        doc.Close(False)
        app.Quit()


# ---------------------------------------------------------------- cite
def cite() -> None:
    from drain_cloud_queue import _collect_open_word_docs, _find_matching_open_doc
    docs, _, _ = _collect_open_word_docs()
    master = _find_matching_open_doc(docs, MASTER_STEM, MASTER_DOC)
    if master is None:
        log("[cite][ERROR] open the T1 master in Word first")
        raise SystemExit(2)
    app = master.Application
    work = app.Documents.Open(str(OUT), AddToRecentFiles=False, Visible=True)
    try:
        work.TrackRevisions = False
        # master: citation controls and their numbers -> titles via the master bibliography text
        ccs = [c for c in master.ContentControls if "MENDELEY_CITATION" in str(c.Tag)]
        bibs = [c for c in master.ContentControls if "MENDELEY_BIB" in str(c.Tag)]
        m_bib = {}
        if bibs:
            for p in bibs[0].Range.Paragraphs:
                m = re.match(r"^\s*\[(\d+)\]\s*(.*)$", ptext(p))
                if m:
                    m_bib[int(m.group(1))] = m.group(2)
        m_title = {n: title_of(e) for n, e in m_bib.items()}
        master_by_set: dict[frozenset, object] = {}
        for c in ccs:
            nums = [x for g in CITE_RE.findall(str(c.Range.Text)) for x in expand(g)]
            key = frozenset(m_title.get(n, f"?{n}") for n in nums)
            master_by_set.setdefault(key, c)
        log(f"[cite] master: {len(ccs)} citation controls, {len(bibs)} bibliography control(s), {len(m_bib)} bib entries")

        rev_bib = {int(k): v for k, v in json.loads((WORK / "rev_bib.json").read_text(encoding="utf-8")).items()}
        r_title = {n: title_of(e) for n, e in rev_bib.items()}

        # body citations, reverse order so offsets stay valid
        dp = section_range(work, "DAFTAR PUSTAKA")
        hits = []
        for p in work.Paragraphs:
            if dp is not None and dp.Start <= p.Range.Start < dp.End:
                continue
            t = str(p.Range.Text)
            for m in CITE_RE.finditer(t):
                hits.append((p.Range.Start + m.start(), p.Range.Start + m.end(), m.group(0), expand(m.group(1))))
        moved = marked = 0
        new_refs: set[int] = set()
        for s, e, raw, nums in sorted(hits, reverse=True):
            tgt = work.Range(s, e)
            if str(tgt.Text) != raw:
                log(f"[cite][WARN] offset drift at {s}: {raw}")
                continue
            key = frozenset(r_title.get(n, f"?{n}") for n in nums)
            src = master_by_set.get(key)
            if src is not None:
                # Word-level copy of the whole control (cc.Range is its inside; widen by one on each side)
                before = work.Content.End
                tgt.FormattedText = master.Range(src.Range.Start - 1, src.Range.End + 1).FormattedText
                match_body_font(work, s, e + (work.Content.End - before))
                moved += 1
            else:
                names = "; ".join((rev_bib.get(n, f"[{n}]")[:60]) for n in nums)
                tgt.Text = f"[INSERT CITATION: {names}]"
                tgt.HighlightColorIndex = WD_YELLOW
                marked += 1
                new_refs |= {n for n in nums if r_title.get(n) not in m_title.values()}
        log(f"[cite] citations copied from master: {moved}; yellow markers: {marked}")

        # bibliography: typed Daftar Pustaka -> copy of the master's Mendeley bibliography control
        if dp is not None and bibs:
            ds, before = dp.Start, work.Content.End
            de = dp.End
            dp.FormattedText = master.Range(bibs[0].Range.Start - 1, bibs[0].Range.End + 1).FormattedText
            bib_rng = work.Range(ds, de + (work.Content.End - before))
            bib_rng.Font.Name = "Times New Roman"
            bib_rng.Font.Size = 12
            log("[cite] Daftar Pustaka -> master Mendeley bibliography control (click Refresh in Mendeley Cite)")
        missing = sorted(new_refs)
        (WORK / "T1_new_refs_to_add.txt").write_text(
            "\n".join(f"[{n}] {rev_bib.get(n, '')}" for n in missing) + "\n", encoding="utf-8")
        log(f"[cite] references not in master Mendeley (add via Mendeley, see T1_new_refs_to_add.txt): {missing}")
        restore_page_breaks(work)
        work.Save()
        log("[cite] DONE")
    finally:
        work.Close(False)


# ---------------------------------------------------------------- pdf
def pdf() -> None:
    tmp = WORK / "T1_rebuild_pdfcopy.docx"
    shutil.copy2(OUT, tmp)  # work on a copy so a lock on T1_rebuild.docx cannot make it read-only
    app, doc = open_isolated(tmp)
    try:
        restore_page_breaks(doc)
        for coll in (doc.TablesOfContents, doc.TablesOfFigures):
            for t in coll:
                try:
                    t.Update()
                except Exception as e:  # noqa: BLE001
                    log(f"[pdf][WARN] list update failed: {e}")
        doc.ExportAsFixedFormat(str(WORK / "T1_rebuild.pdf"), 17)
        log(f"[pdf] {WORK / 'T1_rebuild.pdf'} | pages={doc.ComputeStatistics(2)} "
            f"| fields={doc.Fields.Count} | content controls={doc.ContentControls.Count}")
    finally:
        for fn in (lambda: doc.Close(False), app.Quit):
            try:
                fn()
            except Exception:  # noqa: BLE001
                pass


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    phase = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
    WORK.mkdir(exist_ok=True)
    {"build": build, "cite": cite, "pdf": pdf}.get(phase, lambda: print(__doc__))()
