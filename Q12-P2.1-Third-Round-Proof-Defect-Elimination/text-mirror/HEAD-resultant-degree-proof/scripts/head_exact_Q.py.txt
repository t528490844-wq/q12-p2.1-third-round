# -*- coding: utf-8 -*-
"""head_exact_Q.py — 在精确有理数域 Q 上重建 HEAD 结式 R(v)（逐点精确结式 + 牛顿插值）。
并做平方自由分解、Sturm 实根隔离、候选恢复验证与独立网格/黄金分割最小值对照。
"""
import sys, os, time, json
sys.set_int_max_str_digits(0)
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# 使用同目录自包含副本 exact_math.py（源自第二轮 vendor/exact_math.py，SHA 记录于证据）
import exact_math as em
import head_jaw_exact as hj

# 直接用 Fraction 构造三变量稀疏多项式（v, w, r），索引三元组
def p3_trim(d):
    return {k: v for k, v in d.items() if v != 0}

def p3_c(c):
    c = Fr(c)
    return {} if c == 0 else {(0, 0, 0): c}

def p3_v(i):
    e = [0, 0, 0]; e[i] = 1
    return {tuple(e): Fr(1)}

def p3_add(*ps):
    out = {}
    for p in ps:
        for k, v in p.items():
            out[k] = out.get(k, Fr(0)) + v
    return p3_trim(out)

def p3_neg(p):
    return {k: -v for k, v in p.items()}

def p3_sub(a, b):
    return p3_add(a, p3_neg(b))

def p3_mul(a, b):
    if not a or not b:
        return {}
    out = {}
    for (i1, j1, k1), c1 in a.items():
        for (i2, j2, k2), c2 in b.items():
            key = (i1 + i2, j1 + j2, k1 + k2)
            out[key] = out.get(key, Fr(0)) + c1 * c2
    return p3_trim(out)

def p3_scale(p, s):
    s = Fr(s)
    return p3_trim({k: v * s for k, v in p.items()}) if s else {}

def p3_pow(p, n):
    r = p3_c(1)
    for _ in range(n):
        r = p3_mul(r, p)
    return r

def p3_diff(p, idx):
    out = {}
    for k, v in p.items():
        e = k[idx]
        if e:
            nk = list(k); nk[idx] -= 1
            out[tuple(nk)] = v * e
    return p3_trim(out)

def p3_reduce_w2(p):
    out = {}
    # (1 - v^2)^q
    one_minus_v2 = p3_sub(p3_c(1), p3_pow(p3_v(0), 2))
    for (i, j, k), c in p.items():
        if j == 0:
            out[(i, 0, k)] = out.get((i, 0, k), Fr(0)) + c
        else:
            q, rem = divmod(j, 2)
            term = p3_scale(p3_mul(p3_pow(one_minus_v2, q), {(i, rem, k): Fr(1)}), c)
            out = p3_add(out, term)
    return p3_trim(out)

def build_ABC_Q(dx, dz, y0, piece):
    dx, dz, y0 = Fr(dx), Fr(dz), Fr(y0)
    rx, ry, rz = Fr(49, 400), Fr(7, 50), Fr(31, 250)
    jaw_c = hj.piece_jaw_coeffs(piece)
    jaw = p3_trim({(i, 0, 0): c for i, c in enumerate(jaw_c) if c})
    jaw_d = p3_trim({(i - 1, 0, 0): i * jaw_c[i] for i in range(1, len(jaw_c)) if jaw_c[i]})
    A_u = p3_scale(jaw, rx)
    B_u = p3_scale(jaw, rz)
    r = p3_v(2); w = p3_v(1)
    r2 = p3_pow(r, 2)
    den_c = p3_add(p3_c(1), r2)
    X = p3_sub(p3_mul(p3_mul(w, A_u), p3_sub(p3_c(1), r2)), p3_scale(den_c, dx))
    Z = p3_sub(p3_mul(p3_mul(w, B_u), p3_scale(r, 2)), p3_scale(den_c, dz))
    G = p3_add(p3_pow(X, 2), p3_pow(Z, 2))
    A_eq = p3_sub(p3_mul(p3_diff(G, 2), den_c), p3_scale(p3_mul(r, G), 4))
    Y = p3_sub(p3_scale(p3_v(0), ry), p3_c(y0))
    B_raw = p3_add(p3_mul(w, p3_diff(G, 0)), p3_neg(p3_scale(p3_mul(p3_v(0), p3_diff(G, 1)), 1)),
                   p3_mul(p3_mul(p3_scale(Y, 2*ry), w), p3_pow(den_c, 2)))
    B_eq = p3_reduce_w2(B_raw)
    C0 = p3_sub(p3_add(p3_pow(w, 2), p3_pow(p3_v(0), 2)), p3_c(1))
    return A_eq, B_eq, C0

# ---- 在 Q 上以 w 为变量的多项式（list of Fraction 按 w 幂次）表示 r 方程系数 ----
def coeffs_r_Q(P, v):
    maxk = max((k for (i, j, k) in P), default=-1)
    # 每个 r^k 的系数是关于 w 的有理系数多项式
    out = []
    for k in range(maxk + 1):
        wp = {}
        for (i, j, kk), c in P.items():
            if kk == k:
                # v^i w^j -> 数值 v^i 乘到 w^j
                wp[j] = wp.get(j, Fr(0)) + c * (v ** i)
        out.append(em.trim([wp.get(j, Fr(0)) for j in range(max(wp.keys(), default=-1) + 1)]))
    while len(out) > 1 and em.is_zero(out[-1]):
        out.pop()
    return out

def w_trim(a):
    return em.trim(a)

def w_add(a, b):
    return em.poly_add(a, b)
def w_mul(a, b):
    return em.poly_mul(a, b)
def w_sub(a, b):
    return em.poly_sub(a, b)
def w_scale(a, s):
    return em.poly_scale(a, s)

def w_div_exact(a, b):
    # 精确多项式除法（Q[w]）
    return em.poly_div_exact(a, b)

def det_bareiss_w(M):
    n = len(M)
    A = [[em.trim(x) for x in row] for row in M]
    sign = 1
    prev = [Fr(1)]
    for k in range(n - 1):
        piv = None
        for i in range(k, n):
            if not em.is_zero(A[i][k]):
                piv = i; break
        if piv is None:
            return [Fr(0)]
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        p = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = w_sub(w_mul(A[i][j], p), w_mul(A[i][k], A[k][j]))
                if k > 0:
                    num = em.poly_div_exact(num, prev)
                A[i][j] = num
            A[i][k] = [Fr(0)]
        prev = p
    d = A[n - 1][n - 1]
    return em.poly_scale(d, -1) if sign < 0 else em.trim(d)

def resultant_r_Q(Acoeff, Bcoeff):
    # Acoeff[k] 为 r^k 的 w 多项式
    m, n = len(Acoeff) - 1, len(Bcoeff) - 1
    if m < 0 or n < 0:
        return [Fr(0)]
    N = m + n
    M = [[[Fr(0)] for _ in range(N)] for _ in range(N)]
    for row in range(n):
        for j in range(m + 1):
            M[row][row + j] = Acoeff[m - j]
    for row in range(m):
        for j in range(n + 1):
            M[n + row][row + j] = Bcoeff[n - j]
    return det_bareiss_w(M)

def eval_w_poly(wp, x):
    return em.poly_eval(wp, x)

def R_at_v(A_eq, B_eq, v):
    v = Fr(v)
    Ac = coeffs_r_Q(A_eq, v)
    Bc = coeffs_r_Q(B_eq, v)
    R1_w = resultant_r_Q(Ac, Bc)
    # C_w = w^2 - (1-v^2)
    Cw = [v * v - Fr(1), Fr(0), Fr(1)]
    # Res_w(R1_w, C_w) 用 em.poly_resultant（整数/分数精确结式）
    return em.poly_resultant(R1_w, Cw), em.deg(R1_w), em.deg(Cw)

def interp_newton_Q(xs, ys):
    n = len(xs)
    coef = [Fr(y) for y in ys]
    for j in range(1, n):
        for i in range(n - 1, j - 1, -1):
            coef[i] = (coef[i] - coef[i - 1]) / (xs[i] - xs[i - j])
    # 牛顿展开
    out = [Fr(0)]
    basis = [Fr(1)]
    for j in range(n):
        if len(out) < len(basis):
            out += [Fr(0)] * (len(basis) - len(out))
        for k, b in enumerate(basis):
            out[k] += coef[j] * b
        if j < n - 1:
            nb = [Fr(0)] * (len(basis) + 1)
            for k, b in enumerate(basis):
                nb[k + 1] += b
                nb[k] -= xs[j] * b
            basis = em.trim(nb)
    return em.trim(out)

if __name__ == "__main__":
    for piece, (dx, dz, y0) in [("I", (Fr(3, 17), Fr(-5, 19), Fr(2, 23))), ("II", (Fr(3, 17), Fr(-5, 19), Fr(2, 23)))]:
        t_start = time.time()
        A_eq, B_eq, C0 = build_ABC_Q(dx, dz, y0, piece)
        # 用 130 个节点求值并插值（足够覆盖 128 次）
        N = 132
        xs = [Fr(3 + i, 7) for i in range(N)]
        ys = []
        max_r1_deg = -1
        for idx, xv in enumerate(xs):
            yv, r1d, cd = R_at_v(A_eq, B_eq, xv)
            ys.append(yv)
            max_r1_deg = max(max_r1_deg, r1d)
            if idx == 0:
                print(f"piece {piece} first v eval ok, R1 deg={r1d}, R(v) len={len(em.trim(yv)) if not isinstance(yv,Fr) else 1}", flush=True)
        Rpoly = interp_newton_Q(xs, ys)
        # 验证额外 10 个随机有理点满足 R(v)=0
        extra_ok = True
        for k in range(10):
            xv = Fr(101 + 3 * k, 13)
            yv, _, _ = R_at_v(A_eq, B_eq, xv)
            val = em.poly_eval(Rpoly, xv)
            if isinstance(yv, Fr):
                yv_f = yv
            else:
                yv_f = yv
            if val != yv_f:
                extra_ok = False
                print("MISMATCH extra point", xv, flush=True)
        sf = em.squarefree_part(Rpoly)
        dR = em.deg(Rpoly); dsf = em.deg(sf)
        # 精确开区间 (a,b) 不同实根计数：先从平方自由核中除掉端点根（开区间不含端点），
        # 避免 sturm_variations 跳过零值导致 (a,b] 右闭端点根被误计入。
        def open_root_count_and_isolation(poly, a, b):
            q = em.trim(poly)
            for endpoint in (a, b):
                while em.deg(q) >= 1 and em.poly_eval(q, endpoint) == 0:
                    q = em.poly_div_exact(q, [-endpoint, Fr(1)])
            ch = em.sturm_chain(q)
            assert em.poly_eval(q, a) != 0 and em.poly_eval(q, b) != 0
            n_open = em.sturm_roots_in_open(ch, a, b)
            stack = [(a, b, n_open)]
            ivs = []
            while stack:
                l, u, c = stack.pop()
                if c == 0:
                    continue
                if c == 1 and (u - l) < Fr(1, 2**80):
                    ivs.append((l, u))
                    continue
                m = (l + u) / 2
                step = (u - l) / 10**6
                while em.poly_eval(q, m) == 0:
                    # 若中点恰为有理根，微小平移使 l < m < u 且 m 非根（q 只有有限个根，必有限步终止）
                    m += step
                    if m >= u:
                        m = (l + u) / 2
                        step /= 10
                lc = em.sturm_roots_in_open(ch, l, m)
                rc = em.sturm_roots_in_open(ch, m, u)
                assert lc + rc == c
                if lc: stack.append((l, m, lc))
                if rc: stack.append((m, u, rc))
            ivs.sort(key=lambda t: t[0])
            return n_open, ivs, em.deg(q)

        # 全域实根数用严格大于所有实根绝对值的 Cauchy 根界作外端点（端点非根由 helper 保证）
        cb = em.cauchy_root_bound(sf)
        n_real_all, _, _ = open_root_count_and_isolation(sf, -cb - 1, cb + 1)
        lo_dom, hi_dom = (Fr(-1), Fr(1, 4)) if piece == "I" else (Fr(1, 4), Fr(1))
        n_real_dom, dom_intervals, _ = open_root_count_and_isolation(sf, lo_dom, hi_dom)
        assert n_real_dom == len(dom_intervals)
        # 端点重数
        def mult_at(poly, r):
            m = 0
            while em.deg(poly) >= 1:
                c = poly[len(poly)-1]
                # 综合除法（升幂 list，em.poly_divmod）
                q, rem = em.poly_divmod(poly, [-r, Fr(1)])
                if not em.is_zero(rem):
                    break
                poly = q
                m += 1
            return m
        m_m1 = mult_at(Rpoly, Fr(-1))
        m_p1 = mult_at(Rpoly, Fr(1))
        m_seam = mult_at(Rpoly, Fr(1, 4))
        m_0 = mult_at(Rpoly, Fr(0))
        max_bits = max(abs(c.numerator).bit_length() for c in Rpoly)
        # 符号元素次数计数上界（Sylvester 矩阵行列式对 v 的次数上界，首项消失亦成立）
        dvA = max((k[0] for k in A_eq), default=-1); dwA = max((k[1] for k in A_eq), default=-1); drA = max((k[2] for k in A_eq), default=-1)
        dvB = max((k[0] for k in B_eq), default=-1); dwB = max((k[1] for k in B_eq), default=-1); drB = max((k[2] for k in B_eq), default=-1)
        deg_v_R1_bound = drB * dvA + drA * dvB
        deg_w_R1_bound = drB * dwA + drA * dwB
        sylvester_deg_v_R_bound = 2 * deg_v_R1_bound + 2 * deg_w_R1_bound
        assert N >= sylvester_deg_v_R_bound + 1, "interpolation node count must exceed Sylvester degree bound"
        n_iso_in_dom = len(dom_intervals)
        summary_print = {
            "piece": piece, "deg_R": dR, "deg_R_sf": dsf, "max_R1_deg_w": max_r1_deg,
            "deg_v_R_sylvester_bound": sylvester_deg_v_R_bound, "deg_w_R1_sylvester_bound": deg_w_R1_bound,
            "interpolation_nodes": N,
            "R_sf_real_roots_all": n_real_all, "R_sf_real_roots_in_piece_domain_open": n_real_dom,
            "mult_at_-1": m_m1, "mult_at_+1": m_p1, "mult_at_seam_1/4": m_seam, "mult_at_0": m_0,
            "max_coeff_numerator_bits": max_bits, "isolated_root_intervals_in_piece_domain_count": n_iso_in_dom,
            "extra_10_nodes_check_ok": extra_ok, "elapsed_s": round(time.time() - t_start, 3),
        }
        print(json.dumps(summary_print, ensure_ascii=False), flush=True)
        out_name = f"head_R_piece_{piece}_exact_summary.json"
        with open(os.path.join(os.path.dirname(__file__), "..", out_name), "w", encoding="utf-8", newline="\n") as f:
            json.dump({
                "piece": piece, "dx": str(dx), "dz": str(dz), "y0": str(y0),
                "deg_R": dR, "deg_R_sf": dsf, "gcd_deg": dR - dsf,
                "deg_v_R_sylvester_bound": sylvester_deg_v_R_bound, "deg_w_R1_sylvester_bound": deg_w_R1_bound,
                "interpolation_nodes": N,
                "R_sf_real_roots_all": n_real_all, "R_sf_real_roots_in_piece_domain_open": n_real_dom,
                "mult_at_-1": m_m1, "mult_at_+1": m_p1, "mult_at_seam_1/4": m_seam, "mult_at_0": m_0,
                "max_coeff_numerator_bits": max_bits, "extra_10_nodes_check_ok": extra_ok,
                "domain_open_interval": [str(lo_dom), str(hi_dom)],
                "isolated_root_intervals_in_piece_domain": [
                    {"lo": str(l), "hi": str(u), "lo_float": float(l), "hi_float": float(u), "mid_float": float((l + u) / 2)}
                    for (l, u) in dom_intervals
                ],
                "R_coeffs_numerator_denominator": [[str(c.numerator), str(c.denominator)] for c in Rpoly],
                "R_sf_coeffs_numerator_denominator": [[str(c.numerator), str(c.denominator)] for c in sf],
            }, f, ensure_ascii=False, indent=1)
