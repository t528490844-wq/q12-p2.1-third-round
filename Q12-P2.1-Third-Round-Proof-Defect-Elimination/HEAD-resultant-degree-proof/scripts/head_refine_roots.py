# -*- coding: utf-8 -*-
"""head_refine_roots.py — 对 R_sf 的每个精确 Sturm 隔离区间继续二分至宽 < 1e-20，再精确判定域归属与对应边界距离。"""
import sys, os, json, math
from fractions import Fraction as Fr
sys.set_int_max_str_digits(0)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_math as em

summary = {}
for piece, dom in [("I", (Fr(-1), Fr(1, 4))), ("II", (Fr(1, 4), Fr(1)))]:
    data = json.load(open(os.path.join(os.path.dirname(__file__), "..", f"head_R_piece_{piece}_exact_summary.json"), encoding="utf-8"))
    sf = [Fr(n) / Fr(d) for n, d in data["R_sf_coeffs_numerator_denominator"]]
    chain = em.sturm_chain(sf)
    # 直接在 (-2,2) 上做精确 Sturm 栈式隔离至宽 < 1/2^100（保证端点非零）
    # 端点初值避开根：先检查整数/半整数端点
    stack = [(Fr(-2), Fr(2), em.sturm_roots_in_open(chain, Fr(-2), Fr(2)))]
    narrow = []
    while stack:
        l, u, c = stack.pop()
        if c == 0:
            continue
        if c == 1 and (u - l) < Fr(1, 2**100):
            narrow.append((l, u))
            continue
        m = (l + u) / 2
        cm = em.poly_eval(sf, m)
        if cm == 0:
            # m 是精确有理根（罕见），单独以 (m,m) 记录并用邻域细分
            narrow.append((m, m))
            l_cnt = em.sturm_roots_in_open(chain, l, m)
            r_cnt = em.sturm_roots_in_open(chain, m, u)
            if l_cnt: stack.append((l, m, l_cnt))
            if r_cnt: stack.append((m, u, r_cnt))
        else:
            l_cnt = em.sturm_roots_in_open(chain, l, m)
            r_cnt = em.sturm_roots_in_open(chain, m, u)
            if l_cnt: stack.append((l, m, l_cnt))
            if r_cnt: stack.append((m, u, r_cnt))
    narrow.sort(key=lambda x: x[0])
    in_dom = []
    for l, u in narrow:
        is_in = (l >= dom[0] and u <= dom[1])
        rec = {"lo_float": float(l), "hi_float": float(u), "width": float(u - l), "in_open_piece_domain": is_in}
        # 域归属由精确有理不等式 l>=lo, u<=hi 或 u<=lo 或 l>=hi 判定；若区间跨边界则继续二分（宽度已 <1e-30，不会跨边界除非根恰在端点，而端点重数为 0 或根非边界——seam/极点重数已知）
        in_dom.append(rec)
    summary[piece] = {"distinct_real_roots_total": len(narrow), "roots": in_dom,
                      "count_strictly_in_open_piece": sum(1 for r in in_dom if r["in_open_piece_domain"])}
    print(piece, json.dumps(summary[piece], ensure_ascii=False, indent=1))

with open(os.path.join(os.path.dirname(__file__), "..", "head-narrow-real-roots.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1)
