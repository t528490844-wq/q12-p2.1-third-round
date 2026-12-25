# -*- coding: utf-8 -*-
r"""head_lagrange36_corrected.py — HEAD Lagrange 消元 deg R <= 36 的完整独立推导与修正核验。

几何与坐标（HEAD 横向椭圆截面随下颌函数 J(v) 缩放）：
  v = jy = (y-cy)/ry，ry = 7/50，rx = 49/400，rz = 31/250。
  曲面上点 (X,Z,y) = (rx*J(v)*w*cosθ + cx, rz*J(v)*w*sinθ + cz, cy + ry*v)，w = sqrt(1-v²)。
  相对中心坐标 x' = X-cx, z' = Z-cz：
  x'²/(rx² J²) + z'²/(rz² J²) = 1-v²  <=>  g := x'²/rx² + z'²/rz² - G(v) = 0，G(v) = J(v)²(1-v²)。
  目标距离平方 f = x'² + z'² + (ry*v - py_off)²，其中 pu = px-cx, pv = pz-cz, py_off = py-cy。
  LICQ：开面片内 J(v)>=4/5>0 且 1-v²>0，故曲面上 (x',z') != (0,0)，∇g=(2x'/rx², 2z'/rz²)≠0。

Lagrangian：mathcal{L} = f + λ*g（λ 为拉格朗日乘子）
  ∂L/∂x' = 0 => x' = pu*rx²/(λ+rx²)
  ∂L/∂z' = 0 => z' = pv*rz²/(λ+rz²)
  ∂L/∂y  = 2(y-py) - λ*G'(v)/ry = 0 => 2(ry*v - py_off) = λ*G'(v)/ry
  两边乘 ry：2*ry*(ry*v - py_off) - λ*G'(v) = 0，即
  L_corr(λ,v) = 2*ry²*v - 2*ry*py_off - λ*dG(v) = 0。
约束通分 C（乘 (λ+rx²)²(λ+rz²)²，分母根单独审查）：
  C(λ,v) = pu²*rx²*(λ+rz²)² + pv²*rz²*(λ+rx²)² - G(v)*(λ+rx²)²*(λ+rz²)² = 0。

上游 verify_complex_algebra_and_comparator.py L224–227 的 L_up = ry*v - py_off - (λ/ry)*dG(v)
把 λ*dG 项写成了正确值（L_corr/(2ry) 中该项为 -λ*dG/(2ry)）的 2 倍，漏掉 ∂f/∂y 的因子 2。

形式次数上界完整展开：
  deg_λ C = 4（首项 -lc(G) λ^4，lc(G)=-16384/390625 ≠ 0，与查询点无关）；
  Piece I: deg_v G = 8, deg_v dG = 7 => deg_v C <= 8, deg_v L_corr <= 7。
  固定 5x5 Sylvester（1 行 C + 4 行 L_corr）行列式每一项恰取 1 个 C 系数乘 4 个 L_corr 系数，
  故每项 v 次数 <= 1*8 + 4*7 = 36。
  Piece II: G = 1-v² => deg_v C <= 2, deg_v dG = 1 => deg_v L_corr <= 1，故 deg_v R <= 1*2 + 4*1 = 6。
  形式矩阵固定 5x5，矩阵元素求值（环同态 P(v) -> P(v0)）与行列式可交换，因此固定 5x5 矩阵在
  节点 v0 的 Bareiss 行列式精确等于形式多项式 R(v0)（不做逐点 trim），37/7 个互异有理节点牛顿
  插值由多项式次数上界唯一确定形式多项式 R(v)，另用 20 个新节点逐点全等核验。
"""
import sys, os, json, time
from fractions import Fraction as F
from math import lcm

sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
T3 = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(T3, "TORSO-proof-closure", "scripts", "vendor_torso"))
import exact_math as em
import torso_exact as te
import head_jaw_exact as hj

OUT_DIR = os.path.abspath(os.path.join(HERE, ".."))
RX, RZ, RY = F(49, 400), F(31, 250), F(7, 50)


def p2_clean(d):
    return {k: v for k, v in d.items() if v != 0}


def p2_poly_lambda_at_v(p2, v0):
    by_i = {}
    for (i, j), c in p2.items():
        by_i[i] = by_i.get(i, F(0)) + c * (v0 ** j)
    n = max(by_i.keys(), default=-1)
    return em.trim([by_i.get(i, F(0)) for i in range(n + 1)])


def det_bareiss_frac(M):
    # 精确有理高斯消元（保留函数名兼容调用；实现已替换为带行交换的精确分数消元）
    n = len(M)
    A = [[F(x) for x in row] for row in M]
    det = F(1)
    for k in range(n):
        piv = None
        for i in range(k, n):
            if A[i][k] != 0:
                piv = i
                break
        if piv is None:
            return F(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        pv = A[k][k]
        det *= pv
        for i in range(k + 1, n):
            if A[i][k] == 0:
                continue
            f = A[i][k] / pv
            for j in range(k, n):
                A[i][j] -= f * A[k][j]
    return det


def sylvester_formal_5x5_at_v(C, L, v0):
    # m_lam(C)=4, n_lam(L)=1：1 行 C + 4 行 L，固定 5x5
    M = [[F(0)] * 5 for _ in range(5)]
    pf = p2_poly_lambda_at_v(C, v0)
    pg = p2_poly_lambda_at_v(L, v0)
    for j in range(5):
        if j < len(pf):
            M[0][4 - j] = pf[j]
    for s in range(4):
        for j in range(2):
            if j < len(pg):
                M[1 + s][s + (1 - j)] = pg[j]
    return det_bareiss_frac(M)


def interp_newton_frac(xs, ys):
    assert len(xs) == len(set(xs))
    n = len(xs)
    dd = [F(y) for y in ys]
    coef = []
    for k in range(n):
        coef.append(dd[0])
        for i in range(n - 1 - k):
            dd[i] = (dd[i + 1] - dd[i]) / (xs[i + k + 1] - xs[i])
    poly = [F(0)]
    basis = [F(1)]
    for k in range(n):
        poly = em.poly_add(poly, em.poly_scale(basis, coef[k]))
        basis = em.poly_mul(basis, [-xs[k], F(1)])
    return em.trim(poly)


def to_int_prim(p_frac):
    den = 1
    for c in p_frac:
        den = lcm(den, c.denominator)
    ints = te.ip_trim([int(c * den) for c in p_frac])
    ints = te._ip_primitive(ints)
    if ints[-1] < 0:
        ints = [-x for x in ints]
    return ints


def div_linear_int(p_int, r_frac):
    q_frac, rem = em.poly_divmod([F(x) for x in p_int], [-r_frac, F(1)])
    assert em.is_zero(rem), f"linear factor division failed at {r_frac}"
    return to_int_prim(q_frac)


def strip_endpoints_int(p_int, endpoints):
    f = list(p_int)
    for ep in endpoints:
        while te.ip_sign_at_frac(f, ep.numerator, ep.denominator) == 0:
            f = div_linear_int(f, ep)
    return f


def open_count_chain(f_sqfree_int, lo, hi):
    assert te.ip_sign_at_frac(f_sqfree_int, lo.numerator, lo.denominator) != 0
    assert te.ip_sign_at_frac(f_sqfree_int, hi.numerator, hi.denominator) != 0
    ch = te._ip_sturm_chain(f_sqfree_int)
    return te._ip_variations(ch, lo) - te._ip_variations(ch, hi)


def isolate_open_roots_int(p_sf_int, a, b, target_width=F(1, 2 ** 60)):
    f0 = strip_endpoints_int(p_sf_int, [a, b])
    if len(f0) == 1:
        return []
    results = []
    stack = [(f0, a, b)]
    total_n = open_count_chain(f0, a, b)
    while stack:
        pf, lo, hi = stack.pop()
        n = open_count_chain(pf, lo, hi)
        assert n >= 0
        if n == 0:
            continue
        if n == 1 and (hi - lo) <= target_width:
            results.append({"type": "interval", "lo": lo, "hi": hi})
            continue
        mid = (lo + hi) / 2
        if te.ip_sign_at_frac(pf, mid.numerator, mid.denominator) == 0:
            pf_left = div_linear_int(pf, mid)
            results.append({"type": "point", "value": mid})
            stack.append((pf_left, lo, mid))
            stack.append((pf_left, mid, hi))
        else:
            stack.append((pf, lo, mid))
            stack.append((pf, mid, hi))
    results.sort(key=lambda r: (r["lo"] + r["hi"]) / 2 if r["type"] == "interval" else r["value"])
    assert len(results) == total_n
    return results


def interval_poly_eval(p, lo, hi):
    if lo == hi:
        v = em.poly_eval(p, lo)
        return v, v
    ilo = ihi = p[-1]
    for k in range(len(p) - 2, -1, -1):
        vals = [ilo * lo, ilo * hi, ihi * lo, ihi * hi]
        ilo, ihi = min(vals) + p[k], max(vals) + p[k]
    return ilo, ihi


def interval_mul(a, b):
    vals = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
    return min(vals), max(vals)


def interval_sq(a):
    if a[0] <= 0 <= a[1]:
        return F(0), max(a[0] * a[0], a[1] * a[1])
    return min(a[0] * a[0], a[1] * a[1]), max(a[0] * a[0], a[1] * a[1])


def interval_div(a, b):
    assert b[1] < 0 or b[0] > 0, f"denominator interval contains zero: {b}"
    return interval_mul(a, (1 / b[1], 1 / b[0]))


def piece_data(piece):
    J = hj.piece_jaw_coeffs(piece)
    dom = (F(-1), F(1, 4)) if piece == "I" else (F(1, 4), F(1))
    G = em.poly_mul(em.poly_mul(J, J), [F(1), F(0), F(-1)])
    dG = em.poly_deriv(G)
    return J, G, dG, dom


def build_CL(piece, pu, pv, py_off, kind="corr"):
    _, G, dG, _ = piece_data(piece)
    A2 = em.poly_mul([RX * RX, F(1)], [RX * RX, F(1)])
    B2 = em.poly_mul([RZ * RZ, F(1)], [RZ * RZ, F(1)])
    AB2 = em.poly_mul(A2, B2)
    C = {}
    for i, c in enumerate(em.poly_scale(B2, pu * pu * RX * RX)):
        C[(i, 0)] = C.get((i, 0), F(0)) + c
    for i, c in enumerate(em.poly_scale(A2, pv * pv * RZ * RZ)):
        C[(i, 0)] = C.get((i, 0), F(0)) + c
    for i, ca in enumerate(AB2):
        for j, cg in enumerate(G):
            C[(i, j)] = C.get((i, j), F(0)) - ca * cg
    C = p2_clean(C)
    if kind == "corr":
        L = {(0, 1): 2 * RY * RY, (0, 0): -2 * RY * py_off}
        for j, c in enumerate(dG):
            L[(1, j)] = L.get((1, j), F(0)) - c
    elif kind == "up":
        L = {(0, 1): RY, (0, 0): -py_off}
        for j, c in enumerate(dG):
            L[(1, j)] = L.get((1, j), F(0)) - c / RY
    else:
        raise ValueError(kind)
    return C, p2_clean(L), G, dG


def compute_formal_R(C, L, deg_v_bound):
    xs = []
    k = 0
    while len(xs) < deg_v_bound + 1:
        cand = F(19 + 13 * k, 29) + F(k % 7, 31)
        if cand not in xs:
            xs.append(cand)
        k += 1
    ys = [sylvester_formal_5x5_at_v(C, L, x) for x in xs]
    R = interp_newton_frac(xs, ys)
    assert em.deg(R) <= deg_v_bound
    fresh = [F(3001 + 17 * j, 2999) for j in range(20)]
    assert all(em.poly_eval(R, x) == sylvester_formal_5x5_at_v(C, L, x) for x in fresh)
    return em.trim(R), xs, fresh


def squarefree_int_part(R):
    f_int = to_int_prim(R)
    g_int = te._ip_gcd(f_int, te.ip_deriv(f_int))
    sf_int = te._ip_div_exact(f_int, g_int)
    assert sf_int is not None
    return sf_int


def analyze_R_basic(R, piece):
    _, _, _, dom = piece_data(piece)
    sf_int = squarefree_int_part(R)
    Rbound = F(10 ** 6)
    total_real = open_count_chain(sf_int, -Rbound, Rbound)
    n1 = open_count_chain(strip_endpoints_int(sf_int, [F(-1), F(1, 4)]), F(-1), F(1, 4))
    n2 = open_count_chain(strip_endpoints_int(sf_int, [F(1, 4), F(1)]), F(1, 4), F(1))
    iso = isolate_open_roots_int(sf_int, dom[0], dom[1], F(1, 2 ** 60))
    assert len(iso) == (n1 if piece == "I" else n2)
    return {
        "deg_R_actual": em.deg(R),
        "deg_R_sf": len(sf_int) - 1,
        "mult_at_-1_+1_seam_0": [em.multiplicity_at(R, F(-1)), em.multiplicity_at(R, F(1)), em.multiplicity_at(R, F(1, 4)), em.multiplicity_at(R, F(0))],
        "R_sf_real_roots_all": total_real,
        "R_sf_real_roots_piece_I_open": n1,
        "R_sf_real_roots_piece_II_open": n2,
        "R_sf_real_roots_this_piece_open": n1 if piece == "I" else n2,
        "isolated_this_piece_root_count": len(iso),
    }, sf_int, iso


def narrow_root_interval(sf_frac, item, bits=110):
    if item["type"] == "point":
        v = item["value"]
        return v, v
    lo, hi = item["lo"], item["hi"]
    flo = em.poly_eval(sf_frac, lo)
    for _ in range(bits + 5):
        if (hi - lo) <= F(1, 2 ** bits):
            break
        mid = (lo + hi) / 2
        mv = em.poly_eval(sf_frac, mid)
        if mv == 0:
            return mid, mid
        if (flo < 0 and mv < 0) or (flo > 0 and mv > 0):
            lo = mid
        else:
            hi = mid
            flo = mv
    return lo, hi


def analyze_corr_full(R, piece, C, G, dG, pu, pv, py_off):
    basic, sf_int, iso = analyze_R_basic(R, piece)
    sf_frac = [F(x) for x in sf_int]
    N_lam = em.trim([2 * RY * py_off, -2 * RY * RY])   # λ* = N_lam / P1, P1 = -dG
    P1 = [-c for c in dG]

    # K(v) = sum_{i,j} C_{i,j} N_lam^i P1^{4-i} v^j = P1^4 * C(-P0/P1, v)
    K = [F(0)]
    for (i, j), c in C.items():
        term = em.poly_mul(em.poly_mul(em.poly_pow(P1, 4 - i), em.poly_pow(N_lam, i)),
                           em.poly_pow([F(0), F(1)], j))
        K = em.poly_add(K, em.poly_scale(term, c))
    K = em.trim(K)
    q, rem = em.poly_divmod(K, R)
    ratio_ok = em.deg(q) == 0 and em.is_zero(rem) and q[0] != 0
    ratio_c = str(q[0]) if ratio_ok else None

    D_rx = em.poly_add(N_lam, em.poly_scale(P1, RX * RX))  # 分母 (λ*+rx²)*P1 = D_rx
    D_rz = em.poly_add(N_lam, em.poly_scale(P1, RZ * RZ))

    def gcd_deg_sf(p):
        return len(te._ip_gcd(sf_int, to_int_prim(p))) - 1

    # 曲面约束 g = x'²/rx² + z'²/rz² - G 的分子证书（x' = pu*rx²*P1/D_rx）
    term_x = em.poly_scale(em.poly_mul(em.poly_mul(P1, P1), em.poly_mul(D_rz, D_rz)), pu * pu * RX * RX)
    term_z = em.poly_scale(em.poly_mul(em.poly_mul(P1, P1), em.poly_mul(D_rx, D_rx)), pv * pv * RZ * RZ)
    den2 = em.poly_mul(em.poly_mul(D_rx, D_rx), em.poly_mul(D_rz, D_rz))
    g_res_num = em.poly_sub(em.poly_add(term_x, term_z), em.poly_mul(G, den2))
    _, g_rem = em.poly_divmod(g_res_num, sf_frac)
    g_div_ok = em.is_zero(g_rem)

    # KKT ∂L/∂x' 分子恒等核验：u - pu + (λ/rx²)u = 0 在 λ=N_lam/P1, u=pu rx² P1/D_rx 下的分子
    # x'*(1 + λ/rx²) - pu = [pu*rx²*P1]*(D_rx? ) —— 直接验证 x' - pu*rx²/(λ*+rx²) 为恒等（构造即成立），
    # 另验证 ∂L/∂y 即 L_corr(N_lam, v) = P1*(P0*(?)) —— 由 λ=N_lam/P1 定义显然成立；
    # 用精确多项式恒等验证 N_lam = -P0：
    lam_minus_negP0_ok = em.is_zero(em.poly_sub(N_lam, [-x for x in P0_poly(py_off)]))

    candidates = []
    for item in iso:
        rl, rh = narrow_root_interval(sf_frac, item, 110)
        v_p1 = interval_poly_eval(P1, rl, rh)
        v_drx = interval_poly_eval(D_rx, rl, rh)
        v_drz = interval_poly_eval(D_rz, rl, rh)
        xp_iv = interval_div((pu * RX * RX * v_p1[0], pu * RX * RX * v_p1[1]), v_drx)
        zp_iv = interval_div((pv * RZ * RZ * v_p1[0], pv * RZ * RZ * v_p1[1]), v_drz)
        ydiff_iv = (RY * rl - py_off, RY * rh - py_off)
        d2_iv = (interval_sq(xp_iv)[0] + interval_sq(ydiff_iv)[0] + interval_sq(zp_iv)[0],
                 interval_sq(xp_iv)[1] + interval_sq(ydiff_iv)[1] + interval_sq(zp_iv)[1])
        candidates.append({
            "root_type": item["type"],
            "v_interval_rational": [str(rl), str(rh)],
            "v_mid_float": float((rl + rh) / 2),
            "denominators_nonzero_proved": bool((v_drx[0] > 0 or v_drx[1] < 0) and (v_drz[0] > 0 or v_drz[1] < 0)),
            "dG_nonzero_proved": bool(v_p1[0] > 0 or v_p1[1] < 0),
            "xp_interval_float": [float(xp_iv[0]), float(xp_iv[1])],
            "zp_interval_float": [float(zp_iv[0]), float(zp_iv[1])],
            "d2_interval_exact": [str(d2_iv[0]), str(d2_iv[1])],
            "d2_interval_float": [float(d2_iv[0]), float(d2_iv[1])],
        })

    all_disjoint = True
    for i in range(len(candidates)):
        for j in range(i + 1, len(candidates)):
            alo, ahi = [F(x) for x in candidates[i]["d2_interval_exact"]]
            blo, bhi = [F(x) for x in candidates[j]["d2_interval_exact"]]
            if not (ahi < blo or bhi < alo):
                all_disjoint = False
    global_min_unique = False
    best_idx = None
    if candidates and all_disjoint and all(c["denominators_nonzero_proved"] for c in candidates):
        best_idx = min(range(len(candidates)), key=lambda i: F(candidates[i]["d2_interval_exact"][0]))
        best_hi = F(candidates[best_idx]["d2_interval_exact"][1])
        global_min_unique = all(F(candidates[j]["d2_interval_exact"][0]) > best_hi for j in range(len(candidates)) if j != best_idx)

    basic.update({
        "K_equals_scalar_times_R_verified": ratio_ok,
        "K_over_R_constant_c": ratio_c,
        "lambda_linear_recovery_identity_Nlam_plus_P0_zero_verified": lam_minus_negP0_ok,
        "gcd_deg_sf_with_dG": gcd_deg_sf(dG),
        "gcd_deg_sf_with_D_rx": gcd_deg_sf(D_rx),
        "gcd_deg_sf_with_D_rz": gcd_deg_sf(D_rz),
        "surface_constraint_residual_divisible_by_sf_R_exact": g_div_ok,
        "candidates_interior_algebraic": candidates,
        "candidate_d2_intervals_pairwise_disjoint_tie_excluded": all_disjoint,
        "unique_global_min_among_interior_stationary_proved": global_min_unique,
        "best_interior_candidate_index": best_idx,
        "explicit_boundary_candidates_required_beyond_interior_roots": [
            "极点 v=-1: (x',z',v)=(0,0,-1)",
            "接缝圆 v=1/4: 一维椭圆截面 x'=rx*cosθ, z'=rz*sinθ，需单列 1D 圆周驻点/精确代数候选或 CAD 覆盖",
            "极点 v=1: (x',z',v)=(0,0,1)",
            "例外点（仅当对应 gcd 次数 >0 时非空）：dG(v)=0 或 λ*+rx²=0 或 λ*+rz²=0 处单独解 C=0 与 L_corr=0",
        ],
    })
    return basic


def P0_poly(py_off):
    return em.trim([-2 * RY * py_off, 2 * RY * RY])


t_all = time.time()
results = {"schema": "q12-t3-head-lagrange36-corrected/v1", "mathematical_derivation": {
    "J_piece_I_coeffs_asc": [str(x) for x in piece_data("I")[0]],
    "J_matches_upstream_J": [str(x) for x in piece_data("I")[0]] == ["612/625", "96/625", "-144/625", "-128/625"],
    "G_piece_I_coeffs_asc": [str(x) for x in piece_data("I")[1]],
    "G_matches_upstream_G": [str(x) for x in piece_data("I")[1]] == ["374544/390625", "117504/390625", "-541584/390625", "-301824/390625", "6528/15625", "221184/390625", "20224/390625", "-36864/390625", "-16384/390625"],
    "sylvester_size": 5, "sylvester_row_rule": "n=1 row of C + m=4 rows of L (deg_lam C=4, deg_lam L=1)",
    "piece_I_deg_bound_terms": {"deg_lam_C": 4, "deg_v_C_max": 8, "deg_lam_L": 1, "deg_v_L_max": 7, "bound_formula": "n*deg_v(C)+m*deg_v(L)", "bound": 36},
    "piece_II_deg_bound_terms": {"deg_lam_C": 4, "deg_v_C_max": 2, "deg_lam_L": 1, "deg_v_L_max": 1, "bound": 6},
    "C_lambda4_leading_coefficient_exact": str(-piece_data("I")[1][8]),
    "upstream_L_formula": "ry*v - py_off - (lam/ry)*dG(v)",
    "corrected_L_formula": "L_corr = 2*ry*(ry*v - py_off) - lam*dG(v); L_corr/(2*ry) = (ry*v - py_off) - lam*dG(v)/(2*ry)",
    "upstream_L_factor2_defect": "上游 L_up 的 lam*dG 系数绝对值为正确式的 2 倍（漏掉目标函数 ∂f/∂y=2(y-py) 中的因子 2），故历史 deg=36 是对错误消元对的次数，非真实距离 KKT 方程的根多项式。",
}}

# A) 上游参数点：复现 buggy L_up 的 deg=36，并比较修正 L_corr
up_p = (F(3, 17), F(-5, 23), F(4, 19))
C_u, L_up, G1, dG1 = build_CL("I", *up_p, kind="up")
R_up, _, _ = compute_formal_R(C_u, L_up, 36)
up_basic, _, _ = analyze_R_basic(R_up, "I")

C_uc, L_uc, _, _ = build_CL("I", *up_p, kind="corr")
R_uc, _, _ = compute_formal_R(C_uc, L_uc, 36)
uc_full = analyze_corr_full(R_uc, "I", C_uc, G1, dG1, up_p[0], up_p[1], up_p[2])

sf_up = to_int_prim(em.squarefree_part(R_up))
sf_uc = to_int_prim(em.squarefree_part(R_uc))
common_gcd_deg = len(te._ip_gcd(sf_up, sf_uc)) - 1

results["at_upstream_test_params_pu_3_17_pv_neg5_23_pyoff_4_19"] = {
    "upstream_buggy_L": up_basic,
    "corrected_L_corr": uc_full,
    "R_up_equals_R_corr_as_polynomials": em.trim(R_up) == em.trim(R_uc),
    "common_distinct_real_roots_shared_by_R_up_and_R_corr_via_gcd_degree": common_gcd_deg,
}

# B) 本轮测试点 Piece I 与 Piece II
b_p = (F(3, 17), F(-5, 19), F(2, 23))
C1, L1, G1b, dG1b = build_CL("I", *b_p, kind="corr")
R1, xs1, fresh1 = compute_formal_R(C1, L1, 36)
res1 = analyze_corr_full(R1, "I", C1, G1b, dG1b, b_p[0], b_p[1], b_p[2])
res1.update({"formal_deg_v_bound": 36, "interpolation_nodes": len(xs1), "fresh_nodes_verified": len(fresh1),
             "max_R_coeff_numerator_bits": max(abs(c.numerator).bit_length() for c in R1)})

C2, L2, G2, dG2 = build_CL("II", *b_p, kind="corr")
R2, xs2, fresh2 = compute_formal_R(C2, L2, 6)
res2 = analyze_corr_full(R2, "II", C2, G2, dG2, b_p[0], b_p[1], b_p[2])
res2.update({"formal_deg_v_bound": 6, "interpolation_nodes": len(xs2), "fresh_nodes_verified": len(fresh2),
             "max_R_coeff_numerator_bits": max(abs(c.numerator).bit_length() for c in R2)})

results["round3_test_params_pu_3_17_pv_neg5_19_pyoff_2_23"] = {"piece_I": res1, "piece_II": res2}
results["all_core_checks_ok"] = bool(
    results["mathematical_derivation"]["J_matches_upstream_J"]
    and results["mathematical_derivation"]["G_matches_upstream_G"]
    and up_basic["deg_R_actual"] == 36
    and results["at_upstream_test_params_pu_3_17_pv_neg5_23_pyoff_4_19"]["R_up_equals_R_corr_as_polynomials"] is False
    and uc_full["K_equals_scalar_times_R_verified"] and uc_full["surface_constraint_residual_divisible_by_sf_R_exact"]
    and res1["K_equals_scalar_times_R_verified"] and res1["surface_constraint_residual_divisible_by_sf_R_exact"]
    and res2["K_equals_scalar_times_R_verified"] and res2["surface_constraint_residual_divisible_by_sf_R_exact"]
)
results["elapsed_s_total"] = round(time.time() - t_all, 4)

with open(os.path.join(OUT_DIR, "head-lagrange36-corrected-verification.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

print("upstream test params:", json.dumps({
    "R_up_deg": up_basic["deg_R_actual"], "R_up_open_roots_pieceI": up_basic["R_sf_real_roots_this_piece_open"],
    "R_corr_deg": uc_full["deg_R_actual"], "R_corr_open_roots_pieceI": uc_full["R_sf_real_roots_this_piece_open"],
    "common_gcd_deg": common_gcd_deg, "R_up_equals_R_corr": results["at_upstream_test_params_pu_3_17_pv_neg5_23_pyoff_4_19"]["R_up_equals_R_corr_as_polynomials"],
}, ensure_ascii=False), flush=True)
print("round3 piece I:", json.dumps({k: res1[k] for k in ["deg_R_actual", "deg_R_sf", "R_sf_real_roots_this_piece_open", "K_equals_scalar_times_R_verified", "surface_constraint_residual_divisible_by_sf_R_exact", "gcd_deg_sf_with_dG", "gcd_deg_sf_with_D_rx", "gcd_deg_sf_with_D_rz", "candidate_d2_intervals_pairwise_disjoint_tie_excluded", "unique_global_min_among_interior_stationary_proved"]}, ensure_ascii=False), flush=True)
print("round3 piece II:", json.dumps({k: res2[k] for k in ["deg_R_actual", "deg_R_sf", "R_sf_real_roots_this_piece_open", "K_equals_scalar_times_R_verified", "surface_constraint_residual_divisible_by_sf_R_exact", "gcd_deg_sf_with_dG", "gcd_deg_sf_with_D_rx", "gcd_deg_sf_with_D_rz", "candidate_d2_intervals_pairwise_disjoint_tie_excluded", "unique_global_min_among_interior_stationary_proved"]}, ensure_ascii=False), flush=True)
print("ALL_CORE_OK", results["all_core_checks_ok"], "elapsed_s", results["elapsed_s_total"], flush=True)
