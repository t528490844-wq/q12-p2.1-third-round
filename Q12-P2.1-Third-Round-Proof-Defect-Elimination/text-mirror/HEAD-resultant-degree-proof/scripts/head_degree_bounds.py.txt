# -*- coding: utf-8 -*-
"""head_degree_bounds.py — 输出 A,B,C0 的 v/w/r 次数、r 首项系数、Sylvester 上界链及数值驻点核对。"""
import sys, os, json, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_exact_Q as h

def coeffs_r_poly(P):
    # 返回 r^k 的 P3 子多项式（仅含 v,w）
    out = {}
    for (i, j, k), c in P.items():
        out.setdefault(k, {})[(i, j, 0)] = c
    return {k: h.p3_trim(v) for k, v in out.items()}

res = {}
for piece, (dx, dz, y0) in [("I", (Fr(3, 17), Fr(-5, 19), Fr(2, 23))), ("II", (Fr(3, 17), Fr(-5, 19), Fr(2, 23)))]:
    A, B, C0 = h.build_ABC_Q(dx, dz, y0, piece)
    Adeg = { "deg_v": max((k[0] for k in A), default=-1), "deg_w": max((k[1] for k in A), default=-1), "deg_r": max((k[2] for k in A), default=-1) }
    Bdeg = { "deg_v": max((k[0] for k in B), default=-1), "deg_w": max((k[1] for k in B), default=-1), "deg_r": max((k[2] for k in B), default=-1) }
    # 测试特殊点 dz=0 和 dx=dz=0 下 deg_r A
    A0, B0, _ = h.build_ABC_Q(Fr(1, 7), Fr(0), Fr(-1, 5), piece)
    Aaxis, Baxis, _ = h.build_ABC_Q(Fr(0), Fr(0), Fr(0), piece)
    # Sylvester 通用链上界
    mA, mB = Adeg["deg_r"], Bdeg["deg_r"]
    # Res_r(A,B): deg_w <= mB*deg_wA + mA*deg_wB ; deg_v <= mB*deg_vA + mA*deg_vB
    wR1 = mB * Adeg["deg_w"] + mA * Bdeg["deg_w"]
    vR1 = mB * Adeg["deg_v"] + mA * Bdeg["deg_v"]
    # Res_w(R1, C0): C0 deg_w=2, deg_v(C0 各系数 max)=2 -> 通用公式 deg_v <= n*deg_v(R1_max_coeff)+m*deg_v(C0_maxcoeff)
    # 注意更精细的逐列公式：(2)*vR1 + (wR1)*2
    vR_sylvester = 2 * vR1 + wR1 * 2
    # r^4 首项系数（A_eq 的 r^4 系数）:
    Ac = coeffs_r_poly(A)
    lcA = Ac.get(mA, {})
    # 将 lcA 写成字符串表达式结构
    lcA_terms = {f"v^{i}*w^{j}": str(c) for (i, j, _), c in sorted(lcA.items())}
    res[piece] = {
        "deg_A": Adeg, "deg_B": Bdeg, "deg_C0": {"deg_v": 2, "deg_w": 2, "deg_r": 0},
        "deg_r_A_when_dz0": max((k[2] for k in A0), default=-1),
        "deg_r_A_when_axis_dx_dz0": max((k[2] for k in Aaxis), default=-1),
        "deg_w_R1_sylvester_bound": wR1, "deg_v_R1_sylvester_bound": vR1,
        "deg_v_R_sylvester_bound": vR_sylvester,
        "lc_A_deg_r_str": lcA_terms,
    }
with open(os.path.join(os.path.dirname(__file__), "..", "head-degree-bounds-summary.json"), "w", encoding="utf-8", newline="\n") as _f:
    json.dump(res, _f, ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))

# 数值对照：对 piece I 的 R_sf 的域内实根 vs 直接数值最小化边界距离
from exact_math import isolate_real_roots, poly_eval
data = json.load(open(os.path.join(os.path.dirname(__file__), "..", "head_R_piece_I_exact_summary.json"), encoding="utf-8"))
sf = [Fr(n) / Fr(d) for n, d in data["R_sf_coeffs_numerator_denominator"]]
iso, _iso_stats = isolate_real_roots(sf)
print("iso sample keys/type:", type(iso), len(iso), (list(iso[0].keys()) if iso and isinstance(iso[0], dict) else (iso[0] if iso else None)), flush=True)
# 从区间精确分离域内根，并用牛顿法在 (v, r) 上求真实驻点对照
def jaw_val(v):
    # 精确 smoothstep
    t = (v - Fr(-1)) / Fr(5, 4)
    if t <= 0: s = Fr(0)
    elif t >= 1: s = Fr(1)
    else: s = t*t*(3 - 2*t)
    return Fr(4, 5) + Fr(1, 5)*s

rx, ry, rz = Fr(49, 400), Fr(7, 50), Fr(31, 250)
dx, dz, y0 = Fr(3, 17), Fr(-5, 19), Fr(2, 23)
def d2_boundary(v, theta):
    jw = float(jaw_val(Fr(v)))
    u = math.sqrt(max(0.0, 1 - float(v)*float(v)))
    a = float(rx)*jw*u
    b = float(rz)*jw*u
    y = float(ry)*float(v) + 0.9
    return (a*math.cos(theta)-float(dx))**2 + (y - (float(y0)+0.9))**2 + (b*math.sin(theta)-float(dz))**2

# 密集数值网格 + 局部坐标下降细化（独立于代数推导）
best = (1e9, None, None)
import random
random.seed(20261225)
for i in range(401):
    v = -0.999 + i * 1.998 / 400.0
    for j in range(720):
        th = -math.pi + j * 2*math.pi / 720.0
        val = d2_boundary(v, th)
        if val < best[0]:
            best = (val, v, th)
# 牛顿细化 (v, theta)
v, th = best[1], best[2]
for _ in range(20):
    hstep = 1e-6
    f0 = d2_boundary(v, th)
    fv = d2_boundary(v + hstep, th); fvm = d2_boundary(v - hstep, th)
    ft = d2_boundary(v, th + hstep); ftm = d2_boundary(v, th - hstep)
    fvt = d2_boundary(v + hstep, th + hstep)
    fvtm = d2_boundary(v - hstep, th + hstep)
    fvt2 = d2_boundary(v + hstep, th - hstep)
    fvtm2 = d2_boundary(v - hstep, th - hstep)
    dvv = (fv - 2*f0 + fvm) / hstep**2
    dtt = (ft - 2*f0 + ftm) / hstep**2
    dvt = (fvt - fvtm - fvt2 + fvtm2) / (4*hstep**2)
    dv = (fv - fvm) / (2*hstep)
    dt = (ft - ftm) / (2*hstep)
    det = dvv*dtt - dvt*dvt
    if abs(det) < 1e-20: break
    v -= (dtt*dv - dvt*dt)/det
    th -= (-dvt*dv + dvv*dt)/det
print("numeric best d2=", best[0], "refined v=", v, "theta=", th, "refined d2=", d2_boundary(v, th))
