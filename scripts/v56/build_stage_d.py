# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Build the staged §D (Perhitungan Umum) docx from the v56 calculation document.

Works on a COPY in the scratch dir (never on a OneDrive master). Output: stage_D.docx
and stage_symbols.docx (Daftar Simbol table for the Lampiran).
Usage: uv run build_stage_d.py <v56_src.docx> <out_dir>
"""
from __future__ import annotations
import re
import shutil
import sys
from pathlib import Path
import win32com.client as w

sys.stdout.reconfigure(encoding="utf-8")
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
STAGE = OUT / "stage_D.docx"
SYMS = OUT / "stage_symbols.docx"
shutil.copyfile(SRC, STAGE)

WD_FIND_STOP, WD_REPLACE_ALL, WD_YELLOW = 0, 2, 7
REFS = {
    1: "Sudaryanto dkk. 2022", 2: "Ojolo & Eweina 2019", 3: "Meriam & Kraige 2012",
    4: "Khurmi & Gupta 2005", 5: "Singh 2011", 6: "Beer dkk. 2012",
    7: "Jansen & Slob 2003", 8: "DIN 6885-1", 9: "DIN 705", 10: "McMaster-Carr 4393N33",
}

# Exact text corrections (audit B-01..B-04, KP004 note, §D wording) — applied in order.
FIXES: list[tuple[str, str]] = [
    # wording: document -> section of T6
    ("Dokumen ini memuat perhitungan umum", "Bagian ini memuat perhitungan umum"),
    # B-01 plate material
    ("Plat penekan (baja karbon)", "Plat penekan (AISI 304L)"),
    ("Untuk baja karbon Fe 360 [4], faktor keamanan berdasarkan kekuatan tarik adalah 360/41,5 = 8,7, "
     "memenuhi nilai 8 untuk beban hidup [4], dan terhadap tegangan luluh 220/41,5 = 5,3.",
     "Plat penekan dibuat dari baja tahan karat AISI 304L anil dengan sifat minimum σu = 485 MPa dan "
     "σy = 170 MPa menurut ASTM A240 [11]. Faktor keamanan berdasarkan kekuatan tarik adalah "
     "485/41,5 = 11,7, memenuhi nilai 8 untuk beban hidup [4], dan terhadap tegangan luluh "
     "170/41,5 = 4,10 (untuk AISI 304 dengan σy = 205 MPa nilainya 4,94)."),
    # B-02 bearing bolts
    ("dua baut M6 setiap bantalan", "dua baut M8 setiap bantalan"),
    # B-03 drum set screw
    ("M6 × 30 ISO 4026", "M6 × 20 ISO 4026"),
    ("kepala sekrup masuk 7,5 mm di bawah permukaan drum", "kepala sekrup masuk ±17 mm di bawah permukaan drum"),
    # B-04 short shaft length 450 mm and mass cascade
    ("Poros Ø20 (500, 500, dan 420 mm)", "Poros Ø20 (500, 500, dan 450 mm)"),
    ("W = m · g = 33,8 × 9,81 = 332 N", "W = m · g = 33,9 × 9,81 = 333 N"),
    ("n = 332 × 0,150 / (126,0 × 0,015) = 49,8 / 1,89 = 26,3", "n = 333 × 0,150 / (126,0 × 0,015) = 49,9 / 1,89 = 26,4"),
    ("n = 332 × 0,150 / (126,0 × 0,854) = 49,8 / 107,6 = 0,46", "n = 333 × 0,150 / (126,0 × 0,854) = 49,9 / 107,6 = 0,46"),
    ("n = 332 × 0,200/(126,0 × 0,040) = 13,2", "n = 333 × 0,200/(126,0 × 0,040) = 13,2"),
    ("≥ 7,97", "≥ 7,98"),
    # rekap row plate (Tabel 10 in source)
    ("Plat penekan (σu)", "Plat penekan AISI 304L (σu / σy)"),
]
CELL_FIXES = [  # (table index in source, row, col, old, new)
    # mass table: shaft row + total (source Tabel 6 = 6th table)
    (6, None, 3, "3,5", "3,6"),
    (6, None, 3, "33,8", "33,9"),
    # rekap: plate n 8,7 -> 11,7 / 4,10 ; tipping 7,97 handled by FIXES
    (10, None, 3, "8,7", "11,7 / 4,10"),
]
KP004_NOTE = (
    "Pada RAB, bantalan diadakan sebagai ekuivalen lokal KP004 (pillow block Ø20 mm). "
    "Kapasitas beban dan tinggi pusat KP004 berbeda dari 4393N33, sehingga pemeriksaan Tabel 8 dan "
    "tinggi sumbu hs = 689 mm pada Subbagian 9.b wajib dikonfirmasi ulang dengan katalog KP004 "
    "[Konfirmasi katalog KP004] sebelum fabrikasi."
)


def ptext(p) -> str:
    return str(p.Range.Text).rstrip("\r\x07")


def replace_all(doc, old: str, new: str) -> int:
    """Replace text across body; returns occurrences replaced (counted before)."""
    cnt = 0
    rng = doc.Content
    f = rng.Find
    f.ClearFormatting(); f.Replacement.ClearFormatting()
    while True:
        rng = doc.Content
        f = rng.Find
        f.Text = old[:255]
        f.MatchCase = True
        f.Forward = True
        f.Wrap = WD_FIND_STOP
        if not f.Execute():
            break
        if len(old) > 255:  # extend to full match
            rng.SetRange(rng.Start, rng.Start + len(old))
            if str(rng.Text) != old:
                raise SystemExit(f"[ERR] long match mismatch: {old[:60]}")
        rng.Text = new
        cnt += 1
        if cnt > 50:
            raise SystemExit("runaway replace")
    return cnt


app = w.Dispatch("Word.Application")
doc = app.Documents.Open(str(STAGE), AddToRecentFiles=False, Visible=False)
try:
    doc.TrackRevisions = False
    # ---- 1. Daftar Simbol -> separate doc; cut Daftar Simbol + Daftar Pustaka from §D
    ds = next(i for i in range(1, doc.Paragraphs.Count + 1) if ptext(doc.Paragraphs(i)) == "Daftar Simbol")
    tbl_syms = doc.Paragraphs(ds).Range
    sym_rng = doc.Range(doc.Paragraphs(ds + 1).Range.Start, doc.Content.End)
    dp = next(i for i in range(ds, doc.Paragraphs.Count + 1) if ptext(doc.Paragraphs(i)) == "Daftar Pustaka")
    sym_only = doc.Range(doc.Paragraphs(ds + 1).Range.Start, doc.Paragraphs(dp).Range.Start)
    shutil.copyfile(SRC, SYMS)
    doc.Range(doc.Paragraphs(ds).Range.Start, doc.Content.End).Delete()
    # trailing empty paragraph for safe InsertFile join
    doc.Content.InsertParagraphAfter()

    # ---- 2. drop the document title (Heading 1)
    p1 = doc.Paragraphs(1)
    assert str(p1.Style.NameLocal) == "Heading 1", p1.Style.NameLocal
    p1.Range.Delete()

    # ---- 3. corrections (before citation markers, they contain [n])
    for old, new in FIXES:
        c = replace_all(doc, old, new)
        print(f"[FIX x{c}] {old[:70]}")
        if c == 0:
            raise SystemExit(f"[ERR] not found: {old[:80]}")

    # cell fixes
    for ti, _r, col, old, new in CELL_FIXES:
        t = doc.Tables(ti)
        hit = 0
        for cell in t.Range.Cells:
            if int(cell.ColumnIndex) == col and str(cell.Range.Text).rstrip("\r\x07").strip() == old:
                cr = cell.Range; cr.MoveEnd(1, -1); cr.Text = new; hit += 1
        print(f"[CELL x{hit}] table {ti} col {col}: {old} -> {new}")
        if hit != 1:
            raise SystemExit("cell fix count != 1")

    # KP004 note after the bantalan-table paragraph ("Faktor keamanan beban dihitung terhadap kapasitas katalog")
    anchor = next(doc.Paragraphs(i) for i in range(1, doc.Paragraphs.Count + 1)
                  if ptext(doc.Paragraphs(i)).startswith("Faktor keamanan beban dihitung terhadap kapasitas katalog"))
    anchor.Range.InsertParagraphAfter()
    nxt = anchor.Next()
    nxt.Range.Text = KP004_NOTE
    nxt = anchor.Next()
    nxt.Style = anchor.Style
    nxt.Format = anchor.Format
    nxt.Range.HighlightColorIndex = 0
    rk = nxt.Range.Duplicate
    s = str(rk.Text).find("[Konfirmasi katalog KP004]")
    doc.Range(rk.Start + s, rk.Start + s + len("[Konfirmasi katalog KP004]")).HighlightColorIndex = WD_YELLOW

    # ---- 4. headings: H2 strip "n. ", H3 "n.m Title" -> "a. Title"; collect subsection map
    sub_map: dict[str, str] = {}
    for i in range(1, doc.Paragraphs.Count + 1):
        p = doc.Paragraphs(i)
        sn = str(p.Style.NameLocal)
        t = ptext(p)
        if sn == "Heading 2":
            m = re.match(r"^(\d+)\.\s+(.*)$", t)
            if m:
                r = p.Range.Duplicate; r.SetRange(r.Start, r.Start + len(m.group(1)) + 2)
                assert str(r.Text) == m.group(1) + ". ", repr(r.Text)
                r.Delete()
        elif sn == "Heading 3":
            m = re.match(r"^(\d+)\.(\d+)\s+(.*)$", t)
            if m:
                letter = "abcdefghij"[int(m.group(2)) - 1]
                sub_map[f"{m.group(1)}.{m.group(2)}"] = f"{m.group(1)}.{letter}"
                pre = f"{m.group(1)}.{m.group(2)} "
                r = p.Range.Duplicate; r.SetRange(r.Start, r.Start + len(pre))
                assert str(r.Text) == pre, repr(r.Text)
                r.Text = f"{letter}. "
    # in-text subsection references ("Subbagian 11.2", "Bagian 11", "asumsi 1.3e")
    for k, v in sorted(sub_map.items(), key=lambda kv: -len(kv[0])):
        for pat in (f"Subbagian {k}", f"Subbagian {k})"):
            pass
        c = replace_all(doc, f"Subbagian {k}", f"Subbagian {v}")
        if c:
            print(f"[SUBREF x{c}] {k} -> {v}")
    c = replace_all(doc, "asumsi 1.3e", "asumsi 1.c butir e")
    print(f"[SUBREF x{c}] asumsi 1.3e")
    c = replace_all(doc, "(Bagian 8)", "(Subbagian 8)")

    # ---- 5. caption / reference renumbering: Gambar n -> n+5, Tabel n -> n+3 (descending, placeholder)
    OFF = {"Gambar": 5, "Tabel": 3}
    hits = []
    for para in doc.Paragraphs:
        pr = para.Range
        txt = str(pr.Text)
        for m in re.finditer(r"\b(Gambar|Tabel)[ \u00a0](\d{1,2})(?!\d)(?![,.]\d)", txt):
            hits.append((pr.Start + m.start(2), pr.Start + m.end(2), m.group(2), OFF[m.group(1)]))
    nren = 0
    for st, en, raw, off in sorted(hits, reverse=True):
        rng = doc.Range(st, en)
        if str(rng.Text) != raw:
            print(f"[REN-SKIP] {st}: {rng.Text!r} vs {raw!r}")
            continue
        rng.Text = str(int(raw) + off)
        nren += 1
    print(f"[RENUMBER] {nren} Gambar/Tabel numbers shifted")
    # caption paragraphs -> Caption style (tidy_t6_format turns the number into a SEQ field)
    ncap = 0
    for i in range(1, doc.Paragraphs.Count + 1):
        p = doc.Paragraphs(i)
        t = ptext(p)
        if re.match(r"^(Gambar|Tabel) \d+ \S", t) and int(p.Alignment) == 1 and len(t) < 160 and not t.endswith("."):
            p.Style = "Caption"
            p.Alignment = 1
            ncap += 1
    print(f"[CAPTIONS] {ncap} caption paragraphs styled")

    # ---- 6. citation markers (per-paragraph, reverse order so positions stay valid)
    ncite = 0
    hits = []
    for para in doc.Paragraphs:
        pr = para.Range
        txt = str(pr.Text)
        if "[" not in txt:
            continue
        for m in re.finditer(r"\[(\d{1,2})\]", txt):
            hits.append((pr.Start + m.start(), pr.Start + m.end(), int(m.group(1)), m.group(0)))
    for st, en, num, raw in sorted(hits, reverse=True):
        rng = doc.Range(st, en)
        if str(rng.Text) != raw:
            print(f"[CITE-SKIP] offset mismatch at {st}: {rng.Text!r} vs {raw!r}")
            continue
        name = "ASTM A240" if num == 11 else REFS[num]
        rng.Text = f"[INSERT CITATION: {name}]"
        rng.HighlightColorIndex = WD_YELLOW
        ncite += 1
    print(f"[CITE] {ncite} markers")
    doc.Save()

    # ---- 7. symbols doc: keep only the Daftar Simbol table
    sd = app.Documents.Open(str(SYMS), AddToRecentFiles=False, Visible=False)
    try:
        sd.TrackRevisions = False
        i0 = next(i for i in range(1, sd.Paragraphs.Count + 1) if ptext(sd.Paragraphs(i)) == "Daftar Simbol")
        i1 = next(i for i in range(i0, sd.Paragraphs.Count + 1) if ptext(sd.Paragraphs(i)) == "Daftar Pustaka")
        sd.Range(sd.Paragraphs(i1).Range.Start, sd.Content.End).Delete()
        sd.Range(0, sd.Paragraphs(i0 + 1).Range.Start).Delete()  # through the "Daftar Simbol" heading
        print("[SYMS] tables:", sd.Tables.Count, "first:", ptext(sd.Paragraphs(1))[:60])
        sd.Save()
    finally:
        sd.Close(False)
finally:
    doc.Close(False) if doc.Saved else doc.Close(True)
print("[OK] staged", STAGE)
