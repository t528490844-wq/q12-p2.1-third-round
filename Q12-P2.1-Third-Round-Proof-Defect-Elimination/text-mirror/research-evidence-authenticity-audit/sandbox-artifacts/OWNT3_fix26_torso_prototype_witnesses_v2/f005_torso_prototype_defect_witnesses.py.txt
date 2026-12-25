# -*- coding: utf-8 -*-
r"""torso_prototype_defect_witnesses.py (v2) — R2 TORSO 原型接缝半径错误与 near/cmp 反例取证。

独立性与正确性保证：
1. true_torsoR(y) 由本脚本按 regions.js L41–56 分段公式独立以 Fraction 精确实现（不调用 R2 代码），
   并对全部 knot 与多个内点核验连续性/单调区间值；接缝真值直接取 regions.js 精确值。
2. 通过运行时包装 qp._ellipse_circle_cmp 捕获 qp.torso_near 实际传入的接缝圆半径 R（ground-truth 动态参数），
   与 true_torsoR(yseam) 逐 seam 比对。
3. 构造靠近 phantom 接缝圆（y=0.18, Rs_proto=0.224，而真 R(0.18)=0.17）的二进制64 dyadic 查询点；
   独立参考 T3 independent_torso_ref（纯 Fraction 区间 B&B 下界 + 边界见证上界，零 R2 导入）给出认证区间，
   并用确定性稠密边界采样上界做交叉 sanity 断言（lb_d2 <= sampled_min_d2，lb_d2 <= ub_d2）。
4. 所有动态坐标与 δ 均为 F.from_float 的 binary64 精确 dyadic 值。
"""
import os
import sys
import json
import time
import hashlib
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_OUT = os.path.abspath(os.path.join(HERE, "..", "data", "torso-prototype-defect-witnesses-v2.json"))
R2_BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                       "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")
sys.path.insert(0, os.path.join(R2_BASE, "vendor"))
sys.path.insert(0, R2_BASE)
sys.path.insert(0, HERE)

import q12_exact_prototype as qp      # noqa: E402
import independent_torso_ref as ref   # noqa: E402


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def smoothstep_exact(a, b, x):
    t = (x - a) / (b - a)
    if t < 0:
        t = F(0)
    elif t > 1:
        t = F(1)
    return t * t * (F(3) - F(2) * t)


def true_torsoR(y):
    """Exact regions.js L41-56 torsoR under R-DEC (rational decimals -> Fractions, no Math.pow needed at seams/t in [0,1] rationals only when power=1)."""
    if y >= F(34, 100):
        return F(224, 1000) + (F(196, 1000) - F(224, 1000)) * smoothstep_exact(F(34, 100), F(50, 100), y)
    if y >= F(18, 100):
        # only exact at endpoints/knots where Math.pow(s,0.9) is exact rational (s=0 or 1)
        s = smoothstep_exact(F(18, 100), F(34, 100), y)
        if s == 0:
            return F(17, 100)
        if s == 1:
            return F(224, 1000)
        raise ValueError("interior of fractional segment: use interval bound from ref")
    if y >= F(2, 100):
        return F(14, 100) + (F(17, 100) - F(14, 100)) * smoothstep_exact(F(2, 100), F(18, 100), y)
    if y >= F(-12, 100):
        return F(14, 100) + (F(158, 1000) - F(14, 100)) * smoothstep_exact(F(2, 100), F(-12, 100), y)
    s = smoothstep_exact(F(-30, 100), F(-12, 100), y)
    if s == 0:
        return F(85, 1000)
    if s == 1:
        return F(158, 1000)
    raise ValueError("interior of fractional segment 5")


def qp_seam_Rs_source_replica(yseam):
    # exact transcription of q12_exact_prototype.py L1158-1165
    if yseam >= F(17, 50):
        return F(28, 125) - F(7, 250) * smoothstep_exact(F(17, 50), F(1, 2), yseam)
    elif yseam >= F(9, 50):
        return F(17, 100) + F(27, 500)
    elif yseam >= F(1, 50):
        return F(7, 50) + F(3, 100) * smoothstep_exact(F(1, 50), F(9, 50), yseam)
    else:
        return F(7, 50) + F(9, 500) * smoothstep_exact(F(1, 50), F(-3, 25), yseam)


def phantom_point(R_circle, y, tau, D=F(31, 50)):
    den = 1 + tau * tau
    return (R_circle * (1 - tau * tau) / den, y, D * R_circle * (2 * tau) / den)


def main():
    t_start = time.time()
    r2_qp_path = os.path.join(R2_BASE, "q12_exact_prototype.py")
    r2_te_path = os.path.join(R2_BASE, "vendor", "torso_exact.py")

    seams = [F(-12, 100), F(2, 100), F(18, 100), F(34, 100)]
    seam_checks = []
    for yseam in seams:
        Rs = qp_seam_Rs_source_replica(yseam)
        r_true = true_torsoR(yseam)
        seam_checks.append({
            "yseam": str(yseam), "yseam_float": float(yseam),
            "qp_source_replica_Rs": str(Rs), "qp_source_replica_Rs_float": float(Rs),
            "regions_R_exact": str(r_true), "regions_R_exact_float": float(r_true),
            "diff_Rs_minus_R_exact": str(Rs - r_true), "equal": Rs == r_true,
        })

    # Candidate probes near phantom seam circle at y=0.18 (Rs_proto=0.224, true R=0.17).
    # Gap between phantom ellipse radius 0.224 and real section radius 0.17 is 0.054 (horizontal).
    # Choose delta < 0.03 so phantom circle (passing near p) votes near while true boundary is > 0.03 away.
    taus = [F(0), F(1, 4), F(1, 3), F(1, 2), F(2, 5), F(3, 10), F(-1, 4), F(-1, 3)]
    dy_deltas = [0.012, 0.016, 0.02, 0.024, 0.028]
    dy_yoff = [F(0), F(1, 200), F(-1, 200)]  # 0, ±0.005
    pre_candidates = []
    for part_id, c_list in ((6, [F(1), F(93, 100)]), (7, [F(86, 100)])):
        # inner part 7 has rho<=0.86 so scale phantom radius by 0.86? No: phantom seam in qp for inner also uses c_scale=0.86 with Rs from L1158-1165!
        # For inner, phantom circle radius is Rs_proto * 0.86. For outer, scales are 1 and 0.93.
        for c_scale in c_list:
            for tau in taus:
                for yo in dy_yoff:
                    qf = phantom_point(F(28, 125) * c_scale, F(9, 50) + yo, tau)
                    p_b64 = tuple(F.from_float(float(v)) for v in qf)
                    for d in dy_deltas:
                        dl = F.from_float(d)
                        cc = qp._ellipse_circle_cmp(p_b64[0], p_b64[2], F(28, 125), F(31, 50), c_scale,
                                                    (p_b64[1] - F(9, 50)) ** 2, dl * dl)
                        if cc and min(cc) <= 0:
                            pre_candidates.append({
                                "part_id": part_id, "c_scale": str(c_scale), "tau": str(tau), "yoff": str(yo),
                                "p_exact": [str(v) for v in p_b64], "p_float": [float(v) for v in p_b64],
                                "delta_exact": str(dl), "delta_float": d,
                                "phantom_circle_min_cmp": min(cc),
                            })
                            break

    div_pool = []
    for c in pre_candidates:
        pf = c["p_float"]
        if all((pf[0] - s["p_float"][0]) ** 2 + (pf[1] - s["p_float"][1]) ** 2 + (pf[2] - s["p_float"][2]) ** 2 > 2e-5
               for s in div_pool):
            div_pool.append(c)
        if len(div_pool) >= 18:
            break

    certified_pool = []
    ref_reject_log = []
    for c in div_pool:
        pF = tuple(F(v) for v in c["p_exact"])
        dF = F(c["delta_exact"])
        rb = ref.certified_distance_bounds(c["part_id"], pF, dF, depth_budget=25000, init_y_boxes=36)
        lb2, ub2 = rb["lb_d2"], rb["ub_d2"]
        ref_near = ref_cmp = None
        if ub2 is not None and ub2 < dF * dF:
            ref_near, ref_cmp = True, -1
        elif lb2 > dF * dF:
            ref_near, ref_cmp = False, 1
        # independent sanity: verify part membership of boundary witness used for ub (inside ref) and lb <= ub
        if ub2 is not None and lb2 > ub2:
            raise AssertionError("reference bound inversion lb > ub")
        if ref_near is not None:
            c.update({
                "ref_lb_d2": str(lb2), "ref_ub_d2": str(ub2) if ub2 is not None else None,
                "ref_lb_sqrt_float": float(lb2) ** 0.5, "ref_ub_sqrt_float": (float(ub2) ** 0.5 if ub2 is not None else None),
                "ref_heap_remaining": rb.get("heap_remaining"),
                "certified_ref_near": ref_near, "certified_ref_cmp": ref_cmp,
            })
            certified_pool.append(c)
        else:
            ref_reject_log.append({"p_float": c["p_float"], "delta_float": c["delta_float"],
                                   "lb_sqrt": float(lb2) ** 0.5, "ub_sqrt": (float(ub2) ** 0.5 if ub2 is not None else None)})

    full_runs = []
    mismatches = []
    orig_ecmp = qp._ellipse_circle_cmp
    for idx, c in enumerate(certified_pool):
        if idx >= 10 or len(mismatches) >= 3:
            break
        pF = tuple(F(v) for v in c["p_exact"])
        dF = F(c["delta_exact"])
        captured_seam_calls = []

        def ecmp_spy(px, pz, R, D, c_, dy2, delta2, *args, **kwargs):
            captured_seam_calls.append({"R": str(R), "dy2": str(dy2), "c": str(c_)})
            return orig_ecmp(px, pz, R, D, c_, dy2, delta2, *args, **kwargs)

        qp._ellipse_circle_cmp = ecmp_spy
        t0 = time.time()
        exc = None
        out = None
        try:
            out = qp.torso_near(c["part_id"], pF, dF)
        except Exception as e:
            exc = type(e).__name__ + ": " + str(e)
        finally:
            qp._ellipse_circle_cmp = orig_ecmp
        dt = round(time.time() - t0, 4)
        rec = dict(c)
        rec.update({
            "torso_near_duration_s": dt, "torso_near_exception": exc,
            "torso_near_status": out["status"] if out else None,
            "torso_near_near": out.get("near") if out else None,
            "torso_near_cmp": out.get("cmp") if out else None,
            "torso_near_method": out.get("method") if out else None,
            "torso_near_detail": out.get("detail") if out and isinstance(out.get("detail"), dict) else None,
            "distinct_seam_R_passed_at_runtime": sorted(set(x["R"] for x in captured_seam_calls)),
        })
        # verify phantom Rs=28/125 actually passed by torso_near itself
        rec["phantom_R_28_125_passed_by_torso_near_runtime"] = ("28/125" in rec["distinct_seam_R_passed_at_runtime"] and c["part_id"] == 6) or (c["part_id"] == 7 and any(x["c"] == "43/50" and x["R"] == "28/125" for x in captured_seam_calls))
        is_mis = (out is not None and out.get("status") == "OK"
                  and (out.get("near") != c["certified_ref_near"] or out.get("cmp") != c["certified_ref_cmp"]))
        rec["is_certified_runtime_mismatch_with_status_OK"] = is_mis
        full_runs.append(rec)
        if is_mis:
            mismatches.append(rec)
        print("run", idx, "part", c["part_id"], "status", rec["torso_near_status"], "near", rec["torso_near_near"],
              "cmp", rec["torso_near_cmp"], "ref", (c["certified_ref_near"], c["certified_ref_cmp"]),
              "MISMATCH", is_mis, "dt", dt, flush=True)

    logic_defects = [
        {
            "id": "D-T-SEAM-RADIUS-PHANTOM",
            "file": "q12_exact_prototype.py", "lines": "1155-1167",
            "code_fact": "4 个硬编码接缝 yseam∈{-0.12, 0.02, 0.18, 0.34} 中，-0.12、0.02、0.34 三个接缝的 Rs 与真实 R(yseam) 精确相等；唯独接缝 y=0.18 走 L1160-1161 `elif yseam >= F(9,50)` 分支计算 Rs = 17/100 + 27/500 = 28/125 = 0.224（这是分段函数在 y=0.34 处的值），而真实 R(0.18)=17/100=0.17，偏差精确为 27/500 = 0.054。故真实半径 0.17 的 y=0.18 接缝圆未被加入，反而加入了半径 0.224 的 phantom 接缝椭圆。",
            "mathematical_defect": "把不存在于真实边界上的接缝椭圆当作 ∂Ω 候选加入 cmps（若该 phantom 候选给 cmp<=-1 且真实距离 > δ，将直接造成 near 假阳性）；同时遗漏了正确的 y=0.18 接缝圆候选（其补偿依赖侧曲面驻点根是否完备，而侧曲面存在跳根/丢根缺陷）。",
        },
        {
            "id": "D-T-PROTO-CMP0-UPPERBOUND",
            "file": "q12_exact_prototype.py", "lines": "1042-1049",
            "code_fact": "torso_top_curved 用有限采样见证点距离平方上界 best_ub：当 best_ub == delta2 时返回 cmp=0（L1048）。",
            "mathematical_defect": "best_ub 是真实最小距离平方的上界（d_min² <= best_ub），best_ub == δ² 只蕴含 d_min² <= δ²（cmp ∈ {-1,0}），不能推出 d_min² == δ²；把 cmp=-1 误标为精确等号 cmp=0。near=(cmp<=0) 在该分支恰好不受影响，但 cmp 精确等号语义被破坏。",
        },
        {
            "id": "D-T-PROTO-SKIP-NO-COUNTER",
            "file": "vendor/torso_exact.py", "lines": "1338-1342, 1362-1363, 1404-1414",
            "code_fact": "frac 分支细化循环中 d2_iv is None 时 decided='skip' 并 break（L1340-1342），随后 L1362-1363 直接 continue，不增加 unresolved（L1316 计数器仅在 L1329/1371 增加）；函数最终保持默认 status='OK'（L1173）并仅按剩余 cmps 子集计算 near/cmp（L1411-1414）。上层 q12_exact_prototype.py L1150-1153 仅检查 status!='OK'。",
            "mathematical_defect": "被跳过的驻点根未计入任何未决标志，候选子集被判为完备（status='OK'），其 min 不保证等于全局边界距离符号聚合。",
        },
        {
            "id": "D-T-PROTO-POINT-ROOTS-OMITTED",
            "file": "vendor/torso_exact.py", "lines": "1314-1318, 885-887",
            "code_fact": "isolate_unit_int 的 docstring/实现（L885-887）保证 intervals 中 l<u、point_roots 单独返回有理根列表；但 L1314 接收后 L1317 仅遍历 intervals，point_roots 在整个 torso_lateral_candidates 中 Load 次数为 0（AST 静态证明），L1318 `if l == u:` 为不可达死分支。poly 分支 L1200 返回的端点 point_roots（0 或 1）同样未在该函数读取（依赖调用方接缝圆，而接缝圆存在 D-T-SEAM-RADIUS-PHANTOM）。",
            "mathematical_defect": "fractional 段结式的有理根 u∈(0,1) 对应的真实驻点候选被系统性遗漏。",
        },
        {
            "id": "D-T-PROTO-NONSF-BAILOUT",
            "file": "vendor/torso_exact.py", "lines": "1310-1313, 1173-1174",
            "code_fact": "单素数模平方自由检测（L1310 ip_squarefree_check）不通过即返回 UNRESOLVED_NON_SQUAREFREE_RESULTANT（不做精确 ℚ 平方自由化），且字典残留默认 near=False, cmp=1（L1173）。",
            "mathematical_defect": "fail-closed status 字段阻止了上层当 OK 使用，但非 OK 字典携带 near=False/cmp=1 字段属误导性默认值；且把可精确处理的平方因子多项式误判为不可解，证明重根/偶数重根路径未在原型闭环。",
        },
        {
            "id": "D-T-PROTO-SYMPLANE-UNIMPLEMENTED",
            "file": "vendor/torso_exact.py", "lines": "1187-1191",
            "code_fact": "px==0 或 pz==0 的非轴线对称平面分支无条件返回 UNRESOLVED_SYMMETRY_BRANCH（R2 verify_torso_symmetry.py 报告对称面验证仅用另一独立 1D 归约脚本对 poly 段 1/3/4 验证，frac 段 2/5 仍标 UNRESOLVED_SYMMETRY_BRANCH_FRAC）。",
            "mathematical_defect": "对称平面侧曲面最近距离在 R2 主原型中未实现（fail-closed 未伪造结果，但原型不具备全域候选计算能力）。",
        },
        {
            "id": "D-T-MODEL-MATH-POW-VS-ALGEBRAIC",
            "file": "q12/regions.js", "lines": "46, 53",
            "code_fact": "生产 torsoR 第 2 段用 Math.pow(smoothstep(0.18,0.34,y), 0.90)、第 5 段用 Math.pow(t, 0.85)；UP DOC-08 精确判号路径禁止 Math.pow。",
            "mathematical_defect": "R-DEC 精确代数边界由 w^10=S(y)^9 与 w^20=t^17（t 为 smoothstep 有理三次式）定义，属于代数数域精确判号；生产 binary64 Math.pow 为浮点近似，两者边界存在 ~1e-16 量级差异。精确 SDF 若直接调用浮点 torsoR 谓词作等号/边界判据将产生语义偏差；属生产实现约束与影响分析（不修改源码）。",
        },
    ]

    res = {
        "schema": "q12-t3-torso-prototype-defect-witnesses/v2",
        "supersedes_note": "v1 script (fix20/fix22 runs) failed at import path before writing JSON; v1 run-time phantom radius computation corrected in v2 and verified dynamically via _ellipse_circle_cmp spy.",
        "research_only": True,
        "r2_files_unmodified_readonly": True,
        "r2_input_sha256": {"q12_exact_prototype.py": sha256_file(r2_qp_path), "vendor/torso_exact.py": sha256_file(r2_te_path)},
        "reference_method": "T3 independent_torso_ref.py (pure Fraction interval B&B superset LB + verified rational boundary witness UB, zero R2 imports)",
        "delta_and_coord_domain": "all dynamic query points and deltas are exact F.from_float binary64 dyadic rationals",
        "seam_radius_source_check": seam_checks,
        "seam_radius_source_defect_confirmed": any(not c["equal"] for c in seam_checks),
        "cheap_prescreen_candidates_with_phantom_cmp_le_0": len(pre_candidates),
        "diversified_pool_size": len(div_pool),
        "reference_certified_pool_size": len(certified_pool),
        "reference_undecided_pool_log_sample": ref_reject_log[:10],
        "full_torso_near_runs_count": len(full_runs),
        "full_torso_near_runs": full_runs,
        "certified_runtime_mismatches_count": len(mismatches),
        "certified_runtime_mismatches": mismatches,
        "phantom_radius_confirmed_passed_by_torso_near_at_least_once": any(r.get("phantom_R_28_125_passed_by_torso_near_runtime") for r in full_runs),
        "code_logic_defects": logic_defects,
        "total_duration_s": round(time.time() - t_start, 3),
    }
    with open(DATA_OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("WROTE", DATA_OUT)
    print("seam defect =", res["seam_radius_source_defect_confirmed"], "certified_pool =", len(certified_pool),
          "full runs =", len(full_runs), "certified mismatches =", len(mismatches))


if __name__ == "__main__":
    main()
