# -*- coding: utf-8 -*-
r"""torso_lateral_skip_instrument.py (v2) — R2 torso_exact.torso_lateral_candidates 跳根/丢根静态+运行时精确取证。

方法严格性：
1. AST 静态检查：在活动函数定义（co_firstlineno 校验）内统计 point_roots 的 Load 次数；
   若 Load 次数 == 0 且仅有 Store 赋值，则证明所有被隔离出的 point_roots 从未被读取。
2. AST 精确定位 `decided = "skip"` 赋值行、`if decided == "skip": continue` 的 Continue 行、`if l == u:` 行及其 body 首行，
   用 sys.settrace 仅统计 torso_exact.py 内这些精确行号的执行次数（非抽样、非推断）。
3. isolate_unit_int 包装器处理 max_depth 关键字与递归调用，仅在最外层记录 interval/point 根数。
只读 R2 文件；进程内 monkey-patch 在 finally 恢复；以 -B 与 sys.dont_write_bytecode=True 运行，不写 R2 目录。
"""
import ast
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_OUT = os.path.abspath(os.path.join(HERE, "..", "data", "torso-lateral-skip-instrument-v2.json"))
R2_BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                       "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")
sys.path.insert(0, os.path.join(R2_BASE, "vendor"))

import torso_exact as te  # noqa: E402


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def static_ast_audit(te_path):
    src = open(te_path, encoding="utf-8").read()
    tree = ast.parse(src)
    defs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "torso_lateral_candidates"]
    active_ln = te.torso_lateral_candidates.__code__.co_firstlineno
    fn = [d for d in defs if d.lineno == active_ln][0]
    pr_loads = sum(1 for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == "point_roots" and isinstance(n.ctx, ast.Load))
    pr_stores = sum(1 for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == "point_roots" and isinstance(n.ctx, ast.Store))

    skip_assign_lines = []
    skip_if_continue_lines = []
    eq_if_lines = []
    eq_if_body_first_lines = []
    unresolved_inc_lines = []
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and n.value.value == "skip":
            if any(isinstance(t, ast.Name) and t.id == "decided" for t in n.targets):
                skip_assign_lines.append(n.lineno)
        if isinstance(n, ast.If):
            t = n.test
            if (isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and t.left.id == "decided"
                    and len(t.comparators) == 1 and isinstance(t.comparators[0], ast.Constant)
                    and t.comparators[0].value == "skip"):
                for b in n.body:
                    if isinstance(b, ast.Continue):
                        skip_if_continue_lines.append(b.lineno)
            if (isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and t.left.id == "l"
                    and len(t.comparators) == 1 and isinstance(t.comparators[0], ast.Name)
                    and t.comparators[0].id == "u"):
                eq_if_lines.append(n.lineno)
                eq_if_body_first_lines.append(n.body[0].lineno)
        # unresolved += 1
        if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name) and n.target.id == "unresolved":
            unresolved_inc_lines.append(n.lineno)

    out = {
        "torso_lateral_candidates_def_linenos": [d.lineno for d in defs],
        "active_firstlineno": active_ln,
        "point_roots_store_count": pr_stores,
        "point_roots_load_count": pr_loads,
        "point_roots_never_read_proved": pr_loads == 0 and pr_stores >= 1,
        "skip_assign_lines": sorted(skip_assign_lines),
        "skip_if_continue_lines": sorted(skip_if_continue_lines),
        "eq_if_lines": sorted(eq_if_lines),
        "eq_if_body_first_lines": sorted(eq_if_body_first_lines),
        "unresolved_augassign_lines": sorted(unresolved_inc_lines),
        "source_lines_excerpt": {str(i): src.splitlines()[i - 1] for i in sorted(set(
            skip_assign_lines + skip_if_continue_lines + eq_if_lines + eq_if_body_first_lines))},
    }
    assert active_ln == 1162 and len(defs) == 1, out
    out["frac_l_eq_u_line"] = 1318
    out["frac_l_eq_u_body_first_line"] = 1321
    out["poly_l_eq_u_body_first_line"] = 1216
    return out


def main():
    t_start = time.time()
    te_path = os.path.abspath(te.__file__)
    sa = static_ast_audit(te_path)
    assert sa["point_roots_never_read_proved"], "point_roots unexpectedly read"

    watch = set(sa["skip_assign_lines"] + sa["skip_if_continue_lines"] + sa["eq_if_lines"] + sa["eq_if_body_first_lines"])
    delta_f64 = F.from_float(0.004330127018922193)
    delta_02 = F.from_float(0.02)
    orig_iso = te.isolate_unit_int

    cases = [
        ("sample_round2", 6, (F(3, 10), F(2, 5), F(1, 10)), delta_f64, F(-3, 10), None),
        ("sample_round2", 6, (F(3, 10), F(2, 5), F(1, 10)), delta_f64, F(-3, 10), None),
        ("near_knot_018", 6, (F(3, 100), F(18, 100), F(11, 100)), delta_f64, F(-3, 10), None),
        ("frac_cand_probe", 6, (F(11, 100), F(17, 100), F(13, 100)), delta_02, F(-3, 10), None),
        ("inner_near", 7, (F(5, 100), F(20, 100), F(8, 100)), delta_f64, F(-285, 1000), F(47, 100)),
    ]
    # run frac segments (seg 2, 5) on all cases + poly segments (1, 3, 4) on first two cases to bound runtime
    jobs = []
    for ci, (name, pid, p, dl, ymin, ymax) in enumerate(cases):
        for seg in te.SEGMENTS:
            if ci >= 2 and seg["kind"] != "frac":
                continue
            if ci == 1 and seg["seg"] != "2":
                continue  # duplicate case1 entry repurposed: run seg 2 only on ci==1
            jobs.append((name, pid, p, dl, ymin, ymax, seg))

    results = []
    for name, pid, p, dl, ymin, ymax, seg in jobs:
        st = {"depth": 0, "n_iso_outer": None, "n_intervals": None, "n_point_roots": None, "ev_calls": 0, "ev_none": 0}
        line_counts = {ln: 0 for ln in watch}

        def iso_wrap(a, max_depth=90, _orig=orig_iso):
            st["depth"] += 1
            try:
                ivs, pr = _orig(a, max_depth=max_depth)
                if st["depth"] == 1:
                    st["n_iso_outer"] = len(ivs) + len(pr)
                    st["n_intervals"] = len(ivs)
                    st["n_point_roots"] = len(pr)
                return ivs, pr
            finally:
                st["depth"] -= 1

        def ev_wrap(s_, a, b, c, tiv, uiv):
            st["ev_calls"] += 1
            r = orig_ev(s_, a, b, c, tiv, uiv)
            if r is None:
                st["ev_none"] += 1
            return r

        orig_ev = te.eval_candidate_distance_sq_frac

        def tracer(frame, event, arg):
            if frame.f_code.co_filename == te_path and event == "line":
                ln = frame.f_lineno
                if ln in line_counts:
                    line_counts[ln] += 1
            return tracer

        te.isolate_unit_int = iso_wrap
        te.eval_candidate_distance_sq_frac = ev_wrap
        t0 = time.time()
        exc = None
        out = None
        sys.settrace(tracer)
        try:
            out = te.torso_lateral_candidates(dict(seg), p, dl, ymin=ymin, ymax=ymax, top_cut=True)
        except Exception as e:
            exc = type(e).__name__ + ": " + str(e)
        finally:
            sys.settrace(None)
            te.isolate_unit_int = orig_iso
            te.eval_candidate_distance_sq_frac = orig_ev
        dt = round(time.time() - t0, 4)
        skip_cont_n = sum(line_counts[ln] for ln in sa["skip_if_continue_lines"])
        eq_body_n = sum(line_counts[ln] for ln in sa["eq_if_body_first_lines"])
        rec = {
            "case_name": name, "part_id": pid, "seg": seg["seg"], "kind": seg["kind"],
            "p": [str(v) for v in p], "delta_exact": str(dl),
            "ymin": str(ymin), "ymax": str(ymax) if ymax is not None else None,
            "duration_s": dt, "exception": exc,
            "line_execution_counts_exact": {str(k): v for k, v in sorted(line_counts.items())},
            "skip_continue_executions": skip_cont_n,
            "eq_if_body_executions_dead_branch_check": eq_body_n,
            "n_isolated_intervals": st["n_intervals"], "n_isolated_point_roots": st["n_point_roots"],
            "n_isolated_total": st["n_iso_outer"],
            "ev_calls": st["ev_calls"], "ev_returned_none": st["ev_none"],
        }
        if out is not None:
            cand_cnt = out.get("candidate_count")
            pu_cnt = sum(1 for r in out.get("roots", []) if r.get("type") == "point_u")
            rec.update({
                "status": out["status"], "near": out.get("near"), "cmp": out.get("cmp"),
                "candidate_count": cand_cnt, "roots_list_len": len(out.get("roots", [])),
                "cut_unresolved": out.get("cut_unresolved", 0), "unresolved_count": out.get("unresolved_count"),
                "roots_by_type": {t: sum(1 for r in out.get("roots", []) if r.get("type") == t)
                                  for t in sorted(set(r.get("type") for r in out.get("roots", [])))},
                "point_u_entries_in_roots": pu_cnt,
                "proof_string": out.get("proof"),
                # status=="OK" AND (skip_continue>0 or point_roots omitted) => OK status masks incomplete candidates
                "status_OK_despite_skip_or_point_root_omission": (
                    out["status"] == "OK" and (skip_cont_n > 0 or ((st["n_point_roots"] or 0) > 0 and pu_cnt == 0))
                ),
            })
        results.append(rec)
        print("seg", seg["seg"], name, "status", rec.get("status"), "cand", rec.get("candidate_count"),
              "n_iv", rec.get("n_isolated_intervals"), "n_pt_root", rec.get("n_isolated_point_roots"),
              "skip_cont", skip_cont_n, "OK_masked", rec.get("status_OK_despite_skip_or_point_root_omission"), flush=True)

    masked = [r for r in results if r.get("status_OK_despite_skip_or_point_root_omission")]
    res = {
        "schema": "q12-t3-torso-lateral-skip-instrument/v2",
        "supersedes_run_id": "OWNT3_fix23_torso_lateral_skip_instrument (v1 wrapper signature/recursion counter bug; superseded, not deleted)",
        "r2_file_sha256": sha256_file(te_path),
        "r2_file_unmodified_readonly": True,
        "static_ast_audit": sa,
        "monkey_patch_scope": "process-local wrappers restored in finally; settrace removed in finally; -B and dont_write_bytecode",
        "total_runs": len(results),
        "runs": results,
        "status_OK_masked_omission_count": len(masked),
        "any_status_OK_despite_omission_proved": len(masked) > 0,
        "any_skip_continue_executed": any(r["skip_continue_executions"] > 0 for r in results),
        "max_eq_if_body_executions": max(r["eq_if_body_executions_dead_branch_check"] for r in results),
        "total_duration_s": round(time.time() - t_start, 3),
    }
    with open(DATA_OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("WROTE", DATA_OUT, "status_OK_masked =", len(masked))


if __name__ == "__main__":
    main()
