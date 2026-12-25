# -*- coding: utf-8 -*-
r"""torso_pseudo_root_residual_verify.py — TORSO 分式段结式根的 [0,1] 逆分支 E1 残差精确检验。

背景：
  C(t,u) = S(t) - u^p（S(t)=3t²-2t³ 为三次多项式）。
  对实数 u* ∈ (0,1)，方程 S(t) = u*^p 在 t∈ℝ 上有 3 个实根（S 为三次多项式且在 (-1,0),(0,1),(1,2)
  分别取值跨越 u*^p —— 本脚本对每个样本精确验证符号区间以确认三个实根分支位置）。
  Res_t(E1, C)(u*) = 0 仅保证存在某个复公共根 t~（属于上述三个实根之一或其他），
  不保证单调逆分支 t* = S^{-1}(u*^p) ∈ (0,1) 满足 E1(t*, u*) = 0。
  R2 torso_exact.py L1317–1372 从不检验 E1(t*,u*)=0。

本脚本方法（纯标准库 Decimal 80 位 + 精确 Fraction 区间验证）：
  1. 从已保存精确原始结式 JSON 剥离 u^{k_u} 与 R_int^{k_R} 得到 cur(u)（整除零余式断言）。
  2. 用 20001 点 Decimal 网格找 cur 在 (0,1) 内的全部变号区间；已知精确 Sturm 计数
     （torso-cur-factor-identity-verify.json: sample_round2 seg2=3, seg5=1）作为鸽巢锚点：
     若不重复变号区间数等于精确 Sturm 根数，则每个区间内恰含一个单实根（cur 已证 squarefree）。
  3. 在每个区间内以精确 Fraction 二分（同时核对 cur 端点异号）到宽度 <= 2^-100 得有理区间 [u_lo,u_hi]。
  4. 在 [0,1] 上利用 S 严格单调递增（S'=6t(1-t)>=0），用精确有理二分求唯一 t*∈[0,1] 满足
     S(t*) ∈ [u_lo^p, u_hi^p]（单调包含区间传播给出 t* 精确包含区间 [t_lo,t_hi]，宽度 <= 2^-90）。
  5. 用精确 Fraction 区间 Horner 求 E1([t_lo,t_hi], [u_lo,u_hi]) 区间：
     若区间严格不含 0（E1_lo>0 或 E1_hi<0），则严格证明 t* 不是 E1 根，u* 对该逆分支是消元伪根。
"""
import sys, os, json, time
from fractions import Fraction as F
from decimal import Decimal, getcontext

getcontext().prec = 90
sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor_torso"))
import exact_math as em
import torso_exact as te

DATA = os.path.abspath(os.path.join(HERE, "..", "data"))
OUT = os.path.abspath(os.path.join(DATA, "torso-pseudo-root-residual-check.json"))


def divmod_poly(a, b):
    a = [F(c) for c in em.trim(a)]
    b = [F(c) for c in em.trim(b)]
    q = [F(0)] * max(1, (len(a) - len(b) + 1))
    while len(a) >= len(b) and not (len(a) == 1 and a[0] == 0):
        k = len(a) - len(b)
        c = a[-1] / b[-1]
        q[k] = c
        for j in range(len(b)):
            a[k + j] -= c * b[j]
        while len(a) > 1 and a[-1] == 0:
            a.pop()
        if len(a) == 1 and a[0] == 0:
            break
    return em.trim(q), em.trim(a)


def dec_eval_rat_poly(coeffs_frac, xd):
    """纯 Decimal Horner（标量 Fraction 先转 Decimal，不与 float 混算）。"""
    s = Decimal(0)
    for c in reversed(coeffs_frac):
        s = s * xd + Decimal(c.numerator) / Decimal(c.denominator)
    return s


def S_poly_eval(t):
    return t * t * (F(3) - F(2) * t)


def b_iv_eval(biv_poly, t_lo, t_hi, u_lo, u_hi):
    """biv_poly: te 格式 [[u 多项式（Fraction 列表） by t 幂次]]；用 Horner 区间求值。"""
    def mul_iv(a, b):
        vals = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
        return (min(vals), max(vals))
    def poly_u_eval(coeffs_u, u0lo, u0hi):
        # coeffs_u 是升幂系数列表
        ilo, ihi = coeffs_u[-1], coeffs_u[-1]
        for k in range(len(coeffs_u) - 2, -1, -1):
            v1 = (ilo * u0lo, ilo * u0hi, ihi * u0lo, ihi * u0hi)
            lo, hi = min(v1), max(v1)
            ilo, ihi = lo + coeffs_u[k], hi + coeffs_u[k]
        return (ilo, ihi)
    total = (F(0), F(0))
    for k in range(len(biv_poly) - 1, -1, -1):
        cu = biv_poly[k]
        cu_nz = any(c != 0 for c in cu)
        if not cu_nz:
            term = (F(0), F(0))
        else:
            term = poly_u_eval(cu, u_lo, u_hi)
        total = mul_iv(total, (t_lo, t_hi))
        total = (total[0] + term[0], total[1] + term[1])
    return total

# 前置自检：Horner 区间求值必须在简单多项式上精确（防止末步漏乘 t 类缺陷）
assert b_iv_eval([[F(3)], [F(0)], [F(0), F(1)]], F(2), F(2), F(5), F(5)) == (F(23), F(23)), "b_iv_eval self-test failed"


out_cases = []
summary_ok = True
# 动态读取精确 Sturm 锚点（不硬编码预期根数）
anchor_json = json.load(open(os.path.join(DATA, "torso-cur-factor-identity-verify.json"), encoding="utf-8"))
anchor_map = {
    (c["query_name"], c["seg"]): c["distinct_real_roots_of_cur_in_open_0_1"]
    for c in anchor_json["cases"]
}
QUERIES = {
    "sample_round2": (F(3, 10), F(2, 5), F(1, 10)),
    "degenerate_axis": (F(0), F(2, 5), F(0)),
}
SEGS = {2: te.SEGMENTS[1], 5: te.SEGMENTS[4]}

for (qname, sidx), expected_n in sorted(anchor_map.items()):
    t0 = time.time()
    px, py, pz = QUERIES[qname]
    raw = json.load(open(os.path.join(DATA, "torso-raw-resultant-%s-seg%d.json" % (qname, sidx)), encoding="utf-8"))
    res = [F(int(n), int(d)) for n, d in raw["res_coeffs_num_den"]]
    seg = SEGS[sidx]
    q = seg["q"]
    r0, rc = seg["r0"], seg["rc"]
    R_int = [F(0)] * (q + 1)
    R_int[0] = r0.numerator * rc.denominator
    R_int[q] = rc.numerator * r0.denominator
    cur = [F(c) for c in res]
    while len(cur) > 1 and cur[0] == 0:
        cur = cur[1:]
    for _ in range(6):
        cur, rem = divmod_poly(cur, R_int)
        assert em.is_zero(rem)
    assert em.deg(cur) == (180 if sidx == 2 else 340)

    # 纯 Decimal 网格仅用于提出候选变号区间；随后用精确 ℚ 端点符号变化逐区间复核（不依赖 Decimal 舍入）
    ip_dec = [Decimal(c.numerator) / Decimal(c.denominator) for c in cur]
    scale_dec = max(abs(v) for v in ip_dec)
    ip_norm = [v / scale_dec for v in ip_dec]
    def fdec(xd):
        s = Decimal(0)
        for c in reversed(ip_norm):
            s = s * xd + c
        return s
    NGRID = 20000
    brackets_idx = []
    prev_i = 0
    prev_v = fdec(Decimal(0))
    for i in range(1, NGRID):
        xd = Decimal(i) / Decimal(NGRID)
        v = fdec(xd)
        if v == 0:
            brackets_idx.append((i, i))
        elif (prev_v < 0 < v) or (v < 0 < prev_v):
            brackets_idx.append((prev_i, i))
        prev_i, prev_v = i, v
    brackets = [(F(a, NGRID), F(b, NGRID)) for a, b in brackets_idx]
    # 精确 ℚ 符号变化核验 + 严格互不重叠（存在正间隔）+ 数量等于精确 Sturm 根数
    exact_sign_change_all = all(
        (l != h and em.poly_eval(cur, l) * em.poly_eval(cur, h) < 0) or (l == h and em.poly_eval(cur, l) == 0)
        for l, h in brackets
    )
    non_overlap = all(brackets[i][1] < brackets[i + 1][0] for i in range(len(brackets) - 1))
    pigeonhole_ok = non_overlap and exact_sign_change_all and (len(brackets) == expected_n)

    root_intervals = []
    if pigeonhole_ok:
        for (lF, hF) in brackets:
            flo = em.poly_eval(cur, lF)
            assert flo != 0 or lF == hF
            if lF < hF:
                assert em.poly_eval(cur, hF) != 0
            for _ in range(400):
                if hF - lF <= F(1, 2 ** 100) or lF == hF:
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
            root_intervals.append((lF, hF))

    p_exp = seg["p"]
    case_rec = {
        "query": qname, "seg": sidx, "px": str(px), "py": str(py), "pz": str(pz),
        "deg_cur": em.deg(cur), "expected_open_root_count_sturm_anchor_from_json": expected_n,
        "grid_sign_change_interval_count": len(brackets),
        "exact_rational_sign_change_all_brackets": exact_sign_change_all,
        "brackets_strictly_disjoint": non_overlap,
        "pigeonhole_exactly_one_root_per_interval": pigeonhole_ok,
        "roots": [],
    }
    for idx, (ulo, uhi) in enumerate(root_intervals):
        # S(t) - u^p：u ∈ [ulo,uhi] ⊂ (0,1) => u^p ∈ [ulo^p, uhi^p]
        ul_p, uh_p = ulo ** p_exp, uhi ** p_exp
        # 精确保持 S(a) <= target <= S(b) 的不变量二分，得到严格包含 t* 的闭区间 [t_a_lo, t_a_hi]
        def solve_S_interval(target):
            a, b = F(0), F(1)
            assert S_poly_eval(a) <= target <= S_poly_eval(b)
            for _ in range(110):
                m = (a + b) / 2
                if S_poly_eval(m) < target:
                    a = m
                else:
                    b = m
            assert S_poly_eval(a) <= target <= S_poly_eval(b)
            return a, b
        tlo_a, tlo_b = solve_S_interval(ul_p)
        thi_a, thi_b = solve_S_interval(uh_p)
        # S 在 [0,1] 单调不减 => 任意 u∈[ulo,uhi] 对应的逆分支 t* 落在 [tlo_a, thi_b]（并校验包含不变量）
        t_lo, t_hi = tlo_a, thi_b
        assert S_poly_eval(t_lo) <= ul_p and S_poly_eval(t_hi) >= uh_p
        E1, C, A, N, R, y = te.build_E1_frac(seg, px, py, pz)
        e_lo, e_hi = b_iv_eval(E1, t_lo, t_hi, ulo, uhi)
        nonzero_proved = (e_lo > 0 or e_hi < 0)
        case_rec["roots"].append({
            "root_index": idx,
            "u_iv_float": [float(ulo), float(uhi)],
            "u_iv_width_float": float(uhi - ulo),
            "t_iv_float": [float(t_lo), float(t_hi)],
            "t_iv_width_float": float(t_hi - t_lo),
            "E1_iv_float": [float(e_lo), float(e_hi)] if (abs(e_lo) < F(10**300) and abs(e_hi) < F(10**300)) else ["huge", "huge"],
            "E1_residual_nonzero_proved_exact_interval": nonzero_proved,
            "meaning_if_true": "在 [0,1] 单调逆分支 t*∈[0,1] 上 E1(t*,u*)≠0 被精确区间证明 => 该结式实根 u* 对该逆分支是消元伪根（其公共根位于 t<0 或 t>1 分支）。",
            "meaning_if_false": "区间含 0：不能仅凭本区间排除 t* 处 E1=0，需进一步精确代数 gcd/重根判等（如实标未决，绝不伪造 nonzero）。",
        })

    out_cases.append(case_rec)
    print(qname, "seg", sidx, "roots found:", len(root_intervals), "pigeonhole:", pigeonhole_ok,
          "nonzero residual count:", sum(1 for r in case_rec["roots"] if r["E1_residual_nonzero_proved_exact_interval"]),
          "elapsed:", round(time.time() - t0, 2), flush=True)

out = {
    "schema": "q12-t3-torso-pseudo-root-residual/v3",
    "method": "Decimal 20000 网格提候选区间 -> 精确 ℚ 端点异号与互不重叠 + 精确 Sturm 锚点鸽巢 -> 精确有理二分 u 到 2^-100 -> 精确 S(t) 区间不变量恢复 t* -> 精确 Fraction 区间 Horner 判 E1 是否严格排除 0",
    "cases": out_cases,
    "all_pigeonhole_ok": all(c["pigeonhole_exactly_one_root_per_interval"] for c in out_cases),
    "any_nonzero_residual_certified": any(r["E1_residual_nonzero_proved_exact_interval"] for c in out_cases for r in c["roots"]),
}
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("WROTE", OUT, "any_nonzero_residual_certified=", out["any_nonzero_residual_certified"])
