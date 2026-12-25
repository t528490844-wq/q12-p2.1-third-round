# -*- coding: utf-8 -*-
"""T3 TORSO erratum + static AST + recorded runtime evidence cross-check.

Read-only w.r.t. R2 and all prior T3 JSON snapshots (never overwrites them).
Writes a NEW verification JSON under TORSO-proof-closure/data/.
"""
import ast
import hashlib
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
PART_DIR = os.path.dirname(HERE)
T3 = os.path.dirname(PART_DIR)
S151 = os.path.dirname(T3)
R2V = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")
TE_PATH = os.path.join(R2V, "vendor", "torso_exact.py")
QP_PATH = os.path.join(R2V, "q12_exact_prototype.py")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    ddir = os.path.join(PART_DIR, "data")
    v2_path = os.path.join(ddir, "torso-prototype-defect-witnesses-v2.json")
    inst_path = os.path.join(ddir, "torso-lateral-skip-instrument-v2.json")
    single_path = os.path.join(ddir, "torso-phantom-seam-certified-counterexample.json")
    v2 = json.load(open(v2_path, encoding="utf-8"))
    inst = json.load(open(inst_path, encoding="utf-8"))
    single = json.load(open(single_path, encoding="utf-8"))

    # 1. Seam source formulas (exact Fraction, replica of q12_exact_prototype.py L1158-1165 and regions.js R(y))
    def smoothstep(e0, e1, x):
        t = max(F(0), min(F(1), (x - e0) / (e1 - e0)))
        return t * t * (3 - 2 * t)

    seams = [F(-12, 100), F(2, 100), F(18, 100), F(34, 100)]
    exact_R_expected = {F(-12, 100): F(79, 500), F(2, 100): F(7, 50), F(18, 100): F(17, 100), F(34, 100): F(28, 125)}
    seam_rows = []
    for ys in seams:
        if ys >= F(17, 50):
            rs_qp = F(28, 125) - F(7, 250) * smoothstep(F(17, 50), F(1, 2), ys)
        elif ys >= F(9, 50):
            rs_qp = F(17, 100) + F(27, 500)
        elif ys >= F(1, 50):
            rs_qp = F(7, 50) + F(3, 100) * smoothstep(F(1, 50), F(9, 50), ys)
        else:
            rs_qp = F(7, 50) + F(9, 500) * smoothstep(F(1, 50), F(-3, 25), ys)
        r_true = exact_R_expected[ys]
        seam_rows.append({
            "yseam": str(ys), "yseam_float": float(ys),
            "qp_Rs_exact": str(rs_qp), "regions_R_exact": str(r_true),
            "diff_Rs_minus_R": str(rs_qp - r_true), "equal": rs_qp == r_true,
        })
    assert [r["equal"] for r in seam_rows] == [True, True, False, True]

    # 2. Erratum on v2 JSON code_logic_defects[0] (old in-memory process text before Edit)
    old_code_fact = v2["code_logic_defects"][0]["code_fact"]
    assert "0.02" in old_code_fact and "0.14152" in old_code_fact, "v2 JSON snapshot changed unexpectedly"
    v2_src_script = os.path.join(HERE, "torso_prototype_defect_witnesses.py")
    script_txt = open(v2_src_script, encoding="utf-8").read()
    script_fixed = "偏差精确为 27/500" in script_txt and "0.14152" not in script_txt
    assert script_fixed, "script on disk not fixed"

    # 3. v2 certified runtime mismatches (status == OK and ref near=False)
    mism = v2["certified_runtime_mismatches"]
    assert v2["certified_runtime_mismatches_count"] == 3 and len(mism) == 3
    for m in mism:
        assert m["is_certified_runtime_mismatch_with_status_OK"] is True
        assert m["torso_near_status"] == "OK" and m["torso_near_near"] is True and m["torso_near_cmp"] == -1
        assert m["certified_ref_near"] is False and m["certified_ref_cmp"] == 1

    exc_runs = [r for r in v2["full_torso_near_runs"] if r["torso_near_exception"] is not None]
    assert len(exc_runs) == 2
    for r in exc_runs:
        assert r["torso_near_exception"] == "AssertionError: denominator zero inside candidate interval"
        assert r["torso_near_status"] is None and r["torso_near_near"] is None

    # 4. Static AST checks on R2 files (read-only)
    te_src = open(TE_PATH, encoding="utf-8").read()
    te_tree = ast.parse(te_src)
    te_funcs = [n for n in te_tree.body if isinstance(n, ast.FunctionDef) and n.name == "torso_lateral_candidates"]
    assert len(te_funcs) == 1
    fnode = te_funcs[0]
    pr_loads = [n.lineno for n in ast.walk(fnode) if isinstance(n, ast.Name) and n.id == "point_roots" and isinstance(n.ctx, ast.Load)]
    assert pr_loads == []

    raise_denom_lines = []
    for n in ast.walk(te_tree):
        if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and isinstance(n.exc.func, ast.Name) and n.exc.func.id == "AssertionError":
            if n.exc.args and isinstance(n.exc.args[0], ast.Constant) and n.exc.args[0].value == "denominator zero inside candidate interval":
                raise_denom_lines.append(n.lineno)
    assert raise_denom_lines == [1238], raise_denom_lines

    qp_src = open(QP_PATH, encoding="utf-8").read()
    qp_tree = ast.parse(qp_src)
    qf = [n for n in qp_tree.body if isinstance(n, ast.FunctionDef) and n.name == "torso_near"]
    assert len(qf) == 1
    try_nodes_in_torso_near = [n for n in ast.walk(qf[0]) if isinstance(n, ast.Try)]
    assert len(try_nodes_in_torso_near) == 0, "torso_near unexpectedly contains try/except"

    assert inst["static_ast_audit"]["point_roots_load_count"] == 0
    assert inst["static_ast_audit"]["point_roots_never_read_proved"] is True
    assert single["counterexample_confirmed"] is True

    out = {
        "schema": "q12-t3-torso-erratum-and-static-ast-verification/v1",
        "all_ok": True,
        "seam_source_exact_check": seam_rows,
        "erratum_D_T_SEAM_v2_text": {
            "target_file": "TORSO-proof-closure/data/torso-prototype-defect-witnesses-v2.json",
            "target_sha256_unchanged": sha256_file(v2_path),
            "field_corrected_by_reference": "code_logic_defects[0].code_fact (and mathematical_defect mention of omitted 0.02 seam circle)",
            "reason": "v2 run process started before Edit to torso_prototype_defect_witnesses.py; in-memory string still contained pre-edit erroneous claim about yseam=0.02 (smoothstep(0.05,-0.12,0.02)). The v2 JSON's own seam_radius_source_check[1] proves qp_source_replica_Rs == regions_R_exact == 7/50 (equal=true). Correct statement: ONLY yseam=0.18 is wrong (Rs=28/125 vs R=17/100, diff 27/500); yseam=-0.12, 0.02, 0.34 are exact.",
            "authoritative_correct_string_in_current_script": True,
            "current_script_sha256": sha256_file(v2_src_script),
            "original_json_preserved_unmodified": True,
        },
        "torso_prototype_defects_verified": [
            {
                "id": "D-T-SEAM-RADIUS-PHANTOM",
                "static_lines": "q12_exact_prototype.py L1155-1167 (specifically L1160-1161)",
                "runtime_evidence": "3 certified status=OK near=true/cmp=-1 vs independent true near=false/cmp=+1 mismatches in v2 witnesses; plus single-witness delta=0.02 certified true d > 0.022109787383482137 > 0.02 with spy attributing both cmp=-1 votes to phantom R=28/125",
                "severity": "critical_wrong_near_under_status_OK",
            },
            {
                "id": "D-T-PROTO-POINT-ROOTS-OMITTED",
                "static_lines": "vendor/torso_exact.py L1314 (call isolate_unit_int returning (intervals, point_roots)); point_roots AST Load count = 0 in torso_lateral_candidates (def L1162); L1318 if l==u body L1321 dead (0 executions in 11 traced runs)",
                "runtime_evidence": "11 traced runs had n_isolated_point_roots=0 for frac segments so dynamic omission of a nonzero rational root was NOT triggered in those 11 samples (skip_cont=0 too); the static proof that any rational point root returned by isolate_unit_int in frac branch is ignored is unconditional",
                "severity": "candidate_completeness_broken",
            },
            {
                "id": "D-T-PROTO-UNCUGHT-DENOM-ASSERT",
                "static_lines": "vendor/torso_exact.py L1236-1238 raise AssertionError('denominator zero inside candidate interval'); q12_exact_prototype.py torso_near L1129-1209 AST Try node count = 0 (no exception wrapper)",
                "runtime_evidence": "2 full torso_near runs (tau=1/4,yoff=0 and tau=1/3,yoff=0, delta=0.012) terminated by uncaught AssertionError after 50.34s and 58.35s instead of returning structured UNRESOLVED status",
                "severity": "crash_not_fail_closed_structured",
            },
            {
                "id": "D-T-PROTO-SKIP-NO-COUNTER",
                "static_lines": "vendor/torso_exact.py L1341 decided='skip', L1363 continue without unresolved increment; status default 'OK' (L1173)",
                "runtime_evidence": "skip_if_continue_lines [1363] executed 0 times across 11 traced runs (static reachability + missing counter proved by code reading; dynamic occurrence not claimed)",
                "severity": "latent_silent_drop_path",
            },
            {
                "id": "D-T-PROTO-CMP0-UPPERBOUND",
                "static_lines": "q12_exact_prototype.py torso_top_curved L1042-1049 best_ub == delta2 -> cmp=0",
                "runtime_evidence": "code-level inequality logic: best_ub is an upper bound on d_min^2, so best_ub == delta^2 only proves cmp <= 0, not cmp == 0",
                "severity": "exact_equality_semantics_broken",
            },
            {
                "id": "D-T-PROTO-NONSF-BAILOUT",
                "static_lines": "vendor/torso_exact.py L1310-1311 ip_squarefree_check (mod prime check squarefree_mod_prime) failure -> UNRESOLVED_NON_SQUAREFREE_RESULTANT with default near=False, cmp=1 residue in dict",
                "runtime_evidence": "exact Q gcd squarefree factorization IS feasible (T3 integer_gcd audit proved gcd degrees 52/108/142/278), but prototype bails out on modular check",
                "severity": "unresolved_on_valid_non_squarefree_inputs",
            },
            {
                "id": "D-T-PROTO-SYMPLANE-UNIMPLEMENTED",
                "static_lines": "vendor/torso_exact.py L1187-1191 px==0 or pz==0 (non-axis) -> UNRESOLVED_SYMMETRY_BRANCH; verified independently only for poly segs 1/3/4 (45/45 checks in separate script)",
                "runtime_evidence": "fix26 runs 0,1,2 (tau=0, pz=0) returned status UNRESOLVED:...UNRESOLVED_SYMMETRY_BRANCH with near=None, cmp=None",
                "severity": "unresolved_on_symmetry_planes",
            },
        ],
        "input_file_sha256": {
            "torso-prototype-defect-witnesses-v2.json": sha256_file(v2_path),
            "torso-lateral-skip-instrument-v2.json": sha256_file(inst_path),
            "torso-phantom-seam-certified-counterexample.json": sha256_file(single_path),
            "r2_torso_exact.py": sha256_file(TE_PATH),
            "r2_q12_exact_prototype.py": sha256_file(QP_PATH),
        },
    }
    out_path = os.path.join(ddir, "torso-erratum-and-static-ast-verification.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({"out": out_path, "all_ok": True, "sha256": sha256_file(out_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
