# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib>=3.8"]
# ///
"""Slice-method (metode irisan) data + SFD/BMD figures for the v56 shafts (Lampiran L.1, L.2).

Writes figL1_poros_atas.png, figL2_poros_bawah.png (300 DPI) and lampiran_text.json to <out_dir>.
All loads from Perhitungan_Umum_..._Kelompok06_1.docx §7 and §11.2 (nominal, Fp = 390,5 N).
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(sys.argv[1])
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 10})


def fmt(x: float, nd: int = 1) -> str:
    s = f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "−")


def solve(points):
    """points: list of (label, x_mm, F_N up-positive). Returns segments with V, M = a*x + b."""
    segs = []
    for k in range(len(points) - 1):
        left = points[: k + 1]
        V = sum(F for _, _, F in left)
        b = -sum(F * x for _, x, F in left)
        segs.append({
            "from": points[k][0], "to": points[k + 1][0],
            "x0": points[k][1], "x1": points[k + 1][1],
            "left": [p[0] for p in left], "V": V, "a": V, "b": b,
            "M0": V * points[k][1] + b, "M1": V * points[k + 1][1] + b,
        })
    return segs


T1 = 195.3  # as displayed in v56 §2.2 (Fp/2 rounded)
Fped = 126.0
# upper shaft, x measured from bearing A (A at -209.5 in §7)
xA, xC, xD, xB, xK = 0.0, 105.5, 313.5, 419.0, 449.5
RB = (T1 * xC + T1 * xD + Fped * xK) / xB
RA = 2 * T1 + Fped - RB
atas = [("A", xA, RA), ("C", xC, -T1), ("D", xD, -T1), ("B", xB, RB), ("K", xK, -Fped)]
# lower shaft: each sprocket pulled up 2*T1 = 390,5 N, bearings react downward
Fs = 390.5
bawah = [("A'", 0.0, -Fs), ("C'", 105.5, Fs), ("D'", 313.5, Fs), ("B'", 419.0, -Fs)]

data = {}
for key, pts, fig_name, title in (
    ("atas", atas, "figL1_poros_atas.png", "Poros atas"),
    ("bawah", bawah, "figL2_poros_bawah.png", "Poros bawah"),
):
    segs = solve(pts)
    data[key] = {"points": [{"label": l, "x": x, "F": F} for l, x, F in pts], "segments": segs}
    xs, Vs, Ms = [], [], []
    for s in segs:
        xs += [s["x0"], s["x1"]]; Vs += [s["V"], s["V"]]
        Ms += [s["M0"] / 1000, s["M1"] / 1000]
    fig, ax = plt.subplots(3, 1, figsize=(6.3, 6.0), sharex=True,
                           gridspec_kw={"height_ratios": [1, 1.3, 1.3]})
    # (a) loading
    L = pts[-1][1]
    ax[0].plot([pts[0][1], L], [0, 0], color="k", lw=4)
    for l, x, F in pts:
        dy = 1 if F > 0 else -1
        ax[0].annotate("", xy=(x, 0), xytext=(x, -dy * 0.8),
                       arrowprops=dict(arrowstyle="->", lw=1.2, color="k"))
        ax[0].text(x, -dy * 1.05, f"{l}\n{fmt(abs(F))} N", ha="center",
                   va="top" if dy > 0 else "bottom", fontsize=8)
    ax[0].set_ylim(-2.2, 2.2); ax[0].axis("off")
    ax[0].set_title(f"(a) Diagram benda bebas {title.lower()} (beban nominal)", fontsize=10)
    ax[1].step(xs, Vs, where="post", color="k"); ax[1].fill_between(xs, Vs, step="post", alpha=0.15, color="k")
    ax[1].axhline(0, color="k", lw=0.6); ax[1].set_ylabel("V (N)")
    ax[1].set_title("(b) Diagram gaya geser (SFD)", fontsize=10)
    ax[2].plot(xs, Ms, color="k"); ax[2].fill_between(xs, Ms, alpha=0.15, color="k")
    ax[2].axhline(0, color="k", lw=0.6); ax[2].set_ylabel("M (N·m)"); ax[2].set_xlabel("x dari bantalan kiri (mm)")
    ax[2].set_title("(c) Diagram momen lentur (BMD)", fontsize=10)
    for l, x, _ in pts:
        for a_ in ax[1:]:
            a_.axvline(x, color="0.6", lw=0.5, ls=":")
    fig.tight_layout()
    fig.savefig(OUT / fig_name, dpi=300)
    plt.close(fig)

(OUT / "lampiran_text.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
for k, v in data.items():
    print(k)
    for s in v["segments"]:
        print(f"  {s['from']}-{s['to']}: V={s['V']:.1f}  M={s['a']:.1f}x{s['b']:+.0f}  M0={s['M0']:.0f} M1={s['M1']:.0f}")
