# -*- coding: utf-8 -*-
r"""torso_pseudo_root_branch_origin_verify.py — TORSO 结式根在三次方程 S(t)=u^p 三个实根分支上的归属核验。

对 torso-pseudo-root-residual-check.json 中已精确定位的每个 u* 区间（宽度 <= 2^-100），
三次方程 S(t)=3t²-2t³ = u^p（u*∈(0,1) => 0 < u*^p < 1）在 ℝ 上恰有 3 个实根，分别严格位于：
  N: (-1, 0)  — S(-1)=5 > 1 >= u^p, S(0)=0 <= u^p
  M: (0, 1)   — S(0)=0 <= u^p, S(1)=1 >= u^p（目标逆分支 t∈[0,1]）
  P: (1, 3/2) — S(1)=1 >= u^p, S(3/2)=0 <= u^p
因 S 在 (-∞,0] 严格递减、在 [0,1] 严格递增、在 [1,3/2] 严格递减，以上三开区间各含唯一根。
本脚本用精确有理二分构造包含各分支 t~ 的紧区间（S(a)<=target<=S(b) 不变量），再用精确 Fraction 区间 Horner 求 E1 区间。
"""
import sys, os, json, time
from fractions import Fraction as F

sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor_torso"))
import exact_math as em
import torso_exact as te

DATA = os.path.abspath(os.path.join(HERE, "..", "data"))
OUT = os.path.join(DATA, "torso-pseudo-root-branch-origin.json")


def mul_iv(a, b):
    vals = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(vals), max(vals))


def b_iv_eval(biv_poly, t_lo, t_hi, u_lo, u_hi):
    def poly_u_eval(coeffs_u, u0lo, u0hi):
        ilo, ihi = coeffs_u[-1], coeffs_u[-1]
        for k in range(len(coeffs_u) - 2, -1, -1):
            v1 = (ilo * u0lo, ilo * u0hi, ihi * u0lo, ihi * u0hi)
            ilo, ihi = min(v1) + coeffs_u[k], max(v1) + coeffs_u[k]
        return (ilo, ihi)
    total = (F(0), F(0))
    for k in range(len(biv_poly) - 1, -1, -1):
        cu = biv_poly[k]
        term = poly_u_eval(cu, u_lo, u_hi) if any(c != 0 for c in cu) else (F(0), F(0))
        total = mul_iv(total, (t_lo, t_hi))
        total = (total[0] + term[0], total[1] + term[1])
    return total

assert b_iv_eval([[F(3)], [F(0)], [F(0), F(1)]], F(2), F(2), F(5), F(5)) == (F(23), F(23)), "b_iv_eval self-test failed"


def S_val(t):
    return t * t * (F(3) - F(2) * t)


def solve_branch(target, a, b):
    assert S_val(a) >= target >= S_val(b), (float(S_val(a)), float(target), float(S_val(b)))
    # 单调方向：先判断是递减支还是递增支
    inc = S_val(b) >= S_val(a)  # 在 (0,1) 递增
    a0, b0 = a, b
    if inc:
        for _ in range(115):
            m = (a0 + b0) / 2
            if S_val(m) < target:
                a0 = m
            else:
                b0 = m
    else:
        for _ in range(115):
            m = (a0 + b0) / 2
            if S_val(m) > target:
                a0 = m
            else:
                b0 = m
    lo, hi = min(a0, b0), max(a0, b0)
    assert S_val(lo) >= target and S_val(hi) <= target if not inc else (S_val(lo) <= target <= S_val(hi))
    return lo, hi


prev = json.load(open(os.path.join(DATA, "torso-pseudo-root-residual-check.json"), encoding="utf-8"))
QUERIES = {
    "sample_round2": (F(3, 10), F(2, 5), F(1, 10)),
    "degenerate_axis": (F(0), F(2, 5), F(0)),
}
SEGS = {2: te.SEGMENTS[1], 5: te.SEGMENTS[4]}

out_cases = []
t_start = time.time()
for case in prev["cases"]:
    qname, sidx = case["query"], case["seg"]
    seg = SEGS[sidx]
    p_exp = seg["p"]
    px, py, pz = QUERIES[qname]
    E1, C, A, N, R, y = te.build_E1_frac(seg, px, py, pz)
    # 从精确有理区间宽度为 0 的 float 不可直接用；重算精确 u 区间（从 root 文件只存了 float，故重算精确根区间）
    # 为避免依赖 float，直接从原始 res 精确二分重现 u 区间：
    raw = json.load(open(os.path.join(DATA, "torso-raw-resultant-%s-seg%d.json" % (qname, sidx)), encoding="utf-8"))
    res = [F(int(n), int(d)) for n, d in raw["res_coeffs_num_den"]]
    cur = list(res)
    while len(cur) > 1 and cur[0] == 0:
        cur = cur[1:]
    q, r0, rc = seg["q"], seg["r0"], seg["rc"]
    R_int = [F(0)] * (q + 1)
    R_int[0] = r0.numerator * rc.denominator
    R_int[q] = rc.numerator * r0.denominator
    def poly_divmod(a, b):
        a = [F(c) for c in em.trim(a)]
        b = [F(c) for c in em.trim(b)]
        q_ = [F(0)] * max(1, (len(a) - len(b) + 1))
        while len(a) >= len(b) and not (len(a) == 1 and a[0] == 0):
            k = len(a) - len(b)
            c = a[-1] / b[-1]
            q_[k] = c
            for j in range(len(b)):
                a[k + j] -= c * b[j]
            while len(a) > 1 and a[-1] == 0:
                a.pop()
            if len(a) == 1 and a[0] == 0:
                break
        return em.trim(q_), em.trim(a)
    for _ in range(6):
        cur, rem = poly_divmod(cur, R_int)
        assert em.is_zero(rem)
    roots_u = []
    for r in case["roots"]:
        # 只在预期非退化分支（有根）里重现：以 float 上下邻域 2^-20 为宽括号精确二分单根
        mid_f = r["u_iv_float"][0]
        lF = F(int(mid_f * (1 << 25)) - 2, 1 << 25)
        hF = F(int(mid_f * (1 << 25)) + 2, 1 << 25)
        # 扩张到异号
        while em.poly_eval(cur, lF) * em.poly_eval(cur, hF) > 0 and (hF - lF) < F(1, 10):
            lF *= F(9, 10) if lF > 0 else F(11, 10)
            hF += F(1, 10000)
        # 直接二分找附近变号区间：在 (0,1) 小窗口内扫描 1/2^k 网格
        found = None
        lo_w = max(F(0), F(int(mid_f * 65536) - 4, 65536))
        hi_w = min(F(1), F(int(mid_f * 65536) + 5, 65536))
        NPTS = 64
        pts = [lo_w + (hi_w - lo_w) * i / NPTS for i in range(NPTS + 1)]
        for i in range(NPTS):
            if em.poly_eval(cur, pts[i]) * em.poly_eval(cur, pts[i + 1]) < 0:
                lF, hF, flo = pts[i], pts[i + 1], em.poly_eval(cur, pts[i])
                for _ in range(300):
                    if hF - lF <= F(1, 2 ** 110):
                        break
                    m = (lF + hF) / 2
                    mv = em.poly_eval(cur, m)
                    if mv == 0:
                        lF = hF = m
                        break
                    if (flo > 0) == (mv > 0):
                        lF, flo = m, mv
                    else:
                        hF = m
                found = (lF, hF)
                break
        roots_u.append(found)
    case_out = {"query": qname, "seg": sidx, "p": p_exp, "branch_results": []}
    for idx, (ulo, uhi) in enumerate(roots_u):
        assert ulo is not None
        ulp, uhp = ulo ** p_exp, uhi ** p_exp
        # 目标 value 区间 [ulp, uhp]：各分支求 t_lo 对应 ulp、t_hi 对应 uhp
        # 对单调支：t* 区间 = [solve(target=ulp 下端), solve(target=uhp 上端)] 用保守外包
        b_rec = {"root_index": idx, "u_float": float((ulo + uhi) / 2), "branches": {}}
        specs = [
            ("N_t_negative", F(-1), F(0), True),
            ("M_target_0_1", F(0), F(1), False),
            ("P_t_above_1", F(1), F(3, 2), True),
        ]
        for bname, ba, bb, dec in specs:
            # 求最小 t 使 S(t) >= ulp 与最大 t 使 S(t) <= uhp 的保守闭区间
            # 通用法：把 target 拆成两个精确有理目标，直接求 S(t)=target 的根区间 [la,ha] 与 [lb,hb] 后取外包
            def one_root_interval(target):
                a, b = ba, bb
                # 单调递增或递减统一处理：二分保持根在 [a,b] 内（以 S 中值与 target 比较）
                inc = S_val(b) > S_val(a)
                for _ in range(115):
                    m = (a + b) / 2
                    sm = S_val(m)
                    if (inc and sm < target) or ((not inc) and sm > target):
                        a = m
                    else:
                        b = m
                lo, hi = min(a, b), max(a, b)
                # 验证 target 在 [S(lo),S(hi)] 或 [S(hi),S(lo)] 内
                s_lo, s_hi = S_val(lo), S_val(hi)
                assert min(s_lo, s_hi) <= target <= max(s_lo, s_hi)
                return lo, hi
            la, ha = one_root_interval(ulp)
            lb, hb = one_root_interval(uhp)
            t_lo, t_hi = min(la, lb), max(ha, hb)
            e_lo, e_hi = b_iv_eval(E1, t_lo, t_hi, ulo, uhi)
            excl0 = (e_lo > 0 or e_hi < 0)
            b_rec["branches"][bname] = {
                "t_iv_float": [float(t_lo), float(t_hi)],
                "t_iv_width_float": float(t_hi - t_lo),
                "E1_interval_excludes_zero_proved_exact": excl0,
                "E1_abs_lower_bound_float": float(max(abs(e_lo), abs(e_hi)) if (e_lo > 0 or e_hi < 0) else F(0)),
                "E1_interval_width_float": float(e_hi - e_lo),
            }
        case_out["branch_results"].append(b_rec)
    out_cases.append(case_out)
    print(qname, "seg", sidx, "done", round(time.time() - t_start, 2), flush=True)
    for rb in case_out["branch_results"]:
        summary = {k: (v["E1_interval_excludes_zero_proved_exact"], round(v["E1_abs_lower_bound_float"], 7)) for k, v in rb["branches"].items()}
        print("  root", rb["root_index"], "u~", round(rb["u_float"], 7), summary, flush=True)

out = {
    "schema": "q12-t3-torso-pseudo-root-branch-origin/v1",
    "meaning": "Res_t(E1,C)(u*)=0 只要求存在某公共根 t~。若 M_target_0_1 分支 E1 区间严格排除 0（精确证明）而另一分支 E1 区间含 0（相容），则说明该结式根来自越界 t 分支，被 R2 代码 L1317-1372 未做 E1(t*)=0 检查而误作 [0,1] 分支候选。",
    "cases": out_cases,
}
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("WROTE", OUT)
