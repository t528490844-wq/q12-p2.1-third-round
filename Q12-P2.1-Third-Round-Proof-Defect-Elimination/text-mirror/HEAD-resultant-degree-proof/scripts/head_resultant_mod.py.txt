# -*- coding: utf-8 -*-
"""head_resultant_mod.py — 由源码 headContains 几何直接构造驻点多项式并多素数计算结式。
变量顺序：0=v(=jy), 1=w(=sqrt(1-v^2)), 2=r(=tan(theta/2))。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from poly3_mod import P3, resultant_scalar, lagrange_interp, trim1, deg1, gcd1, rem1, mul1, sub1, add1

POW = pow

def poly_in_v(coeffs, p=None):
    out = {}
    for i, c in enumerate(coeffs):
        if c != 0:
            out[(i, 0, 0)] = (c % p if p else c)
    return P3(out, p)

def jaw_polys(piece, p=None):
    # jaw = 4/5 + (1/5) S(-1, 1/4, v), S = t^2(3-2t), t = (v+1)/(5/4) = 4(v+1)/5
    # t = (4/5)v + 4/5
    # S = 3t^2 - 2t^3
    # 精确有理系数：
    import head_jaw_exact as hj
    jaw = hj.piece_jaw_coeffs(piece)
    # 在 F_p 上构造
    jaw_v = []
    for c in jaw:
        # c = num/den -> num * den^{-1} mod p
        jaw_v.append(int(c.numerator) * POW(int(c.denominator), -1, p) % p)
    jawp_v = [(i + 1) * jaw_v[i + 1] % p for i in range(len(jaw_v) - 1)] or [0]
    return poly_in_v(jaw_v, p), poly_in_v(jawp_v, p), jaw_v

def build_ABC(dx, dz, y0, piece, p):
    """dx, dz, y0 为 mod p 整数（已约化）。rx=49/400, ry=7/50, rz=31/250。"""
    rx = 49 * POW(400, -1, p) % p
    ry = 7 * POW(50, -1, p) % p
    rz = 31 * POW(250, -1, p) % p
    jaw, jaw_d, _ = jaw_polys(piece, p)
    A_u = jaw.scale(rx)
    A_ud = jaw_d.scale(rx)
    B_u = jaw.scale(rz)
    B_ud = jaw_d.scale(rz)

    r = P3.var(2, p)
    w = P3.var(1, p)
    one = P3.const(1, p)
    r2 = r.pow(2)
    c_fac = one - r2            # 1 - r^2
    s_fac = r.scale(2)          # 2r
    den_c = one + r2            # 1 + r^2
    dx_p = P3.const(dx, p)
    dz_p = P3.const(dz, p)

    # X = w*A_u*(1-r^2) - dx*(1+r^2)；Z = w*B_u*(2r) - dz*(1+r^2)
    X = w * A_u * c_fac - dx_p * den_c
    Z = w * B_u * s_fac - dz_p * den_c
    G = X.pow(2) + Z.pow(2)

    # A_eq = G_r*(1+r^2) - 4*r*G （对 theta 驻点：dF/dtheta=0 的等价分子，证明见报告）
    A_eq = G.diff(2) * den_c - (r * G).scale(4)
    # E_v_raw = w*G_v - v*G_w + 2*Y*ry*w*(1+r^2)^2
    Y = poly_in_v([(-y0) % p, ry], p)
    B_raw = w * G.diff(0) - P3.var(0, p) * G.diff(1) + Y.scale(2 * ry) * w * den_c.pow(2)
    B_eq = B_raw.reduce_w2()
    # C0 = w^2 + v^2 - 1
    C0 = w.pow(2) + P3.var(0, p).pow(2) - one
    return A_eq, B_eq, C0

def biv_eval_p3(P, v, w, p):
    # P 仅含 (v,w) 或 (v,w,r)，先指定 r 在外面处理
    s = 0
    for (i, j, k), c in P.d.items():
        s += c * POW(v, i, p) * POW(w, j, p) * POW(0, k, p) if k == 0 else 0
    return s % p

def eval_p3_at_vw(P, v, w, p):
    return sum(c * POW(v, i, p) * POW(w, j, p) for (i, j, k), c in P.d.items() if k == 0) % p

def coeffs_r(P, v, w, p):
    # 在固定 (v,w) 下返回 r 升幂系数列表（模 p）
    maxk = P.deg(2)
    out = [0] * (maxk + 1)
    for (i, j, k), c in P.d.items():
        out[k] = (out[k] + c * POW(v, i, p) * POW(w, j, p)) % p
    return trim1(out, p)

def resultant_rw_poly(R1_w, v, p):
    # R1_w: 关于 w 的系数列表（模 p）；C0 = w^2 + (v^2-1)
    C = [(v * v - 1) % p, 0, 1]
    return resultant_scalar(R1_w, C, p)

def interp2(vals, xs, ys, p):
    # vals[i][j] = f(xs[i], ys[j]) -> 返回 f 关于 x 的系数列表，每个元素为 y 系数列表
    nx, ny = len(xs), len(ys)
    tmp = [lagrange_interp(ys, vals[i], p) for i in range(nx)]  # 每个长度 ny
    # tmp[i][k] 为 x=xs[i] 时 w^k 系数
    out = []
    for k in range(ny):
        col = [tmp[i][k] if k < len(tmp[i]) else 0 for i in range(nx)]
        out.append(lagrange_interp(xs, col, p))
    # 转置为 [v 次幂][w 次幂]
    res = []
    for i in range(nx):
        row = [out[j][i] if i < len(out[j]) else 0 for j in range(ny)]
        while len(row) > 1 and row[-1] == 0:
            row.pop()
        res.append(row)
    while len(res) > 1 and all(x == 0 for x in res[-1]):
        res.pop()
    return res

def compute_R_for_point(dx_q, dz_q, y0_q, piece, p, verbose=False):
    # dx_q 等为 Fr 有理数或 mod p 整数
    if isinstance(dx_q, Fr):
        dx = int(dx_q.numerator) * POW(int(dx_q.denominator), -1, p) % p
        dz = int(dz_q.numerator) * POW(int(dz_q.denominator), -1, p) % p
        y0 = int(y0_q.numerator) * POW(int(y0_q.denominator), -1, p) % p
    else:
        dx, dz, y0 = dx_q % p, dz_q % p, y0_q % p
    A_eq, B_eq, C0 = build_ABC(dx, dz, y0, piece, p)

    # 探测 deg_w 和 deg_v 上界（插值长度）：先用较大网格再裁剪
    # deg_r(A)<=4, deg_r(B)<=?  先记录实际 deg_r
    drA = A_eq.deg(2)
    drB = B_eq.deg(2)
    # Sylvester 结式对 w 的次数上界：deg_w Res_r(A,B) <= drB*deg_w(A) + drA*deg_w(B)
    Nw = drB * A_eq.deg(1) + drA * B_eq.deg(1) + 2
    Nv = drB * A_eq.deg(0) + drA * B_eq.deg(0) + 2
    if verbose:
        print(f"piece={piece} deg_r A={drA} B={drB}; deg_w A={A_eq.deg(1)} B={B_eq.deg(1)}; deg_v A={A_eq.deg(0)} B={B_eq.deg(0)}; trial Nw={Nw} Nv={Nv}")

    xs = list(range(7, 7 + Nv + 10))
    ys = list(range(101, 101 + Nw + 10))
    vals = [[0] * len(ys) for _ in range(len(xs))]
    for ii, xv in enumerate(xs):
        for jj, yw in enumerate(ys):
            vals[ii][jj] = resultant_scalar(coeffs_r(A_eq, xv, yw, p), coeffs_r(B_eq, xv, yw, p), p)
    R1 = interp2(vals, xs, ys, p)  # list over v-power of (w-poly coeff list)
    # 裁剪尾部全零 v 系数
    while len(R1) > 1 and all(c == 0 for c in R1[-1]):
        R1.pop()
    # 转置为 w^k 的 v 多项式列表以便 Res_w
    max_w = max((len(row) - 1 for row in R1 if any(row)), default=0)
    wpolys = []
    for k in range(max_w + 1):
        col = [row[k] if k < len(row) else 0 for row in R1]
        wpolys.append(trim1(col, p))  # v 多项式（w^k 的系数）

    # 现在对任意 v 值，求 R(v) = Res_w(R1(v, ·), w^2 - (1-v^2))
    # 先估计 deg_w R1 与 deg_v R(v)：每个 w^k 系数的 deg_v
    dw1 = max((k for k, wp in enumerate(wpolys) if deg1(wp, p) >= 0), default=-1)
    dv1 = max((deg1(wp, p) for wp in wpolys), default=-1)
    # Res_w(R1, C0): deg_v <= max(2*max_k deg_v(coeff w^{dw1-k})? Sylvester 标准界：
    # deg_v Res_w(P,Q) <= deg_w(P)*max deg_v(Qcoeff) + deg_w(Q)*max deg_v(Pcoeff) = dw1*0 + 2*dv1
    Nv2 = 2 * dv1 + max(dw1, 1) * 2 + 8
    vnodes = [pow(2, i % 60, p) + i // 60 + 3 for i in range(Nv2 + 4)]
    # 去重
    seen = []
    for x in vnodes:
        if x not in seen:
            seen.append(x)
    vnodes = seen
    rvals = []
    for v in vnodes:
        # 在每个 w^k 系数代入 v 值
        R1_at_v = [0] * (dw1 + 1)
        for k, wp in enumerate(wpolys):
            s = 0
            for j, c in enumerate(wp):
                s = (s + c * POW(v, j, p)) % p
            R1_at_v[k] = s
        C_at_v = [(v * v - 1) % p, 0, 1]
        rvals.append(resultant_scalar(R1_at_v, C_at_v, p))
    Rpoly = lagrange_interp(vnodes, rvals, p)
    degR = deg1(Rpoly, p)
    # gcd(R, R') 次数
    Rder = [(i * Rpoly[i]) % p for i in range(1, len(Rpoly))] or [0]
    g = gcd1(Rpoly, Rder, p)
    deg_gcd = deg1(g, p)
    # v=±1 与 v=1/4 的重数（精确因子除法）
    def root_mult(rval):
        rr = trim1(Rpoly[:], p)
        m = 0
        while deg1(rr, p) >= 1:
            # 除以 (v - rval)
            b = [(-rval) % p, 1]
            # 综合除法
            n = len(rr) - 1
            q = [0] * n
            acc = 0
            for i in range(n - 1, -1, -1):
                q[i] = (rr[i + 1] + acc * rval) % p if False else 0
            # 直接用余式定理：若余式为 0 则除
            rem = sum(rr[j] * POW(rval, j, p) for j in range(len(rr))) % p
            if rem != 0:
                break
            # 综合除法升幂：从最高次向下
            q = [0] * n
            cur = rr[n]
            q[n - 1] = cur
            for i in range(n - 1, 0, -1):
                cur = (rr[i] + cur * rval) % p
                q[i - 1] = cur
            rr = trim1(q, p)
            m += 1
        return m, deg1(rr, p)
    m_m1, _ = root_mult(p - 1)
    m_p1, _ = root_mult(1)
    inv4 = POW(4, -1, p)
    m_seam, _ = root_mult(inv4)
    return {
        "p": p, "piece": piece,
        "deg_r_A": drA, "deg_r_B": drB,
        "deg_u": dw1, "R1_max_deg_v": dv1,
        "deg_R": degR, "gcd_R_Rprime_deg": deg_gcd,
        "mult_v_eq_1": m_p1, "mult_v_eq_m1": m_m1, "mult_v_eq_quarter": m_seam,
        "R_len": len(Rpoly),
    }

if __name__ == "__main__":
    PRIMES = [1000000007, 1000000009, 1000000033]
    for piece in ["I", "II"]:
        for (dx, dz, y0) in [(Fr(3, 17), Fr(-5, 19), Fr(2, 23)), (Fr(1, 7), Fr(0), Fr(-1, 5)), (Fr(0), Fr(0), Fr(0))]:
            res = []
            for p in PRIMES:
                res.append(compute_R_for_point(dx, dz, y0, piece, p))
            print(f"piece={piece} dx={dx} dz={dz} y0={y0}")
            for r in res:
                print("  ", r)
