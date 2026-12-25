# -*- coding: utf-8 -*-
"""head_symbolic_lc_and_globalmin.py — 参数 (dx,dz,y0) 全符号推导 r^4 首项系数 + 全候选最小距离总核对。"""
import sys, os, json, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_math as em
import head_jaw_exact as hj

# 6 变量指数 (v, w, r, dx, dz, y0)
def t_c(c):
    c = Fr(c)
    return {} if c == 0 else {(0,0,0,0,0,0): c}
def t_v(i):
    e = [0]*6; e[i] = 1
    return {tuple(e): Fr(1)}
def t_add(*ps):
    out = {}
    for p in ps:
        for k, v in p.items():
            out[k] = out.get(k, Fr(0)) + v
    return {k: v for k, v in out.items() if v != 0}
def t_neg(p): return {k: -v for k, v in p.items()}
def t_sub(a, b): return t_add(a, t_neg(b))
def t_mul(a, b):
    if not a or not b: return {}
    out = {}
    for ka, ca in a.items():
        for kb, cb in b.items():
            k = tuple(x+y for x, y in zip(ka, kb))
            out[k] = out.get(k, Fr(0)) + ca * cb
    return {k: v for k, v in out.items() if v != 0}
def t_sc(p, s):
    s = Fr(s)
    return {k: v*s for k, v in p.items()} if s else {}
def t_pow(p, n):
    r = t_c(1)
    for _ in range(n): r = t_mul(r, p)
    return r
def t_diff(p, i):
    out = {}
    for k, v in p.items():
        if k[i]:
            nk = list(k); nk[i] -= 1
            out[tuple(nk)] = v*k[i]
    return {k: v for k, v in out.items() if v}
def t_red_w2(p):
    out = {}
    omv2 = t_sub(t_c(1), t_pow(t_v(0), 2))
    for (i, j, r, dx, dz, y0), c in p.items():
        if j == 0:
            k = (i, 0, r, dx, dz, y0)
            out[k] = out.get(k, Fr(0)) + c
        else:
            q, rem = divmod(j, 2)
            term = t_sc(t_mul(t_pow(omv2, q), {(i, rem, r, dx, dz, y0): Fr(1)}), c)
            out = t_add(out, term)
    return {k: v for k, v in out.items() if v}

rx, ry, rz = Fr(49,400), Fr(7,50), Fr(31,250)
dx_s, dz_s, y0_s = t_v(3), t_v(4), t_v(5)
sym_report = {}
def fkey(k):
    names = ["v", "w", "r", "dx", "dz", "y0"]
    parts = [f"{names[i]}^{k[i]}" for i in range(6) if k[i] > 0]
    return "*".join(parts) if parts else "1"

def fmt_poly(d):
    return {fkey(k[:6]): str(v) for k, v in sorted(d.items())}

for piece in ["I", "II"]:
    jc = hj.piece_jaw_coeffs(piece)
    jaw = t_trim = { (i,0,0,0,0,0): c for i, c in enumerate(jc) if c }
    r, w, v = t_v(2), t_v(1), t_v(0)
    r2 = t_pow(r, 2)
    den = t_add(t_c(1), r2)
    A_u, B_u = t_sc(jaw, rx), t_sc(jaw, rz)
    X = t_sub(t_mul(t_mul(w, A_u), t_sub(t_c(1), r2)), t_sc(den, 1))  # dx 分开：下面乘 dx_s
    X = t_sub(t_mul(t_mul(w, A_u), t_sub(t_c(1), r2)), t_mul(dx_s, den))
    Z = t_sub(t_mul(t_mul(w, B_u), t_sc(r, 2)), t_mul(dz_s, den))
    G = t_add(t_pow(X, 2), t_pow(Z, 2))
    A_eq = t_sub(t_mul(t_diff(G, 2), den), t_sc(t_mul(r, G), 4))
    Y = t_sub(t_sc(v, ry), y0_s)
    B_raw = t_add(t_mul(w, t_diff(G, 0)), t_neg(t_mul(v, t_diff(G, 1))), t_mul(t_mul(t_sc(Y, 2*ry), w), t_pow(den, 2)))
    B_eq = t_red_w2(B_raw)
    lcA = fmt_poly({k: v for k, v in A_eq.items() if k[2] == 4})
    lcB = fmt_poly({k: v for k, v in B_eq.items() if k[2] == 4})
    # 各 r^k 系数关于 (dx,dz,y0) 的次数
    drA_max = max((k[2] for k in A_eq), default=-1)
    drB_max = max((k[2] for k in B_eq), default=-1)
    sym_report[piece] = {
        "lc_r4_A_eq": lcA,
        "lc_r4_B_eq": lcB,
        "max_deg_r_A_all_p": drA_max,
        "max_deg_r_B_all_p": drB_max,
        "max_deg_v_A_all_p": max((k[0] for k in A_eq), default=-1),
        "max_deg_v_B_all_p": max((k[0] for k in B_eq), default=-1),
        "max_deg_w_A_all_p": max((k[1] for k in A_eq), default=-1),
        "max_deg_w_B_all_p": max((k[1] for k in B_eq), default=-1),
    }

with open(os.path.join(os.path.dirname(__file__), "..", "head-symbolic-leading-coefficients.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(sym_report, f, ensure_ascii=False, indent=1)
for p in ["I", "II"]:
    s = sym_report[p]
    print(p, "max deg v/w/r A:", s["max_deg_v_A_all_p"], s["max_deg_w_A_all_p"], s["max_deg_r_A_all_p"],
          "B:", s["max_deg_v_B_all_p"], s["max_deg_w_B_all_p"], s["max_deg_r_B_all_p"])
    print("  lc_r4_A_eq:", s["lc_r4_A_eq"])
    # lc_r4_B_eq 的 w^0 系数（与 dx,dz,y0 无关者）
    w0_terms = {k: v for k, v in s["lc_r4_B_eq"].items() if k.startswith("v^") and ("w^" not in k) and ("r^" not in k) and ("dx^" not in k) and ("dz^" not in k) and ("y0^" not in k)}
    print("  lc_r4_B_eq (w^0, p-independent) terms:", w0_terms)

# 全候选最小距离核对（精确窄根中点 v_root，在其截面上做高精度 1D 全局最小搜索 θ，再与分段接缝、极点比较）
def jawf(v):
    t = (v + 1.0) / 1.25
    return 0.8 if t <= 0 else (1.0 if t >= 1 else 0.8 + 0.2*t*t*(3-2*t))
def d2f(v, th):
    jw = jawf(v); u = math.sqrt(max(0.0, 1 - v*v))
    a = rx*jw*u; b = rz*jw*u
    return (float(a)*math.cos(th)-dx)**2 + (float(ry)*v - y0)**2 + (float(b)*math.sin(th)-dz)**2
dx, dz, y0 = float(Fr(3,17)), float(Fr(-5,19)), float(Fr(2,23))
rx, ry, rz = float(Fr(49,400)), float(Fr(7,50)), float(Fr(31,250))

roots_data = json.load(open(os.path.join(os.path.dirname(__file__), "..", "head-domain-interior-real-roots.json"), encoding="utf-8"))
def min_theta_at_fixed_v(v):
    # 对椭圆截面 theta 的全局最小：20000 点网格找全部离散极小后局部模式搜索
    N = 20000
    vals = [d2f(v, -math.pi + 2*math.pi*j/N) for j in range(N)]
    best_local = []
    for j in range(N):
        if vals[j] <= vals[(j-1)%N] and vals[j] <= vals[(j+1)%N]:
            th = -math.pi + 2*math.pi*j/N
            ht = 1e-4
            f = vals[j]
            for _ in range(200):
                improved = False
                for dth in (ht, -ht):
                    fn = d2f(v, th+dth)
                    if fn < f:
                        f, th, improved = fn, th+dth, True
                if not improved: ht *= 0.5
            best_local.append(f)
    return min(best_local) if best_local else min(vals)

cand_report = []
for piece, lo, hi in [("I", -1.0, 0.25), ("II", 0.25, 1.0)]:
    for it in roots_data[piece]["intervals"]:
        vr = 0.5*(it["lo_float"] + it["hi_float"])
        if lo < vr < hi:
            cand_report.append({"type": f"algebraic_interior_root_piece_{piece}", "v": vr, "min_d2_on_cross_section": min_theta_at_fixed_v(vr)})
# 接缝 v=1/4 与极点 v=±1
cand_report.append({"type": "seam_v=1/4", "v": 0.25, "min_d2_on_cross_section": min_theta_at_fixed_v(0.25)})
for v, name in [(-1.0, "pole_jy=-1"), (1.0, "pole_jy=+1")]:
    # 极点坐标 (0, cy±ry, 0.01)，p=(dx, cy+y0, 0.01+dz)
    px, py, pz = dx, 0.9+y0, 0.01+dz
    yy = 0.9 + ry*v
    d2pole = (px)**2 + (yy-py)**2 + (pz-0.01)**2
    cand_report.append({"type": name, "v": v, "min_d2_on_cross_section": d2pole})
best_cand = min(cand_report, key=lambda c: c["min_d2_on_cross_section"])
out = {"candidates_checked": cand_report, "global_min_from_algebraic_candidates": best_cand}
with open(os.path.join(os.path.dirname(__file__), "..", "head-global-min-crosscheck.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("candidates:", json.dumps(cand_report, ensure_ascii=False, indent=1))
