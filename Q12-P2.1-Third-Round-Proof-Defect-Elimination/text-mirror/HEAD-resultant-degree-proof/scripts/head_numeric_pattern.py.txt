# -*- coding: utf-8 -*-
"""head_numeric_pattern.py — 独立数值对照：粗网格局部极小种子 + 单调模式搜索（无导数/Hessian）。
域内精确根数与窄隔离区间直接读取 head-domain-interior-real-roots.json（由精确 Sturm + 栈式二分产生）。
二阶导仅为数值分类诊断标签，数学全局最小完备性不依赖该标签。
"""
import sys, os, json, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.set_int_max_str_digits(0)

rx, ry, rz = 0.1225, 0.14, 0.124
dx, dz, y0 = float(Fr(3, 17)), float(Fr(-5, 19)), float(Fr(2, 23))
cy = 0.9
def jawf(v):
    t = (v + 1.0) / 1.25
    if t <= 0.0: return 0.8
    if t >= 1.0: return 1.0
    return 0.8 + 0.2 * (t*t*(3 - 2*t))
def d2f(v, th):
    jw = jawf(v)
    u = math.sqrt(max(0.0, 1 - v*v))
    a = rx*jw*u
    b = rz*jw*u
    x = a*math.cos(th)
    y = cy + ry*v
    z = 0.01 + b*math.sin(th)
    px, py, pz = dx, y0 + cy, dz + 0.01
    return (x-px)**2 + (y-py)**2 + (z-pz)**2
def wrap(t): return (t + math.pi) % (2*math.pi) - math.pi

def section_min(v, lo, hi):
    # 固定 v 时对 theta 做细密网格 + 局部模式搜索，得到截面最小值近似
    ths = [-math.pi + 2*math.pi*j/180 for j in range(180)]
    best = min((d2f(v, t), t) for t in ths)
    fv, t = best, best and min(ths, key=lambda t: d2f(v, t))
    ht = 2*math.pi/180
    for _ in range(40):
        cand = [(d2f(v, t + k*ht), t + k*ht) for k in (-1, 0, 1)]
        fv, t = min(cand)
        ht *= 0.5
    return fv, wrap(t)

def pattern_search(v, th, lo, hi):
    f = d2f(v, th)
    hv = 0.02 * (hi - lo) / 2.0
    ht = 0.05
    dirs = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
    iters = 0
    while max(hv/(hi-lo), ht/(2*math.pi)) > 1e-12 and iters < 500:
        best = None
        for dv, dt in dirs:
            nv, nt = v + dv*hv, wrap(th + dt*ht)
            if lo + 1e-7 < nv < hi - 1e-7:
                fn = d2f(nv, nt)
                if fn < f - 1e-19:
                    if best is None or fn < best[0]: best = (fn, nv, nt)
        if best is not None: f, v, th = best
        else: hv *= 0.5; ht *= 0.5
        iters += 1
    eps = 1e-7
    gv = (d2f(min(hi, v+eps), th) - d2f(max(lo, v-eps), th)) / (2*eps)
    gt = (d2f(v, th+eps) - d2f(v, th-eps)) / (2*eps)
    return v, th, f, max(abs(gv), abs(gt)), iters

summary = {}
base = os.path.join(os.path.dirname(__file__), "..")
dom = json.load(open(os.path.join(base, "head-domain-interior-real-roots.json"), encoding="utf-8"))
for piece, (lo, hi) in [("I", (-1.0, 0.25)), ("II", (0.25, 1.0))]:
    dinfo = dom[piece]
    exact_ivs = [(float(Fr(it["lo"])), float(Fr(it["hi"]))) for it in dinfo["intervals"]]
    nv_g, nt_g = 300, 360
    grid = [[d2f(lo + (hi-lo)*(i+0.5)/nv_g, -math.pi + 2*math.pi*(j+0.5)/nt_g) for j in range(nt_g)] for i in range(nv_g)]
    seeds = []
    for i in range(nv_g):
        for j in range(nt_g):
            val = grid[i][j]
            ok = True
            for di in (-1,0,1):
                for dj in (-1,0,1):
                    if di == 0 and dj == 0: continue
                    ii = i + di
                    if ii < 0 or ii >= nv_g: continue
                    jj = (j + dj) % nt_g
                    if grid[ii][jj] < val: ok = False; break
                if not ok: break
            if ok:
                seeds.append((val, lo + (hi-lo)*(i+0.5)/nv_g, -math.pi + 2*math.pi*(j+0.5)/nt_g))
    # 同时把每个精确域内根的区间中点与最优 theta 加入种子，检验模式搜索收敛性
    for ilo, ihi in exact_ivs:
        vm = 0.5*(ilo+ihi)
        sm, thm = section_min(vm, lo, hi)
        seeds.append((sm, vm, thm))
    seeds.sort()
    minima = []
    for _, sv, st in seeds:
        rv, rt, fv, gnorm, iters = pattern_search(sv, st, lo, hi)
        if not (lo + 1e-4 < rv < hi - 1e-4): continue
        if all(abs(rv - m["v"]) > 1e-6 or abs(wrap(rt - m["theta"])) > 1e-5 for m in minima):
            # 二阶差分分类诊断
            h2 = 1e-4
            dvv = (d2f(min(hi-1e-9, rv+h2), rt) - 2*d2f(rv, rt) + d2f(max(lo+1e-9, rv-h2), rt))/(h2*h2)
            m = {"v": rv, "theta": rt, "d2": fv, "grad_inf_norm_est": gnorm, "pattern_iters": iters,
                 "d2_dv2_numeric_est": dvv}
            minima.append(m)
    minima.sort(key=lambda m: m["d2"])
    for m in minima:
        m["bracketed_by_exact_domain_root_interval"] = any(a - 1e-9 <= m["v"] <= b + 1e-9 for a, b in exact_ivs)
    summary[piece] = {
        "exact_domain_interior_root_count_authoritative": dinfo["Q_real_roots_in_open_piece_domain"],
        "exact_domain_root_narrow_intervals_float": exact_ivs,
        "numeric_stationary_local_minima": minima,
        "all_numeric_stationary_local_minima_bracketed": all(m["bracketed_by_exact_domain_root_interval"] for m in minima),
    }

with open(os.path.join(base, "head-candidate-crosscheck.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1)
for p, s in summary.items():
    print(p, "exact domain roots:", s["exact_domain_interior_root_count_authoritative"],
          "numeric local minima:", len(s["numeric_stationary_local_minima"]),
          "all bracketed:", s["all_numeric_stationary_local_minima_bracketed"])
    for m in s["numeric_stationary_local_minima"]:
        print("   ", {k: (round(v, 10) if isinstance(v, float) else v) for k, v in m.items()})
