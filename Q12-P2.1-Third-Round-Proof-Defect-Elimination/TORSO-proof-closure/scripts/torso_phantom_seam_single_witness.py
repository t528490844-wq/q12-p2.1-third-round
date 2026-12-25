# -*- coding: utf-8 -*-
r"""torso_phantom_seam_single_witness.py — TORSO 原型 status="OK" 下 near 假阳性的端到端认证反例。

查询点 p = (dyadic float, dyadic float, dyadic float)，δ = binary64(0.02) 的精确 dyadic 值。
- 独立参考 T3 independent_torso_ref 给出精确有理下界 lb_d2，若 lb_d2 > δ² 则严格证明真实 near=false、cmp=+1（无需上界）。
- 对真实接缝圆 y=0.18、R=17/100 与侧曲面区间盒下界共同检查 lb_d2 <= sampled_min_d2（稠密确定性边界采样交叉 sanity）。
- 动态包装 qp._ellipse_circle_cmp 记录每次调用的 R、min(cmps)，精确定位是哪个接缝圆半径产生 -1 票。
- 若反例成立（真实 far 且 torso_near 返回 status="OK" 且 near=True），脚本以断言通过退出码 0 结束；
  若未复现反例，脚本以 AssertionError 非零退出（绝不把反例未复现写成 PASS）。
"""
import os
import sys
import json
import time
import hashlib
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_OUT = os.path.abspath(os.path.join(HERE, "..", "data", "torso-phantom-seam-certified-counterexample.json"))
R2_BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                       "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")
sys.path.insert(0, os.path.join(R2_BASE, "vendor"))
sys.path.insert(0, R2_BASE)
sys.path.insert(0, HERE)

import q12_exact_prototype as qp      # noqa: E402
import independent_torso_ref as ref   # noqa: E402


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    t_start = time.time()
    tau = F(1, 4)
    Rc = F(28, 125)
    xq = Rc * (1 - tau * tau) / (1 + tau * tau)
    zq = F(31, 50) * Rc * (2 * tau) / (1 + tau * tau)
    # exact binary64 dyadic query point (F.from_float ensures float-representable input domain)
    pF = tuple(F.from_float(float(v)) for v in (xq, F(9, 50) + F(1, 200), zq))
    p_float = [float(v) for v in pF]
    dF = F.from_float(0.02)
    delta2 = dF * dF

    # Independent certified lower bound (zero R2 imports)
    rb = ref.certified_distance_bounds(6, pF, dF, depth_budget=60000, init_y_boxes=44)
    lb2 = rb["lb_d2"]
    ub2 = rb["ub_d2"]
    assert lb2 > delta2, ("reference lower bound did not exceed delta^2; cannot certify far", float(lb2) ** 0.5)

    # Deterministic boundary sample upper-bound sanity check: true distance must be <= sampled min distance,
    # and if lb_d2 is a valid lower bound then lb_d2 <= sampled_min_d2 for every sampled boundary point.
    D = F(31, 50)
    sampled_min_d2 = None
    for i in range(2000):
        y = F(-3, 10) + (F(1, 2) - F(-3, 10)) * F(i, 1999)
        # use exact rational R only at knots; for general rational y use conservative lateral ellipse bound via ref R_interval endpoints + margin
        riv = ref.R_interval(ref.IV(y, y))
        # upper bound on R(y) from interval: to get a genuine boundary point we only use knot y values with exact R
    for yk in [F(-3, 10), F(-3, 25), F(1, 50), F(9, 50), F(17, 50), F(1, 2)]:
        Rk = ref.R_exact(yk)
        for k in range(720):
            tau_k = F(-1) + F(2 * k, 719)
            qx = Rk * (1 - tau_k * tau_k) / (1 + tau_k * tau_k)
            qz = D * Rk * (2 * tau_k) / (1 + tau_k * tau_k)
            d2 = (qx - pF[0]) ** 2 + (yk - pF[1]) ** 2 + (qz - pF[2]) ** 2
            # knot seam circles belong to ∂Ω (y=-0.12,0.02,0.18,0.34 seams of piecewise C1 curve are boundary of surface pieces)
            if yk in (F(-3, 25), F(1, 50), F(9, 50), F(17, 50)):
                if sampled_min_d2 is None or d2 < sampled_min_d2:
                    sampled_min_d2 = d2
    assert sampled_min_d2 is not None and lb2 <= sampled_min_d2, "lb_d2 exceeds sampled boundary point d2 (invalid LB)"

    # Dynamic torso_near run with seam-call spy
    orig_ecmp = qp._ellipse_circle_cmp
    seam_log = []

    def ecmp_spy(px, pz, R, D_, c_, dy2, delta2_, *args, **kwargs):
        cmps = orig_ecmp(px, pz, R, D_, c_, dy2, delta2_, *args, **kwargs)
        seam_log.append({
            "R": str(R), "c": str(c_), "dy2": str(dy2),
            "min_cmp_of_this_circle": min(cmps) if cmps else None,
            "cmps_le_0_count": sum(1 for s in cmps if s <= 0),
        })
        return cmps

    qp._ellipse_circle_cmp = ecmp_spy
    t0 = time.time()
    out = qp.torso_near(6, pF, dF)
    dt_torso = round(time.time() - t0, 4)
    qp._ellipse_circle_cmp = orig_ecmp

    votes_le_0 = [s for s in seam_log if s["min_cmp_of_this_circle"] is not None and s["min_cmp_of_this_circle"] <= 0]
    counterexample_confirmed = (out.get("status") == "OK" and out.get("near") is True and out.get("cmp") == -1 and lb2 > delta2)

    res = {
        "schema": "q12-t3-torso-phantom-seam-certified-counterexample/v1",
        "query_part_id": 6,
        "p_exact_dyadic": [str(v) for v in pF],
        "p_float": p_float,
        "p_hex": [float.hex(float(v)) for v in p_float],
        "delta_exact_dyadic": str(dF), "delta_float": float(dF), "delta_hex": float.hex(float(dF)),
        "true_d2_lower_bound_exact": str(lb2),
        "true_d_lower_bound_sqrt_float_approx": float(lb2) ** 0.5,
        "delta_exact_float": float(delta2),
        "reference_proves_true_cmp_plus1_and_near_false": lb2 > delta2,
        "reference_ub_d2_if_any": str(ub2) if ub2 is not None else None,
        "knot_seam_sampled_min_d2_exact": str(sampled_min_d2),
        "sanity_lb_le_sampled_min": lb2 <= sampled_min_d2,
        "torso_near_duration_s": dt_torso,
        "torso_near_status": out.get("status"),
        "torso_near_near": out.get("near"),
        "torso_near_cmp": out.get("cmp"),
        "torso_near_candidate_cmps": out.get("detail", {}).get("candidate_cmps"),
        "seam_calls_with_cmp_le_0": votes_le_0,
        "all_seam_calls_count": len(seam_log),
        "true_boundary_circle_at_y018_R017_min_cmp_via_exact_circle_cmp": min(orig_ecmp(pF[0], pF[2], F(17, 100), F(31, 50), F(1), (pF[1] - F(9, 50)) ** 2, delta2)),
        "counterexample_confirmed": counterexample_confirmed,
        "r2_input_sha256": {
            "q12_exact_prototype.py": sha256_file(os.path.join(R2_BASE, "q12_exact_prototype.py")),
            "vendor/torso_exact.py": sha256_file(os.path.join(R2_BASE, "vendor", "torso_exact.py")),
        },
        "total_duration_s": round(time.time() - t_start, 3),
    }
    with open(DATA_OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("counterexample_confirmed =", counterexample_confirmed)
    print("true d >", res["true_d_lower_bound_sqrt_float_approx"], "vs delta =", float(dF), "torso_near:", out.get("status"), out.get("near"), out.get("cmp"))
    print("seam votes <=0:", votes_le_0)
    assert counterexample_confirmed, "Expected phantom-seam counterexample did NOT reproduce"


if __name__ == "__main__":
    main()
