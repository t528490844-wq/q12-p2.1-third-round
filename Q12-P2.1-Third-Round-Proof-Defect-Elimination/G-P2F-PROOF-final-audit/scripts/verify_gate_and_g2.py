#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify G-P2F-PROOF 14-item gate audit, G2 readiness package and root boundary docs."""
import os, sys, json, hashlib, subprocess

sys.dont_write_bytecode = True
J = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
T3 = os.path.join(J, "deliver", "v035", "s151", "Q12-P2.1-Third-Round-Proof-Defect-Elimination")

def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def main():
    gate = json.load(open(os.path.join(T3, "G-P2F-PROOF-final-audit", "G-P2F-PROOF-final-audit.json"), encoding="utf-8"))
    g2 = json.load(open(os.path.join(T3, "G2-readiness-final-package", "G2-readiness-package.json"), encoding="utf-8"))
    checks = []
    def ck(n, ok, d=None): checks.append({"name": n, "ok": bool(ok), "detail": d})
    expected_names = ["18/18 数学证明", "六个复杂部件", "144 项软件证书义务", "严格 iff", "精确等号",
                      "根隔离与候选完整性", "binary64 与超越函数", "研究证据真实性", "正式测试", "基线完整性",
                      "规则版本一致性", "生产接口一致性", "变更授权", "未解决问题"]
    allowed = {"PASS", "NOT PASS", "NOT RUN", "NOT PROVEN", "BLOCKED"}
    ck("14_items_exact_order", [i["name"] for i in gate["items"]] == expected_names)
    ck("status_vocabulary_exact", all(i["status"] in allowed for i in gate["items"]))
    ck("gate_not_pass_and_no_pass_recommendation", gate["status"] == "NOT PASS" and gate["recommend_pass"] is False)
    ck("only_baseline_integrity_pass", [i["name"] for i in gate["items"] if i["status"] == "PASS"] == ["基线完整性"])
    ck("blocking_items_complete", len(gate["blocking_items"]) == 13)
    ck("all_evidence_files_exist_and_sha_ok", all(
        os.path.isfile(os.path.join(J, e["path"].replace("/", os.sep))) and sha(os.path.join(J, e["path"].replace("/", os.sep))) == e["sha256"]
        for i in gate["items"] for e in i["evidence"]))
    ck("g2_preparation_only_not_authorization", g2["preparation_only"] is True and g2["is_g2_implementation_authorization"] is False)
    ck("g2_whitelist_phases", [w["phase"] for w in g2["whitelist_by_phase"]] == ["G2", "G4", "G5"])
    ck("g2_doc11_3_interfaces", len(g2["unified_interface_contract"]["interfaces"]) == 3 and
       [i["params"] for i in g2["unified_interface_contract"]["interfaces"]] == [5, 5, 4])
    ck("root_docs_exist", all(os.path.getsize(os.path.join(T3, f)) > 500 for f in
        ["authorization-boundary-audit.md", "unresolved-issues.md", "reproducibility-guide.md"]))
    ck("authorization_12_prohibitions", sum(1 for l in open(os.path.join(T3, "authorization-boundary-audit.md"), encoding="utf-8") if l.startswith("### ") and "— 未突破" in l) == 12)
    ck("unresolved_tech_and_authz_split", os.path.join(T3, "unresolved-issues.md") and
       "## 一、技术未完成（T 类）" in open(os.path.join(T3, "unresolved-issues.md"), encoding="utf-8").read() and
       "## 二、授权阻断（A 类）" in open(os.path.join(T3, "unresolved-issues.md"), encoding="utf-8").read())
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=J, capture_output=True, text=True).stdout.strip()
    d1 = subprocess.run(["git", "diff", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    d2 = subprocess.run(["git", "diff", "--cached", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    ck("production_boundary_unchanged", head == "e0171d8d45b189ed1034cab2a69570ecee786b44" and not d1 and not d2)
    out = {"schema": "q12-t3-gate-g2-verification/v1", "checks": checks,
           "passed": sum(1 for c in checks if c["ok"]), "total": len(checks),
           "all_ok": all(c["ok"] for c in checks)}
    p = os.path.join(T3, "G-P2F-PROOF-final-audit", "gate-and-g2-verification.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2); f.write("\n")
    print(json.dumps({"all_ok": out["all_ok"], "passed": out["passed"], "total": out["total"],
                      "failed": [c["name"] for c in checks if not c["ok"]],
                      "result_sha256": sha(p)}, ensure_ascii=False))
    return 0 if out["all_ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
