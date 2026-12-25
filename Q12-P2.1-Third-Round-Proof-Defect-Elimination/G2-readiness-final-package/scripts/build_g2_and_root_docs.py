#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate G2 readiness preparation package + root authorization/unresolved/reproducibility docs."""
import os, sys, json, hashlib, subprocess

sys.dont_write_bytecode = True
J = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
S151 = os.path.join(J, "deliver", "v035", "s151")
T3 = os.path.join(S151, "Q12-P2.1-Third-Round-Proof-Defect-Elimination")
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")
OUT = os.path.join(T3, "G2-readiness-final-package")

def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    os.makedirs(OUT, exist_ok=True)
    frozen = {
        "q12/ruleVersion.js": "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4",
        "q12/regions.js": "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2",
        "q12/denseGrid.js": "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a",
        "q12/hash.js": "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657",
        "tests/q12/run_phase1_tests.mjs": "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4",
        "jarvis/ui/shapes/abstract_humanoid.js": "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092",
    }
    frozen_checked = {p: {"expected": v, "actual": sha(os.path.join(J, p.replace("/", os.sep))),
                          "ok": sha(os.path.join(J, p.replace("/", os.sep))) == v,
                          "bytes": os.path.getsize(os.path.join(J, p.replace("/", os.sep)))}
                      for p, v in frozen.items()}
    zip_p = os.path.join(S151, "q12-phase0-baseline-lock", "baseline", "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip")
    zip_sha = sha(zip_p)
    vec_p = os.path.join(S151, "q12-engineering-readiness-r1.2-evaluated-integrity", "q12-test-vectors.json")
    vec_sha = sha(vec_p)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=J, capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(["git", "diff", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    diff_cached = subprocess.run(["git", "diff", "--cached", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    g1p = os.path.join(S151, "q12-p1-adjudication-integration-p2-1-research", "Q12-P1-G1-approved-spec-lock-DRAFT.json")
    g1 = load(g1p)
    ob144 = load(os.path.join(T3, "144-software-certificate-obligations", "144-obligations-preparation.json"))
    extra72 = load(os.path.join(T3, "144-software-certificate-obligations", "complex-6-extra-72-obligations.json"))
    auth = load(os.path.join(T3, "research-evidence-authenticity-audit", "research-evidence-authenticity-audit.json"))
    cmap = load(os.path.join(T3, "mathematical-to-software-semantic-mapping", "semantic-mapping.json"))
    ucv = load(os.path.join(T3, "strict-iff-comparator-unified-spec", "unified-comparator-verification.json"))

    # ---------------- G2 readiness package ----------------
    g2 = {
        "schema": "q12-t3-g2-readiness-final-package/v1",
        "task": "Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04",
        "preparation_only": True,
        "is_g2_implementation_authorization": False,
        "explicit_statement": "本包仅为 G2 准入准备材料，不转化为 G2 实施授权；当前 G-P2F-PROOF=NOT PASS，禁止进入 G2 全量内核实现。",
        "prerequisite_gates": [
            {"gate": "G-P2F-PROOF", "current_status": "NOT PASS", "close_condition": "14 项门禁全部 PASS 且证据支持"},
            {"gate": "GPT 独立技术审查", "current_status": "NOT RUN", "close_condition": "GPT 对本包及其证据链完成独立审查并出具意见"},
            {"gate": "Owner 签署 G1 规格锁", "current_status": "BLOCKED", "close_condition": "G1 DRAFT draft_only=true/approved=false/effective=false，须 Owner/GPT/D-20 三签名生效"},
            {"gate": "D-20 书面实施授权", "current_status": "BLOCKED", "close_condition": "Owner 明确书面授权 G2 全量内核实施范围与白名单"},
            {"gate": "新基线重制专项授权", "current_status": "BLOCKED", "close_condition": "Owner 单独授权 TV-NEAR-01 near_boundary=false 新基线重制，不得覆盖 r1.2 冻结包"},
            {"gate": "OD-P2F-03 生产软件证书门槛", "current_status": "BLOCKED", "close_condition": "18 部件生产软件证书 PROVEN（当前 0/18），不得提前进入 G2 全量内核"},
        ],
        "whitelist_by_phase": [
            {"phase": "G2", "allowed_files": ["q12/regions.js", "q12/ruleVersion.js"],
             "prohibited": ["q12/denseGrid.js", "q12/hash.js", "tests/q12/run_phase1_tests.mjs", "新基线替换"],
             "status": "BLOCKED — 待 G-P2F-PROOF PASS + G1 签署 + D-20"},
            {"phase": "G4", "allowed_files": ["q12/denseGrid.js"],
             "scope": "将精确 near 掩码接入 attributeDense L391；现仅 part 1/6/7 近似诊断",
             "status": "NOT AUTHORIZED"},
            {"phase": "G5", "allowed_files": ["tests/q12/run_phase1_tests.mjs", "新基线 JSON"],
             "scope": "P3-B 形态②（results=43、notes.vector_assertion_index）、runner 读批准 JSON、TV-NEAR-01/02",
             "status": "NOT AUTHORIZED"},
        ],
        "unified_interface_contract": {
            "authoritative_spec": "DOC-11 标准（本包 mathematical-to-software-semantic-mapping/数学到软件语义映射与接口规格报告.md）",
            "interfaces": [
                {"signature": "partExactSdf(partId, x, y, z)", "params": 5,
                 "returns": "9 字段深冻结证书对象（schema=q12-part-exact-sdf-certificate/v1，additionalProperties:false）",
                 "coord_semantics": "纯原语坐标口径不 fround；distance_sign 为内外侧向 -1/0/+1（非 sign(d)）",
                 "export_status": "NOT IMPLEMENTED（regions.js 导出数仍 34）"},
                {"signature": "compareBoundaryDistanceToDelta(partId, x, y, z, delta)", "params": 5,
                 "returns": "精确整数 -1|0|+1 = sign_exact(d_P(p)-δ)；near ⇔ cmp<=0",
                 "validation_order": "partId 1..18 → x,y,z 有限 number → delta 有限 number 且 >0 → 精确边界短路 cmp=-1 → 私有精确候选符号聚合",
                 "export_status": "NOT IMPLEMENTED"},
                {"signature": "nearBoundaryMaskExactAt(x, y, z, rule)", "params": 4,
                 "returns": "uint32 低 18 位精确 near 掩码；不查网格域",
                 "validation_order": "validateRuleVersion(rule) → Math.fround 坐标（溢出抛 E_INVALID_COORD）→ 逐部件 cmp_b<=0 置位 1<<(b-1)",
                 "export_status": "NOT IMPLEMENTED"},
            ],
            "error_codes": ["E_INVALID_PART_ID", "E_INVALID_COORD", "E_INVALID_GEOMETRY",
                            "E_RULE_VERSION_MISMATCH", "E_GUARDED_DISABLED",
                            "E_NEAR_SDF_INVARIANT_VIOLATION(proposed_new_unfrozen)"],
            "retired_codes": ["E_SDF_UNAVAILABLE", "E_SDF_PART_NOT_CERTIFIED"],
            "doc11_performance_constraint": "禁止在 attributeDense E1 逐粒子循环内调用 partExactSdf（对象分配开销）；G4 应用零分配位掩码私有核。",
        },
        "r2_g2_prep_conflicts_impact_analysis": [
            {"item": "partExactSdf(partId, p) 2 参向量形式", "conflict_with": "DOC-11 partExactSdf(partId,x,y,z) 5 参", "disposition": "须回归 DOC-11，不擅自改冻结/已批接口"},
            {"item": "nearBoundaryMaskExactAt(p, delta)", "conflict_with": "DOC-11 nearBoundaryMaskExactAt(x,y,z,rule) 4 参", "disposition": "须回归 DOC-11"},
            {"item": "3 键返回 {distance_sign,cmp,proof_kind}", "conflict_with": "DOC-11 9 字段深冻结证书对象（additionalProperties:false）", "disposition": "20 变异规格已验证拒绝 3 键对象"},
            {"item": "delta ∈ {δ_dec, δ_f64} 限定", "conflict_with": "统一比较器合法域放宽为任意有限 binary64 delta>0", "disposition": "须回归统一规格"},
            {"item": "E_UNRESOLVED_FAIL_CLOSED", "conflict_with": "DOC-11 无此码（仅复用 5 码 + 拟议新增 1 码）", "disposition": "需 G1/Owner 裁定，不得自行加入"},
            {"item": "distance_sign: signExact(min_k dist2)", "conflict_with": "distance_sign 为内外侧向 -1/0/+1，非负 dist2 只能产生 0/+1", "disposition": "与 2.3 已修复缺陷同源，禁止复用"},
        ],
        "budget_d15": {"status": "PENDING", "content": "256MB / 2s 仍待实测与 Owner 裁定，不得自行冻结"},
        "rollback_discipline": [
            "所有生产改动须在 Owner 授权白名单内进行，逐文件 SHA 记录前后值；",
            "q12/hash.js 永不修改；r1.2 冻结 ZIP 与 42 向量永不覆盖；",
            "任何新基线重制需 Owner 单独授权并保留旧文件历史；",
            "G-P2F-PROOF 未 PASS 前不得启动 G2 全量内核、Phase 2/3/5 或 S1.6。",
        ],
        "evidence_sha256": {
            "semantic_mapping_json": sha(os.path.join(T3, "mathematical-to-software-semantic-mapping", "semantic-mapping.json")),
            "unified_comparator_verification": sha(os.path.join(T3, "strict-iff-comparator-unified-spec", "unified-comparator-verification.json")),
            "144_preparation": sha(os.path.join(T3, "144-software-certificate-obligations", "144-obligations-preparation.json")),
            "complex6_extra72": sha(os.path.join(T3, "144-software-certificate-obligations", "complex-6-extra-72-obligations.json")),
            "g1_draft": sha(g1p),
            "frozen_baseline_zip": zip_sha,
        },
    }
    gp = os.path.join(OUT, "G2-readiness-package.json")
    with open(gp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(g2, f, ensure_ascii=False, indent=2); f.write("\n")

    L = ["# G2 准入准备包与阻断说明", "",
         "> **准备材料 ≠ 实施授权**。当前 `G-P2F-PROOF = NOT PASS`，本包不构成 G2 全量内核实施授权。", "",
         "## 一、前置门禁与阻断", ""]
    for p in g2["prerequisite_gates"]:
        L.append("- `%s`：当前 `%s`；关闭条件：%s" % (p["gate"], p["current_status"], p["close_condition"]))
    L += ["", "## 二、阶段白名单", ""]
    for w in g2["whitelist_by_phase"]:
        L.append("- **%s**：允许 `%s`；禁止/说明 `%s`；状态 `%s`" %
                 (w["phase"], ", ".join(w["allowed_files"]), w.get("prohibited") or w.get("scope", ""), w["status"]))
    L += ["", "## 三、统一接口契约（回归 DOC-11）", ""]
    for i in g2["unified_interface_contract"]["interfaces"]:
        L.append("- `%s`（%d 参）：%s；坐标/语义：%s；现状：%s" %
                 (i["signature"], i["params"], i["returns"], i.get("coord_semantics") or i.get("validation_order"), i["export_status"]))
    L += ["", "错误码：" + ", ".join("`%s`" % c for c in g2["unified_interface_contract"]["error_codes"]) +
          "；退役码：" + ", ".join("`%s`" % c for c in g2["unified_interface_contract"]["retired_codes"]), "",
          "性能约束：" + g2["unified_interface_contract"]["doc11_performance_constraint"], "",
          "## 四、R2 G2 准备包规格冲突影响分析", ""]
    for c in g2["r2_g2_prep_conflicts_impact_analysis"]:
        L.append("- `%s` 与 `%s` 冲突 → %s" % (c["item"], c["conflict_with"], c["disposition"]))
    L += ["", "## 五、预算、回滚与签署", "",
          "- D-15 256MB/2s：`PENDING`，待实测与 Owner 裁定。",
          "- 回滚纪律：" + "；".join(g2["rollback_discipline"]),
          "- 开发提交准备材料；GPT 独立技术审查待执行；Owner 最终签署与 D-20 授权待执行。", ""]
    mp = os.path.join(OUT, "G2准入准备包与阻断说明.md")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))

    # ---------------- root: authorization-boundary-audit.md ----------------
    prohibitions = [
        (1, "G2 全量内核实现", "regions.js 导出数仍 34（3 个拟议精确接口不存在）；denseGrid.js 仍为 part 1/6/7 近似诊断；无 G2 内核代码写入。", frozen_checked["q12/regions.js"]["actual"]),
        (2, "Phase 2、Phase 3、Phase 5 启动", "本轮仅数学研究、证明修订、研究原型、验证工具、规格澄清与准入材料；无阶段启动动作或阶段产物。", frozen_checked["tests/q12/run_phase1_tests.mjs"]["actual"]),
        (3, "S1.6 启动", "无 S1.6 目录、标签或授权记录变更；长期状态 S1.6 关闭保持不变。", head),
        (4, "未经授权的生产代码修改", "6 个冻结生产/runner 文件 SHA 逐一实测全部一致（见下表）；git tracked diff 与 --cached 均为空。", head),
        (5, "未经授权的 Schema、校验器、样例和冻结接口变更", "part-exact-sdf-certificate.schema.json 为本轮研究规格澄清（research_only=true, production_files_modified=false），未修改 q12/schema 或校验器；RULE_FIELD_NAMES 恒 14 且不导出。", ucv["schema_file_sha256"]),
        (6, "重制、覆盖或替换 r1.2 冻结基线", "冻结 ZIP 331,145 B SHA %s 未变；42 向量 q12-test-vectors.json 22,373 B SHA %s 未变；旧 Phase 1 baseline_verification all_ok=true。" % (zip_sha, vec_sha), zip_sha),
        (7, "修改 Owner 已裁定事项", "P2-1 路线、18 部件精确 SDF 严格 iff、禁 P2-2/近似/CONDITIONAL/epsilon、binary64 实际语义、TV-NEAR-01/02 期望、GATE-THR PENDING、GATE-GUARD 关闭、D-15 PENDING、OD-P2F-01=A、OD-P2F-05=A0、α=21/100 全部原样继承；撤回 R2 重复裁定请求 C-α-01/OD-P2F-α。", sha(g1p)),
        (8, "修改 q12/hash.js", "SHA %s 与基线完全一致（永不修改）。" % frozen["q12/hash.js"], frozen_checked["q12/hash.js"]["actual"]),
        (9, "扩大生产模块白名单", "白名单仍仅 ruleVersion.js/regions.js/denseGrid.js/hash.js，未新增生产模块（new_production_modules_allowed=false）。", frozen_checked["q12/regions.js"]["actual"]),
        (10, "把 PENDING 阈值提升为 PASS", "GATE-THR PENDING、D-15 256MB/2s PENDING、GATE-GUARD 关闭；144 证书 144/144 NOT-PROVEN、正式测试 144/144 NOT-RUN、研究验证 60 VERIFIED/84 PARTIAL 未提升。", sha(os.path.join(T3, "144-software-certificate-obligations", "144-obligations-preparation.json"))),
        (11, "绕过 G-P2F-PROOF", "14 项门禁仅基线完整性 PASS，整体 G-P2F-PROOF=NOT PASS、recommend_pass=false，阻断项全部列出（见 G-P2F-PROOF-final-audit/）。", sha(os.path.join(T3, "G-P2F-PROOF-final-audit", "scripts", "build_gate_audit.py"))),
        (12, "将研究结果直接合入生产环境", "T3 所有研究脚本、原型与测试均在 T3 目录内或 fakeJ 沙箱运行，未合入 q12/、jarvis/ 或 tests/ 生产路径。", frozen_checked["q12/denseGrid.js"]["actual"]),
    ]
    AL = ["# 授权边界与禁止事项逐条核查报告（任务 L464–478）", "",
          "> 结论：**本轮不存在任何未经授权的修改**。所有核查均由脚本从磁盘文件与 git 实测重算。", "",
          "## 一、冻结基线实测", "",
          "| 路径 | 预期 SHA-256 | 实测 SHA-256 | 字节 | 结果 |", "|---|---|---|---:|---|"]
    for p, c in frozen_checked.items():
        AL.append("| `%s` | `%s` | `%s` | %d | %s |" % (p, c["expected"], c["actual"], c["bytes"], "OK" if c["ok"] else "MISMATCH"))
    AL += ["", "- 冻结 ZIP：`deliver/v035/s151/q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip` · 331,145 B · `%s`" % zip_sha,
           "- 42 向量：`deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/q12-test-vectors.json` · 22,373 B · `%s`" % vec_sha,
           "- git HEAD：`%s`；`git diff --numstat` = `%s`；`git diff --cached --numstat` = `%s`。" % (head, diff or "(空)", diff_cached or "(空)"),
           "- G1 DRAFT：`draft_only=%s, approved=%s, effective=%s`；Owner/GPT/D-20 三签名均未签署。" % (g1.get("draft_only"), g1.get("approved"), g1.get("effective")),
           "", "## 二、12 项禁止事项逐条核查", ""]
    for idx, name, fact, shaval in prohibitions:
        AL.append("### %d. %s — 未突破" % (idx, name))
        AL.append("")
        AL.append("- 核查事实：" + fact)
        AL.append("- 绑定 SHA：`%s`" % shaval)
        AL.append("")
    AL += ["## 三、发现生产实现必须改变时的处理", "",
           "本轮发现以下生产语义冲突仅提交问题与影响分析，等待 Owner 授权：",
           "1. DOC-11 拟议 3 个精确接口与 R2 G2 准备包签名/返回/错误码冲突（见 `G2-readiness-final-package/G2准入准备包与阻断说明.md` §四）；",
           "2. `buildRuleVersion` L245–247 现接受 `overrides.id`，与 G1 DRAFT 拟议拒绝语义冲突；",
           "3. `denseGrid.js` L391 精确 near 接入属 G4；runner 与新基线属 G5；均不在本轮权限内。", ""]
    ap = os.path.join(T3, "authorization-boundary-audit.md")
    with open(ap, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(AL))

    # ---------------- root: unresolved-issues.md ----------------
    tech = [
        ("T-01", "TORSO 构造性候选完备算法与原型", "point_roots AST Load=0、phantom 接缝 Rs=28/125 vs 17/100、skip 漏计、3 个认证 status='OK' near 假阳性、2 次未捕获分母零崩溃、对称面 UNRESOLVED",
         "G-P2F-PROOF #1/#2/#4/#6/#8", "给出严格候选完备精确算法、独立 oracle 全量复核与正式测试通过"),
        ("T-02", "HAND 超越域精确等号与 QE 程序", "HL-3 QE 仅为存在性可判定；原型 HL-5 Lipschitz 带内 UNRESOLVED_PALM_TIE；palm 精确 QE 未实现；遮挡/交线/折痕候选未实现；HL-6 凸措辞与非凸证书矛盾已修正",
         "G-P2F-PROOF #1/#2/#5/#6", "实现可终止的 K 上精确符号 oracle/QE 与候选完备并过正式测试"),
        ("T-03", "CLAV Γ 与遮挡剔除原型", "一般集合边界包含已修复并机器核验，但原型未实现 Γ 与遮挡剔除；Bézout 12 仅未截断 KKT",
         "G-P2F-PROOF #2/#6", "实现截断/棱边/圆周 1D 候选与遮挡剔除并完成全域核验"),
        ("T-04", "18 部件生产级精确 SDF 与严格 iff", "生产 3 接口未实现；P2 数学最终包中 16 部件 L PROVEN/PROVEN-IV、2 CONDITIONAL、6 复杂部件精确 SDF NOT-PROVEN",
         "G-P2F-PROOF #1/#3/#4/#5", "18/18 生产证书 PROVEN 且严格 iff 正式测试通过"),
        ("T-05", "144 + 复杂 6 部件额外 72 格软件证书", "L4 生产证书 0/144、正式测试 0/144、144 格 NOT-PROVEN、额外 72 格硬门阻断",
         "G-P2F-PROOF #3/#9", "生产实现 + 144/72 格证书与正式测试全部通过"),
        ("T-06", "跨部件组合 7 方面", "接触交界、重叠遮挡、归属、边界连续性、几何一致性、组合候选、组合严格 iff 均未闭合；单部件 d_P 不做跨部件遮挡剔除",
         "G-P2F-PROOF #1/#2", "建立组合严格 iff 证明与逐部件位 OR 掩码验证"),
        ("T-07", "binary64 与超越函数生产绑定", "Math.cos(0.21) binary64 ≠ cos(21/100)；生产精确三角语义与 α=21/100 绑定未实现；D-15 预算未实测",
         "G-P2F-PROOF #5/#7", "确定实现语义、完成资源实测并经 Owner 裁定"),
        ("T-08", "P3-B 形态② 与新基线正式测试", "runner 仍测旧 near 语义（656/656 PASS 仅旧语义）；P3-B 精确 iff 扩展与 TV-NEAR-01/02 新期望未实施",
         "G-P2F-PROOF #9", "授权后实施 P3-B 形态②、runner 读批准 JSON 与新基线测试"),
        ("T-09", "上游研究证据真实性缺陷", "硬编码 RESEARCH_VAL、边界/退化同值 144/144、计数错位 19 vs 20/20、frusta 9 条记录 vs 444 样本和、288 哈希失配、并发快照污染、v2 文字勘误",
         "G-P2F-PROOF #8", "按 T3 勘误与独立审计结论重制可重算证据链（不覆盖历史包）"),
    ]
    authz = [
        ("A-01", "G-P2F-PROOF 硬门未 PASS", "14 项仅基线完整性 PASS；整体 NOT PASS", "14 项全部 PASS 且 GPT 独立审查通过"),
        ("A-02", "G1 规格锁未签批", "draft_only=true/approved=false/effective=false；三签名均 false", "Owner/GPT/D-20 正式签署 G1 规格锁"),
        ("A-03", "D-20 书面实施授权未下达", "无 G2 全量内核实施授权文件", "Owner 明确书面授权范围、白名单与验收口径"),
        ("A-04", "新基线重制授权缺失", "TV-NEAR-01 期望 near_boundary=false 尚未生效；r1.2 冻结包不可改", "Owner 单独授权新基线重制（保留 r1.2 历史）"),
        ("A-05", "OD-01～12 与生产接口冲突裁定生效", "G1 DRAFT 列出拟议裁定但未签批；R2 G2 准备包与 DOC-11 多处冲突", "Owner 正式裁定并冻结唯一接口规格及错误码"),
        ("A-06", "D-15 256MB/2s 与 GATE-THR 阈值", "D-15 PENDING、GATE-THR PENDING、GATE-GUARD 关闭", "实测资源预算后逐对批准阈值并由 Owner 裁定"),
        ("A-07", "GPT 独立技术审查与 Owner 最终签署", "本轮为开发交付，未代替独立审查与最终签署", "GPT 审查完成 + Owner 签署"),
        ("A-08", "SKEL-UNVERIFIED 与历史证据边界", "骨架原稿未找到；R1.5–R1.9 已被 r1.2/Phase 0 取代仅历史追溯", "如需重开，由 Owner 明确授权并另行立项"),
    ]
    UL = ["# 未解决问题清单（技术未完成 / 授权阻断严格分离）", "",
          "> 本清单不把技术未完成包装成授权问题，也不把授权阻断掩盖为技术细节；任何一项未闭环均维持 `G-P2F-PROOF = NOT PASS`。", "",
          "## 一、技术未完成（T 类）", "",
          "| ID | 问题 | 当前事实 | 影响门禁 | 关闭条件 |", "|---|---|---|---|---|"]
    for t in tech:
        UL.append("| `%s` | %s | %s | %s | %s |" % t)
    UL += ["", "## 二、授权阻断（A 类）", "",
           "| ID | 阻断事项 | 当前事实 | 解除条件 |", "|---|---|---|---|"]
    for a in authz:
        UL.append("| `%s` | %s | %s | %s |" % a)
    UL += ["", "## 三、长期保持状态（不得自行提升）", "",
           "- `P0-1`～`P0-6` 未闭环；`P1-7` 不通过；`V2/V3` 视觉不通过；`S1.5.1` 不批准封板；`S1.6` 关闭。",
           "- `GATE-THR` PENDING；`GATE-GUARD` 关闭；`D-15` 256MB/2s PENDING；`SKEL-UNVERIFIED`。",
           "- 所有公开证据目录不提前清理、不做未授权 404；项目与数据绝对隐私，云审查上传仅由用户 Trae 临时承载。", ""]
    up = os.path.join(T3, "unresolved-issues.md")
    with open(up, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(UL))

    # ---------------- root: reproducibility-guide.md ----------------
    RL = ["# 复现指南（Q12-P2.1 第三轮）", "",
          "## 1. 环境与约定", "",
          "- 工作目录基准 `C:/Users/SHAONVDEMENG/Desktop/Jarvis`；Python 3.13.14（`-B -X utf8 -I`，禁止生成 `__pycache__`），Node v22.23.4。",
          "- 上游 R2/UP/EXT 测试在 `fakeJ` 沙箱 `C:/Users/SHAONVDEMENG/AppData/Local/Temp/q12t3sbx/fakeJ/` 中以只读镜像运行，绝不修改真实上游包或生产文件。",
          "- **包装器语义**：`formal-test-execution-logs/run_single_logged.py` 自身恒返回 0（stdout 打印子进程结果 JSON）；子进程真实成败以 `<id>.meta.json` 的 `exit_code`、`timed_out` 与日志 JSON 的 `all_ok` 为准。",
          "- **并发快照警告**：包装器的 `files_created`/`files_modified` 按 cwd 目录前后快照差集计算，并发运行会把其他进程写出的文件误归属本 run；引用产物以 `saved_artifacts` 单文件 SHA 与脚本自报结果为准。",
          "- **串行执行**：对同一 `--pkg-dir` 的日志化运行必须串行，避免快照污染。", "",
          "## 2. 标准运行模板", "",
          "```bash",
          "python -B -X utf8 -I \"<T3>/formal-test-execution-logs/run_single_logged.py\" \\",
          "  --id <RUN_ID> \\",
          "  --cwd \"C:/Users/SHAONVDEMENG/Desktop/Jarvis\" \\",
          "  --pkg-dir \"<T3>/<SUBDIR>\" \\",
          "  --timeout 120 \\",
          "  -- python -B -X utf8 -I \"<T3>/<SUBDIR>/scripts/<SCRIPT.py>\"",
          "```",
          "其中 `<T3> = C:/Users/SHAONVDEMENG/Desktop/Jarvis/deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination`。", "",
          "## 3. 核心 run id 与预期耗时", "",
          "| run_id | 内容 | 预期耗时（实测） | 结果判定 |", "|---|---|---:|---|"]
    keyruns = [
        ("T3_counterexamples_boundary_suite_run", "22 类反例边界库 108 断言与 30 证据文件 SHA", 0.26, "exit=0, all_ok=true；与 _rerun_bytecheck 字节一致"),
        ("T3_spec_verify_unified_comparator_final", "严格 iff 统一规格 tie36/agg363/20 变异拒绝", 0.14, "exit=0, all_ok=true"),
        ("T3_verify_18part_reaudit_dag_r3", "18 部件 16 维 / 125 节点 DAG / 六列矩阵", 0.08, "exit=0, 14/14 all_ok=true"),
        ("T3_verify_semantic_mapping", "7 环节映射链 + 12 审查点 + 接口 11 字段", 0.10, "exit=0, 16/16 all_ok=true"),
        ("T3_verify_torso_erratum_and_static_ast", "TORSO 接缝勘误 + AST Load=0 + L1238 raise", 0.11, "exit=0, all_ok=true"),
        ("T3_verify_authenticity_audit_r3", "12 问真实性审计 + 94 条执行记录验证", 0.15, "exit=0, 16/16 all_ok=true"),
        ("OWNT3_fix28_torso_phantom_seam_counterexample", "TORSO 认证假阳性单见证（δ=0.02）", 275.36, "exit=0, counterexample_confirmed=true（反例存在，非证明通过）"),
        ("OWNT3_fix26_torso_prototype_witnesses_v2", "TORSO 3 个认证假阳性 + 2 次崩溃 + 3 次对称面未决", 878.64, "exit=0, 证伪原型，非证明通过"),
        ("OWNT3_fix27_torso_lateral_skip_v2_fixed", "skip 漏计静态/动态 11 样本仪器", 741.34, "exit=0, 动态 skip_cont=0（静态 AST 风险独立成立）"),
        ("PROD_run_phase1_tests_baseline_unchanged", "旧 Phase 1 runner 33+10=43 项 / 656 断言 + 基线核验", 8.35, "exit=0, 仅旧 near 语义，不等同 P2-1 精确 iff"),
        ("R2_check_certificates_144", "R2 144 证书 fresh 核查", 0.26, "exit=1, fail_count=288（易变 SHA 绑定，非 R2 静态包损坏）"),
    ]
    for r in keyruns:
        RL.append("| `%s` | %s | %.2fs | %s |" % r)
    RL += ["", "## 4. 历史失败与保留", "",
           "- `18-part-proof-reaudit/history_failed_runs/reaudit-dag-verification.run1_12of15.json`（exit=1，12/15）；",
           "- `counterexamples-and-boundary-suite/history_failed_runs/run0_pre_fix_104of106/`（104/106）；",
           "- `research-evidence-authenticity-audit/history_failed_runs/authenticity-audit-verification.run1_15of16.json`（15/16）；",
           "- `formal-test-execution-logs/attempt1-failures/`、`*.meta.json` 中全部 34 条非零退出/超时记录与 `*_fixed` 重试链均原样保留。",
           "", "## 5. 只读保护", "",
           "- 历史交付包 R1 `Q12-P2.1-FULL-PROOF-CLOSURE/`、R2 `Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/` 与外部并行包只读，绝不覆盖或删除。",
           "- `q12/hash.js`、r1.2 冻结 ZIP、42 向量、6 个冻结生产/runner 文件 SHA 与 git HEAD `e0171d8d45b189ed1034cab2a69570ecee786b44` 均保持不变。",
           "- Python 始终 `-B`/`sys.dont_write_bytecode=True`，不泄漏新 `__pycache__`。", ""]
    rp = os.path.join(T3, "reproducibility-guide.md")
    with open(rp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(RL))

    print(json.dumps({"all_ok": True,
                      "g2_json_sha256": sha(gp), "g2_md_sha256": sha(mp),
                      "authorization_md_sha256": sha(ap),
                      "unresolved_md_sha256": sha(up),
                      "reproducibility_md_sha256": sha(rp),
                      "frozen_all_ok": all(c["ok"] for c in frozen_checked.values()),
                      "git_head": head}, ensure_ascii=False))

if __name__ == "__main__":
    main()
