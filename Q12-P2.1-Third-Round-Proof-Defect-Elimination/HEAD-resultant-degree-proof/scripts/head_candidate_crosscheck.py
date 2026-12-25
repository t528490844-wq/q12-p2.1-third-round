# -*- coding: utf-8 -*-
"""head_candidate_crosscheck.py — 阻尼牛顿（回溯线搜索 + 步长上限）求独立数值局部极小，与精确 R_sf 根区间核对。"""
import sys, os, json, math
sys.set_int_max_str_digits(0)
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_math as em

rx, ry, rz = 0.1225, 0.14, 0.124
dx, dz, y0 = float(Fr(3, 17)), float(Fr(-5, 19)), float(Fr(2, 23))
cy = 0.9
def jawf(v):
    if v <= -1: return 0.8
    if v >= 0.25: return 1.0
    t = (v + 1.0) / 1.25
    return 0.8 + 0.2 * (t*t*(3 - 2*t))
def pt_boundary(v, th):
    jw = jawf(v)
    u = math.sqrt(max(0.0, 1 - v*v))
    a = rx*jw*u
    b = rz*jw*u
    return (a*math.cos(th), cy + ry*v, 0.01 + b*math.sin(th))
def d2f(v, th):
    x, y, z = pt_boundary(v, th)
    px = dx  # cx=0 -> px = dx
    py = y0 + cy
    pz = dz + 0.01
    return (x-px)**2 + (y-py)**2 + (z-pz)**2

def damped_newton(v, th, lo, hi):
    def wrap(t):
        return (t + math.pi) % (2*math.pi) - math.pi
    th = wrap(th)
    for _ in range(60):
        eps = 1e-6
        f0 = d2f(v, th)
        fv1, fv0 = d2f(min(hi, v+eps), th), d2f(max(lo, v-eps), th)
        ft1, ft0 = d2f(v, th+eps), d2f(v, th-eps)
        f11, f12 = d2f(v+eps, th+eps), d2f(v+eps, th-eps)
        f21, f22 = d2f(v-eps, th+eps), d2f(v-eps, th-eps)
        dvv = (fv1 - 2*f0 + fv0)/(eps*eps)
        dtt = (ft1 - 2*f0 + ft0)/(eps*eps)
        dvt = (f11 - f12 - f21 + f22)/(4*eps*eps)
        dv = (fv1 - fv0)/(2*eps)
        dt = (ft1 - ft0)/(2*eps)
        det = dvv*dtt - dvt*dvt
        if abs(det) < 1e-14:
            break
        step_v = (dtt*dv - dvt*dt)/det
        step_t = (-dvt*dv + dvv*dt)/det
        nrm = max(abs(step_v), abs(step_t))
        if nrm > 0.05:
            step_v *= 0.05/nrm
            step_t *= 0.05/nrm
        accepted = False
        alpha = 1.0
        for _ in range(20):
            nv, nt = v - alpha*step_v, wrap(th - alpha*step_t)
            if lo < nv < hi and d2f(nv, nt) < f0:
                v, th = nv, nt
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            break
    return v, wrap(th), d2f(v, th)

out = {}
num_report = {}
match_report = {}
for piece, (lo, hi) in [("I", (-1.0, 0.25)), ("II", (0.25, 1.0))]:
    data = json.load(open(os.path.join(os.path.dirname(__file__), "..", f"head_R_piece_{piece}_exact_summary.json"), encoding="utf-8"))
    sf = [Fr(n) / Fr(d) for n, d in data["R_sf_coeffs_numerator_denominator"]]
    roots, meta = em.isolate_real_roots(sf)
    in_dom = []
    out_dom = []
    for it in roots:
        l, u = it["lo"], it["hi"]
        if l >= lo and u <= hi:
            in_dom.append({"lo_float": float(l), "hi_float": float(u), "width": float(u - l)})
        else:
            out_dom.append({"lo_float": float(l), "hi_float": float(u)})
    mins = []
    for i in range(40):
        v0 = lo + (hi - lo) * (i + 0.5) / 40.0
        for j in range(16):
            th0 = -math.pi + 2*math.pi*(j + 0.5)/16.0
            rv, rth, val = damped_newton(v0, th0, lo + 1e-6, hi - 1e-6)
            # 去重按参数距离（含 seam 两侧小跳变则允许，靠 d2 与 v 判断）
            if not (lo + 1e-5 < rv < hi - 1e-5):
                continue  # 非内点局部极小，归入分段端点/接缝单列候选
            if all(abs(rv - m["v"]) > 1e-5 or abs(((rth - m["theta"] + math.pi) % (2*math.pi)) - math.pi) > 1e-3 for m in mins):
                mins.append({"v": rv, "theta": rth, "d2": val})
    mins.sort(key=lambda m: m["d2"])
    matches = []
    for m in mins:
        mv = Fr(str(m["v"]))
        hit = any(abs((l+u)/2 - mv) < 1e-4 for l, u in [(Fr(str(r["lo_float"])), Fr(str(r["hi_float"]))) for r in in_dom])
        # 直接用 lo_float/hi_float 区间包含判断
        hit = any(r["lo_float"] - 1e-6 <= m["v"] <= r["hi_float"] + 1e-6 for r in in_dom)
        matches.append({"v": m["v"], "theta": m["theta"], "d2": m["d2"], "in_exact_algebraic_root_interval": hit})
    out[piece] = {"in_domain_roots": in_dom, "outside_domain_roots": out_dom}
    num_report[piece] = mins
    match_report[piece] = {
        "exact_R_sf_distinct_roots_in_open_piece": len(in_dom),
        "numeric_interior_local_minima_count": len(mins),
        "numeric_min_matches": matches,
        "all_numeric_interior_local_minima_covered": all(x["in_exact_algebraic_root_interval"] for x in matches),
    }

# 分段 II 全局最小对照（覆盖全边界：piece I + II + seam v=0.25 + poles v=±1）
# 汇总全局数值最小 d2
all_min_d2 = min([m["d2"] for lst in num_report.values() for m in lst] + [d2f(0.25, j*0.01) for j in range(629)])
final = {
    "method": "exact Q resultant R -> squarefree part R_sf -> exact Sturm isolation (independent) vs damped Newton local minima (floating, diagnostic crosscheck only)",
    "exact_root_intervals": out,
    "numeric_interior_local_minima": num_report,
    "match_report": match_report,
    "note": "代数完备性由定理给出（所有光滑驻点必满足未过滤方程组且分母/乘子非零）；数值对照仅作辅助交叉验证，不作证明依据。",
}
with open(os.path.join(os.path.dirname(__file__), "..", "head-candidate-crosscheck.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(final, f, ensure_ascii=False, indent=1)
print(json.dumps({"match_report": match_report}, ensure_ascii=False, indent=1))
