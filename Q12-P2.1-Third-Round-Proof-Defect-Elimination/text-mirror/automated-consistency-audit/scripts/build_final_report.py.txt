#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate root GPT-READ-FIRST.txt, README.md, FINAL-THIRD-ROUND-ENGINEERING-REPORT.md and FILE-INDEX."""
import os, sys, json, hashlib, subprocess
from collections import Counter

sys.dont_write_bytecode = True
J = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
T3 = os.path.join(J, "deliver", "v035", "s151", "Q12-P2.1-Third-Round-Proof-Defect-Elimination")

def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    gate = load(os.path.join(T3, "G-P2F-PROOF-final-audit", "G-P2F-PROOF-final-audit.json"))
    g2 = load(os.path.join(T3, "G2-readiness-final-package", "G2-readiness-package.json"))
    ob144 = load(os.path.join(T3, "144-software-certificate-obligations", "144-obligations-preparation.json"))
    extra72 = load(os.path.join(T3, "144-software-certificate-obligations", "complex-6-extra-72-obligations.json"))
    reaudit = load(os.path.join(T3, "18-part-proof-reaudit", "18-part-reaudit.json"))
    auth = load(os.path.join(T3, "research-evidence-authenticity-audit", "research-evidence-authenticity-audit.json"))
    recs = load(os.path.join(T3, "research-evidence-authenticity-audit", "test-execution-records.json"))
    bsuite = load(os.path.join(T3, "counterexamples-and-boundary-suite", "boundary-suite-test-results.json"))
    ce22 = load(os.path.join(T3, "counterexamples-and-boundary-suite", "counterexamples-22.json"))
    ucv = load(os.path.join(T3, "strict-iff-comparator-unified-spec", "unified-comparator-verification.json"))
    cmap = load(os.path.join(T3, "mathematical-to-software-semantic-mapping", "semantic-mapping-verification.json"))
    torso = load(os.path.join(T3, "TORSO-proof-closure", "data", "torso-closure-summary.json"))
    hand = load(os.path.join(T3, "HAND-proof-closure", "hand-closure-summary.json"))
    other = load(os.path.join(T3, "other-complex-parts", "other-complex-parts-and-cross-part.json"))
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=J, capture_output=True, text=True).stdout.strip()
    basezip = os.path.join(J, "deliver", "v035", "s151", "q12-phase0-baseline-lock", "baseline", "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip")

    # ---- FINAL REPORT ----
    R = ["# Q12-P2.1 第三轮全量数学证明缺陷清零与 G2 准入最终工程报告", "",
         "**任务**：`Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04`", "",
         "**总体结论**：`G-P2F-PROOF = NOT PASS`（不建议 PASS）；本轮完成不自动授权 G2；开发侧不存在任何未经授权修改；最终由 GPT 独立技术审查、Owner 保留重大事项裁定与最终签署权。", "",
         "## 交付声明（任务 §十三严格 1–12 编号项）", ""]
    R.append("### 1. 本轮实际修复的缺陷")
    for x in [
        "**HEAD 36 次结式次数上界**：从原始方程/变量次数/消元顺序/分段系数/分母清除/公共因子逐项展开并精确复算（Piece I 5×5 Sylvester 36 紧、deg R_sf=33；Piece II 6；轨道 2 消 r 8×8 + 消 w 14×14 得 128/32；37+20 节点插值 K=1·R）；修正 R2 `deg_τ E_θ ≤2` 为一般 4（Δz=0 ≤3）与 `D-H-SYM` L64 取 B0²、L66 凸性误判（修正 `u_c=clamp(B·Δz/(B²−A²),−1,1)`），对 `head-lagrange36-corrected-verification.json` 整体结论发 erratum 仅保留局部有效结论。",
        "**CLAV 集合包含关系**：重写 `∂(A∪B)=[(∂A\\int B)∪(∂B\\int A)]\\I₀` 的正/反向包含，明确 `I₀=(∂A∩∂B)∩int(A∪B)` 与 `\\I₀` 唯一使用位置；用半平面反例证 `\\I₀` 不可省，用 `q₀=(0,577/1000,107/2000)` 证伪 R2 伪蕴含，用 `t=0` 公共圆周点 `in_int_other=true` 证伪“公共圆周一律 ∂Ω”；报告去口语化清理并保留原始归档与 SHA 日志。",
        "**严格 iff 比较器统一**：消除 `distance_sign` 与 `sign(d)` 矛盾（`distance_sign` 固定为内外侧向 `-1/0/+1`；`cmp=sign_exact(d_P(p)−δ)`，`near ⇔ cmp≤0`；可达 7 对）；δ 合法域放宽为任意有限 binary64 `δ>0`；精确差 `δ_f64−δ_dec=143209886741/549755813888000000000000000000`；统一数学/伪代码/Schema/接口，`tie36=36`、`agg363=363`、20 个变异规格被拒绝。",
        "**144 状态口径统一**：建立五层级、字段字典、计数规则与历史修订链，144 格底层准备 13 字段齐备；修止把 `boundary_tests`/`degenerate_tests` 同值写成两个独立验证，明确 `NOT-PROVEN`/`NOT-RUN` 与 `'待生产实施授权'`。",
        "**圆台次数与全域正性**：修正 `U/V/F_sq` 紧次数（线性 r：`deg U=1, deg V=0, deg F_sq=2`；二次 r：`3/1/6`，DOC-07 `≤4` 为非紧上界），并用二次顶点+端点解析最小值替代 `exact_frustum.py` L168 的 101 点有限采样断言。",
        "**TORSO 接缝勘误**：精确 Fraction 复算 4 接缝，证明仅 `yseam=0.18` 处 `Rs=28/125` 与真实 `R=17/100` 差 `27/500`，`yseam=0.02` 处 `Rs=R=7/50`；原 v2 JSON 不动，出具独立勘误 JSON 与 AST 复核。",
    ]:
        R.append("- " + x)
    R.append("")
    R.append("### 2. 本轮新增发现的缺陷")
    for x in [
        "**`D-T-PROTO-UNCUGHT-DENOM-ASSERT`**：`vendor/torso_exact.py` L1238 在分母零时 `raise AssertionError`，`q12_exact_prototype.py` `torso_near` 中 `ast.Try` 节点数=0，实测 2 次未捕获崩溃。",
        "**TORSO 认证 `status='OK'` 假阳性 3 个不同点**（fix28 δ=0.02 + fix26 三个 δ=0.012 点中 3 个不同查询点，另加同点不同 δ 独立复现）：原型 `near=True,cmp=-1` vs 独立零 R2 导入 Fraction 区间参考 `near=False,cmp=+1`；trace 将两笔 `cmp=-1` 归因于 phantom 接缝 `R=28/125`。",
        "**TORSO `point_roots` 丢弃与 `skip` 漏计**：`torso_lateral_candidates` 中 `point_roots` Store=2/Load=0；`skip` 不计 `unresolved`；动态 11 样本 `skip_cont=0`、`n_isolated_point_roots=0`，故风险为静态 AST 证明而非动态复现。",
        "**`torso_exact.py` L1398–1416 `valid=None` 先置 `valid=True` 后设 `UNRESOLVED_CUT`**：上层 `torso_near` L1150 安全返回 `near=None/cmp=None`，但直接调用方只读 near/cmp 有风险。",
        "**R2 144 证书 fresh 288 处 SHA 失配根因**：证书硬编码绑定含 `elapsed_s` 的易变结果文件（kfield `0.046`→`0.05`、torso-symmetry `0.49`→`0.494`）；静态 R2 包 1512 处引用 0 失配，归档检查器 `all_ok=true`，重跑顺序非原子。",
        "**上游报告/脚本计数错位**：`kfield` 19 vs 文字 20/20；`frusta` 顶层 9 条记录（4 命名 tie + 5 汇总，采样合计 444）vs“444 例”表述；`palm` `'exact'` 实为 inside 布尔；`torso-symmetry` 45/45 仅多项式段 1/3/4。",
        "**并发快照污染与包装器恒 exit 0**：`fix26`、`PROD_run_phase1_tests_baseline_unchanged` 等 meta 的 `files_created` 混入并行进程文件；包装器始终 exit 0，成败须看 `.meta.json`。",
        "**R2 G2 准备包与 DOC-11 接口冲突**：`(partId,p)`、`(p,delta)`、3 键返回、`E_UNRESOLVED_FAIL_CLOSED`、`signExact(min_k dist2)` 共 6 类；`buildRuleVersion` L245–247 现接受 `overrides.id` 与 G1 DRAFT 拟议拒绝冲突。",
        "**HAND HL-6 凸措辞与 20/20 非凸证书矛盾**；**HAND α 重复裁定请求 `OD-P2F-α`/`C-α-01` 撤回**（R-DEC 数学 α=21/100 已定，仅剩生产 binary64 绑定授权）。",
    ]:
        R.append("- " + x)
    R.append("")
    R.append("### 3. 每项缺陷的证明和验证依据")
    R.append("- 全部缺陷均绑定 `TORSO-proof-closure/data/`、`HEAD-resultant-degree-proof/`、`CLAV-boundary-set-proof/data/`、`strict-iff-comparator-unified-spec/`、`research-evidence-authenticity-audit/` 与 `formal-test-execution-logs/*.meta.json` 中的精确算术/区间/AST/日志证据；逐条 SHA 见 `automated-consistency-audit.json` 与门禁 14 项证据表。")
    R.append("- 新增认证反例采用零 R2 导入独立 Fraction 区间参考（`independent_torso_ref.py`），与原型不共享几何半径假设；勘误以原 JSON 字节不动 + 独立勘误 JSON 方式处理。")
    R.append("")
    R.append("### 4. 18 个部件的最终数学证明状态")
    R.append("- 18 部件按 16 维全量再审，命题/引理依赖 DAG `%d` 节点、`%d` 边、Kahn 无环、已证不依赖未证/被证伪节点（%d 处违规）。" % (
        reaudit["graph_stats"]["node_count"], reaudit["graph_stats"]["edge_count"], reaudit["graph_stats"]["proven_depends_on_refuted_or_unproven_count"]))
    R.append("- HEAD 36 次结式与全边界证明、CLAV 集合边界一般证明、简单圆台紧次数与 r(t)>0 全域正性在 R-DEC 数学层成立；但 6 个复杂部件 `{1,3,6,7,16,17}` 的构造性候选完备算法与软件级严格 iff 未闭合，TORSO/HAND/CLAV 原型缺口已如实登记，part 7 与 part 17 各有特有缺口。")
    R.append("- 结论：**18/18 严格 iff 数学证明未完成**；`G-P2F-PROOF` 第 1/2 项 `NOT PASS`。")
    R.append("")
    R.append("### 5. 144 项证书义务的实际状态")
    R.append("- 144 格（12 简单部件 × SC-01..12）准备完成：L1 研究证据存在 %d/144、L2 研究验证通过（研究口径）%d/144、L3 证书准备完成 %d/144；" % (
        ob144["five_level_counts"]["L1_research_evidence_exists_true"],
        ob144["five_level_counts"]["L2_research_validation_passed_research_scope_true"],
        ob144["five_level_counts"]["L3_software_certificate_preparation_complete_true"]))
    R.append("- L4 生产软件证书完成 **%d/144**（正式状态 144/144 `NOT-PROVEN`）、L5 正式测试通过 **%d/144**（144/144 `NOT-RUN`），144/144 标 `'待生产实施授权'`。" % (
        ob144["five_level_counts"]["L4_production_software_certificate_complete_true"],
        ob144["five_level_counts"]["L5_formal_test_passed_true"]))
    R.append("- 复杂 6 部件另负 `%d` 格 SC 义务（%s，硬门阻断=%s），不计入 144 计数。" % (
        extra72["total_entries"], "不混入 144" if not extra72["counted_in_144"] else "混入错误",
        extra72["hard_gate_blocking"]))
    R.append("")
    R.append("### 6. 研究原型与正式软件验证的区别")
    R.append("- 研究原型（Python Fraction/Sturm/区间）仅用于发现与定位数学/算法缺陷；R2 144 证书 `math_proof PROVEN` / `research_prototype RESEARCH_PROTOTYPE_VERIFIED` / `research_validation 60 VERIFIED + 84 PARTIAL` 均属研究层级，不迁移为生产证书。")
    R.append("- 正式软件证书要求生产代码在白名单内实现、接口契约经 G1/Owner 批准、144 格证书逐格签发、正式测试通过；当前生产 3 个精确接口未实现、`regions.js` 导出数仍 34、`denseGrid.js` 仍为 part 1/6/7 近似诊断，生产软件证书部件数 = 0。")
    R.append("")
    R.append("### 7. 所有真实执行的测试及失败项")
    R.append("- 按任务 §六实际运行当前授权范围内可运行研究测试，登记 **%d** 条日志化执行（脚本解析 %d/%d、日志 SHA %d/%d、沙箱快照 %s）；10 字段明细见 `research-evidence-authenticity-audit/test-execution-records.json`，12 问逐项回答见 `research-evidence-authenticity-audit.json`。" % (
        auth["execution_summary"]["logged_run_count"], auth["execution_summary"]["scripts_resolved"],
        auth["execution_summary"]["logged_run_count"], auth["execution_summary"]["log_sha_verified"],
        auth["execution_summary"]["logged_run_count"], auth["execution_summary"]["saved_artifacts_verified"]))
    R.append("- 子进程 `exit=0` 且未超时 %d 条；失败/超时 %d 条（超时 %d、非零退出 %d）全部原样保留，含 `R2_check_certificates_144`（exit=1，fail_count=288）、`UP_verify_ellipsoid_exact` / `UP_verify_node_facts` 首轮沙箱缺输入及 `_sbxfix` 重试、TORSO 崩溃与 3 个认证假阳性、18 部件验证器首轮 12/15、反例库首轮 104/106、真实性审计验证器首轮 15/16。" % (
        auth["execution_summary"]["exit_0_non_timeout"], len(auth["failures"]),
        auth["execution_summary"]["timeout_count"], auth["execution_summary"]["nonzero_exit_count"]))
    R.append("- 关键确定性验证全部实测通过：22 类反例/边界库 108/108（两次字节一致）；统一比较器 `tie36=36/agg363=363/20 mutants rejected`；18 部件 DAG 14/14；语义映射 16/16；TORSO 勘误 AST 16/16；真实性审计 16/16；门禁与 G2 13/13；旧 Phase 1 runner 43 项 656/656 断言（仅旧 near 语义，非 P2-1 精确 iff）。")
    R.append("")
    R.append("### 8. G-P2F-PROOF 是否建议 PASS")
    R.append("- **不建议 PASS**。`G-P2F-PROOF = NOT PASS`，14 项状态分布 `%s`；仅「基线完整性」PASS，其余 13 项阻断（NOT PASS 6、NOT PROVEN 3、NOT RUN 1、BLOCKED 3）。" % json.dumps(gate["status_counts"], ensure_ascii=False))
    R.append("- 按任务 L446 与 L564，任何一项未闭环必须保持 NOT PASS 并列阻断项，不得通过报告修改、状态映射或人工声明绕过。")
    R.append("")
    R.append("### 9. G2 准备材料是否完整")
    R.append("- **准备/申请层完整可用，但未获授权且不闭环硬门**：`G2-readiness-final-package/` 已给出前置门禁、G0–G6 阶段白名单、DOC-11 统一接口契约、R2 G2 准备包 6 类冲突影响分析、D-15 PENDING、回滚纪律；配套数学→软件 7 环节映射链、12 审查点与接口 11 字段规格已无歧义化。")
    R.append("- 但准备包明确 `preparation_only=true, is_g2_implementation_authorization=false`，**不转化为 G2 实施授权**；不得表述为「实施就绪」。")
    R.append("")
    R.append("### 10. 尚存技术问题")
    R.append("- 见 `unresolved-issues.md` §一 T-01～T-09：TORSO 构造算法、HAND QE 与精确等号、CLAV Γ/遮挡原型、18 部件生产精确 SDF 与严格 iff、144 + 72 格证书、跨部件组合 7 方面、binary64/超越函数绑定、P3-B 形态②新基线正式测试、上游证据真实性重制。")
    R.append("")
    R.append("### 11. 尚存授权阻断")
    R.append("- 见 `unresolved-issues.md` §二 A-01～A-08：G-P2F-PROOF 硬门、G1 规格锁签批（draft_only=true/approved=false/effective=false）、D-20 书面实施授权、新基线重制专项授权、OD-01～12 与接口冲突裁定生效、D-15/GATE-THR PENDING、GPT 独立审查与 Owner 最终签署、SKEL-UNVERIFIED。")
    R.append("")
    R.append("### 12. 是否存在任何未经授权的修改")
    R.append("- **不存在任何未经授权的修改**。6 个冻结生产/runner 文件 SHA 逐一实测与基线一致（`q12/hash.js` 8e5d1365… 永不修改）；r1.2 冻结 ZIP 331,145 B `%s` 与 42 向量 `b796fa53…` 未变；规则版本 `rule_version.id=q12-r12-580b327dce6321feb979bef2`、几何模型 `R-DEC-ANALYTIC-CLOSURE-V1` 与 git HEAD `%s` 均保持不变；`git diff` 与 `git diff --cached` 均为空；无新生产模块、无 PENDING 提升、无基线重制、无 G2/S1.6 启动。逐条对照 12 项禁止事项见 `authorization-boundary-audit.md`。" % (
        sha(basezip), head))
    R += ["", "## 关键文件索引与 SHA-256", ""]
    for p in ["GPT-READ-FIRST.txt", "README.md", "authorization-boundary-audit.md", "unresolved-issues.md",
              "reproducibility-guide.md", "G-P2F-PROOF-final-audit/G-P2F-PROOF-final-audit.json",
              "G2-readiness-final-package/G2-readiness-package.json",
              "18-part-proof-reaudit/18-part-reaudit.json",
              "144-software-certificate-obligations/144-obligations-preparation.json",
              "counterexamples-and-boundary-suite/counterexamples-22.json",
              "counterexamples-and-boundary-suite/boundary-suite-test-results.json",
              "research-evidence-authenticity-audit/research-evidence-authenticity-audit.json",
              "research-evidence-authenticity-audit/test-execution-records.json",
              "strict-iff-comparator-unified-spec/unified-comparator-verification.json",
              "mathematical-to-software-semantic-mapping/semantic-mapping-verification.json"]:
        fp = os.path.join(T3, p.replace("/", os.sep))
        if os.path.isfile(fp):
            R.append("- `%s` · %d B · `%s`" % (p, os.path.getsize(fp), sha(fp)))
    R += ["", "## 最终签署链", "",
          "- 开发交付：`G-P2F-PROOF = NOT PASS`，不建议 PASS；无未经授权修改。",
          "- GPT 独立技术审查：待执行。",
          "- Owner 重大事项裁定与最终签署：待执行；本任务完成不自动授权 G2。", ""]
    rp = os.path.join(T3, "FINAL-THIRD-ROUND-ENGINEERING-REPORT.md")
    with open(rp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(R))

    # ---- README ----
    M = ["# Q12-P2.1-Third-Round-Proof-Defect-Elimination", "",
         "第三轮全量数学证明缺陷清零、严格 iff 语义统一、研究证据真实性复核、软件证书义务准备与 G2 准入材料完整性审查。", "",
         "**先读**：`GPT-READ-FIRST.txt` → `FINAL-THIRD-ROUND-ENGINEERING-REPORT.md` → `G-P2F-PROOF-final-audit/G-P2F-PROOF-14项门禁最终审查报告.md`。", "",
         "## 硬门结论", "",
         "- `G-P2F-PROOF = NOT PASS`（14 项仅基线完整性 PASS；13 项阻断），不建议 PASS。",
         "- G2 准备包仅为准备材料，**不构成 G2 实施授权**；本任务完成不自动授权 G2。",
         "- 不存在任何未经授权修改：冻结生产/runner SHA、r1.2 ZIP、42 向量与 git HEAD 实测未变。",
         "- 纯本地交付、无 ZIP；项目与数据绝对隐私，不上传非 Trae 平台。", "",
         "## 15 个核心子目录", ""]
    subs = [
        ("18-part-proof-reaudit/", "18 部件 16 维全量再审、125 节点/198 边命题引理 DAG、六列状态矩阵"),
        ("HEAD-resultant-degree-proof/", "36 次结式完整推导、轨道 2 消元、全边界与 D-H-SYM 修正、erratum"),
        ("CLAV-boundary-set-proof/", "∂(A∪B) 正/反向包含修复、I₀ 与圆盘关系、集合图与机器核验"),
        ("TORSO-proof-closure/", "11 项闭环与原型缺口、4 接缝精确表、认证假阳性反例、勘误与 AST 复核"),
        ("HAND-proof-closure/", "超越域 K、HL-1/2/3/5/6/7/8、20/20 非凸证书、8 项状态"),
        ("other-complex-parts/", "§4.5 part 7/part 17 与全 18 部件开放事项、§4.6 跨部件 7 方面"),
        ("strict-iff-comparator-unified-spec/", "统一数学/伪代码/Schema/接口、δ 精确差、tie36/agg363/20 变异拒绝"),
        ("mathematical-to-software-semantic-mapping/", "7 环节链、12 审查点、接口 11 字段、R2 G2 冲突影响分析"),
        ("research-evidence-authenticity-audit/", "12 问逐项审计、94 条 10 字段真实执行记录、58 个沙箱快照"),
        ("144-software-certificate-obligations/", "144 格 13 字段准备、五层级、状态/字段/计数词典、复杂 6 额外 72 格"),
        ("counterexamples-and-boundary-suite/", "22 类 × 10 字段反例库、108/108 精确断言与 30 证据 SHA"),
        ("automated-consistency-audit/", "10 项交叉一致性审计、底层事实构建脚本"),
        ("formal-test-execution-logs/", "全部日志化执行 .meta.json/.log、执行索引、fakeJ 沙箱、失败归档"),
        ("G-P2F-PROOF-final-audit/", "14 项门禁逐条审查（严格状态字面量）与阻断项"),
        ("G2-readiness-final-package/", "G2 准入准备包、阶段白名单、DOC-11 契约与冲突分析（非授权）"),
    ]
    for s, d in subs:
        M.append("- `%s` — %s" % (s, d))
    M += ["", "## 根目录文档", "",
          "- `authorization-boundary-audit.md`：12 项禁止事项逐条核查（无未授权修改）。",
          "- `unresolved-issues.md`：技术未完成（T-01～T-09）与授权阻断（A-01～A-08）严格分离。",
          "- `reproducibility-guide.md`：环境、fakeJ 沙箱、串行运行模板、核心 run id 与失败保留。",
          "- `FILE-INDEX.json` / `FILE-INDEX.md`：完整文件索引。",
          "- `text-mirror/`：纯文本逐字节镜像。",
          "- `manifest.json`、`SHA256SUMS`：清单与逐文件 SHA-256。", ""]
    mp = os.path.join(T3, "README.md")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(M))

    # ---- GPT-READ-FIRST ----
    G = ["Q12-P2.1 THIRD ROUND — GPT READ FIRST", "======================================", "",
         "TASK: Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04", "",
         "BOTTOM LINE (DEVELOPER SUBMISSION):",
         "  G-P2F-PROOF = NOT PASS (recommend_pass=false). 14 items: 1 PASS (baseline integrity only),",
         "  6 NOT PASS, 3 NOT PROVEN, 1 NOT RUN, 3 BLOCKED. Do NOT treat G2 prep pack as G2 authorization.",
         "  No unauthorized production change: frozen SHA / r1.2 ZIP / 42 vectors / git HEAD e0171d8 unchanged.", "",
         "READ ORDER:",
         "  1. FINAL-THIRD-ROUND-ENGINEERING-REPORT.md  (strict 1..12 delivery declarations)",
         "  2. G-P2F-PROOF-final-audit/G-P2F-PROOF-14项门禁最终审查报告.md",
         "  3. research-evidence-authenticity-audit/研究证据真实性12问与测试执行汇总报告.md",
         "  4. 18-part-proof-reaudit/18部件全量证明重新审查报告.md",
         "  5. TORSO-proof-closure/TORSO-11项闭环与原型缺口审计报告.md",
         "  6. G2-readiness-final-package/G2准入准备包与阻断说明.md",
         "  7. authorization-boundary-audit.md, unresolved-issues.md, reproducibility-guide.md", "",
         "KEY FALSIFYING EVIDENCE (research prototypes, NOT production):",
         "  - TORSO 3 certified status='OK'/near=True/cmp=-1 false positives vs independent Fraction interval ref",
         "    (torso-phantom-seam-certified-counterexample.json, torso-prototype-defect-witnesses-v2.json)",
         "  - 2 uncaught AssertionError('denominator zero inside candidate interval') at torso_exact.py L1238",
         "  - point_roots AST Store=2/Load=0; phantom seam Rs=28/125 vs true R=17/100 at yseam=0.18",
         "  - R2 144 certificates hardcode RESEARCH_VAL 5/7 and boundary_tests==degenerate_tests 144/144;",
         "    fresh check 288 sha_mismatch due to volatile elapsed_s (R2 static 1512 refs: 0 missing/0 mismatch)",
         "  - 94 real logged runs (34 failures/timeouts preserved); wrapper run_single_logged.py ALWAYS exits 0;",
         "    use <id>.meta.json exit_code/timed_out and stdout assertions, not wrapper exit status.", "",
         "PRIVACY / DEPLOYMENT: local files only, no ZIP, no WorkBuddy static site upload; Owner uses Trae only.",
         "FINAL SIGN-OFF: GPT independent technical review pending; Owner final adjudication pending.", ""]
    gp = os.path.join(T3, "GPT-READ-FIRST.txt")
    with open(gp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(G))

    # ---- FULL FILE INDEX (excluding SHA256SUMS/text-mirror for stable generation) ----
    files = []
    for r, ds, fn in os.walk(T3):
        ds[:] = [d for d in ds if d not in ("text-mirror",)]
        for f in fn:
            p = os.path.join(r, f)
            files.append(os.path.relpath(p, T3).replace("\\", "/"))
    files = sorted(files)
    idx = {"schema": "q12-t3-file-index/v1", "root": "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination",
           "file_count": len(files), "files": files}
    ip = os.path.join(T3, "FILE-INDEX.json")
    with open(ip, "w", encoding="utf-8", newline="\n") as f:
        json.dump(idx, f, ensure_ascii=False, indent=2); f.write("\n")
    with open(os.path.join(T3, "FILE-INDEX.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# 完整文件索引\n\n共 %d 个文件（不含 `text-mirror/` 与本索引生成后的 `SHA256SUMS`）。\n\n" % len(files))
        for x in files:
            f.write("- `%s`\n" % x)
    print(json.dumps({"all_ok": True, "indexed_files": len(files),
                      "report_sha256": sha(rp), "readme_sha256": sha(mp),
                      "gpt_read_first_sha256": sha(gp), "file_index_sha256": sha(ip)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
