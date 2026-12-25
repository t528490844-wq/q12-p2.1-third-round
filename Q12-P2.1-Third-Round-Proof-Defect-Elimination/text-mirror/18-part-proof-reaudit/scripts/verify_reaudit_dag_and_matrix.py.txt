# -*- coding: utf-8 -*-
"""Independent verifier for 18-part reaudit JSON, six-column MD matrix, and proposition/lemma DAG."""
import ast
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
PART_DIR = os.path.dirname(HERE)
T3 = os.path.dirname(PART_DIR)
S151 = os.path.dirname(T3)
JROOT = os.path.abspath(os.path.join(S151, "..", "..", ".."))
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    jp = os.path.join(PART_DIR, "18-part-reaudit.json")
    mp = os.path.join(PART_DIR, "18部件全量证明重新审查报告.md")
    j = json.load(open(jp, encoding="utf-8"))
    md_txt = open(mp, encoding="utf-8").read()

    checks = []
    def ck(name, cond, detail=None):
        checks.append({"check": name, "ok": bool(cond), "detail": detail})

    dims_expected = [
        "几何定义与输入域", "精确 SDF 表达式", "内外边界分类", "最近点和候选集合定义",
        "候选完整性", "根枚举和根隔离", "极值点及边界最优性", "分支切换",
        "重根、偶数重根和退化多项式", "对称性与多解", "并列候选和 tie 处理",
        "数值误差及误差传递", "超越函数及其计算语义", "最坏情况复杂度和中间位宽",
        "证明适用范围", "组合边界和跨部件关系",
    ]
    ck("dimension_names_exact_16", j["dimension_names_16"] == dims_expected)
    ck("parts_count_18_ids_1_to_18", len(j["parts"]) == 18 and [p["part_id"] for p in j["parts"]] == list(range(1, 19)))
    ck("all_parts_16_dims_exact", all([d["dimension"] for d in p["dimensions_16"]] == dims_expected and len(p["dimensions_16"]) == 16 for p in j["parts"]))
    ck("every_dim_nonempty_status", all(all(isinstance(d["finding"], str) and len(d["finding"]) > 8 and d["status"] for d in p["dimensions_16"]) for p in j["parts"]), {"min_finding_len": min(len(d["finding"]) for p in j["parts"] for d in p["dimensions_16"])})

    six = ["原始状态", "问题", "修订内容", "证明位置", "独立检查方法", "最终状态"]
    ck("six_column_keys_exact", all(list(p["matrix_six_columns"].keys()) == six for p in j["parts"]))

    # MD table row check: unescaped pipes must be exactly 7 (6 cells) per row; \| inside math formulas is allowed and rendered as literal |
    import re
    unesc_count = lambda s: len(re.findall(r"(?<!\\)\|", s))
    md_rows = [ln for ln in md_txt.splitlines() if ln.startswith("| **P-")]
    ck("md_matrix_has_18_rows_each_6_cells", len(md_rows) == 18 and all(unesc_count(ln) == 7 for ln in md_rows), {"rows": len(md_rows), "unescaped_pipe_counts": sorted(set(unesc_count(ln) for ln in md_rows))})

    # Independent topological sort & transitive proven-deps check
    nodes = {}
    for n in j["shared_lemmas"]:
        nodes[n["id"]] = n
    for p in j["parts"]:
        for n in p["propositions_lemmas"]:
            nodes[n["id"]] = n
    indeg = {k: 0 for k in nodes}
    adj = {k: [] for k in nodes}
    missing = 0
    for k, n in nodes.items():
        for d in n["depends_on"]:
            if d not in nodes:
                missing += 1
            else:
                adj[d].append(k)
                indeg[k] += 1
    queue = [k for k in sorted(nodes) if indeg[k] == 0]
    topo = []
    while queue:
        u = queue.pop(0)
        topo.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    ck("no_missing_dependency_ids", missing == 0)
    ck("dag_acyclic_kahn_complete", len(topo) == len(nodes), {"nodes": len(nodes), "topo_len": len(topo)})

    bad_proven_edges = []
    for k, n in nodes.items():
        if n["proof_status"].startswith("PROVEN") and n["proof_status"] != "PROVEN_EXISTENCE_QE_ONLY":
            stack = list(n["depends_on"])
            seen = set()
            while stack:
                v = stack.pop()
                if v in seen:
                    continue
                seen.add(v)
                sv = nodes[v]["proof_status"]
                if sv in ("REFUTED_IN_R2_PROTOTYPE", "PARTIAL_PROTOTYPE_ONLY", "NOT_PROVEN_SOFTWARE"):
                    bad_proven_edges.append([k, v])
                stack.extend(nodes[v]["depends_on"])
    ck("no_proven_node_depends_on_refuted_or_unproven", len(bad_proven_edges) == 0, bad_proven_edges)

    # Cross-check key claims directly against production / R2 read-only sources
    regions_p = os.path.join(JROOT, "q12", "regions.js")
    rv_p = os.path.join(JROOT, "q12", "ruleVersion.js")
    ck("production_regions_sha_unchanged", sha(regions_p) == "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2")
    ck("production_ruleVersion_sha_unchanged", sha(rv_p) == "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4")
    ck("production_has_no_proposed_exports_yet", all(s not in open(regions_p, encoding="utf-8").read() for s in ("export function partExactSdf", "export function compareBoundaryDistanceToDelta", "export function nearBoundaryMaskExactAt")))

    te_path = os.path.join(R2, "10-RESEARCH-VALIDATION", "vendor", "torso_exact.py")
    te_tree = ast.parse(open(te_path, encoding="utf-8").read())
    fl = [n for n in te_tree.body if isinstance(n, ast.FunctionDef) and n.name == "torso_lateral_candidates"]
    pr_load = sum(1 for f in fl for x in ast.walk(f) if isinstance(x, ast.Name) and x.id == "point_roots" and isinstance(x.ctx, ast.Load))
    ck("r2_torso_point_roots_load_zero_independently_recomputed", pr_load == 0, {"load_count": pr_load})

    r2c = json.load(open(os.path.join(R2, "09-144-SOFTWARE-CERTIFICATES", "certificates-144.json"), encoding="utf-8"))
    ck("r2_144_boundary_eq_degenerate_recomputed", len(r2c["entries"]) == 144 and sum(1 for e in r2c["entries"] if e["boundary_tests"] == e["degenerate_tests"]) == 144)

    all_ok = all(c["ok"] for c in checks)
    out = {
        "schema": "q12-t3-18part-reaudit-dag-verification/v1",
        "all_ok": all_ok,
        "checks_total": len(checks), "checks_passed": sum(1 for c in checks if c["ok"]),
        "checks": checks,
        "input_sha256": {"18-part-reaudit.json": sha(jp), "18部件全量证明重新审查报告.md": sha(mp)},
    }
    op = os.path.join(PART_DIR, "reaudit-dag-verification.json")
    with open(op, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({"all_ok": all_ok, "passed": out["checks_passed"], "total": out["checks_total"]}, ensure_ascii=False))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
