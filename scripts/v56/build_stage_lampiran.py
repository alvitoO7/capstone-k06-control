# /// script
# requires-python = ">=3.10"
# dependencies = ["pywin32>=306"]
# ///
"""Build stage_L.docx (new Lampiran L.1–L.3 for v56) in the scratch dir via Word COM.

Inputs in <dir>: lampiran_text.json, figL1_poros_atas.png, figL2_poros_bawah.png, stage_symbols.docx
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
import win32com.client as w

sys.stdout.reconfigure(encoding="utf-8")
D = Path(sys.argv[1])
data = json.loads((D / "lampiran_text.json").read_text(encoding="utf-8"))


def fmt(x: float, nd: int = 1) -> str:
    if abs(x) < 0.05:
        x = 0.0
    s = f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "−")


def fmt0(x: float) -> str:
    return fmt(round(x), 0)


def sjoin(items):
    out = items[0]
    for it in items[1:]:
        out += f" − {it[1:]}" if it.startswith("−") else f" + {it}"
    return out


def seg_paras(segs, names):
    out = []
    for s in segs:
        left = s["left"]
        terms = " + ".join(names[l] for l in left)
        vals = sjoin([fmt(n_val[l]) for l in left])
        out.append(("Body Text",
                    f"Segmen {s['from']}–{s['to']} ({fmt(s['x0'])} < x < {fmt(s['x1'])} mm). Potongan berada di antara "
                    f"titik {s['from']} dan {s['to']}; bagian kiri potongan memuat gaya {', '.join(names[l] for l in left)}."))
        vtail = f" = {fmt(s['V'])}" if len(left) > 1 else ""
        out.append(("Body Text", f"ΣFy = 0:  {terms} − V = 0  ⇒  V = {vals}{vtail} N"))
        mterms = sjoin([f"{fmt(n_val[l])}(x − {fmt(n_x[l])})" if n_x[l] else f"{fmt(n_val[l])} x" for l in left])
        b = s["b"]
        a_ = s['a']
        if abs(a_) < 0.05:
            simp = fmt0(b)
        elif abs(b) < 0.5:
            simp = f"{fmt(a_)} x"
        else:
            simp = f"{fmt(a_)} x {'+' if b >= 0 else '−'} {fmt0(abs(b))}"
        rhs = f"{mterms} = {simp}" if len(left) > 1 else simp
        out.append(("Body Text", f"ΣMirisan = 0:  M = {rhs} N·mm"))
        out.append(("Body Text",
                    f"Pada x = {fmt(s['x0'])} mm diperoleh M = {fmt0(s['M0'])} N·mm dan pada x = {fmt(s['x1'])} mm diperoleh "
                    f"M = {fmt0(s['M1'])} N·mm."))
    return out


paras: list[tuple[str, str]] = []
paras.append(("Body Text",
              "Lampiran ini memuat penjabaran langkah irisan gaya dalam poros atas dan poros bawah serta daftar simbol "
              "sebagai pendukung ketertelusuran perhitungan umum pada Bagian D (sesuai Pedoman Tugas 6 bagian I.5). "
              "Gaya ke atas bertanda positif, posisi x diukur dari bantalan kiri, dan gaya geser V serta momen M digambar "
              "pada arah positifnya pada muka potongan bagian kiri, sehingga tanda hasil hitungan langsung menunjukkan arah sebenarnya."))
# --- L.1 poros atas
a = data["atas"]
n_val = {p["label"]: p["F"] for p in a["points"]}
n_x = {p["label"]: p["x"] for p in a["points"]}
names = {"A": "RA", "C": "FC", "D": "FD", "B": "RB", "K": "Fpedal"}
paras.append(("Heading 2", "L.1 Metode Irisan Gaya Dalam Poros Atas"))
paras.append(("Body Text",
              f"Poros atas ditumpu bantalan A (x = 0) dan B (x = 419,0 mm), menerima tarikan rantai FC = FD = 195,3 N ke bawah "
              f"pada sprocket C (x = 105,5 mm) dan D (x = 313,5 mm), serta gaya pedal 126,0 N ke bawah di engkol K (x = 449,5 mm). "
              f"Reaksi bantalan dari Persamaan 36 dan 37 adalah RA = {fmt(n_val['A'])} N dan RB = {fmt(n_val['B'])} N. "
              f"Diagram benda bebas, SFD, dan BMD hasil irisan ditunjukkan pada Gambar L1."))
paras.append(("FIG", "figL1_poros_atas.png"))
paras.append(("Caption", "Gambar L1 Diagram benda bebas, SFD, dan BMD poros atas dengan metode irisan (beban nominal)"))
paras += seg_paras(a["segments"], names)
paras.append(("Body Text",
              "Momen lentur terbesar 19,6 N·m terjadi di sprocket C dan momen di sprocket D 17,7 N·m, sesuai Persamaan 38 dan 39. "
              "Momen negatif −3,8 N·m di bantalan B berasal dari gaya pedal pada ujung menggantung (Persamaan 40)."))
# --- L.2 poros bawah
b = data["bawah"]
n_val = {p["label"]: p["F"] for p in b["points"]}
n_x = {p["label"]: p["x"] for p in b["points"]}
names = {"A'": "RA'", "C'": "FC'", "D'": "FD'", "B'": "RB'"}
paras.append(("Heading 2", "L.2 Metode Irisan Gaya Dalam Poros Bawah"))
paras.append(("Body Text",
              "Poros bawah ditumpu bantalan A' (x = 0) dan B' (x = 419,0 mm). Kedua sprocket C' (x = 105,5 mm) dan D' "
              "(x = 313,5 mm) ditarik ke atas sebesar 2T1 = 390,5 N, sedangkan kedua bantalan menahan poros ke bawah "
              "dengan RA' = RB' = 390,5 N (Persamaan 63). Hasil irisan ditunjukkan pada Gambar L2."))
paras.append(("FIG", "figL2_poros_bawah.png"))
paras.append(("Caption", "Gambar L2 Diagram benda bebas, SFD, dan BMD poros bawah dengan metode irisan (beban nominal)"))
paras += seg_paras(b["segments"], names)
paras.append(("Body Text",
              "Gaya geser bernilai nol di antara C' dan D', sehingga momen lentur konstan 41,2 N·m (nilai mutlak) sepanjang "
              "segmen tersebut, sesuai Persamaan 64. Alur pasak sprocket berada tepat pada segmen momen terbesar ini."))
# --- L.3 daftar simbol
paras.append(("Heading 2", "L.3 Daftar Simbol"))
paras.append(("Body Text", "Simbol yang dipakai pada Bagian D dan Lampiran dirangkum pada Tabel L1."))
paras.append(("Caption", "Tabel L1 Daftar simbol"))
paras.append(("SYMS", ""))

app = w.Dispatch("Word.Application")
out = D / "stage_L.docx"
doc = app.Documents.Add(Visible=False)
try:
    doc.TrackRevisions = False
    first = True
    for sty, txt in paras:
        rng = doc.Content
        rng.Collapse(0)  # end
        if not first:
            rng.InsertParagraphAfter()
            rng = doc.Content; rng.Collapse(0)
        first = False
        p = doc.Paragraphs(doc.Paragraphs.Count)
        if sty == "FIG":
            p.Range.InlineShapes.AddPicture(str(D / txt), False, True)
            pic = p.Range.InlineShapes(1)
            ratio = pic.Height / pic.Width
            pic.Width = 425  # ~15 cm text width
            pic.Height = 425 * ratio
            p.Style = "Normal"; p.Alignment = 1
            continue
        if sty == "SYMS":
            r = p.Range
            r.InsertFile(str(D / "stage_symbols.docx"))
            for q in list(doc.Paragraphs):
                if str(q.Range.Text).strip().startswith("Tabel 11 Daftar simbol") and not q.Range.Information(12):
                    q.Range.Delete()
                    print("[OK] removed old symbols caption")
                    break
            continue
        p.Range.Text = txt
        p = doc.Paragraphs(doc.Paragraphs.Count)
        p.Style = sty
        p.Range.Font.Name = "Times New Roman"
        p.Range.Font.Size = 12
        if sty == "Caption":
            p.Alignment = 1
            p.Range.Font.Bold = False
            p.Range.Font.Italic = False
        if sty == "Body Text":
            p.Alignment = 3
    doc.SaveAs2(str(out), FileFormat=16)
    print("[OK] stage_L paragraphs:", doc.Paragraphs.Count, "tables:", doc.Tables.Count, "pics:", doc.InlineShapes.Count)
finally:
    doc.Close(False)
