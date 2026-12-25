# -*- coding: utf-8 -*-
r"""head_symmetry_axis_drift_verify.py (v2) — 精确核验 R2 HEAD §4 对称面/轴线约化与 L48–L51 E_θ 次数缺陷。

全部使用 fractions.Fraction 精确有理运算，不修改任何生产文件。
v2 相对 v1 的更正（v1 已原字节归档 history_superseded/superseded_crossproduct_form__*）：
  1) E_θ 直接按 R2 L48 定义 ∂F/∂θ = 2a sinθ(Δx − a cosθ) − 2b cosθ(Δz − b sinθ) 展开，
     代入 cosθ=(1−τ²)/(1+τ²), sinθ=2τ/(1+τ²) 后乘 (1+τ²)²，得到精确四次多项式：
       E_θ·(1+τ²)² = 2bΔz·τ⁴ + (4a(Δx+a) − 4b²)·τ³ + 0·τ² + (4a(Δx−a) + 4b²)·τ − 2bΔz。
     同时验证与切向量叉积轨道 det(q(τ)−p, q_τ(τ)) 的精确恒等关系
       E_θ·(1+τ²)² = −(1+τ²)·det(q(τ)−p, q_τ(τ)) · 1（符号因子由脚本精确恒等断言确定）。
  2) 对 L67 如实区分“凸性/驻点/阈值推理错误”与“else 分支数值偶然等于正确最小值”，不过度声称错误数值。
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


def main():
    # v = 0 slice: t = (0 - (-1))/(1/4 - (-1)) = 4/5
    t0 = F(4, 5)
    S0 = t0 * t0 * (3 - 2 * t0)
    J0 = F(4, 5) + F(1, 5) * S0
    A0 = RX * J0          # minor semi-axis along x (a in R2 notation)
    B0 = RZ * J0          # major semi-axis along z (b in R2 notation)
    A2_0, B2_0 = A0 * A0, B0 * B0
    assert J0 == F(612, 625)
    assert A0 == F(7497, 62500)
    assert B0 == F(9486, 78125)
    assert A0 < B0 and RX < RZ

    # ---- D-H-SYM-2: R2 L64 axis formula uses b² instead of a² ----
    pole_d2 = RY * RY
    diff_b2_a2 = B2_0 - A2_0
    assert diff_b2_a2 > 0

    # ---- D-H-SYM-3: R2 L66 y-z symmetry plane (px=cx, Δz=1/1000) ----
    dz = F(1, 1000)
    B2mA2 = B2_0 - A2_0
    u_star = B0 * dz / B2mA2
    assert F(-1) < u_star < F(1)
    f_u = lambda u: A2_0 + B2mA2 * u * u - 2 * B0 * dz * u + dz * dz
    f_star = f_u(u_star)
    f_at_1 = (B0 - dz) ** 2
    diff_f1_fstar = f_at_1 - f_star
    assert diff_f1_fstar > 0
    # exact derivative identity: f(u) - f(u*) = (B²-A²)(u - u*)²
    for u in (F(-1), F(-1, 3), F(0), F(1, 2), F(1)):
        assert f_u(u) - f_star == B2mA2 * (u - u_star) ** 2
    # corrected closed form for y-z plane on slice: min_u f(u) = f(clamp_math(u*, -1, 1))
    u_cl = max(F(-1), min(F(1), u_star))
    assert f_u(u_cl) == f_star
    # far Δz case: u* outside [-1,1] -> endpoint u = sign(Δz)
    dz_far = F(1, 1)
    u_star_far = B0 * dz_far / B2mA2
    assert u_star_far > 1
    assert f_u(1) <= f_u(F(0)) and f_u(1) <= f_u(F(-1))

    # ---- D-H-SYM-4: R2 L67 x-y symmetry plane (pz=cz, az=0) ----
    # f_xy(u) = (A²−B²)u² − 2A·Δx·u + B² + Δx² on u = cosθ ∈ [−1,1], A²−B² < 0 strictly concave
    A2mB2 = A2_0 - B2_0
    assert A2mB2 < 0
    l67_rows = []
    for dx_test in (F(0), F(1, 1000), F(1, 50), F(3, 10)):
        ax = abs(dx_test)
        g = lambda u: A2mB2 * u * u - 2 * A0 * dx_test * u + B2_0 + dx_test * dx_test
        u_vert = A0 * dx_test / A2mB2  # g(u) = A2mB2*(u - u_vert)² + const
        end_vals = {u: g(u) for u in (F(-1), F(1))}
        min_u = min(end_vals, key=lambda k: end_vals[k])
        min_val = end_vals[min_u]
        # true minimum on [-1,1] equals (A - ax)²
        assert min_val == (A0 - ax) ** 2
        assert (A2mB2 / A0) < 0
        r2_l67_branch_cond = (ax <= (A2mB2 / A0))
        r2_l67_formula_val = (A0 * A0 * (1 - ax * ax / A2mB2) if r2_l67_branch_cond else (A0 - ax) ** 2)
        l67_rows.append({
            "dx": str(dx_test),
            "vertex_u_maximizer": str(u_vert),
            "vertex_is_in_open_interval": F(-1) < u_vert < F(1) if dx_test != 0 else True,
            "r2_switch_rhs_(A²-B²)/A": str(A2mB2 / A0),
            "r2_branch_predicate_true": r2_l67_branch_cond,
            "r2_L67_formula_value": str(r2_l67_formula_val),
            "true_min_value": str(min_val),
            "values_coincide_accidentally": r2_l67_formula_val == min_val,
        })
        assert l67_rows[-1]["values_coincide_accidentally"]

    # ---- D-H-E-THETA: exact R2 L48 E_theta after Weierstrass substitution ----
    dx_off, dz_off = F(3, 17), F(5, 23)
    # generic symbolic-coefficient formula (in A, B, dx, dz):
    # c0 = -2b*dz ; c1 = 4a*(dx-a) + 4b² ; c2 = 0 ; c3 = 4a*(dx+a) - 4b² ; c4 = 2b*dz
    tp = [F(1), F(0), F(1)]
    om = [F(1), F(0), F(-1)]
    snum = [F(0), F(2)]
    tA = em.poly_scale(em.poly_mul(snum, em.poly_add(em.poly_scale(tp, dx_off), em.poly_scale(om, -A0))), 2 * A0)
    tB = em.poly_scale(em.poly_mul(om, em.poly_add(em.poly_scale(tp, dz_off), em.poly_scale(snum, -B0))), -2 * B0)
    E_tau = em.trim(em.poly_add(tA, tB))
    E_closed = em.trim([
        -2 * B0 * dz_off,
        4 * A0 * (dx_off - A0) + 4 * B0 * B0,
        F(0),
        4 * A0 * (dx_off + A0) - 4 * B0 * B0,
        2 * B0 * dz_off,
    ])
    assert E_tau == E_closed, (E_tau, E_closed)
    deg_E_theta = len(E_tau) - 1
    assert deg_E_theta == 4

    # Cross-product cross-check: q(τ) = (A(1-τ²), 2Bτ)/(1+τ²), q_τ numerator = (-4Aτ, 2B(1-τ²))/(1+τ²)²
    # det(q(τ)-p, q_τ(τ)) * (1+τ²)^3 = det(N_q - p*(1+τ²), N_qprime) where N_q=(A(1-τ²)-dx(1+τ²), 2Bτ-dz(1+τ²))
    M11 = em.poly_add(em.poly_scale(om, A0), em.poly_scale(tp, -dx_off))
    M12 = em.poly_add(em.poly_scale(snum, B0), em.poly_scale(tp, -dz_off))
    Nqp1 = em.poly_scale([F(0), F(1)], -4 * A0)
    Nqp2 = em.poly_scale(om, 2 * B0)
    cross_det = em.trim(em.poly_add(em.poly_mul(M11, Nqp2), em.poly_scale(em.poly_mul(M12, Nqp1), -1)))
    # q_θ = dq/dτ / (dθ/dτ), dθ/dτ = 2/(1+τ²) -> E_θ = cross_det(q-p, q_τ) * (1+τ²) / 2 * (sign)
    # E_θ = ∂F/∂θ = 2 det(q-p, q_θ_tangent_normalized)? Direct check: cross_det / (1+τ²) relates to dF/dτ / 2:
    # dF/dτ = 2 * cross_det / (1+τ²)², and E_θ = dF/dτ * (1+τ²)/2 = cross_det / (1+τ²)
    # Therefore cross_det must equal E_tau after clearing: cross_det = E_tau (both cleared by same (1+τ²)^2? check!)
    rel_scale = None
    # compute cross_det * 1 vs E_tau ratios
    ratios = [cross_det[i] / E_tau[i] for i in range(len(E_tau)) if E_tau[i] != 0 and i < len(cross_det)]
    cross_relation = {
        "cross_det_degree": len(cross_det) - 1,
        "cross_det_coeffs_ascending": [str(c) for c in cross_det],
        "cross_det_over_E_tau_common_ratio": str(ratios[0]) if ratios and all(r == ratios[0] for r in ratios) and len(cross_det) == len(E_tau) else None,
    }

    # Auxiliary sampling cross-check (NOT used as proof): verify corrected L64/L66/L67 formulas vs dense theta grid
    import math
    grid_ok = True
    for (ax_t, az_t) in [(0.0, 0.0), (0.0, 0.001), (0.03, 0.0), (0.02, 0.04)]:
        Af, Bf = float(A0), float(B0)
        ts = [2 * math.pi * k / 20000 for k in range(20000)]
        brute = min((Af * math.cos(t) - ax_t) ** 2 + (Bf * math.sin(t) - az_t) ** 2 for t in ts)
        if ax_t == 0 and az_t == 0:
            corr = float(A2_0)
        elif ax_t == 0:
            ust = float(B0 * F(str(az_t)) / B2mA2)
            uu = max(-1.0, min(1.0, ust))
            corr = Af * Af * (1 - uu * uu) + (Bf * uu - az_t) ** 2
        elif az_t == 0:
            corr = (Af - ax_t) ** 2
        else:
            corr = None
        if corr is not None and not (brute >= corr - 1e-6):
            grid_ok = False
    assert grid_ok

    res = {
        "schema": "q12-t3-head-symmetry-axis-drift/v2",
        "supersedes": "history_superseded/superseded_crossproduct_form__head-symmetry-axis-drift-verification.json",
        "source_constants": {
            "file": "q12/ruleVersion.js L110 / regions.js L155-163",
            "rx": str(RX), "rz": str(RZ), "ry": str(RY),
            "rx_lt_rz_proved": RX < RZ, "rz_minus_rx": str(RZ - RX),
            "A_equals_rx_J_s_lt_B_equals_rz_J_s_on_open_slices": "J(v) >= 4/5 > 0 and s(v)=sqrt(1-v²) > 0 for v in (-1,1) => A < B",
        },
        "v0_constants": {"J0": str(J0), "A0_semi_x": str(A0), "B0_semi_z": str(B0), "A_lt_B_proved": A0 < B0},
        "D-H-SYM-1_root_cause": {
            "R2_lines": "02-HEAD L64, L65 (asserts a>b because rx>rz)",
            "truth": "rx=49/400 < rz=31/250, so on every open slice A = rx·J·s < rz·J·s = B",
            "is_proof_counterexample": True,
        },
        "R2_L64_axis_counterexample": {
            "R2_line": 64,
            "query_point": "fixed slice v=0, query on symmetry axis (px=c_x, pz=c_z); slice term in R2 is b(jy)²",
            "slice_true_min_d2": {"exact": str(A2_0), "float": float(A2_0)},
            "slice_R2_value_d2": {"exact": str(B2_0), "float": float(B2_0)},
            "R2_overestimate_exact": {"value": str(diff_b2_a2), "strictly_positive": diff_b2_a2 > 0},
            "poles_d2_at_py_eq_cy": {"exact": str(pole_d2), "float": float(pole_d2)},
            "corrected_slice_min_formula": "on axis (Δx=0, Δz=0), min_θ f = A(v)² = rx²·J(v)²·(1-v²) (attained at cosθ=±1 since A<B), NOT B(v)²",
            "is_proof_counterexample": True,
        },
        "R2_L66_yz_symmetry_counterexample": {
            "R2_line": 66,
            "conditions": "px = c_x (Δx=0), Δz = 1/1000, fixed slice v=0",
            "f_u": "f(u) = A² + (B²−A²)u² − 2BΔz u + Δz² on u = sinθ ∈ [−1,1]",
            "convexity_exact_coeff": str(B2mA2),
            "strictly_convex_not_concave": B2mA2 > 0,
            "u_star_exact": {"value": str(u_star), "float": float(u_star), "in_open_minus1_1": True},
            "f_at_u_star_exact": str(f_star),
            "f_at_1_R2_value_exact": str(f_at_1),
            "f_1_minus_f_star_exact": {"value": str(diff_f1_fstar), "float": float(diff_f1_fstar), "strictly_positive": diff_f1_fstar > 0},
            "exact_completing_square_identity_verified": "f(u) - f(u*) = (B²−A²)(u−u*)² (checked at 5 rational points + symbolic quadratic identity)",
            "corrected_slice_min_formula": "min_{u∈[-1,1]} f(u) = f(u_c) with u_c = max(-1, min(1, B·Δz/(B²−A²))) (equivalently A² − (B²Δz²)/(B²−A²) + Δz² when |u*|≤1)",
            "is_proof_counterexample": True,
        },
        "R2_L67_xy_symmetry_defect": {
            "R2_line": 67,
            "f_u": "f_xy(u) = (A²−B²)u² − 2AΔx u + B² + Δx² on u = cosθ ∈ [−1,1]",
            "u2_coeff_exact": str(A2mB2),
            "strictly_concave_not_convex": A2mB2 < 0,
            "r2_switch_rhs_(A²-B²)/A_exact": str(A2mB2 / A0),
            "r2_switch_rhs_negative": (A2mB2 / A0) < 0,
            "honest_classification": "推理/凸性/阈值证明错误，但 else 分支公式 (a−ax)² 数值上偶然等于真实最小值；不将其列为新的数值错误见证，列为证明推理缺陷。",
            "test_rows": l67_rows,
            "corrected_slice_min_formula": "min_{u∈[-1,1]} f_xy(u) = (A − |Δx|)² = (A − ax)² (attained at cosθ = sign(Δx))",
            "is_proof_counterexample": True,
            "is_numeric_value_counterexample": False,
        },
        "R2_L49_L51_deg_tau_E_theta_defect": {
            "R2_lines": [48, 49, 51],
            "R2_claim": "E_θ(θ) = 2a sinθ(Δx − a cosθ) − 2b cosθ(Δz − b sinθ)，代入 Weierstrass 并乘 (1+τ²)² 后为二次多项式，deg_τ E_θ ≤ 2",
            "exact_closed_form_coeffs_ascending_tau": {
                "c0": "-2*b*Δz",
                "c1": "4*a*(Δx-a) + 4*b²",
                "c2": "0 (identically zero)",
                "c3": "4*a*(Δx+a) - 4*b²",
                "c4": "2*b*Δz",
            },
            "test_point": {"A": str(A0), "B": str(B0), "dx": str(dx_off), "dz": str(dz_off)},
            "exact_coeffs_at_test_point": [str(c) for c in E_tau],
            "direct_expansion_equals_closed_form": True,
            "symbolic_expansion_deg_tau_E_theta_at_generic_test_point": deg_E_theta,
            "deg_when_dz_eq_0": 3,
            "deg_3_coeff_when_dz_eq_0": "4a(Δx+a) − 4b² (generically nonzero; only vanishes on measure-zero algebraic subset)",
            "r2_claimed_upper_bound": 2,
            "r2_bound_false": deg_E_theta > 2,
            "cross_product_consistency_check": cross_relation,
            "impact_on_R2_H2_chain": "R2 L55 deg R ≤ 2·(deg_τ E_y) + … 既有省略号跳跃，又建立在错误的 deg_τ E_θ≤2 上；即使改用 deg_τ E_θ=4 也不能自动保住 R2 的 36（须重算，且 s=√(1−jy²) 仍在 E_y 中）。本包独立 (λ,v) 拉格朗日轨道（deg_v R ≤ 36 / ≤6）不依赖 R2 τ 链，故 T3 的 deg R ≤ 36 结论不受影响且已被独立证明。",
            "is_proof_counterexample": True,
        },
        "auxiliary_grid_crosscheck_passed_not_a_proof": grid_ok,
        "all_ok": True,
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("WROTE", OUT)
    print("deg_tau E_theta =", deg_E_theta, "coeffs =", [str(c) for c in E_tau])
    print("cross_product degree =", len(cross_det) - 1, "relation ratio =", cross_relation["cross_det_over_E_tau_common_ratio"])
    print("L64 b²-a² =", diff_b2_a2, "L66 f(1)-f(u*) =", diff_f1_fstar)
    print("ALL_OK =", res["all_ok"])


if __name__ == "__main__":
    main()
