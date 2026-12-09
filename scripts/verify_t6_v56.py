"""Independent recomputation of the v56 T6 calculations (read-only, no Word I/O).

Source: Revision Input/Perhitungan_Umum_Alat_Pengupas_Mete_Kelompok06_1.docx (73 eqs)
plus audit corrections B-01..B-04 (Capstone_K06_Audit_Perhitungan_dan_Buku_Acuan_T6_ID.md).
Run: uv run --offline scripts/verify_t6_v56.py
"""
import math

out = []
def row(eq, name, val, ref=None, fmt="{:.4g}"):
    s = fmt.format(val)
    flag = ""
    if ref is not None:
        rel = abs(val - ref) / max(abs(ref), 1e-12)
        flag = "OK" if rel < 0.006 else f"DIFF (doc {ref})"
    out.append((eq, name, s, flag))
    return val

# ---- inputs (v56 Tabel 1) ----
Ff = 390.5; m_g = 5.42; delta = 3.72e-3; Q_dro = 2.0
p50 = 15.875; z50 = 21; K50 = 84; x50 = 500.0; L_pl = 177.0
p40 = 12.7; z16 = 16; x40 = 139.7
R = 165.0; i = 1.0; d = 20.0; n = 30.0; eta_k = 0.70
E = 200e3; G = 80e3

# 2 Gaya penggerak
Fp = row("1-2", "Fp [N]", Ff, 390.5)
T1 = row("3-4", "T1=T2 [N]", Fp / 2, 195.3)
Ft = T1 * 2
dp50 = row("5", "dp #50 [mm]", p50 / math.sin(math.pi / z50), 106.51)
rp = dp50 / 2
Ts = row("6", "Ts [N.m]", Ft * rp / 1000, 20.80)
row("7", "Ry [N]", Ft, 390.5)
WB50 = row("9", "WB #50 =106p^2 [N]", 106 * p50**2, 26714)
row("9", "n #50", WB50 / T1, 136.8)
Fped = row("10", "F_pedal [N]", Ts * 1000 / (i * R), 126.0)
row("11", "F_pedal virtual work [N]", Fp * rp / R, 126.0)
row("-", "MA = R/rp", R / rp, 3.10)

# 3 Kapasitas
N_dro = row("12", "N_DRO [butir/jam]", Q_dro * 1000 / m_g, 369.0)
N_teo = row("13", "N_teo", 60 * n, 1800)
N_ef = row("13", "N_ef", eta_k * N_teo, 1260)
Q = row("14", "Q [kg/jam]", N_ef * m_g / 1000, 6.83)
row("-", "Q 4 jam [kg]", 4 * Q, 27.3)
row("-", "Q/Q_DRO", Q / Q_dro, 3.4)
row("15", "n_min [rpm]", N_dro / (60 * eta_k), 8.79)

# 4 Kinematika
w = row("17", "omega [rad/s]", 2 * math.pi * n / 60, 3.142)
v = row("18", "v chain [m/s]", z50 * p50 / 1000 * n / 60, 0.167)
row("19", "v_handle [m/s]", w * R / 1000, 0.518)
row("20", "t_plat [s]", 21 * p50 / 1000 / v, 2.00)
def links(z1, z2, x, p):
    return (z1 + z2) / 2 + 2 * x / p + ((z2 - z1) / (2 * math.pi))**2 * p / x
row("21", "K #50", links(21, 21, x50, p50), 84.0)
row("21", "K RS40", links(16, 16, x40, p40), 38.0)

# 5 Energi
U = row("22", "U [J]", 0.5 * Ff * delta, 0.726)
row("23", "P_rata [W]", U * N_teo / 3600, 0.363)
row("24", "P_puncak [W]", Ts * w, 65.3)
row("25", "dt [s]", (delta * 1000 / rp) / w, 0.022)

# 6 Pasak 6x6x22
T = Ts * 1000
F = row("26", "F key [N]", 2 * T / d, 2080)
row("27", "l_geser [mm]", 2 * T / (6 * 42 * d), 8.25)
row("28", "l_tekan [mm]", F / (2.5 * 70), 11.89)
tk = row("29", "tau_k [MPa]", F / (22 * 6), 15.76)
sp = row("30", "sigma_c poros [MPa]", F / (22 * 3.5), 27.01)
sh = row("31", "sigma_c hub [MPa]", F / (22 * 2.5), 37.82)
row("-", "n key (hub)", 70 / sh, 1.85)
row("-", "n key (hub) x1.5 kejut", 70 / sh / 1.5, 1.23)
tp = row("32", "tau_p [MPa]", 16 * T / (math.pi * d**3), 13.24)
e = row("33", "e Moore", 1 - 0.2 * 6 / 20 - 1.1 * 3.5 / 20, 0.7575)
row("-", "n alur (56e/tau)", 56 * e / tp, 3.20)
row("34", "d setscrew rule [mm]", 0.125 * 20 + 8, 10.5)
Fss = row("35", "F setscrew M6 [N]", 6.6 * 6**2.3, 407)
row("35", "T setscrew [N.m]", Fss * 0.010, 4.1)

# 7 Poros atas
xA, xC, xD, xB, xK = -209.5, -104.0, 104.0, 209.5, 240.0
Lb = xB - xA
RB = row("36", "RB atas [N]", (T1 * (xC - xA) + T1 * (xD - xA) + Fped * (xK - xA)) / Lb, 330.5)
RA = row("37", "RA atas [N]", 2 * T1 + Fped - RB, 186.1)
MC = row("38", "MC [N.mm]", RA * (xC - xA), 19636)
MD = row("39", "MD [N.mm]", RA * (xD - xA) - T1 * (xD - xC), 17729)
row("40", "MB [N.mm]", -Fped * (xK - xB), -3843)
Te = row("41", "Te at D [N.m]", math.hypot(2 * MD, 1.5 * T) / 1000, 47.2)
Me = row("42", "Me at D [N.m]", 0.5 * (2 * MD / 1000 + Te), 41.3)
tau = row("43", "tau [MPa]", 16 * Te * 1000 / (math.pi * d**3), 30.1)
sig = row("44", "sigma [MPa]", 32 * Me * 1000 / (math.pi * d**3), 52.6)
row("-", "n geser atas", 42 / tau, 1.40)
row("-", "n lentur atas", 84 / sig, 1.60)
row("45", "dmin atas [mm]", (16 * Te * 1000 / (math.pi * 42))**(1 / 3), 17.9)
# check section C too (larger M, half torque)
TeC = math.hypot(2 * MC, 1.5 * T / 2) / 1000
row("-", "Te at C [N.m] (info)", TeC)
row("-", "tau no-shock D [MPa]", 16 * math.hypot(MD, T) / (math.pi * d**3), 17.4)

# 9 Statika & kestabilan
row("46", "sum F dalam", -390.5 + 781.0 - 390.5, 0.0)
At = row("47", "A hollow [mm2]", 30**2 - 26**2, 224)
mt = row("47", "m/m [kg/m]", At * 1e-6 * 7860, 1.76)
row("-", "rangka 8.92 m [kg]", mt * 8.92, 15.7)
# mass table: doc uses 420 mm short shaft (B-04 says 450)
msh = lambda Lmm: math.pi / 4 * 0.02**2 * Lmm / 1000 * 7860
row("-", "poros 500+500+420 [kg]", msh(1420), 3.5)
row("-", "poros 500+500+450 [kg] (B-04)", msh(1450))
mass_doc = 15.7 + 3.5 + 4.4 + 0.7 + 2.7 + 0.3 + 0.6 + 0.9 + 5.0
row("-", "massa total doc [kg]", mass_doc, 33.8)
row("-", "massa total w/ 450 mm [kg]", mass_doc - 3.5 + msh(1450))
W = row("48", "W [N]", 33.8 * 9.81, 332)
hs, b = 689.0, 300.0
def n_tip(th_deg, F=Fped, Wt=W):
    th = math.radians(th_deg)
    yh = R * math.cos(th); zh = hs - R * math.sin(th)
    Fy = -F * math.sin(th); Fz = -F * math.cos(th)
    worst = 0.0
    for ye in (150.0, -150.0):
        # overturning about edge ye: horizontal Fy at height zh, vertical Fz at lever (yh-ye)
        MF = (Fy * zh - Fz * (yh - ye)) * (1 if ye > 0 else -1)
        worst = max(worst, MF)
    return math.inf if worst <= 0 else Wt * (b / 2) / worst
row("51", "n tip theta=0", n_tip(0), 26.3)
row("52", "n tip theta=270", n_tip(270), 0.46)
sweep = [(t / 2, n_tip(t / 2)) for t in range(0, 720)]
tmin, nmin = min(sweep, key=lambda s: s[1])
row("-", f"n tip min (theta={tmin:.1f} deg)", nmin, 0.45)
lo = [t for t, nn in sweep if nn < 1]
row("-", "n tip min over 0-30 deg", min(nn for t, nn in sweep if t <= 30), 7.97)
row("-", "W_min no-tip [N]", Fped * 0.854 / 0.150, 717)
def mu_min(th_deg):
    th = math.radians(th_deg)
    return abs(-Fped * math.sin(th)) / (W + Fped * math.cos(th))
mus = [(t / 2, mu_min(t / 2)) for t in range(0, 720)]
tm, mm = max(mus, key=lambda s: s[1])
row("53", f"mu_min max (theta={tm:.1f})", mm, 0.41)
row("53", "mu_min max over 0-30", max(mu for t, mu in mus if t <= 30), 0.14)
row("-", "n tip axial (x dir)", W * 0.200 / (Fped * 0.040), 13.2)
I_shs = row("54", "I SHS [mm4]", (30**4 - 26**4) / 12, 29419)
S_shs = I_shs / 15
s55 = row("55", "sigma batang bantalan [MPa]", 390.5 * 270 / 4 / S_shs, 13.4)
row("56", "delta batang [mm]", 390.5 * 270**3 / (48 * E * I_shs), 0.027)
row("-", "n rangka (360/sigma)", 360 / s55, 26.8)
row("-", "Euler kaki L=340 [kN]", math.pi**2 * E * I_shs / 340**2 / 1000, 502)

# 10 Dinamika
Ieq = 0.01030 + 0.00243 + 0.00146 + 0.00943 + 0.00033
row("57", "Ieq [kg.m2]", Ieq, 0.0240)
Ek = row("58", "Ek [J]", 0.5 * Ieq * w**2, 0.118)
Ta = row("59", "Ta [N.m]", Ieq * w / 0.5, 0.151)
row("59", "Fa [N]", Ta / 0.165, 0.91)

# 11 Kekuatan bahan - plat
Mpl = row("60", "M plat [N.mm]", Fp * L_pl / 4, 17280)
spl = row("61", "sigma plat [MPa]", 6 * Mpl / (4 * 25**2), 41.5)
Ipl = 25**3 * 4 / 12
row("62", "delta plat (E=200) [mm]", Fp * L_pl**3 / (48 * E * Ipl), 0.043)
row("62*", "delta plat (E=193 SS304) [mm]", Fp * L_pl**3 / (48 * 193e3 * Ipl))
row("-", "n_y plat 304L (170)", 170 / spl, 4.10)
row("-", "n_y plat 304 (205)", 205 / spl, 4.94)
row("-", "n_u plat 304L (485)", 485 / spl, 11.7)
row("-", "n_u plat Fe360 (doc)", 360 / spl, 8.7)
# Soderberg 0->sigma for plate (old L2 approach, kept for info)
se = 0.5 * 485 * 0.8 * 0.85
row("L2*", "FS lelah plat 304L Soderberg", 1 / ((spl / 2) / 170 + (spl / 2) / se))

# poros bawah
RAp = row("63", "RA'=RB' [N]", 2 * 390.5 / 2, 390.5)
Mb = row("64", "M bawah [N.mm]", RAp * 105.5, 41198)
sb = row("65", "sigma bawah [MPa]", 32 * 2 * Mb / (math.pi * d**3), 104.9)
row("66", "dmin bawah (84) [mm]", (32 * 2 * Mb / (math.pi * 84))**(1 / 3), 21.5)
row("-", "n bawah ASME 84", 84 / sb, 0.80)
row("-", "n bawah AISI1045 157.5", 157.5 / sb, 1.50)
row("-", "dmin bawah (157.5) [mm]", (32 * 2 * Mb / (math.pi * 157.5))**(1 / 3), 17.5)
row("-", "dmin bawah if d=25 check sigma", 32 * 2 * Mb / (math.pi * 25**3))
Ish = math.pi * d**4 / 64
row("67", "y_max bawah [mm]", Mb * (3 * Lb**2 - 4 * 105.5**2) / (24 * E * Ish), 0.527)
row("68", "theta bearing bawah [rad]", Mb * (Lb - 105.5) / (2 * E * Ish), 0.0041)
# numeric deflection poros atas (simply supported A,B with overhang crank)
N = 20000
xs = [xA + (xK - xA) * k / N for k in range(N + 1)]
def Mx(x):
    m_ = 0.0
    if x > xA: m_ += RA * (x - xA)
    if x > xC: m_ -= T1 * (x - xC)
    if x > xD: m_ -= T1 * (x - xD)
    if x > xB: m_ += RB * (x - xB)
    return m_
dx = xs[1] - xs[0]
th_ = [0.0]; y_ = [0.0]
for k in range(N):
    th_.append(th_[-1] + Mx(xs[k] + dx / 2) / (E * Ish) * dx)
for k in range(N):
    y_.append(y_[-1] + (th_[k] + th_[k + 1]) / 2 * dx)
kB = min(range(N + 1), key=lambda k: abs(xs[k] - xB))
c1 = -y_[kB] / (xs[kB] - xA)
yy = [y_[k] + c1 * (xs[k] - xA) for k in range(N + 1)]
row("-", "y_max atas between A-B [mm]", max(abs(yy[k]) for k in range(kB + 1)), 0.237)
row("69", "twist atas [deg]", math.degrees((T * 136 + T / 2 * 208) / (G * math.pi * d**4 / 32)), 0.23)
row("-", "twist limit 20d=344 mm [deg]", 344 / 400, 0.86)
tsq = row("70", "tau square 14 [MPa]", T / (0.208 * 14**3), 36.4)
row("-", "n square ASME 56", 56 / tsq, 1.54)
row("-", "n square x1.5", 56 / tsq / 1.5, 1.02)
row("-", "n square 1045 (105/(1.5 tau))", 105 / (1.5 * tsq), 1.92)

# 12 Bantalan 4393N33 & RS40
pcat = 711.7 / (21.5 * 20)
for nm, P in (("A atas", RA), ("B atas", RB), ("bawah", 390.5)):
    pb = P / (21.5 * 20)
    row("71", f"pb {nm} [MPa]", pb)
    row("-", f"n beban {nm}", 711.7 / P)
row("72", "V [m/s]", math.pi * 0.02 * n / 60, 0.0314)
row("-", "PV cat [MPa.m/s]", pcat * 0.0628, 0.104)
dp16 = p40 / math.sin(math.pi / 16)
row("5", "dp RS40 16T [mm]", dp16, 65.10)
F40 = row("73", "F RS40 upper bound [N]", 2 * T / dp16, 639)
row("73", "n RS40 (106p^2)", 106 * p40**2 / F40, 26.8)
row("-", "n RS40 (ANSI min 13.9 kN)", 13900 / F40)
row("-", "n #50 (ANSI min 21.7 kN)", 21700 / T1)

w_ = max(len(r[1]) for r in out)
for eq, nm, s, fl in out:
    print(f"Pers.{eq:>5}  {nm:<{w_}}  {s:>12}  {fl}")
print(f"\ntipping n<1 ranges (deg): from {lo[0]:.1f}..; count {len(lo)} half-deg samples")
runs, start = [], None
for t, nn in sweep:
    if nn < 1 and start is None: start = t
    if nn >= 1 and start is not None: runs.append((start, t - 0.5)); start = None
if start is not None: runs.append((start, sweep[-1][0]))
print("n<1 runs:", runs)
nd = sum(1 for r in out if r[3].startswith("DIFF"))
print(f"\n{len(out)} values checked, {nd} DIFF vs v56 doc")
