"""Write T6_v56_New_Refs.ris (from v56 Daftar Pustaka [2],[7]-[10] + ASTM A240) and T6_v56_Citation_Spots.md."""
import re
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
STAGE = Path(sys.argv[1])
OUT = Path(sys.argv[2])

RIS = """TY  - JOUR
AU  - Ojolo, J. S.
AU  - Eweina, B. A.
TI  - Predicting cashew nut cracking using hertz theory of contact stress
JO  - Journal of the Saudi Society of Agricultural Sciences
VL  - 18
IS  - 2
SP  - 157
EP  - 167
PY  - 2019
DO  - 10.1016/j.jssas.2017.04.002
ER  - 

TY  - CONF
AU  - Jansen, A. J.
AU  - Slob, P.
TI  - Human power; comfortable one-hand cranking
T2  - Proceedings of the International Conference on Engineering Design (ICED 03)
CY  - Stockholm, Sweden
PY  - 2003
DA  - 2003/08
ER  - 

TY  - STAND
TI  - Drive type fastenings without taper action; parallel keys, keyways, deep pattern
AU  - Deutsches Institut für Normung
PB  - Deutsches Institut für Normung
CY  - Berlin, Germany
PY  - 1968
M1  - DIN 6885-1
ER  - 

TY  - STAND
TI  - Adjusting rings
AU  - Deutsches Institut für Normung
PB  - Deutsches Institut für Normung
CY  - Berlin, Germany
PY  - 2019
DA  - 2019/03
M1  - DIN 705:2019-03
ER  - 

TY  - ELEC
AU  - McMaster-Carr
TI  - Dry-running mounted sleeve bearings, 20 mm shaft diameter (4393N33)
T2  - McMaster-Carr Online Catalog
UR  - https://www.mcmaster.com/bearings/id~20-03mm
Y2  - 2026/12/08
ER  - 

TY  - STAND
TI  - Standard Specification for Chromium and Chromium-Nickel Stainless Steel Plate, Sheet, and Strip for Pressure Vessels and for General Applications
AU  - ASTM International
PB  - ASTM International
CY  - West Conshohocken, PA, USA
M1  - ASTM A240/A240M
N1  - [Konfirmasi edisi/tahun ASTM A240 sebelum disisipkan — tidak tercantum di Daftar Pustaka v56]
ER  - 
"""
OUT.joinpath("T6_v56_New_Refs.ris").write_text(RIS, encoding="utf-8")

x = zipfile.ZipFile(STAGE).read("word/document.xml").decode("utf-8")
paras = []
for p in re.findall(r"<w:p[ >].*?</w:p>", x, flags=re.S):
    style = re.search(r'<w:pStyle w:val="([^"]+)"', p)
    txt = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))
    txt = txt.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    paras.append((style.group(1) if style else "", txt))
h2 = h3 = ""
n2 = 0
rows = []
for sty, t in paras:
    if sty.lower().replace(" ", "") in ("heading2",):
        n2 += 1; h2 = f"{n2}. {t}"; h3 = ""
        continue
    if sty.lower().replace(" ", "") in ("heading3",):
        h3 = t
        continue
    for m in re.finditer(r"\[INSERT CITATION: ([^\]]+)\]", t):
        ctx = t[max(0, m.start() - 110):m.start()].strip()
        rows.append((h2, h3, m.group(1), ctx))
md = ["# T6 v56 — tempat sisipan sitasi Mendeley Cite", "",
      "Setiap penanda kuning `[INSERT CITATION: …]` di §D Tugas 6 diganti dengan sitasi Mendeley Cite "
      "(jangan ketik nomor manual, BUG-06). Referensi baru ada di `T6_v56_New_Refs.ris` (impor ke Mendeley dulu).", "",
      f"Total penanda: {len(rows)}", "",
      "Catatan: Khurmi & Gupta di T6 tercatat \"1st multicolour ed.\", sedangkan v56 menulis \"14th ed.\" — samakan edisi di Mendeley. "
      "ASTM A240 tidak ada di Daftar Pustaka v56; konfirmasi edisinya sebelum disisipkan.", "",
      "| # | Subbagian D | Sub-subbagian | Referensi | Teks sebelum penanda |", "|---|---|---|---|---|"]
for i, (a, b, ref, ctx) in enumerate(rows, 1):
    md.append(f"| {i} | {a} | {b} | {ref} | …{ctx.replace('|', '/')} |")
OUT.joinpath("T6_v56_Citation_Spots.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("markers", len(rows))
