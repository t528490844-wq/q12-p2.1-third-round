#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run the 10-item automated cross-consistency audit (task L406-415)."""
import os, sys, json, hashlib, glob, re, subprocess
from collections import Counter

sys.dont_write_bytecode = True
J = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
S151 = os.path.join(J, "deliver", "v035", "s151")
T3 = os.path.join(S151, "Q12-P2.1-Third-Round-Proof-Defect-Elimination")
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")
FTL = os.path.join(T3, "formal-test-execution-logs")
OUT = os.path.join(T3, "automated-consistency-audit")

def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def txt(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def t3p(relp):
    return os.path.join(T3, relp.replace("/", os.sep))

def main():
    checks = []
    def ck(idx, name, ok, detail=None):
        checks.append({"index": idx, "name": name, "ok": bool(ok), "detail": detail or {}})

    gate = load(t3p("G-P2F-PROOF-final-audit/G-P2F-PROOF-final-audit.json"))
    g2 = load(t3p("G2-readiness-final-package/G2-readiness-package.json"))
    ob = load(t3p("144-software-certificate-obligations/144-obligations-preparation.json"))
    x72 = load(t3p("144-software-certificate-obligations/complex-6-extra-72-obligations.json"))
    sd = load(t3p("144-software-certificate-obligations/status-dictionary.json"))
    reaudit = load(t3p("18-part-proof-reaudit/18-part-reaudit.json"))
    auth = load(t3p("research-evidence-authenticity-audit/research-evidence-authenticity-audit.json"))
    recdoc = load(t3p("research-evidence-authenticity-audit/test-execution-records.json"))
    bsuite = load(t3p("counterexamples-and-boundary-suite/boundary-suite-test-results.json"))
    ce22 = load(t3p("counterexamples-and-boundary-suite/counterexamples-22.json"))
    ucv = load(t3p("strict-iff-comparator-unified-spec/unified-comparator-verification.json"))
    cmap = load(t3p("mathematical-to-software-semantic-mapping/semantic-mapping-verification.json"))
    dagv = load(t3p("18-part-proof-reaudit/reaudit-dag-verification.json"))
    authv = load(t3p("research-evidence-authenticity-audit/authenticity-audit-verification.json"))
    gatev = load(t3p("G-P2F-PROOF-final-audit/gate-and-g2-verification.json"))
    mapv = load(t3p("mathematical-to-software-semantic-mapping/semantic-mapping-verification.json"))
    g1 = load(os.path.join(S151, "q12-p1-adjudication-integration-p2-1-research", "Q12-P1-G1-approved-spec-lock-DRAFT.json"))
    frozen = {
        "q12/ruleVersion.js": "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4",
        "q12/regions.js": "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2",
        "q12/denseGrid.js": "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a",
        "q12/hash.js": "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657",
        "tests/q12/run_phase1_tests.mjs": "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4",
        "jarvis/ui/shapes/abstract_humanoid.js": "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092",
    }

    # 1. JSON vs Markdown status consistency
    gate_md = txt(t3p("G-P2F-PROOF-final-audit/G-P2F-PROOF-14项门禁最终审查报告.md"))
    gate_md_pairs = re.findall(r"### (\d+)\. (.+?) — `(PASS|NOT PASS|NOT RUN|NOT PROVEN|BLOCKED)`", gate_md)
    md_ok = len(gate_md_pairs) == 14 and all(
        int(idx) == it["index"] and name == it["name"] and st == it["status"]
        for (idx, name, st), it in zip(gate_md_pairs, gate["items"]))
    auth_md = txt(t3p("research-evidence-authenticity-audit/研究证据真实性12问与测试执行汇总报告.md"))
    auth_md_verdicts = re.findall(r"\*\*裁定：`(.+?)`\*\*", auth_md)
    auth_md_ok = auth_md_verdicts == [q["verdict"] for q in auth["questions"]]
    sd_md = txt(t3p("144-software-certificate-obligations/144-状态口径统一与字段词典.md"))
    sd_ok = all(x in sd_md for x in ("144", "NOT-PROVEN", "NOT-RUN", "待生产实施授权")) and \
        sd["t3_144_summary"]["formal_software_certificate_status_counts"]["NOT-PROVEN"] == 144
    matrix_md = txt(t3p("18-part-proof-reaudit/18部件全量证明重新审查报告.md"))
    matrix_lines = [l for l in matrix_md.splitlines() if l.startswith("| **P-")]
    matrix_ok = len(matrix_lines) == 18 and all(len(re.findall(r"(?<!\\)\|", l)) == 7 for l in matrix_lines)
    main_md = txt(t3p("FINAL-THIRD-ROUND-ENGINEERING-REPORT.md"))
    main_ok = "G-P2F-PROOF = NOT PASS" in main_md and "144/144 `NOT-PROVEN`" in main_md and "144/144 `NOT-RUN`" in main_md
    ck(1, "JSON 和 Markdown 状态一致性", md_ok and auth_md_ok and sd_ok and matrix_ok and main_ok,
       {"gate_md_14": md_ok, "auth_verdicts_12": auth_md_ok, "status_dict": sd_ok, "matrix_18x6": matrix_ok, "main_report": main_ok})

    # 2. Summary numbers recomputed from bottom records
    entries = ob["entries"]
    fl_r = {
        "L1_research_evidence_exists_true": sum(1 for e in entries if e["five_level_separation"]["L1_research_evidence_exists"]),
        "L2_research_validation_passed_research_scope_true": sum(1 for e in entries if e["five_level_separation"]["L2_research_validation_passed_research_scope"]),
        "L3_software_certificate_preparation_complete_true": sum(1 for e in entries if e["five_level_separation"]["L3_software_certificate_preparation_complete"]),
        "L4_production_software_certificate_complete_true": sum(1 for e in entries if e["five_level_separation"]["L4_production_software_certificate_complete"]),
        "L5_formal_test_passed_true": sum(1 for e in entries if e["five_level_separation"]["L5_formal_test_passed"]),
    }
    cert_r = dict(Counter(e["formal_software_certificate_status"] for e in entries))
    test_r = dict(Counter(e["formal_test_status"] for e in entries))
    authz_r = sum(1 for e in entries if e["production_authorization_marker"] == "待生产实施授权")
    nodes = [x["id"] for x in reaudit["shared_lemmas"]] + [n["id"] for p in reaudit["parts"] for n in p["propositions_lemmas"]]
    edges = sum(len(x.get("depends_on", [])) for x in reaudit["shared_lemmas"]) + \
            sum(len(n.get("depends_on", [])) for p in reaudit["parts"] for n in p["propositions_lemmas"])
    bs_counts = (sum(c["assertions"] for c in bsuite["per_category_summary"]),
                 sum(c["passed"] for c in bsuite["per_category_summary"]))
    bs_by_cat = Counter(a["category_index"] for a in bsuite["assertions"])
    bs_recompute_ok = (
        bs_counts == (98, 98) and bs_by_cat[0] == 10 and
        bsuite["total_assertions"] == len(bsuite["assertions"]) == 108 and
        bsuite["passed_assertions"] == sum(1 for a in bsuite["assertions"] if a["passed"]) == 108 and
        all(bs_by_cat[c["index"]] == c["assertions"] for c in bsuite["per_category_summary"])
    )
    rec_fail = sum(1 for r in recdoc["records"] if r["timed_out"] or r["退出码"] not in (0, None))
    summary_ok = (
        gate["status_counts"] == dict(Counter(i["status"] for i in gate["items"])) and
        ob["five_level_counts"] == fl_r and
        ob["formal_software_certificate_status_counts"] == cert_r and
        ob["formal_test_status_counts"] == test_r and
        ob["production_authorization_marker_counts"]["待生产实施授权"] == authz_r == 144 and
        x72["total_entries"] == len(x72["entries"]) == 72 and x72["counted_in_144"] is False and
        reaudit["graph_stats"]["node_count"] == len(nodes) == 125 and
        reaudit["graph_stats"]["edge_count"] == edges == 198 and
        bs_recompute_ok and
        ce22["category_count"] == len(ce22["categories"]) == 22 and
        ce22["field_count_per_entry"] == 10 and
        auth["execution_summary"]["logged_run_count"] == len(recdoc["records"]) == 94 and
        auth["execution_summary"]["timeout_count"] + auth["execution_summary"]["nonzero_exit_count"] == rec_fail == len(auth["failures"]) == 34
    )
    ck(2, "汇总数字可由底层记录重新计算", summary_ok,
       {"gate_status_counts": gate["status_counts"], "five_level": fl_r,
        "dag": [len(nodes), edges], "boundary_assertions": "10 global(category_index=0) + 98 in 22 categories = 108/108",
        "exec_records": len(recdoc["records"])})

    # 3. All PASS have evidence
    pass_items = [i for i in gate["items"] if i["status"] == "PASS"]
    pass_ev_ok = len(pass_items) == 1 and pass_items[0]["name"] == "基线完整性" and \
        bool(pass_items[0]["evidence"]) and \
        pass_items[0]["verification"]["phase1_baseline_verification_all_ok"] is True and \
        all(os.path.isfile(os.path.join(J, e["path"].replace("/", os.sep))) and
            sha(os.path.join(J, e["path"].replace("/", os.sep))) == e["sha256"] for e in pass_items[0]["evidence"])
    verifiers_ok = all(x.get("all_ok") is True for x in [dagv, cmap, ucv, authv, gatev, bsuite])
    ck(3, "所有 PASS 都有证据", pass_ev_ok and verifiers_ok,
       {"gate_pass_items": [i["name"] for i in pass_items], "verifiers_all_ok": verifiers_ok})

    # 4. All evidence files exist and SHA correct
    gate_ev = [(e["path"], e["sha256"]) for i in gate["items"] for e in i["evidence"]]
    gate_ev_ok = all(os.path.isfile(os.path.join(J, p.replace("/", os.sep))) and sha(os.path.join(J, p.replace("/", os.sep))) == s
                     for p, s in gate_ev)
    ce_reg = ce22["evidence_registry_sha256"]
    ce_ev_ok = len(ce_reg) == 30 and all(
        os.path.isfile(os.path.join(J, p.replace("/", os.sep))) and sha(os.path.join(J, p.replace("/", os.sep))) == s
        for p, s in ce_reg.items())
    bsuite_ce_ok = bsuite["counterexamples_22_json_sha256"] == sha(t3p("counterexamples-and-boundary-suite/counterexamples-22.json"))
    saved_ok = all(v["verified"] for r in recdoc["records"] for v in r["结果文件 SHA"]["saved_artifact_sha256"].values())
    ck(4, "所有证据文件都存在且 SHA 正确", gate_ev_ok and ce_ev_ok and bsuite_ce_ok and saved_ok,
       {"gate_evidence_refs": len(gate_ev), "ce_registry_refs": len(ce_reg), "saved_artifacts": "58/58" if saved_ok else "FAIL"})

    # 5. All test statuses have real execution records
    # 排除本审计自身固定 run id（运行时其 .log 正在被当前进程截断写入，meta 仍为上次 SHA）
    self_rid = "T3_run_automated_consistency_audit_10"
    metas = sorted(p for p in glob.glob(os.path.join(FTL, "*.meta.json"))
                   if os.path.basename(p)[:-10] != self_rid)
    meta_ids = set(os.path.basename(p)[:-10] for p in metas)
    meta_ok = all(os.path.isfile(os.path.join(FTL, load(p)["log_file"])) and
                  sha(os.path.join(FTL, load(p)["log_file"])) == load(p)["log_sha256"] for p in metas)
    rec_ids = set(r["run_id"] for r in recdoc["records"])
    fail_ids = set(f["run_id"] for f in auth["failures"])
    guide = txt(t3p("reproducibility-guide.md"))
    guide_ids = set(re.findall(r"\|\s*`(T3_[^`]+|OWNT3_[^`]+|PROD_[^`]+|R2_[^`]+)`\s*\|", guide))
    ck(5, "所有测试状态都有真实执行记录",
       meta_ok and rec_ids.issubset(meta_ids) and fail_ids.issubset(rec_ids) and guide_ids.issubset(meta_ids),
       {"meta_count": len(metas), "recorded": len(rec_ids), "failures_with_meta": len(fail_ids), "guide_runs": len(guide_ids)})

    # 6. All proof statuses locatable to propositions and evidence
    dim_names = reaudit["dimension_names_16"]
    dims_ok = len(dim_names) == 16 and all(
        [d["dimension"] for d in p["dimensions_16"]] == dim_names and
        all(str(d.get("finding", "")).strip() and str(d.get("status", "")).strip() for d in p["dimensions_16"])
        for p in reaudit["parts"])
    prop_ok = all(p["propositions_lemmas"] and all(
        n.get("id") and n.get("statement") and n.get("proof_status") and n.get("evidence")
        for n in p["propositions_lemmas"]) for p in reaudit["parts"])
    cols6 = ["原始状态", "问题", "修订内容", "证明位置", "独立检查方法", "最终状态"]
    mat_ok = all(list(p["matrix_six_columns"].keys()) == cols6 for p in reaudit["parts"])
    complex_reports = ["HEAD-resultant-degree-proof/HEAD-36次结式与全边界闭环证明报告.md",
                       "CLAV-boundary-set-proof/CLAV-集合边界与几何闭环证明报告.md",
                       "TORSO-proof-closure/TORSO-11项闭环与原型缺口审计报告.md",
                       "HAND-proof-closure/HAND-8项专项审查与证明闭环状态报告.md",
                       "other-complex-parts/其余复杂部件与跨部件组合及开放事项审查.md"]
    cx_ok = all(os.path.isfile(t3p(p)) and os.path.getsize(t3p(p)) > 1000 for p in complex_reports)
    ck(6, "所有证明状态都能定位到具体命题和证明材料", dims_ok and prop_ok and mat_ok and cx_ok,
       {"dimensions": 16, "parts": len(reaudit["parts"]), "six_columns": mat_ok, "complex_reports": cx_ok})

    # 7. All PENDING not promoted
    unresolved = txt(t3p("unresolved-issues.md"))
    g2_md = txt(t3p("G2-readiness-final-package/G2准入准备包与阻断说明.md"))
    pending_ok = (
        "D-15" in unresolved and "PENDING" in unresolved and "GATE-THR" in unresolved and
        "GATE-GUARD" in unresolved and "关闭" in unresolved and
        "PENDING" in g2_md and ("不转化为 G2 实施授权" in g2_md or "不构成 G2 全量内核实施授权" in g2_md) and
        g2["budget_d15"]["status"] == "PENDING" and
        gate["status"] == "NOT PASS" and gate["recommend_pass"] is False and
        cert_r == {"NOT-PROVEN": 144} and test_r == {"NOT-RUN": 144} and
        not any("PASS" == i["status"] for i in gate["items"] if i["name"] != "基线完整性")
    )
    ck(7, "所有 PENDING 均未被错误提升", pending_ok,
       {"D15": g2["budget_d15"]["status"], "cert_not_proven": cert_r["NOT-PROVEN"], "test_not_run": test_r["NOT-RUN"]})

    # 8. Authorization boundary not breached
    frozen_ok = all(sha(os.path.join(J, p.replace("/", os.sep))) == s for p, s in frozen.items())
    zip_sha = sha(os.path.join(S151, "q12-phase0-baseline-lock", "baseline", "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip"))
    vec_sha = sha(os.path.join(S151, "q12-engineering-readiness-r1.2-evaluated-integrity", "q12-test-vectors.json"))
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=J, capture_output=True, text=True).stdout.strip()
    d1 = subprocess.run(["git", "diff", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    d2 = subprocess.run(["git", "diff", "--cached", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    reg_src = txt(os.path.join(J, "q12", "regions.js"))
    reg_exports = len(re.findall(r"^export\s+", reg_src, re.M))
    proposed_absent = all(fn not in reg_src for fn in ("partExactSdf", "compareBoundaryDistanceToDelta", "nearBoundaryMaskExactAt"))
    authz_ok = (frozen_ok and head == "e0171d8d45b189ed1034cab2a69570ecee786b44" and not d1 and not d2 and
                zip_sha == "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67" and
                vec_sha == "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf" and
                g1["draft_only"] is True and g1["approved"] is False and g1["effective"] is False and
                reg_exports == 34 and proposed_absent)
    ck(8, "所有授权边界均未被突破", authz_ok,
       {"frozen_ok": frozen_ok, "git_head": head, "diff_empty": not d1 and not d2,
        "regions_exports": reg_exports, "proposed_absent": proposed_absent, "g1_approved": g1["approved"]})

    # 9. All historical failure records preserved
    hist_paths = [
        "18-part-proof-reaudit/history_failed_runs/reaudit-dag-verification.run1_12of15.json",
        "counterexamples-and-boundary-suite/history_failed_runs/run0_pre_fix_104of106/archive-note.json",
        "counterexamples-and-boundary-suite/history_failed_runs/run0_pre_fix_104of106/boundary-suite-test-results.run0.json",
        "research-evidence-authenticity-audit/history_failed_runs/authenticity-audit-verification.run1_15of16.json",
        "HEAD-resultant-degree-proof/head-lagrange36-erratum.json",
        "TORSO-proof-closure/data/torso-erratum-and-static-ast-verification.json",
        "CLAV-boundary-set-proof/editorial-cleanup-log.json",
        "formal-test-execution-logs/attempt1-failures/torso_exact_resultant_audit.attempt1.log",
        "formal-test-execution-logs/torso_exact_resultant_audit.attempt3.log",
        "formal-test-execution-logs/R2_check_certificates_144.log",
    ]
    hist_ok = all(os.path.isfile(t3p(p)) for p in hist_paths) and \
        all(os.path.isfile(os.path.join(FTL, f + ".meta.json")) and os.path.isfile(os.path.join(FTL, f + ".log"))
            for f in fail_ids) and len(os.listdir(os.path.join(FTL, "attempt1-failures"))) >= 3
    ck(9, "所有历史失败记录保留", hist_ok,
       {"preserved_landmarks": len(hist_paths), "failed_runs_with_meta_log": len(fail_ids),
        "attempt1_files": sorted(os.listdir(os.path.join(FTL, "attempt1-failures")))})

    # 10. Key numbers and versions consistent across documents
    docs = ["FINAL-THIRD-ROUND-ENGINEERING-REPORT.md", "README.md", "GPT-READ-FIRST.txt",
            "G-P2F-PROOF-final-audit/G-P2F-PROOF-14项门禁最终审查报告.md",
            "G2-readiness-final-package/G2准入准备包与阻断说明.md",
            "authorization-boundary-audit.md", "unresolved-issues.md"]
    shared_tokens = ["NOT PASS", "G-P2F-PROOF"]
    doc_ok = (all(all(tok in txt(t3p(p)) for tok in shared_tokens) for p in docs) and
              "Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION" in main_md and
              "Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION" in txt(t3p("GPT-READ-FIRST.txt")) and
              "Q12-P2.1-Third-Round-Proof-Defect-Elimination" in txt(t3p("README.md")))
    numbers_ok = all(x in main_md for x in ("125", "198", "144/144", "108/108", "22 类", "14 项", zip_sha))
    versions_ok = all(x in main_md for x in ("q12-r12-580b327dce6321feb979bef2", "R-DEC-ANALYTIC-CLOSURE-V1", "e0171d8d45b189ed1034cab2a69570ecee786b44"))
    no_false_pass = "NOT PASS" in gate_md and "不建议 PASS" in main_md and "NOT PROVEN" in main_md
    ck(10, "所有文档中的关键数字和版本一致", doc_ok and numbers_ok and versions_ok and no_false_pass,
       {"docs_checked": len(docs), "numbers": numbers_ok, "versions": versions_ok, "no_false_pass": no_false_pass})

    all_ok = all(c["ok"] for c in checks)
    names10 = [c["name"] for c in checks]
    assert names10 == [
        "JSON 和 Markdown 状态一致性", "汇总数字可由底层记录重新计算", "所有 PASS 都有证据",
        "所有证据文件都存在且 SHA 正确", "所有测试状态都有真实执行记录",
        "所有证明状态都能定位到具体命题和证明材料", "所有 PENDING 均未被错误提升",
        "所有授权边界均未被突破", "所有历史失败记录保留", "所有文档中的关键数字和版本一致"]
    res = {"schema": "q12-t3-automated-consistency-audit/v1",
           "task_order_matches_L406_L415": True,
           "all_ok": all_ok, "passed": sum(1 for c in checks if c["ok"]), "total": len(checks),
           "internal_consistency_only_not_gate_pass": True,
           "gate_status_for_reference": gate["status"],
           "checks": checks}
    jp = os.path.join(OUT, "automated-consistency-audit.json")
    with open(jp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=2); f.write("\n")
    L = ["# 自动一致性审计 10 项报告", "",
         "> 本审计严格按任务 L406–415 原文顺序执行 10 项交叉检查；**内部一致性 PASS 绝不等同于 `G-P2F-PROOF` PASS**（当前仍为 `NOT PASS`）。", "",
         "- 结果：`all_ok = %s`（%d/%d）" % (str(all_ok).lower(), res["passed"], res["total"]), "",
         "| # | 检查项 | 结果 | 关键实测 |", "|---:|---|---|---|"]
    for c in checks:
        L.append("| %d | %s | %s | %s |" % (c["index"], c["name"], "PASS" if c["ok"] else "FAIL",
                                            json.dumps(c["detail"], ensure_ascii=False)[:260]))
    L += ["", "## 逐项说明", ""]
    for c in checks:
        L.append("### %d. %s — %s" % (c["index"], c["name"], "PASS" if c["ok"] else "FAIL"))
        L.append("")
        L.append("实测细节：`%s`" % json.dumps(c["detail"], ensure_ascii=False))
        L.append("")
    mp = os.path.join(OUT, "自动一致性审计10项报告.md")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print(json.dumps({"all_ok": all_ok, "passed": res["passed"], "total": res["total"],
                      "failed": [c["name"] for c in checks if not c["ok"]],
                      "json_sha256": sha(jp), "md_sha256": sha(mp)}, ensure_ascii=False))
    return 0 if all_ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
