# -*- coding: utf-8 -*-
"""head_clean_roots.py — 除掉已知端点因子 (v-1)(v+1) 后精确统计各分段开区间实根并窄化区间。"""
import sys, os, json
from fractions import Fraction as Fr
sys.set_int_max_str_digits(0)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_math as em

out = {}
for piece, dom in [("I", (Fr(-1), Fr(1, 4))), ("II", (Fr(1, 4), Fr(1)))]:
    data = json.load(open(os.path.join(os.path.dirname(__file__), "..", f"head_R_piece_{piece}_exact_summary.json"), encoding="utf-8"))
    sf = [Fr(n) / Fr(d) for n, d in data["R_sf_coeffs_numerator_denominator"]]
    Q = em.poly_div_exact(em.poly_div_exact(sf, [Fr(1), Fr(1)]), [-Fr(1), Fr(1)])
    chain = em.sturm_chain(Q)
    # 全域 (-2,2) 实根数与域内实根数
    n_all = em.sturm_roots_in_open(chain, Fr(-2), Fr(2))
    n_dom = em.sturm_roots_in_open(chain, dom[0], dom[1])
    # 直接对域内开区间 (lo, hi) 用栈式 Sturm 二分隔离（端点非根：先验证 poly_eval != 0）
    assert em.poly_eval(Q, dom[0]) != 0 and em.poly_eval(Q, dom[1]) != 0
    stack = [(dom[0], dom[1], em.sturm_roots_in_open(chain, dom[0], dom[1]))]
    intervals = []
    while stack:
        l, u, c = stack.pop()
        if c == 0: continue
        if c == 1 and (u - l) < Fr(1, 2**90):
            intervals.append((l, u)); continue
        m = (l + u) / 2
        assert em.poly_eval(Q, m) != 0
        lc = em.sturm_roots_in_open(chain, l, m)
        rc = em.sturm_roots_in_open(chain, m, u)
        assert lc + rc == c
        if lc: stack.append((l, m, lc))
        if rc: stack.append((m, u, rc))
    intervals.sort(key=lambda x: x[0])
    # 每个区间内的根对应的真实驻点 v（区间中值近似）与局部最小对照
    recs = [{"lo": str(l), "hi": str(u), "lo_float": float(l), "hi_float": float(u), "mid_float": float((l+u)/2)} for l, u in intervals]
    out[piece] = {
        "Q_degree_after_removing_v_pm_1": em.deg(Q),
        "Q_real_roots_all": n_all,
        "Q_real_roots_in_open_piece_domain": n_dom,
        "isolated_root_intervals_in_piece_domain_count": len(intervals),
        "intervals": recs,
    }
    print(piece, "deg Q=", em.deg(Q), "real roots all=", n_all, "in open piece=", n_dom)
    for r in recs:
        print("   root mid:", r["mid_float"], "interval width:", r["hi_float"] - r["lo_float"])

with open(os.path.join(os.path.dirname(__file__), "..", "head-domain-interior-real-roots.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
