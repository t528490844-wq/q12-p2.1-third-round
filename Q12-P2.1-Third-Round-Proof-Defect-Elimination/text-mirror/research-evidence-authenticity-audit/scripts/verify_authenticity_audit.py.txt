#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent verification of research-evidence authenticity audit + test records."""
import os, sys, json, hashlib, glob, subprocess
from collections import Counter

sys.dont_write_bytecode = True
J = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
T3 = os.path.join(J, "deliver", "v035", "s151", "Q12-P2.1-Third-Round-Proof-Defect-Elimination")
OUT = os.path.join(T3, "research-evidence-authenticity-audit")
FTL = os.path.join(T3, "formal-test-execution-logs")
R2 = os.path.join(J, "deliver", "v035", "s151", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")
UP = os.path.join(J, "deliver", "v035", "s151", "q12-p1-adjudication-integration-p2-1-research")

def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    checks = []
    def ck(name, ok, detail=None):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    audit = load(os.path.join(OUT, "research-evidence-authenticity-audit.json"))
    recs = load(os.path.join(OUT, "test-execution-records.json"))
    md = open(os.path.join(OUT, "研究证据真实性12问与测试执行汇总报告.md"), "r", encoding="utf-8").read()
    # 排除本审计验证器自身族（避免验证器每次运行新增 meta 造成自指计数漂移）
    metas = sorted(p for p in glob.glob(os.path.join(FTL, "*.meta.json"))
                   if not os.path.basename(p).startswith("T3_verify_authenticity_audit"))
    expected_q = [
        "报告声称的测试是否存在真实可执行脚本？",
        "脚本是否实际执行了被声称的命题？",
        "断言是否检查了正确对象？",
        "是否存在空断言、弱断言或只检查非空结果？",
        "是否存在测试数据与算法实现共用同一错误假设？",
        "oracle 是否真正独立？",
        "是否存在硬编码预期？",
        "是否存在随机测试不可复现？",
        "是否存在测试覆盖不足却声称全域正确？",
        "是否存在脚本执行失败后仍生成 PASS 状态？",
        "是否存在报告状态由人工维护、无法从实际结果重算？",
        "是否存在不同版本脚本和报告引用错位？",
    ]
    qs = audit["questions"]
    ck("12_questions_exact_order", len(qs) == 12 and [q["question"] for q in qs] == expected_q)
    ck("12_verdicts_nonempty", all(q["verdict"] and q["findings"] and q["evidence"] for q in qs))
    fields10 = ["命令", "环境", "依赖版本", "输入", "输出", "断言", "退出码", "运行时间", "结果文件 SHA", "是否可重复执行"]
    ck("10_fields_exact", all([k for k in r.keys() if k in fields10] == fields10 for r in recs["records"]),
       "record count=%d; run_id kept as auxiliary key" % len(recs["records"]))
    ck("records_cover_all_metas", len(recs["records"]) == len(metas) and
       set(r["run_id"] for r in recs["records"]) == set(os.path.basename(p)[:-10] for p in metas))
    ck("all_log_sha_verified", all(r["结果文件 SHA"]["log_sha256_verified"] for r in recs["records"]))
    saved_all = [v for r in recs["records"] for v in r["结果文件 SHA"]["saved_artifact_sha256"].values()]
    ck("all_saved_artifacts_verified", len(saved_all) == 58 and all(v["verified"] for v in saved_all),
       "count=%d" % len(saved_all))
    # failures consistency
    bad_fail = []
    for r in recs["records"]:
        is_fail = r["timed_out"] or r["退出码"] not in (0, None)
        in_list = any(f["run_id"] == r["run_id"] for f in audit["failures"])
        if is_fail != in_list: bad_fail.append(r["run_id"])
    ck("failures_list_consistent", not bad_fail, "mismatches=%s" % bad_fail)
    ck("failures_preserved_in_meta", all(os.path.isfile(os.path.join(FTL, f["run_id"] + ".meta.json")) for f in audit["failures"]))
    # upstream facts
    f = audit["r2_facts_recomputed"]
    ck("r2_144_counts", f["certificate_status_counts"]["overall"] ==
       {"PRODUCTION_CERTIFICATE_PENDING": 60, "RESEARCH_VALIDATION_PARTIAL_PRODUCTION_PENDING": 84} and
       f["boundary_eq_degenerate"] == 144)
    ck("r2_1512_refs_zero_mismatch", f["evidence_ref_total"] == 1512 and
       f["evidence_ref_missing"] == 0 and f["evidence_ref_mismatch"] == 0,
       "total=%d missing=%d mismatch=%d" % (f["evidence_ref_total"], f["evidence_ref_missing"], f["evidence_ref_mismatch"]))
    ck("r2_known_count_discrepancies", f["kfield_check_count"] == 19 and f["palm_check_count"] == 16 and
       f["torso_symmetry_check_count"] == 45 and f["frusta_top_records"] == 9 and f["frusta_summary_samples"] == 444 and
       f["cross_validation_margin"] == 1e-05 and f["fresh_cert_check_fail_count"] == 288 and
       f["static_cert_check_all_ok"] is True)
    ck("md_table_row_count", sum(1 for l in md.splitlines() if l.startswith("| `") and " | " in l) == len(metas))
    ck("md_has_all_12_questions", all("### Q%d." % (i + 1) in md for i in range(12)))
    # frozen production SHAs
    frozen = {
        "q12/ruleVersion.js": "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4",
        "q12/regions.js": "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2",
        "q12/denseGrid.js": "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a",
        "q12/hash.js": "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657",
        "tests/q12/run_phase1_tests.mjs": "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4",
        "jarvis/ui/shapes/abstract_humanoid.js": "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092",
    }
    ck("frozen_production_sha_unchanged", all(sha(os.path.join(J, p.replace("/", os.sep))) == v for p, v in frozen.items()))
    basezip = os.path.join(J, "deliver", "v035", "s151", "q12-phase0-baseline-lock", "baseline", "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip")
    ck("frozen_baseline_zip_unchanged", sha(basezip) == "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=J, capture_output=True, text=True).stdout.strip()
    diff1 = subprocess.run(["git", "diff", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    diff2 = subprocess.run(["git", "diff", "--cached", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    ck("git_head_and_tracked_diff_clean", head == "e0171d8d45b189ed1034cab2a69570ecee786b44" and not diff1 and not diff2)
    out = {"schema": "q12-t3-authenticity-audit-verification/v1",
           "checks": checks, "passed": sum(1 for c in checks if c["ok"]), "total": len(checks),
           "all_ok": all(c["ok"] for c in checks)}
    p = os.path.join(OUT, "authenticity-audit-verification.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"all_ok": out["all_ok"], "passed": out["passed"], "total": out["total"],
                      "failed": [c["name"] for c in checks if not c["ok"]],
                      "result_sha256": sha(p)}, ensure_ascii=False))
    return 0 if out["all_ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
