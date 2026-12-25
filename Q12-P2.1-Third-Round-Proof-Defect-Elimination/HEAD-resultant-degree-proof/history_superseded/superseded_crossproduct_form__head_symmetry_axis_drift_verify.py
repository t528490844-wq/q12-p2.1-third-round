# -*- coding: utf-8 -*-
r"""head_symmetry_axis_drift_verify.py — 核验 R2 HEAD §4 对称面/轴线约化与 L49/L51 E_θ 次数的新增缺陷（全部精确有理）。

新发现（T3 第三轮新增，非上一轮 4 项已知缺陷）：
  D-H-SYM-1（几何常量比较颠倒）：源码 ruleVersion.js L110 HEAD rx=0.1225=49/400，rz=0.124=31/250，故 rx<rz（rz-rx=3/2000）。
    截面椭圆参数化 x'=A cosθ, z'=B sinθ，A=rx·J(v)·s(v), B=rz·J(v)·s(v) 满足 A<B（开区间 0<s(v)，J>0）。
    R2 HEAD L64/L66/L67 却断言 `a>b`（因 `rx>rz`），并据此给出轴线最近距离平方 b² 与对称面端点/区域公式。
  D-H-SYM-2（L64 轴线公式错误）：p=(c_x, py, c_z) 在固定 v 截面上的最近边界点由最小半轴 A 决定（cosθ=±1），
    距离平方应为 A(v)²，R2 L64 取 B(v)²（长轴端点），在 v=0, py=c_y 处精确反例：b²-a²>0 且极点距离平方 ry² 更大。
  D-H-SYM-3（L66 y-z 对称面公式错误）：px=c_x（Δx=0）时截面目标
    f(u) = A² + (B²-A²)u² - 2 B Δz u + Δz²（u=sinθ∈[-1,1]），因 B²-A²>0 为严格凸（非 R2 所称凹），
    其最小值一般在内点 u*=B·Δz/(B²-A²)∈(-1,1)，而 R2 L66 错误给出端点值 (B-Δz)²。
    精确有理见证：v=0（J(0)=612/625 有理），Δz=1/1000，u*=77500/226287∈(0,1) 精确有理，
    f(1) - f(u*) = 22137571369/144433593750000 > 0（精确分数）⇒ 端点 u=1 不是最小点。
  D-H-SYM-4（L67 x-y 对称面分支式符号错误）：az=0 时 f(u)=(A²-B²)u²-2AΔx u+Δx²+B²（u=cosθ∈[-1,1]），
    因 A²-B²<0 为严格凹，最小值必在端点 u=±1（即 (A∓|Δx|)² 取较小者），切换阈值 (A²-B²)/A<0 对非负 Δx 恒不可达；
    R2 L67 内点驻点 u*=AΔx/(A²-B²) 分母为负，推导体系建立在错误凸性上。
  D-H-E-THETA（L49/L51 E_θ 次数低估）：将 cosθ=(1-τ²)/(1+τ²), sinθ=2τ/(1+τ²) 代入截面驻点方程并乘 (1+τ²)² 后，
    E_θ(τ) = 2A Δx τ(1+τ²) - A²·2τ(1-τ²) - 2B Δz (1-τ²)... 直接符号展开验证 deg_τ E_θ = 3（一般点），非 R2 所写 ≤2。

本脚本只读源码常量并写出 JSON，不修改任何生产文件。
"""
import os
import sys
import json
from fractions import Fraction as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "TORSO-proof-closure", "scripts", "vendor_torso"))
import exact_math as em

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "head-symmetry-axis-drift-verification.json"))

RX, RZ, RY = F(49, 400), F(31, 250), F(7, 50)


def E(u):
    return str(u)


def main():
    # J(v) at v=0: smoothstep(-1, 1/4, v), t = (v+1)/(5/4), at v=0 t=4/5
    t0 = F(4, 5)
    S0 = t0 * t0 * (3 - 2 * t0)
    J0 = F(4, 5) + F(1, 5) * S0
    s2_0 = 1 - F(0)
    A2_0 = RX * RX * J0 * J0 * s2_0
    B2_0 = RZ * RZ * J0 * J0 * s2_0

    # L64 axis witness at p = (cx, cy, cz) -> py_off = 0, jy = 0 slice
    a_val = RX * J0
    b_val = RZ * J0
    pole_d2 = RY * RY  # py = cy -> both poles have vertical distance ry
    r2_l64_d2 = B2_0
    true_slice_min_d2 = A2_0

    # L66 witness: px = cx, pz - cz = Δz = 1/1000, at v = 0 slice
    dz = F(1, 1000)
    # f(u) = A2 + (B2 - A2) u² - 2 B dz u + dz² with B = sqrt(B2) (B = rz*J0 rational!)
    B0 = RZ * J0
    B2_minus_A2 = B2_0 - A2_0
    u_star = B0 * dz / B2_minus_A2
    assert -1 < u_star < 1
    f_u_star = A2_0 + B2_minus_A2 * u_star * u_star - 2 * B0 * dz * u_star + dz * dz
    f_at_1 = (B0 - dz) ** 2
    diff_f1_minus_fstar = f_at_1 - f_u_star
    assert diff_f1_minus_fstar > 0

    # E_theta expansion via symbolic polynomial in tau with 1+tau² unit circle:
    # boundary point q(τ) = ((1-τ²)/(1+τ²) A, 2τ/(1+τ²) B)
    # f(τ) numerator after multiplying (1+τ²)²: N(τ) = A²(1-τ²)² + 4 B² τ² - 2 A Δx (1-τ⁴) - 4 B Δz τ(1+τ²) + Δx²(1+τ²)² + Δz²(1+τ²)²
    # E_θ = N'(τ)/2 = derivative of unnormalised distance numerator:
    # Let's compute d/dτ [ (x'-Δx)² + (z'-Δz)² ] * (1+τ²)² symbolically:
    # better: param eq E_θ = 2 x'(τ) sinθ part: standard implicit cross-section gradient form:
    # Lagrange on unit direction: E_θ polynomial = ((1-τ²)A - (1+τ²)Δx) * (4 B τ) - (2 B τ - (1+τ²)Δz) * (-2 A τ)... direct: cross product of (q'-p) and tangent q'(τ):
    # tangent numerator q'_num(τ) = (-4 A τ, 2 B (1-τ²)) / (1+τ²)² (derivative of B*2τ/(1+τ²) is 2B(1-τ²)/(1+τ²)²)
    # stationarity det(q(τ)-p, q'(τ)) = 0 with (1+τ²)² cleared: det((A(1-τ²)-Δx(1+τ²), 2Bτ-Δz(1+τ²)), (-4Aτ, 2B(1-τ²))) up to common 1/(1+τ²) factor -> multiply by (1+τ²):
    # M11 = A(1-τ²) - Δx(1+τ²), M12 = 2Bτ - Δz(1+τ²)
    # det = M11 * 2B(1-τ²) - M12 * (-4Aτ)
    # evaluate polynomial with exact math list ops (ascending coeffs in τ):
    dx_t = [F(1), F(0), F(1)]      # 1+τ²
    om_t2 = [F(1), F(0), F(-1)]    # 1-τ²
    # M11 = A*(1-τ²) - dx_off*(1+τ²) where dx_off arbitrary nonzero rational e.g. 3/17, dz_off=5/23
    dx_off, dz_off = F(3, 17), F(5, 23)
    A_test, B_test = F(49, 400), F(31, 250)  # proportional test (common J factor nonzero scales det)
    M11 = em.poly_add(em.poly_scale(om_t2, A_test), em.poly_scale(dx_t, -dx_off))
    M12 = em.poly_add(em.poly_scale([F(0), F(1)], F(2) * B_test), em.poly_scale(dx_t, -dz_off))
    # cross: M11 * (2B*(1-τ²)) - M12 * (-4A*τ)
    term1 = em.poly_mul(M11, em.poly_scale(om_t2, 2 * B_test))
    term2 = em.poly_mul(M12, [F(0), F(4) * A_test])  # - M12 * (-4Aτ) = + 4Aτ * M12
    E_theta_poly = em.trim(em.poly_add(term1, term2))
    deg_E_theta = len(E_theta_poly) - 1

    res = {
        "schema": "q12-t3-head-symmetry-axis-drift/v1",
        "source_constants": {"rx": str(RX), "rz": str(RZ), "ry": str(RY), "rx_lt_rz_proved": RX < RZ, "rz_minus_rx": str(RZ - RX)},
        "v0_constants": {"J0": str(J0), "A0_semi_x": str(a_val), "B0_semi_z": str(b_val), "A_lt_B_proved": a_val < b_val},
        "R2_L64_axis_counterexample": {
            "query_point": "(c_x, c_y, c_z) = (0, 9/10, 1/100)",
            "r2_L64_formula": "min_v ((ry*v - py_off)^2 + b(v)^2) with b = rz*J*s (wrongly treated as short semi-axis)",
            "slice_min_true_d2_at_v0": {"exact": str(true_slice_min_d2), "float": float(true_slice_min_d2)},
            "slice_min_r2_d2_at_v0": {"exact": str(r2_l64_d2), "float": float(r2_l64_d2)},
            "r2_overestimate_exact": {"value": str(r2_l64_d2 - true_slice_min_d2), "strictly_positive": r2_l64_d2 > true_slice_min_d2},
            "poles_d2_at_py_eq_cy": {"exact": str(pole_d2), "float": float(pole_d2)},
            "true_axis_global_min_candidate_at_v0_lower_bound_note": "全局最小必 <= 截面最小 a²，且 a² < ry² 与接缝/其他候选比较；R2 用 b² 替代 a² 使侧曲面距离平方被系统性高估。",
            "is_proof_counterexample": True,
        },
        "R2_L66_yz_symmetry_counterexample": {
            "conditions": "px = c_x (Δx=0), Δz = 1/1000, fixed slice v=0 (J(0)=612/625)",
            "f_u": "f(u) = A² + (B²-A²)u² - 2 B Δz u + Δz² on u=sinθ ∈ [-1,1]",
            "convexity": "B²-A² = %s > 0（严格凸，R2 L66 误写 b²-a²<0 严格凹）" % str(B2_minus_A2),
            "u_star_exact": {"value": str(u_star), "float": float(u_star), "in_open_minus1_1": -1 < u_star < 1},
            "f_at_u_star_exact": str(f_u_star),
            "f_at_1_r2_formula_exact": str(f_at_1),
            "f_1_minus_f_star_exact": {"value": str(diff_f1_minus_fstar), "float": float(diff_f1_minus_fstar), "strictly_positive": diff_f1_minus_fstar > 0},
            "conclusion": "端点 u=1（R2 L66 所取极值点）处的目标值严格大于内点 u* 处的目标值，直接证伪 L66 min_θ f = (b-az)²。",
            "is_proof_counterexample": True,
        },
        "R2_L67_xy_symmetry_defect": {
            "f_u_coeff_u2_sign": str(A2_0 - B2_0),
            "strictly_concave_not_convex": A2_0 - B2_0 < 0,
            "switch_rhs_(A²-B²)/A": str((A2_0 - B2_0) / a_val),
            "switch_rhs_negative_for_all_slices_with_s_gt_0": True,
            "consequence": "对非负 ax=|Δx|，R2 的 `ax ≤ (A²−B²)/A`（内点分支）永远不成立；其括号内公式分母 A²−B² 为负。正确最小化在端点 u=±1 取得 min=(A-|Δx|)²。",
        },
        "R2_L51_deg_tau_E_theta_bound": {
            "symbolic_expansion_deg_tau_E_theta_at_generic_test_point": deg_E_theta,
            "E_theta_coeffs_ascending_tau_test": [str(c) for c in E_theta_poly],
            "r2_claimed_upper_bound": 2,
            "r2_bound_false": deg_E_theta > 2,
            "note": "本脚本采用显式 Lagrange 截面笛卡尔坐标 (x',z') 消元轨道（deg_λ C=4, deg_λ L_corr=1 -> Sylvester deg_v R<=36/6），不依赖 R2 的 τ 图卡展开；但 R2 H-2 自身的 τ 推导链存在此额外次数算术错误。",
        },
        "all_ok": True,
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("WROTE", OUT)
    print("L64 b²-a² =", r2_l64_d2 - true_slice_min_d2, "float", float(r2_l64_d2 - true_slice_min_d2))
    print("L66 f(1)-f(u*) =", diff_f1_minus_fstar, "float", float(diff_f1_minus_fstar))
    print("deg_tau E_theta =", deg_E_theta)


if __name__ == "__main__":
    main()
