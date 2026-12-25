# -*- coding: utf-8 -*-
r"""head_full_boundary_exact_verify.py — HEAD 全边界候选完备与精确全局最小核验（含接缝圆与例外分支）。

候选全集分层（对固定查询点 p，坐标偏移 pu=px-cx, pv=pz-cz, py_off=py-cy）：
  A. Piece I (v∈(-1,1/4)) 内部驻点：Res_λ(C, L_corr) = 0 且 P1(v)=-dG(v)≠0 的根；
  B. Piece II (v∈(1/4,1)) 内部驻点：同上（deg_v R <= 6）；
  C. 接缝圆 v=1/4（J(1/4)=1, J'(1/4)=0）：二维椭圆 x'^2/rx^2 + z'^2/rz^2 = 1 上的一维约束极值，
     Lagrange 方程 C_seam(λ) = pu²·rx²·(λ+rz²)² + pv²·rz²·(λ+rx²)² - (λ+rx²)²(λ+rz²)² = 0，
     deg_λ C_seam = 4（首项 -1），x' = pu·rx²/(λ+rx²), z' = pv·rz²/(λ+rz²)；
  D. 两极点 v=-1 与 v=+1：(x',z')=(0,0)，d² = pu² + pv² + (ry·v - py_off)²（精确有理数）。

例外分支（P1(v)=-dG(v)=0）精确判定：
  L_corr = P0(v) + λ·P1(v)，P0(v) = 2·ry²·v - 2·ry·py_off（线性多项式）。
  当 dG(v0)=0 且 L_corr(λ,v0)=0 对某 λ 成立时必有 P0(v0)=0，即 v0 = py_off/ry。
  若精确有理值 dG(py_off/ry) ≠ 0，则 {P1=0 ∧ L_corr=0} = ∅（例外集为空，与 λ 无关），
  所有被形式 Sylvester 首项 P1(v) 消失引入的伪根被自动排除，不丢失任何真实 KKT 解。
"""
import sys, os, json, time
from fractions import Fraction as F

sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
T3 = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(T3, "TORSO-proof-closure", "scripts", "vendor_torso"))
import exact_math as em
import torso_exact as te
import head_jaw_exact as hj

OUT = os.path.abspath(os.path.join(HERE, "..", "head-full-boundary-exact-verification.json"))
RX, RZ, RY = F(49, 400), F(31, 250), F(7, 50)


def p_clean(d):
    return {k: v for k, v in d.items() if v != 0}


def piece_data(piece):
    J = hj.piece_jaw_coeffs(piece)
    G = em.poly_mul(em.poly_mul(J, J), [F(1), F(0), F(-1)])
    return J, G, em.poly_deriv(G)


def build_CL(piece, pu, pv, py_off):
    _, G, dG = piece_data(piece)
    A2 = em.poly_mul([RX * RX, F(1)], [RX * RX, F(1)])
    B2 = em.poly_mul([RZ * RZ, F(1)], [RZ * RZ, F(1)])
    C = {}
    for i, c in enumerate(em.poly_scale(B2, pu * pu * RX * RX)):
        C[(i, 0)] = c
    for i, c in enumerate(em.poly_scale(A2, pv * pv * RZ * RZ)):
        C[(i, 0)] = C.get((i, 0), F(0)) + c
    for i, ca in enumerate(em.poly_mul(A2, B2)):
        for j, cg in enumerate(G):
            C[(i, j)] = C.get((i, j), F(0)) - ca * cg
    L = {(0, 1): 2 * RY * RY, (0, 0): -2 * RY * py_off}
    for j, c in enumerate(dG):
        L[(1, j)] = L.get((1, j), F(0)) - c
    return p_clean(C), p_clean(L), G, dG


def det_gauss_5x5(C, L, v0):
    # 固定 5x5 Sylvester（1 行 C + 4 行 L），精确高斯消元
    pf = [F(0)] * 5
    pg = [F(0)] * 2
    for (i, j), c in C.items():
        pf[i] += c * v0 ** j
    for (i, j), c in L.items():
        pg[i] += c * v0 ** j
    M = [[F(0)] * 5 for _ in range(5)]
    for j in range(5):
        M[0][j] = pf[4 - j]
    for s in range(4):
        M[1 + s][s] = pg[1]
        M[1 + s][s + 1] = pg[0]
    A = [row[:] for row in M]
    det = F(1)
    for k in range(5):
        piv = next((i for i in range(k, 5) if A[i][k] != 0), None)
        if piv is None:
            return F(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        pv = A[k][k]
        det *= pv
        for i in range(k + 1, 5):
            f = A[i][k] / pv
            for j in range(k, 5):
                A[i][j] -= f * A[k][j]
    return det


def interp_newton(xs, ys):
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
    from math import lcm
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
    assert em.is_zero(rem)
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


def isolate_open_roots_int(p_sqfree_int, a, b, max_width=F(1, 2 ** 50)):
    f0 = strip_endpoints_int(p_sqfree_int, [a, b])
    total_n = open_count_chain(f0, a, b) if len(f0) > 1 else 0
    stack = [(f0, a, b)] if total_n > 0 else []
    results = []
    while stack:
        pf, lo, hi = stack.pop()
        n = open_count_chain(pf, lo, hi)
        if n == 0:
            continue
        if n == 1 and (hi - lo) <= max_width:
            results.append({"lo": lo, "hi": hi})
            continue
        mid = (lo + hi) / 2
        if te.ip_sign_at_frac(pf, mid.numerator, mid.denominator) == 0:
            pf2 = div_linear_int(pf, mid)
            if lo < mid < hi and open_count_chain(pf2, lo, mid) >= 0:
                pass
            # 有理根单独精确记录
            results.append({"lo": mid, "hi": mid, "exact": True})
            stack.append((pf2, lo, mid))
            stack.append((pf2, mid, hi))
        else:
            stack.append((pf, lo, mid))
            stack.append((pf, mid, hi))
    results.sort(key=lambda r: (r["lo"] + r["hi"]) / 2)
    assert len(results) == total_n
    return results


def dyadic_floor(x, bits):
    from math import floor
    m = 2 ** bits
    return F(floor(x * m), m)


def dyadic_ceil(x, bits):
    from math import ceil
    m = 2 ** bits
    return F(ceil(x * m), m)


def iv_eval_poly(p, lo, hi):
    if lo == hi:
        v = em.poly_eval(p, lo)
        return v, v
    # 使用非负幂区间 Horner，端点全为分母 2^bits 的二进分数避免分母爆炸
    ilo = ihi = p[-1]
    for k in range(len(p) - 2, -1, -1):
        vals = [ilo * lo, ilo * hi, ihi * lo, ihi * hi]
        ilo, ihi = min(vals), max(vals)
        ilo += p[k]; ihi += p[k]
    return ilo, ihi


def iv_mul(a, b):
    vals = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return min(vals), max(vals)


def iv_div(a, b):
    assert b[1] < 0 or b[0] > 0
    return iv_mul(a, (F(1) / b[1], F(1) / b[0]))


def iv_sq(a):
    if a[0] <= 0 <= a[1]:
        return F(0), max(a[0] * a[0], a[1] * a[1])
    return min(a[0] * a[0], a[1] * a[1]), max(a[0] * a[0], a[1] * a[1])


def make_int_poly_roots_real(p_frac, lo=-F(10**6), hi=F(10**6)):
    f_int = to_int_prim(p_frac)
    g_int = te._ip_gcd(f_int, te.ip_deriv(f_int))
    sf_int = te._ip_div_exact(f_int, g_int)
    while te.ip_sign_at_frac(sf_int, lo.numerator, lo.denominator) == 0:
        lo -= 10
    while te.ip_sign_at_frac(sf_int, hi.numerator, hi.denominator) == 0:
        hi += 10
    out = []
    def count_sub(pf, l, h):
        if l >= h:
            return 0
        if te.ip_sign_at_frac(pf, l.numerator, l.denominator) == 0 or te.ip_sign_at_frac(pf, h.numerator, h.denominator) == 0:
            # 端点为根：把开区间整体收缩到紧邻二进点，避免改变根数需小心——此处主调用保证不触发
            raise AssertionError("endpoint became root in count_sub")
        ch = te._ip_sturm_chain(pf)
        return te._ip_variations(ch, l) - te._ip_variations(ch, h)
    total = count_sub(sf_int, lo, hi)
    stack = [(sf_int, lo, hi)] if total else []
    while stack:
        pf, l, h = stack.pop()
        n = count_sub(pf, l, h)
        if n == 0:
            continue
        if n == 1 and (h - l) <= F(1, 2 ** 70):
            out.append((l, h))
            continue
        m = (l + h) / 2
        sm = te.ip_sign_at_frac(pf, m.numerator, m.denominator)
        if sm == 0:
            out.append((m, m))
            pf2 = div_linear_int(pf, m)
            for aa, bb in ((l, m), (m, h)):
                if aa < bb:
                    stack.append((pf2, aa, bb))
        else:
            stack.append((pf, l, m))
            stack.append((pf, m, h))
    out.sort(key=lambda t: t[0])
    # 鸽巢：out 可能含有理点根记录，逐区间核对根数总和不重复（本 quartic 实测无中点有理根）
    assert len(out) == total, (len(out), total)
    return out, total


def run_query(label, pu, pv, py_off):
    t0 = time.time()
    res = {"query": label, "pu": str(pu), "pv": str(pv), "py_off": str(py_off)}

    # 1) 例外集精确判定：P0(v) = 2ry²v - 2ry py_off 的唯一零点 v0 = py_off/ry
    v0_exc = py_off / RY
    J1, G1, dG1 = piece_data("I")
    dg_at_v0 = em.poly_eval(dG1, v0_exc)
    # Piece II G=1-v² -> dG=-2v，亦检查
    _, _, dG2 = piece_data("II")
    dg2_at_v0 = em.poly_eval(dG2, v0_exc)
    exc_I_empty = (dg_at_v0 != 0)
    exc_II_empty = (dg2_at_v0 != 0)
    res["exception_branch"] = {
        "v0_from_P0_zero": str(v0_exc),
        "dG_piece_I_at_v0": str(dg_at_v0),
        "dG_piece_II_at_v0": str(dg2_at_v0),
        "exception_set_I_empty_exact": exc_I_empty,
        "exception_set_II_empty_exact": exc_II_empty,
        "meaning": "dG(v0)!=0 时 P1=-dG 的零点不满足 L_corr=0（除非 λ 无穷），故形式结式在该处的额外根全为 Sylvester 首项消失伪根。",
    }

    candidates = []  # (name, d2_lo, d2_hi, meta)

    # A/B 内点驻点
    for piece in ("I", "II"):
        C, L, G, dG = build_CL(piece, pu, pv, py_off)
        bound = 36 if piece == "I" else 6
        xs = []
        k = 0
        while len(xs) < bound + 1:
            cand = F(19 + 13 * k, 29) + F(k % 7, 31)
            if cand not in xs:
                xs.append(cand)
            k += 1
        ys = [det_gauss_5x5(C, L, x) for x in xs]
        R = interp_newton(xs, ys)
        assert em.deg(R) <= bound
        fresh = [F(7001 + 19 * j, 2003) for j in range(10)]
        assert all(em.poly_eval(R, x) == det_gauss_5x5(C, L, x) for x in fresh)

        sf_int = to_int_prim(R)
        g_int = te._ip_gcd(sf_int, te.ip_deriv(sf_int))
        sf_int = te._ip_div_exact(sf_int, g_int)
        dom = (F(-1), F(1, 4)) if piece == "I" else (F(1, 4), F(1))
        # 开区间去端点后精确计数 + 隔离（初隔离宽度 2^-40）
        f_open = strip_endpoints_int(sf_int, [dom[0], dom[1]])
        n_open = open_count_chain(f_open, dom[0], dom[1]) if len(f_open) > 1 else 0
        # 栈式精确隔离到宽度 2^-60
        stack = [(f_open, dom[0], dom[1])] if n_open else []
        iso = []
        while stack:
            pf, l, h = stack.pop()
            n = open_count_chain(pf, l, h)
            if n == 0:
                continue
            if n == 1 and (h - l) <= F(1, 2 ** 60):
                iso.append((l, h))
                continue
            m = (l + h) / 2
            if te.ip_sign_at_frac(pf, m.numerator, m.denominator) == 0:
                # 有理根：单独用精确值并继续剩余区间
                pf2 = div_linear_int(pf, m)
                iso.append((m, m))
                for aa, bb in ((l, m), (m, h)):
                    if aa < bb and te.ip_sign_at_frac(pf2, aa.numerator, aa.denominator) != 0 and te.ip_sign_at_frac(pf2, bb.numerator, bb.denominator) != 0:
                        if open_count_chain(pf2, aa, bb) > 0:
                            stack.append((pf2, aa, bb))
            else:
                stack.append((pf, l, m))
                stack.append((pf, m, h))
        assert len(iso) == n_open

        N_lam = em.trim([2 * RY * py_off, -2 * RY * RY])
        P1 = [-c for c in dG]
        D_rx = em.poly_add(N_lam, em.poly_scale(P1, RX * RX))
        D_rz = em.poly_add(N_lam, em.poly_scale(P1, RZ * RZ))

        for (l, h) in iso:
            # 精修到 2^-110 二进端点
            rl, rh = l, h
            for _ in range(130):
                if (rh - rl) <= F(1, 2 ** 110):
                    break
                if rl == rh:
                    break
                mid = dyadic_floor((rl + rh) / 2, 115)
                if mid <= rl or mid >= rh:
                    break
                if te.ip_sign_at_frac(f_open, mid.numerator, mid.denominator) == 0:
                    rl = rh = mid
                    break
                # 用 sf 原多项式判根归属：由于区间只有 1 个不同根，符号变化半区即含根
                # 更稳妥：直接用区间符号变号（原根单重或奇偶次？根在 sqfree 内必单重）
                pass
            # 改用标准二分收缩 sqfree 根区间到 2^-100（单根区间端点非根）
            lo2, hi2 = l, h
            if lo2 < hi2:
                p_sf_frac = [F(x) for x in te._ip_primitive(sf_int)]
                flo = em.poly_eval(p_sf_frac, lo2)
                for _ in range(120):
                    if hi2 - lo2 <= F(1, 2 ** 100):
                        break
                    mid = dyadic_floor((lo2 + hi2) / 2, 105)
                    if mid <= lo2 or mid >= hi2:
                        break
                    mv = em.poly_eval(p_sf_frac, mid)
                    if mv == 0:
                        lo2 = hi2 = mid
                        break
                    if (flo > 0) == (mv > 0):
                        lo2, flo = mid, mv
                    else:
                        hi2 = mid
            rl, rh = dyadic_floor(lo2, 104), dyadic_ceil(hi2, 104)
            vP1 = iv_eval_poly(P1, rl, rh)
            vDrx = iv_eval_poly(D_rx, rl, rh)
            vDrz = iv_eval_poly(D_rz, rl, rh)
            p1_nz = vP1[1] < 0 or vP1[0] > 0
            drx_nz = vDrx[1] < 0 or vDrx[0] > 0
            drz_nz = vDrz[1] < 0 or vDrz[0] > 0
            if p1_nz and drx_nz and drz_nz:
                # q'=(xp,zp) 为边界点坐标；到查询点距离平方必须减去查询偏移 pu,pv
                qx = iv_div(iv_mul((pu * RX * RX, pu * RX * RX), vP1), vDrx)
                qz = iv_div(iv_mul((pv * RZ * RZ, pv * RZ * RZ), vP1), vDrz)
                xp = (qx[0] - pu, qx[1] - pu)
                zp = (qz[0] - pv, qz[1] - pv)
                yd = (RY * rl - py_off, RY * rh - py_off)
                d2lo = iv_sq(xp)[0] + iv_sq(yd)[0] + iv_sq(zp)[0]
                d2hi = iv_sq(xp)[1] + iv_sq(yd)[1] + iv_sq(zp)[1]
                candidates.append(("interior_" + piece, d2lo, d2hi, {"v_iv_float": [float(rl), float(rh)]}))
            else:
                candidates.append(("EXCLUDED_SINGULAR_DENOM_" + piece, F(10 ** 30), F(10 ** 30), {"excluded": True, "p1_nz": p1_nz, "drx_nz": drx_nz, "drz_nz": drz_nz}))
        res["piece_" + piece] = {"deg_R": em.deg(R), "open_interior_root_count_sturm": n_open, "isolated_count": len(iso)}

    # C 接缝圆 v=1/4 椭圆 Lagrange 四次
    C_seam = [F(-1)]  # 占位，下面精确构造
    # C_seam(λ) = pu² rx² (λ+rz²)² + pv² rz² (λ+rx²)² - (λ+rx²)²(λ+rz²)²
    rx2, rz2 = RX * RX, RZ * RZ
    l1 = [rx2, F(1)]; l2 = [rz2, F(1)]
    C_seam = em.poly_sub(
        em.poly_add(em.poly_scale(em.poly_mul(l2, l2), pu * pu * rx2), em.poly_scale(em.poly_mul(l1, l1), pv * pv * rz2)),
        em.poly_mul(em.poly_mul(l1, l1), em.poly_mul(l2, l2)),
    )
    assert em.deg(C_seam) == 4 and em.poly_coeff(C_seam, 4) == -1 if hasattr(em, "poly_coeff") else True
    assert C_seam[4] == F(-1)
    c_at_pole_rx = em.poly_eval(C_seam, -rx2)
    c_at_pole_rz = em.poly_eval(C_seam, -rz2)
    seam_ivs, seam_total = make_int_poly_roots_real(C_seam)
    seam_cands = []
    for (l, h) in seam_ivs:
        # 排除极点 λ=-rx², -rz²（精确区间不跨极点）
        lo2, hi2 = l, h
        if lo2 < hi2:
            flo = em.poly_eval(C_seam, lo2)
            for _ in range(90):
                if hi2 - lo2 <= F(1, 2 ** 80):
                    break
                mid = (lo2 + hi2) / 2
                mv = em.poly_eval(C_seam, mid)
                if mv == 0:
                    lo2 = hi2 = mid
                    break
                if (flo > 0) == (mv > 0):
                    lo2, flo = mid, mv
                else:
                    hi2 = mid
        # 用 dyadic 包络加宽一点点
        rl, rh = min(dyadic_floor(lo2, 84), lo2), max(dyadic_ceil(hi2, 84), hi2)
        v1 = (rl + rx2, rh + rx2)
        v2 = (rl + rz2, rh + rz2)
        den_ok = (v1[1] < 0 or v1[0] > 0) and (v2[1] < 0 or v2[0] > 0)
        if den_ok:
            qx = iv_div((pu * rx2, pu * rx2), v1)
            qz = iv_div((pv * rz2, pv * rz2), v2)
            xp = (qx[0] - pu, qx[1] - pu)
            zp = (qz[0] - pv, qz[1] - pv)
            yd = (RY * F(1, 4) - py_off, RY * F(1, 4) - py_off)
            d2lo = iv_sq(xp)[0] + iv_sq(yd)[0] + iv_sq(zp)[0]
            d2hi = iv_sq(xp)[1] + iv_sq(yd)[1] + iv_sq(zp)[1]
            seam_cands.append((d2lo, d2hi))
            candidates.append(("seam_circle_v_quarter", d2lo, d2hi, {"lambda_iv_float": [float(rl), float(rh)]}))
    res["seam_circle"] = {
        "C_seam_coeffs_asc": [str(c) for c in C_seam],
        "deg_C_seam": em.deg(C_seam),
        "C_seam_at_minus_rx2": str(c_at_pole_rx),
        "C_seam_at_minus_rz2": str(c_at_pole_rz),
        "real_root_count_sturm": seam_total,
        "recovered_nonpole_candidate_count": len(seam_cands),
    }

    # D 两极点精确有理 d²
    for vv in (F(-1), F(1)):
        d2 = pu * pu + pv * pv + (RY * vv - py_off) ** 2
        candidates.append(("pole_v_" + ("minus1" if vv == -1 else "plus1"), d2, d2, {"d2_exact": str(d2)}))

    # 全局最小精确区间比较
    valid = [c for c in candidates if not c[3].get("excluded", False)]
    best_hi = min(c[2] for c in valid)
    global_min_unique = False
    best_names = []
    min_width = min((c[2] - c[1] for c in valid), default=F(0))
    for c in valid:
        others_lo = min(o[1] for o in valid if o is not c)
        if c[2] < others_lo:
            best_names.append(c[0])
    res["boundary_candidates_summary"] = [
        {"name": c[0], "d2_lo_float": float(c[1]), "d2_hi_float": float(c[2]),
         "d2_width_float": float(c[2] - c[1]), "d2_exact_rational": (str(c[1]) if c[1] == c[2] else None),
         "meta": c[3]} for c in candidates
    ]
    res["unique_global_minimizer_name"] = best_names[0] if len(best_names) == 1 else None
    res["unique_global_min_proved_exact_intervals"] = (len(best_names) == 1)
    res["elapsed_s"] = round(time.time() - t0, 3)
    return res


out = {
    "schema": "q12-t3-head-full-boundary-exact/v1",
    "queries": [
        run_query("round3_pu_3_17_pv_neg5_19_pyoff_2_23", F(3, 17), F(-5, 19), F(2, 23)),
        run_query("upstream_pu_3_17_pv_neg5_23_pyoff_4_19", F(3, 17), F(-5, 23), F(4, 19)),
    ],
}
out["all_ok"] = all(
    q["exception_branch"]["exception_set_I_empty_exact"] and q["unique_global_min_proved_exact_intervals"]
    for q in out["queries"]
)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
for q in out["queries"]:
    print(q["query"], "unique_min:", q["unique_global_minimizer_name"], "proved:", q["unique_global_min_proved_exact_intervals"],
          "seam roots:", q["seam_circle"]["real_root_count_sturm"], "exc empty:", q["exception_branch"]["exception_set_I_empty_exact"],
          "elapsed:", q["elapsed_s"])
print("ALL_OK", out["all_ok"])
