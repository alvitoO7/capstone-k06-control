"""Generate PATCH_T6_v56.json (APPROVED by Muhammad Alvito in chat 2026-12-10, "Proceed (recommended)").

§A–C, §E, §F prose + Tabel 1/2/3/20 cells for the v56 sync. Validates length (<240),
no '[' in find_text, and uniqueness against snapshots/06_T6_Embodiment.txt.
Usage: python scripts/v56/make_patch_cards.py <out.json>
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SNAP = (REPO / "snapshots" / "06_T6_Embodiment.txt").read_text(encoding="utf-8")
TBD = "[TBD — Konfirmasi CAD v56 Adib]"

T = []  # (section, find, replace, italic_terms)
def t(sec, f, r, it=()):
    T.append(("replace_text", sec, f, r, list(it), None))
def c(caption, row, col, f, r, it=()):
    T.append(("replace_table_cell", f"{caption} | {row} | {col}", f, r, list(it), (caption, row, col)))

# ---------------- §A
t("A.1", "berpenggerak pedal duduk (0 VA) dengan drum feeder sinkron",
  "berpenggerak engkol tangan (0 VA) dengan drum pengumpan (Saluran Muat) sinkron")
t("A.1", "mengonversi kayuhan kaki operator (50 rpm) menjadi gaya tekan kontinu melalui V-rail 90° dan Pisau STAY/ADJS (AISI 304L) untuk menghasilkan 4,07 kg/jam (16,3 kg/4 jam)",
  "mengonversi putaran engkol tangan operator (30 rpm, rasio 1:1) menjadi gaya tekan plat penekan melalui V-Guide Adjustable dan pasangan Pisau Y (AISI 304L) untuk menghasilkan 6,83 kg/jam (27,3 kg/4 jam)",
  ["V-Guide Adjustable"])
t("A.1", "sekaligus menjamin jarak aman pasif tangan–pisau >264 mm dan mencegah",
  "sekaligus memisahkan tangan operator dari zona pisau secara pasif dan mencegah")
t("A.1", "lewat hopper dan drum feeder; (2) mentransmisikan daya kayuhan pedal lewat rantai tiga tingkat ke konveyor ganda;",
  "lewat hopper dan drum Saluran Muat; (2) mentransmisikan putaran engkol tangan lewat transmisi rantai dua tingkat ke konveyor ganda;",
  ["hopper"])
t("A.1", "(3) memusatkan kacang di V-rail 90° dan membelah cangkang lewat Pisau STAY/ADJS; (4) mengembalikan bukaan Pisau ADJS dengan pegas ganda;",
  "(3) memusatkan kacang di V-Guide Adjustable dan membelah cangkang lewat pasangan Pisau Y; (4) menyesuaikan bukaan V-Guide terhadap ukuran kacang dengan pegas ganda;",
  ["V-Guide Adjustable"])
t("A.2 Sub-sistem 1", "(BJ 37) dengan tinggi kaki 800 mm serta basis kaki pedal depan y ≥ 550 mm dari garis tengah agar aman terhadap guling.",
  "(Fe 360 / BJ 37) berdimensi luar 400 × 300 × 900 mm yang dapat dibaut ke lantai atau landasan agar aman terhadap guling.")
t("A.2 Sub-sistem 1", "konveyor rantai, dan V-rail 90° terhadap zona pisau",
  "konveyor rantai, dan V-Guide Adjustable terhadap zona pisau", ["V-Guide Adjustable"])
t("A.2 Sub-sistem 2", "sekaligus bertindak sebagai pelindung geometris yang menjamin jarak tangan–pisau >264 mm (melampaui batas DRO ≥150 mm).",
  "sekaligus bertindak sebagai pelindung geometris yang memisahkan tangan operator dari zona pisau (target DRO ≥ 150 mm).")
t("A.2 Sub-sistem 2", "drum feeder dua kantong berpenggerak rantai ANSI 25 (21T–37T, 8,93 rpm), serta V-rail 90° dan rel pegas dalam.",
  "drum Saluran Muat Ø100 × 50 mm satu kantong berpenggerak rantai ANSI 40 (RS40, 16T–16T, 38 mata, 30 rpm), serta V-Guide Adjustable berpegas ganda.",
  ["V-Guide Adjustable"])
t("A.2 Sub-sistem 3", "Sistem Penggerak Pedal & Konveyor Rantai mengonversi kayuhan duduk 50 rpm (0 VA) menjadi gerak tekan kontinu",
  "Sistem Penggerak Engkol Tangan & Konveyor Rantai mengonversi putaran engkol tangan 30 rpm (0 VA) menjadi gerak tekan kontinu")
t("A.2 Sub-sistem 3", "Komponennya meliputi crank arm 30×10×170 mm, rantai ANSI 40 (17T–54T), konveyor ganda ANSI 50 (21T–21T, 87,46 mm/s) berisi 4 press plate AISI 304L (4×25 mm) di atas chain guide UHMW-PE.",
  "Komponennya meliputi lengan engkol (crank arm) R = 165 mm pada poros atas (rasio 1:1) dan konveyor ganda ANSI 50 (2 × 84 mata, 21T–21T, 0,167 m/s) berisi 4 plat penekan AISI 304L 192 × 25 × 4 mm.",
  ["crank arm"])
t("A.2 Sub-sistem 3", "Daya ditopang poros 45C8 (Ø25 mm bawah, Ø20 mm atas/pedal) dan bantalan UCP205/UCP204, menghasilkan gaya tekan aman pada beban nominal 390,5 N hingga maksimum 830 N dengan gaya kaki 81,2–166,1 N.",
  "Daya ditopang tiga poros Ø20 mm AISI 1045 / S45C, 6 bantalan 4393N33 (ekuivalen lokal KP004), 6 collar DIN 705 A 20, dan 7 pasak 6 × 6 × 22 mm; gaya tekan 390,5 N dicapai dengan gaya engkol puncak 126,0 N.")
t("A.2 Sub-sistem 4", "terdiri dari pasangan Pisau STAY dan Pisau ADJS berhadapan berbahan AISI 304L dengan dua pegas sejajar SWG 10 stainless steel (k = 42,29 N/mm) pada V-rail 90°.",
  "terdiri dari pasangan Pisau Y berhadapan dari plat strip AISI 304L 4 × 50 mm, dipadukan dengan V-Guide Adjustable yang ditopang dua pegas tekan (OD 23–25 mm, L 38–50 mm).",
  ["V-Guide Adjustable"])
t("A.2 Sub-sistem 4", "Konfigurasi Pisau STAY dan Pisau ADJS berpegas ganda memungkinkan penetrasi serentak",
  "Konfigurasi pasangan Pisau Y dengan V-Guide berpegas ganda memungkinkan penetrasi serentak")
t("A.3", "(pedal → ANSI 40 → konveyor ANSI 50 & drum feeder ANSI 25 → Pisau STAY/ADJS → chute gravitasi)",
  "(engkol tangan → poros atas → konveyor ANSI 50 & drum Saluran Muat via ANSI 40 → Pisau Y → chute gravitasi)", ["chute"])
t("A.3", "Posisi V-rail 90° dan lintasan press plate harus selaras secara geometris dengan celah Pisau STAY/ADJS.",
  "Posisi V-Guide Adjustable dan lintasan plat penekan harus selaras secara geometris dengan celah pasangan Pisau Y.",
  ["V-Guide Adjustable"])
t("A.3", "Rasio reduksi rantai ANSI 40 (17T–54T) dan ANSI 50 harus mencukupi beban nominal 390,5 N hingga maksimum 830 N agar gaya injak tetap ergonomis dan kapasitas 16,3 kg/4 jam terjaga.",
  "Engkol R = 165 mm dan sprocket utama 21T (rp = 53,26 mm) memberi keuntungan mekanis 3,10, sehingga gaya fraktur 390,5 N cukup dilawan gaya engkol puncak 126,0 N dan kapasitas 27,3 kg/4 jam terjaga.")
t("A.3", "Dua pegas SWG 10 pada Pisau ADJS (k = 42,29 N/mm) mengembalikan bukaan pisau antar-plat (21,49 plat/menit) tanpa menimbulkan tegangan berlebih.",
  "Dua pegas tekan pada V-Guide Adjustable mengembalikan bukaan pemandu antar-plat (30 plat/menit pada 30 rpm) tanpa menimbulkan tegangan berlebih.",
  ["V-Guide Adjustable"])
t("A.5", "untuk menjamin jarak geometris tangan–pisau >264 mm sehingga",
  "untuk memisahkan tangan dari pisau secara geometris (target DRO ≥ 150 mm) sehingga")
t("A.5", "Konsep A (Model v3) memakai transmisi rantai-sproket standar ANSI 40/50/25 berpenggerak pedal duduk (0 VA)",
  "Konsep A (Model CAD v56) memakai transmisi rantai-sproket standar ANSI 50/40 berpenggerak engkol tangan (0 VA)")
t("A.5", "V-guide (V-rail 90°, Sub-sistem 2) memposisikan",
  "V-Guide Adjustable (Sub-sistem 2) memposisikan", ["V-Guide Adjustable"])
t("A.5", "Orientasi ini menjaga beban nominal 390,5 N (diuji hingga batas atas kukus 830 N) sehingga gaya injak pedal duduk tetap ringan (81,2 N nominal) dalam operasi 4 jam.",
  "Orientasi ini menjaga gaya fraktur pada 390,5 N sehingga gaya engkol puncak hanya 126,0 N dan bekerja sesaat (0,022 s per putaran) dalam operasi 4 jam.")
t("A.5", "melalui drum feeder sinkron (1 kacang/plat), didorong kontinu oleh 4 press plate melewati Pisau STAY/ADJS (16,3 kg/4 jam)",
  "melalui drum Saluran Muat sinkron (1 kacang/plat), didorong kontinu oleh 4 plat penekan melewati pasangan Pisau Y (27,3 kg/4 jam)")
# ---------------- §B
t("B.1", "(operator di depan pedal, jarak tangan–pisau >264 mm melalui hopper dan drum feeder)",
  "(operator di sisi engkol, tangan terpisah dari pisau melalui hopper dan drum Saluran Muat)", ["hopper"])
t("B.1", "Di bagian bawah-depan terdapat pedal duduk dan crank arm (30×10×170 mm) pada basis kaki rangka y ≥ 550 mm yang digerakkan operator pada 50 rpm menuju rantai reduksi ANSI 40 (17T–54T).",
  "Di sisi kanan poros atas terpasang lengan engkol tangan (crank arm, R = 165 mm, plat 10 × 33 × 300 mm) pada ujung persegi 14 × 14 mm yang diputar operator pada 30 rpm dengan rasio langsung 1:1.",
  ["crank arm"])
t("B.1", "Pada badan tengah rangka terpasang poros bawah (Ø25 mm, UCP205) dan poros atas (Ø20 mm, UCP204) yang menggerakkan konveyor rantai ganda horizontal ANSI 50 (21T–21T) dengan 4 press plate di atas chain guide UHMW-PE.",
  "Pada rangka terpasang poros atas dan poros bawah Ø20 mm (jarak sumbu 500 mm, bantalan 4393N33 / KP004) yang menggerakkan konveyor rantai ganda vertikal ANSI 50 (21T–21T, 2 × 84 mata) dengan 4 plat penekan.")
t("B.1", "Di hulu atas konveyor terpasang hopper corong AISI 304L (tinggi 172 mm) dan drum feeder dua kantong (Ø92 mm, ANSI 25 21T–37T, 8,93 rpm) berjarak >264 mm dari zona pisau.",
  "Di bagian atas terpasang hopper AISI 304L (bibir hopper ±1.110 mm dari lantai) dan drum Saluran Muat satu kantong (Ø100 × 50 mm) pada poros pendek 450 mm, diputar rantai ANSI 40 (16T–16T, 30 rpm).",
  ["hopper"])
t("B.1", "Di sepanjang lintasan konveyor terpasang V-rail 90° dan rel pegas dalam (AISI 304L) yang menstabilkan",
  "Di sepanjang lintasan konveyor terpasang V-Guide Adjustable (AISI 304L) yang menstabilkan", ["V-Guide Adjustable"])
t("B.1", "Pada zona pembelahan (panjang efektif 130 mm) terpasang Pisau STAY tetap dan Pisau ADJS berpegas ganda (2× SWG 10 SS, k = 42,29 N/mm) yang membelah cangkang saat press plate melintas.",
  "Pada zona pembelahan terpasang pasangan Pisau Y (plat strip AISI 304L 4 × 50 mm) yang membelah cangkang saat plat penekan melintas.")
t("B.1", "Seluruh sub-sistem ditopang rangka baja hollow SHS 30×30×2 mm (tinggi kaki 800 mm, massa total alat 39,7 kg).",
  "Seluruh sub-sistem ditopang rangka baja hollow SHS 30×30×2 mm (dimensi luar 400 × 300 × 900 mm, perkiraan massa total alat 33,9 kg).",
  ["hollow"])
t("B.4", "Empat press plate pada konveyor rantai ganda ANSI 50 bergerak horizontal (87,46 mm/s) mendorong kacang dari drum feeder melewati V-rail 90° menuju Pisau STAY/ADJS.",
  "Empat plat penekan pada konveyor rantai ganda ANSI 50 bergerak vertikal ke bawah (0,167 m/s) mendorong kacang dari drum Saluran Muat melewati V-Guide Adjustable menuju pasangan Pisau Y.",
  ["V-Guide Adjustable"])
t("B.4", "Operator duduk di depan basis pedal (y ≥ 550 mm) mengayuh pada 50 rpm (gaya injak 81,2 N nominal / 166,1 N maks.) sambil mengisi hopper dari satu posisi tanpa berpindah.",
  "Operator berdiri atau semi-duduk di sisi engkol dan memutar engkol tangan pada 30 rpm (gaya engkol puncak 126,0 N selama 0,022 s per putaran) sambil mengisi hopper dari satu posisi tanpa berpindah.",
  ["hopper"])
t("B.4", "Jarak horizontal dari tepi rangka ke titik optimal duduk operator sekitar 300–400 mm, sesuai zona kerja nyaman untuk posisi duduk.",
  "Sumbu engkol berada ±689 mm dari lantai dengan lintasan pegangan 524–854 mm, sesuai zona kerja tangan untuk posisi berdiri atau semi-duduk.")
t("B.4", "Komponen kontak pangan (Pisau STAY/ADJS, V-rail 90°, press plate, hopper, drum feeder, chute)",
  "Komponen kontak pangan (pasangan Pisau Y, V-Guide Adjustable, plat penekan, hopper, drum Saluran Muat, chute)",
  ["V-Guide Adjustable", "hopper", "chute"])
t("B.4", "penyetelan tegangan rantai ANSI 40/50/25", "penyetelan tegangan rantai ANSI 50/40")
t("B.4", "Pisau STAY/ADJS dan pegas SWG 10 dapat dilepas", "Pasangan Pisau Y dan pegas V-Guide dapat dilepas")
t("B.4", "Jarak tangan operator ke zona pisau aktif dijamin secara geometris >264 mm melalui tinggi hopper (172 mm) dan drum feeder (Ø92 mm), melampaui batas DRO ≥150 mm.",
  "Tangan operator dipisahkan dari zona pisau aktif secara geometris oleh hopper dan drum Saluran Muat (target DRO ≥ 150 mm; nilai CAD v56 dikonfirmasi pada Tabel 1).",
  ["hopper"])
t("B.4", "rantai berhenti seketika saat kayuhan dihentikan", "rantai berhenti seketika saat putaran engkol dihentikan")
t("B.6", "konveyor rantai berpenggerak pedal duduk 0 VA dengan transmisi standar ANSI 40/50/25, hopper dan drum feeder yang menjamin jarak aman >264 mm by design",
  "konveyor rantai berpenggerak engkol tangan 0 VA dengan transmisi standar ANSI 50/40, hopper dan drum Saluran Muat yang memisahkan tangan dari pisau by design",
  ["hopper", "by design"])
t("B.6", "pasangan Pisau STAY/ADJS berpegas ganda dengan V-rail 90° (WKR ≥70%, 16,3 kg/4 jam)",
  "pasangan Pisau Y dengan V-Guide Adjustable berpegas ganda (target WKR ≥70%, 27,3 kg/4 jam)",
  ["V-Guide Adjustable"])
# ---------------- §C
t("C", "Sementara itu, polimer rekayasa UHMW-PE (ASTM D4020, ρ ≈ 0,93–0,94 g/cm³) digunakan pada rel pemandu rantai karena bobotnya ringan, koefisien gesek rendah, dan tahan aus tanpa pelumasan berlebih.",
  "Model CAD v56 tidak lagi memakai pemandu rantai UHMW-PE maupun karet peredam. Total RAB material dan komponen sesuai Tabel 3 adalah Rp 5.487.240, di bawah pagu anggaran Rp 5.500.000 pada Tugas 1.")

# ---------------- Tabel 1 (Dimensi Envelope)
T1C = "Tabel 1 Dimensi Envelope"
c(T1C, "Panjang total (termasuk basis pedal)", "Keterangan", "Basis depan pedal y ≥ 550 mm dari garis tengah",
  "Rangka 400 mm + proyeksi engkol kanan; batas DRO ≤ 800 mm")
c(T1C, "Panjang total (termasuk basis pedal)", "Nilai Awal", "TBD — Konfirmasi CAD v3.1 Adib", "TBD — Konfirmasi CAD v56 Adib")
c(T1C, "Panjang total (termasuk basis pedal)", "Parameter", "Panjang total (termasuk basis pedal)", "Panjang total (termasuk engkol)")
c(T1C, "Lebar total", "Keterangan", "Konfirmasi lebar rangka + chute output", "Lebar rangka; memenuhi batas DRO ≤ 600 mm")
c(T1C, "Tinggi total (kaki + drum + hopper)", "Keterangan", "Kaki 800 mm + drum Ø92 mm + hopper 172 mm (cek ≤100 cm DRO)",
  "Rangka ≤ 1.000 mm; bibir hopper +110 mm di atas batas DRO (opsi pangkas hopper)", ["hopper"])
c(T1C, "Tinggi total (kaki + drum + hopper)", "Parameter", "Tinggi total (kaki + drum + hopper)", "Tinggi total (rangka / bibir hopper)", ["hopper"])
c(T1C, "Massa total alat", "Nilai Awal", "39,7 kg", "±33,9 kg")
c(T1C, "Massa total alat", "Keterangan", "Dari CAD Model v3 (≤60 kg DRO)", "Perkiraan analitis v56 (≤60 kg DRO); konfirmasi Inspect Properties CAD")
c(T1C, "Jarak aman tangan–pisau", "Keterangan", "Melalui hopper & drum feeder (≥150 mm DRO)",
  "Melalui hopper & drum Saluran Muat (≥150 mm DRO)", ["hopper"])
c(T1C, "Kecepatan konveyor utama", "Nilai Awal", "87,46 mm/s", "0,167 m/s")
c(T1C, "Kecepatan konveyor utama", "Keterangan", "Konveyor rantai ganda ANSI 50 (21,49 plat/menit)",
  "Konveyor rantai ganda ANSI 50 pada 30 rpm (30 plat/menit)")
# ---------------- Tabel 2
T2C = "Tabel 2 Dimensi Sub-Sistem / Komponen"
c(T2C, "Rangka utama (SHS 30×30×2 mm)", "Dimensi Awal", "Tinggi kaki 800 mm; jarak sumbu poros utama 420 mm; basis pedal y ≥ 550 mm",
  "Dimensi luar 400 × 300 × 900 mm; jarak sumbu poros atas–bawah 500 mm; Fe 360 / BJ 37")
c(T2C, "Lengan engkol pedal (Crank arm)", "Dimensi Awal", "30 × 10 × 170 mm (kayuhan duduk 50 rpm)",
  "R = 165 mm; plat 10 × 33 × 300 mm; ujung persegi 14 × 14 mm; gagang Ø20 mm (30 rpm)")
c(T2C, "Lengan engkol pedal (Crank arm)", "Sub-sistem / Komponen", "Lengan engkol pedal (Crank arm)", "Lengan engkol tangan (Crank arm)", ["Crank arm"])
c(T2C, "Transmisi rantai 3 tingkat", "Dimensi Awal", "ANSI 40 (17T–54T, 94 mata), 2× ANSI 50 (21T–21T, 74 mata), ANSI 25 (21T–37T, 72 mata)",
  "2× ANSI 50-1 (21T–21T, 84 mata/untai, x = 500 mm); ANSI 40-1 (16T–16T, 38 mata, x = 139,7 mm)")
c(T2C, "Transmisi rantai 3 tingkat", "Sub-sistem / Komponen", "Transmisi rantai 3 tingkat", "Transmisi rantai 2 tingkat")
c(T2C, "Poros transmisi & bantalan", "Dimensi Awal", "Poros bawah Ø25 mm (UCP205); poros atas & pedal Ø20 mm (UCP204)",
  "3 poros Ø20 mm AISI 1045 (500, 500, 450 mm); 6× bantalan 4393N33 / KP004 (baut M8); 7× pasak 6 × 6 × 22 mm")
c(T2C, "Press plate (4 unit)", "Dimensi Awal", "4 × 25 mm (revisi CAD v3.1 dari 4 × 20 mm, AISI 304L)",
  "192 × 25 × 4 mm AISI 304L (σ = 41,5 MPa; ny = 4,10)")
c(T2C, "Pengumpan (Hopper & Drum feeder)", "Dimensi Awal", "Drum Ø92 mm (2 kantong, 8,93 rpm); tinggi hopper 172 mm",
  "Drum Ø100 × 50 mm (1 kantong, 30 rpm); hopper, V-Guide, dan chute plat SS304 1 mm", ["hopper", "chute"])
c(T2C, "Pengumpan (Hopper & Drum feeder)", "Sub-sistem / Komponen", "Pengumpan (Hopper & Drum feeder)", "Pengumpan (Hopper & Drum Saluran Muat)", ["Hopper"])
c(T2C, "Zona pisau & pemandu", "Dimensi Awal", "Panjang pisau efektif 130 mm; V-rail 90°; 2× pegas SWG 10 SS (k = 42,29 N/mm)",
  "2× Pisau Y (plat strip AISI 304L 4 × 50 mm); V-Guide Adjustable dengan 2 pegas tekan (CAD OD 23 L 38 mm; beli OD 25 L 50 mm)",
  ["V-Guide Adjustable"])
c(T2C, "Pemandu rantai (Chain guide)", "Dimensi Awal", "Profil UHMW-PE sepanjang zona tekan 130 mm",
  "6× collar DIN 705 A 20 (Ø20 × Ø32 × 14 mm); baut M5/M6/M8 dan set screw M6 ISO 4026", ["set screw"])
c(T2C, "Pemandu rantai (Chain guide)", "Sub-sistem / Komponen", "Pemandu rantai (Chain guide)", "Pengunci aksial & pengencang")
# ---------------- Tabel 3 (12 rows; row header = No)
T3C = "Tabel 3 Kandidat Material Awal"
ROWS3 = {
  "1": ("Rangka utama (besi hollow)", "Baja Struktural BJ 37", "SHS 30×30×2 mm (kaki 800 mm, basis y ≥ 550 mm)", "Rp 160.000/batang", None,
        "Rangka utama (besi hollow)", "Baja Struktural Fe 360 / BJ 37", "SHS 30×30×2 mm × 6 m (rangka 400×300×900 mm, ±8,92 m)", "Rp 150.500/batang (2 batang)", None),
  "2": ("Lengan engkol & pedal (crank arm)", "Baja Struktural BJ 37", "Pelat 30×10×170 mm & pedal duduk", "[Konfirmasi RAB v3]", None,
        "Lengan engkol tangan (crank arm)", "Baja Karbon S45C", "Plat 10×33×300 mm (R = 165 mm) + gagang Ø20 mm dari sisa poros", "Rp 30.000/potong", None),
  "3": ("Pisau STAY & Pisau ADJS", "Baja Tahan Karat AISI 304L", "Custom pelat AISI 304L (zona 130 mm)", "[Konfirmasi RAB v3]", None,
        "Pisau Y (2 unit)", None, "Plat strip SS304 4×50×500 mm", "Rp 160.000/batang", None),
  "4": ("Press plate (4 unit)", "Baja Tahan Karat AISI 304L", "4×25 mm AISI 304L anil (revisi CAD v3.1)", "[Konfirmasi RAB v3]", None,
        "Plat penekan (4 unit)", None, "Plat strip 4×25×1000 mm (dipotong 4× 192×25×4 mm)", "Rp 185.000/batang", None),
  "5": ("V-rail 90° & rel pegas dalam", "Baja Tahan Karat AISI 304L", "Pelat AISI 304L + 2 pegas rel (stopper δ ≤ 9,1 mm)", "[Konfirmasi RAB v3]", None,
        "Hopper, drum Saluran Muat, V-Guide & chute", None, "Plat SS304 1 mm, lembar 1220×2440 mm", "Rp 1.485.000/lembar", None),
  "6": ("Hopper & drum feeder (2 kantong)", "Baja Tahan Karat AISI 304L", "Hopper 172 mm & drum Ø92 mm AISI 304L", "[Konfirmasi RAB v3]", "Langsung",
        "Poros atas, bawah & drum (3 unit)", "Baja Karbon AISI 1045 / S45C bersertifikat", "As Ø20 mm × 6 m (terpakai 1.450 mm)", "Rp 374.400/batang", "Tidak langsung"),
  "7": ("Chute output", "Baja Tahan Karat AISI 304L", "Plat 304L 1 mm", "Rp 367.000/lembar", "Langsung",
        "Rantai konveyor ANSI 50 & attachment K1", "Baja Karbon Standar", "RS50-1 10 ft (2×84 mata) + 8 connecting link K1", "Rp 489.000/roll; K1 Rp 26.000/buah", "Tidak langsung"),
  "8": ("Pegas Pisau ADJS (2 unit)", "Kawat Pegas Stainless Steel (SWG 10)", "SWG 10 SS, k = 42,29 N/mm (2× paralel)", "[Konfirmasi RAB v3]", None,
        "Rantai drum ANSI 40 & sproket RS40 16T", "Baja Karbon Standar", "RS40-1 10 ft (38 mata) + 2 sproket 16T", "Rp 320.000/roll; sproket Rp 34.000/buah", None),
  "9": ("Poros utama & poros pedal", "Baja Karbon 45C8 (≈ AISI 1045)", "Ø25 mm bawah (revisi CAD v3.1), Ø20 mm atas & pedal", "[Konfirmasi RAB v3]", None,
        "Sproket utama ANSI 50 21T (4 unit)", "Baja Karbon Standar", "RS50-1 21T, bore Ø20 mm + alur pasak 6 mm", "Rp 89.570/buah", None),
  "10": ("Sproket, rantai ANSI 40/50/25 & bantalan UCP", "Baja Karbon Standar (dilindungi dari cipratan CNSL)", "ANSI 40/50/25 + UCP205 (bawah) & UCP204 (atas/pedal)", "[Konfirmasi RAB v3]", None,
        "Bantalan Ø20 mm (6) & shaft collar (6)", "Paduan logam & baja standar", "KP004 Ø20 mm (ek. 4393N33) + collar DIN 705 A 20", "Rp 34.000/buah; collar Rp 70.000/buah", None),
  "11": ("Chain guide & baut pengencang", "UHMW-PE + Baut Stainless / Baja Karbon", "Chain guide UHMW-PE 130 mm + pasak 10×8/8×7 & baut standar", "[Konfirmasi RAB v3]", None,
        "Pasak 6×6×22 mm (7) & pegas V-Guide (2)", "Baja pasak DIN 6885 & baja pegas", "Spi 6×6×300 mm + pegas kawat Ø4 mm OD 25 L 50 mm", "Rp 60.000/batang; pegas Rp 57.000/buah", None),
  "12": ("Karet peredam (rubber damper)", "Karet Sintetis (beli jadi)", "Damper standar", "Rp 25.000/buah", "Tidak langsung",
        "Fastener M5/M6/M8, set screw & bahan las", "SS304 / baja; elektroda NSN-308 & RD-260", "Baut, mur, ring, set screw sesuai BOM 3D; kawat las, dempul, amplas", "Fastener Rp 119.060; las & finishing Rp 488.500 (total)", "Sebagian langsung"),
}
COLS3 = ["Komponen", "Kandidat Material", "Spesifikasi (dari RAB)", "Harga Satuan", "Paparan CNSL"]
for no, v in ROWS3.items():
    old, new = v[:5], v[5:]
    for col, o, n in zip(COLS3, old, new):
        if n is None or o is None or o == n:
            continue
        c(T3C, no, col, o, n, [w for w in ("hollow", "crank arm", "chute", "attachment", "connecting link", "shaft collar", "set screw") if w in n])
# ---------------- §E + Tabel 20
t("E", "Berdasarkan model CAD v3 dan hasil perhitungan umum pada bagian D", "Berdasarkan model CAD v56 dan hasil perhitungan umum pada bagian D")
T20 = "Evaluasi pemenuhan DRO pada desain awal"
for row, col, o, n in [
    ("1", "Status", "Memenuhi", "Prediksi; uji prototipe"),
    ("1", "Hasil Model v3", "V-rail 90° + Pisau STAY/ADJS (orientasi D)", "V-Guide Adjustable + pasangan Pisau Y (orientasi D)"),
    ("2", "Hasil Model v3", "4,07 kg/jam (16,3 kg/4 jam)", "6,83 kg/jam (27,3 kg/4 jam)"),
    ("2", "Status", "Melampaui (>2×)", "Melampaui (3,4×)"),
    ("3", "Hasil Model v3", "> 264 mm (hopper 172 mm + drum Ø92 mm)", TBD + " (hopper + drum Saluran Muat)"),
    ("3", "Status", "Memenuhi", "Perlu Verifikasi CAD"),
    ("4", "Hasil Model v3", "0 VA (kayuhan duduk 50 rpm; 32,8 W rata-rata)", "0 VA (engkol tangan 30 rpm; 0,363 W rata-rata, 65,3 W puncak)"),
    ("5", "Hasil Model v3", "AISI 304L (pisau, press plate, V-rail, hopper, chute)", "AISI 304L (Pisau Y, plat penekan, V-Guide, hopper, drum, chute)"),
    ("6", "Hasil Model v3", "39,7 kg (CAD Model v3)", "±33,9 kg (perkiraan analitis v56)"),
    ("7", "Hasil Model v3", "Kayuh duduk 50 rpm; gaya kaki 81,2 N nominal", "Sumbu engkol 689 mm, pegangan 524–854 mm; bibir hopper ±1.110 mm"),
    ("7", "Status", "Memenuhi", "Memenuhi sebagian (hopper)"),
    ("8", "Hasil Model v3", "Kaki 800 mm, basis y ≥ 550 mm; cek tinggi total CAD v3.1", "Rangka 400 × 300 × 900 mm; bibir hopper ±1.110 mm"),
    ("8", "Status", "Perlu Verifikasi CAD", "Memenuhi sebagian (hopper +110 mm)"),
]:
    # header text is renamed by the card above, so cell cards run first (ordering handled in apply)
    c(T20, row, col, o, n, [w for w in ("V-Guide Adjustable", "hopper", "chute") if w in n])
t("E Tabel 20 header", "Hasil Model v3", "Hasil Model CAD v56")
t("E", "Hasil evaluasi menunjukkan seluruh parameter kinerja, daya, keselamatan pasif, material kontak, dan massa telah memenuhi atau melampaui DRO.",
  "Hasil evaluasi menunjukkan parameter kapasitas, daya, material kontak, dan massa telah memenuhi atau melampaui DRO, sedangkan jarak tangan–pisau dan tinggi bibir hopper masih perlu dikonfirmasi pada CAD v56.",
  ["hopper"])
t("E", "terdapat empat penyesuaian geometris wajib dari Tabel 19 untuk diterapkan pada pembaruan CAD v3.1, yaitu:",
  "terdapat empat penyesuaian wajib dari Tabel 13, yaitu:")
t("E", "(1) pembesaran diameter poros bawah dari Ø20 mm menjadi Ø25 mm beserta bantalan UCP205 dan pasak 10 × 8 mm;",
  "(1) penetapan material ketiga poros Ø20 mm AISI 1045 / S45C bersertifikat (wajib untuk poros bawah, n = 1,50);")
t("E", "(2) penebalan plat penekan (press plate) dari 4 × 20 mm menjadi 4 × 25 mm AISI 304L anil (atau alternatif AISI 304L cold-rolled 4 × 20 mm);",
  "(2) pengaturan fase engkol agar cangkang retak pada θ = 0°–30° (n ≥ 7,98) atau pembautan kaki rangka ke lantai, karena pada fase bebas n minimum 0,45;")
t("E", "(3) penambahan stopper pembatas defleksi pegas rel dalam maksimum ±9,1 mm; serta",
  "(3) pemindahan collar kanan poros atas ke sisi dalam bantalan B; serta")
t("E", "(4) perpanjangan landasan kaki pedal depan hingga y ≥ 550 mm dari garis tengah alat beserta pemeriksaan tinggi total (kaki + drum + hopper) agar tetap berada dalam batas ≤ 100 cm.",
  "(4) penggantian massa perkiraan, posisi bantalan, dan data bantalan KP004 dengan data CAD dan katalog, termasuk opsi memangkas hopper 110 mm agar tinggi total ≤ 100 cm.",
  ["hopper"])
t("E", "bergantung pada kestabilan ritme kayuhan operator di sekitar 50 rpm serta keteraturan pengumpanan satu butir kacang per kantong drum feeder",
  "bergantung pada kestabilan ritme putaran engkol operator di sekitar 30 rpm serta keteraturan pengumpanan satu butir kacang per putaran drum Saluran Muat")
t("E", "transmisi rantai tiga tingkat memerlukan", "transmisi rantai dua tingkat memerlukan")
t("E", "berbasis pemusatan V-rail 90° dan bukaan pegas Pisau ADJS", "berbasis pemusatan V-Guide Adjustable berpegas dan pasangan Pisau Y",
  ["V-Guide Adjustable"])
# ---------------- §F
t("F", "mesin pengupas kacang mete konveyor rantai berpenggerak pedal (Model v3) menghasilkan",
  "mesin pengupas kacang mete konveyor rantai berpenggerak engkol tangan (Model CAD v56) menghasilkan")
t("F", "dengan kapasitas aktual 16,3 kg/4 jam, jarak aman pasif tangan–pisau > 264 mm, massa 39,7 kg, dan seluruh zona kontak pangan berbahan Stainless Steel AISI 304L.",
  "dengan kapasitas efektif 6,83 kg/jam (27,3 kg/4 jam pada 30 rpm), daya rata-rata 0,363 W, perkiraan massa 33,9 kg, zona kontak pangan AISI 304L, dan RAB Rp 5.487.240.")
t("F", "setelah empat penyesuaian dimensi pada CAD v3.1 diterapkan.",
  "setelah empat penyesuaian pada bagian E diterapkan, terutama material poros AISI 1045 bersertifikat dan pengaturan fase engkol atau angkur rangka.")

# ---------------- preserve teammate edits (Lenovo loq, 2026-12-10 01:22 WIB): "V-rail 90°" -> "V-guide",
# A.1 "kayuhan tangan", Sub-sistem 1 "tinggi kaki 900 mm", Sub-sistem 2 "drum feeder 1 kantong".
# Adopt their terms (V-guide, drum feeder) and only add v56 data to sentences they already edited.
DROP = (
    "(BJ 37) dengan tinggi kaki 800 mm serta basis kaki pedal depan",
    "konveyor rantai, dan V-rail 90° terhadap zona pisau",
    "sekaligus bertindak sebagai pelindung geometris yang menjamin jarak tangan–pisau >264 mm",
)
REWRITE = {
    "mengonversi kayuhan kaki operator (50 rpm)": (
        "mengonversi kayuhan tangan menjadi gaya tekan kontinu melalui V-guide dan Pisau STAY/ADJS (AISI 304L) untuk menghasilkan 4,07 kg/jam (16,3 kg/4 jam)",
        "mengonversi kayuhan tangan (engkol 30 rpm, rasio 1:1) menjadi gaya tekan kontinu melalui V-guide dan pasangan Pisau Y (AISI 304L) untuk menghasilkan 6,83 kg/jam (27,3 kg/4 jam)"),
    "drum feeder dua kantong berpenggerak rantai ANSI 25": (
        "drum feeder 1 kantong berpenggerak rantai, serta V-guide dan rel pegas dalam.",
        "drum feeder 1 kantong (Ø100 × 50 mm) berpenggerak rantai ANSI 40 (16T–16T, 30 rpm), serta V-guide dan rel pegas dalam."),
}
T2 = []
for op, sec, f, r, it, cell in T:
    if any(f.startswith(d) for d in DROP):
        continue
    hit = next((v for k, v in REWRITE.items() if f.startswith(k)), None)
    if hit:
        f, r = hit
    f = f.replace("V-rail 90°", "V-guide")
    r = (r.replace("V-Guide Adjustable", "V-guide").replace("drum pengumpan (Saluran Muat)", "drum feeder")
          .replace("Drum Saluran Muat", "Drum feeder").replace("drum Saluran Muat", "drum feeder")
          .replace("V-Guide", "V-guide")
          .replace("mentransmisikan putaran engkol tangan", "mentransmisikan kayuhan tangan (engkol)"))
    it = [x for x in it if x != "V-Guide Adjustable"]
    if f == r:
        continue
    if f == "V-guide (V-guide, Sub-sistem 2) memposisikan":  # BUG-08: do not start on the term
        f, r = "(V-guide, Sub-sistem 2) memposisikan", "(Sub-sistem 2) memposisikan"
    T2.append((op, sec, f, r, it, cell))
T = T2
# cells holding "[Konfirmasi RAB v3]" placeholders cannot pass the drain's bracket guard -> separate tracked COM step
MANUAL = [x for x in T if x[0] == "replace_table_cell" and ("[" in x[2] or "]" in x[2])]
T = [x for x in T if x not in MANUAL]
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text(json.dumps([{"caption": m[5][0], "row": m[5][1], "col": m[5][2], "find": m[2],
                                              "replace": m[3]} for m in MANUAL], ensure_ascii=False, indent=1), encoding="utf-8")

# ---------------- build + validate
sys.stdout.reconfigure(encoding="utf-8")
cards, errs = [], []
for k, (op, sec, f, r, it, cell) in enumerate(T, 1):
    cid = f"T6v56-{k:03d}"
    if len(f) >= 240 or len(r) >= 240:
        errs.append(f"{cid} len find={len(f)} repl={len(r)} :: {f[:50]}")
    if op == "replace_text":
        if "[" in f or "]" in f:
            errs.append(f"{cid} bracket in find")
        n = SNAP.count(f)
        if n != 1:
            errs.append(f"{cid} snapshot count={n} :: {f[:70]}")
    else:
        if f not in SNAP:
            errs.append(f"{cid} cell text not in snapshot :: {f[:70]}")
    for w in it:
        if w not in r:
            errs.append(f"{cid} italic {w!r} not in replace")
    card = {"card_id": cid, "section": sec, "operation": op, "find_text": f, "replace_text": r,
            "italic_terms": it, "reason": "v56 sync (ASSEMBLY.f3z v56 + Perhitungan_Umum_Kelompok06_1 + RAB Rp 5.487.240)",
            "status": "APPROVED", "approved_by": "Muhammad Alvito"}
    if cell:
        card.update({"table_caption": cell[0], "row_header": cell[1], "col_header": cell[2], "match_case": True})
    cards.append(card)

out = {"schema_version": "3.4-json", "queue_type": "docx_patch",
       "target_doc": "Kelompok 06_Nahlayla Punta_Tugas 6.docx", "canonical_stem": "06_T6_Embodiment",
       "created_by": "Claude Code", "created_at": "2026-12-10T00:30:00+07:00", "cards": cards}
print(f"{len(cards)} cards; {len(errs)} errors")
for e in errs:
    print("  ", e)
if not errs:
    Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written", sys.argv[1])
