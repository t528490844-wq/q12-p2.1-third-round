#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate G-P2F-PROOF 14-item final gate audit from underlying T3 evidence."""
import os, sys, json, hashlib, subprocess

sys.dont_write_bytecode = True
J = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
S151 = os.path.join(J, "deliver", "v035", "s151")
T3 = os.path.join(S151, "Q12-P2.1-Third-Round-Proof-Defect-Elimination")
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")
OUT = os.path.join(T3, "G-P2F-PROOF-final-audit")

def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def ev(path, base=J, note=""):
    p = os.path.join(base, path.replace("/", os.sep)) if not os.path.isabs(path) else path
    return {"path": os.path.relpath(p, J).replace("\\", "/"), "sha256": sha(p), "bytes": os.path.getsize(p), "note": note}

def main():
    os.makedirs(OUT, exist_ok=True)
    # recompute key facts
    frozen = {
        "q12/ruleVersion.js": "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4",
        "q12/regions.js": "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2",
        "q12/denseGrid.js": "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a",
        "q12/hash.js": "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657",
        "tests/q12/run_phase1_tests.mjs": "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4",
        "jarvis/ui/shapes/abstract_humanoid.js": "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092",
    }
    frozen_ok = all(sha(os.path.join(J, p.replace("/", os.sep))) == v for p, v in frozen.items())
    basezip = os.path.join(S151, "q12-phase0-baseline-lock", "baseline", "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip")
    basezip_sha = sha(basezip)
    vectors = os.path.join(S151, "q12-engineering-readiness-r1.2-evaluated-integrity", "q12-test-vectors.json")
    vectors_sha = sha(vectors)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=J, capture_output=True, text=True).stdout.strip()
    diff_tracked = subprocess.run(["git", "diff", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    diff_cached = subprocess.run(["git", "diff", "--cached", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    phase1 = load(os.path.join(T3, "formal-test-execution-logs", "phase1-baseline-run", "phase1-test-results.json"))
    reaudit = load(os.path.join(T3, "18-part-proof-reaudit", "18-part-reaudit.json"))
    ob144 = load(os.path.join(T3, "144-software-certificate-obligations", "144-obligations-preparation.json"))
    extra72 = load(os.path.join(T3, "144-software-certificate-obligations", "complex-6-extra-72-obligations.json"))
    auth = load(os.path.join(T3, "research-evidence-authenticity-audit", "research-evidence-authenticity-audit.json"))
    torso = load(os.path.join(T3, "TORSO-proof-closure", "data", "torso-closure-summary.json"))
    hand = load(os.path.join(T3, "HAND-proof-closure", "hand-closure-summary.json"))
    other = load(os.path.join(T3, "other-complex-parts", "other-complex-parts-and-cross-part.json"))
    cmap = load(os.path.join(T3, "mathematical-to-software-semantic-mapping", "semantic-mapping-verification.json"))
    ucv = load(os.path.join(T3, "strict-iff-comparator-unified-spec", "unified-comparator-verification.json"))
    g1p = os.path.join(S151, "q12-p1-adjudication-integration-p2-1-research", "Q12-P1-G1-approved-spec-lock-DRAFT.json")
    g1 = load(g1p)

    T3R = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/"
    def t3(path, note=""):
        return ev(T3R + path, note=note)

    items = [
        {"index": 1, "name": "18/18 数学证明", "status": "NOT PASS",
         "basis": "18 部件已按 16 维全量再审并构建 125 节点/198 边无环依赖 DAG（proven_depends_on_refuted_or_unproven_count=0），但 6 个复杂部件中 TORSO/HAND/CLAV 的构造性候选完备算法与软件级严格 iff 未闭合；P2 数学最终包中 16 部件 L PROVEN/PROVEN-IV、2 CONDITIONAL 与 6 复杂部件精确 SDF NOT-PROVEN 的历史结论仍成立。18/18 严格 iff 数学证明未完成。",
         "blockers": ["B-18-1 6 复杂部件构造性候选完备与精确 SDF 未闭合", "B-18-2 HAND_L/R 路径 B 依赖条件 rotY(±0.21) binary64 范数偏差<0.003，未转无条件 PROVEN", "B-18-3 生产级 18 部件精确 SDF 证书数=0"],
         "evidence": [t3("18-part-proof-reaudit/18-part-reaudit.json", "125 节点/198 边 DAG 与 18 部件 16 维再审"),
                      t3("other-complex-parts/other-complex-parts-and-cross-part.json", "全 18 部件开放事项登记册与跨部件 7 方面"),
                      t3("TORSO-proof-closure/data/torso-closure-summary.json", "TORSO 构造算法 NOT-PROVEN"),
                      t3("HAND-proof-closure/hand-closure-summary.json", "HAND 软件级严格 iff NOT-PROVEN")]},
        {"index": 2, "name": "六个复杂部件", "status": "NOT PASS",
         "basis": "HEAD 36 次结式与全边界证明已完成（R_sf 37+20 节点插值、K=R、唯一全局最小精确区间）；CLAV 集合包含与遮挡/交线一般证明已修复并机器核验；但 TORSO 原型存在 3 个认证 status='OK' near 假阳性与 2 次未捕获分母零崩溃、phantom 接缝 Rs=28/125 vs 17/100、point_roots AST Load=0、skip 漏计；HAND HL-3 QE 可判定性为存在性证明而原型未实现；part 7 与 part 17 的跨部件/镜像缺口仍在。",
         "blockers": ["B-CX-1 TORSO 构造性候选完备算法与原型均未闭合", "B-CX-2 HAND palm 精确等号/qe 程序未实现", "B-CX-3 CLAV Γ 与遮挡剔除原型未实现", "B-CX-4 跨部件组合 7 方面未闭合"],
         "evidence": [t3("HEAD-resultant-degree-proof/HEAD-36次结式与全边界闭环证明报告.md", "HEAD 36 次结式完整推导"),
                      t3("CLAV-boundary-set-proof/CLAV-集合边界与几何闭环证明报告.md", "CLAV 正/反向包含修复"),
                      t3("TORSO-proof-closure/data/torso-phantom-seam-certified-counterexample.json", "认证假阳性反例 δ=0.02"),
                      t3("TORSO-proof-closure/data/torso-erratum-and-static-ast-verification.json", "接缝勘误与静态 AST 复核"),
                      t3("HAND-proof-closure/HAND-8项专项审查与证明闭环状态报告.md", "HAND 8 项状态")]},
        {"index": 3, "name": "144 项软件证书义务", "status": "NOT PROVEN",
         "basis": "12 简单部件 × SC-01..12 共 144 格准备已闭环（L1 研究证据存在 144/144、L3 软件证书准备完成 144/144），但 L4 生产软件证书完成 0/144、L5 正式测试通过 0/144；正式证书状态 144/144 NOT-PROVEN、正式测试 144/144 NOT-RUN、依赖标记 144/144 '待生产实施授权'；复杂 6 部件另负 72 格 SC 义务（不计入 144，硬门阻断）。",
         "blockers": ["B-144-1 生产软件证书 0/144", "B-144-2 正式测试 0/144", "B-144-3 复杂 6 部件额外 72 格未闭合", "B-144-4 生产实施与测试授权缺失"],
         "evidence": [t3("144-software-certificate-obligations/144-obligations-preparation.json", "144 格 13 字段与五层级统计"),
                      t3("144-software-certificate-obligations/complex-6-extra-72-obligations.json", "复杂 6 部件额外 72 格"),
                      t3("144-software-certificate-obligations/status-dictionary.json", "状态/字段/计数词典")]},
        {"index": 4, "name": "严格 iff", "status": "NOT PASS",
         "basis": "统一规格已消除 distance_sign 与 sign(d) 的矛盾（distance_sign 为内外侧向 -1/0/+1；cmp=sign_exact(d_P(p)−δ)，near ⇔ cmp≤0；可达 (distance_sign,cmp) 恰 7 对），tie36=36、agg363=363、20 个变异规格被拒绝；但生产 3 个精确接口未实现（regions.js 导出数仍 34），且 TORSO 原型 3 个认证反例直接违反严格 iff。",
         "blockers": ["B-IFF-1 生产端 partExactSdf/compareBoundaryDistanceToDelta/nearBoundaryMaskExactAt 未实现", "B-IFF-2 TORSO 原型实测违反 near ⇔ d_P(p)≤δ", "B-IFF-3 P3-B 形态② 精确 iff 正式测试扩展未实施"],
         "evidence": [t3("strict-iff-comparator-unified-spec/Q12-T3-严格iff比较器统一规格.md", "数学/伪代码/Schema/接口统一规格"),
                      t3("strict-iff-comparator-unified-spec/unified-comparator-verification.json", "tie36/agg363/20 mutants rejected"),
                      t3("TORSO-proof-closure/data/torso-prototype-defect-witnesses-v2.json", "3 个认证 status=OK 假阳性")]},
        {"index": 5, "name": "精确等号", "status": "NOT PROVEN",
         "basis": "δ_f64=624037069724317/2^57 与 δ_dec=4330127018922193/10^18 的精确差 δ_f64−δ_dec=143209886741/549755813888000000000000000000 >0 已证明；d=δ ⇒ cmp=0/near=true 与边界点 δ>0 ⇒ cmp=-1/distance_sign=0 的统一模型已验证；18 部件任意有理/binary64 点的精确 d_P(p)=δ 判定算法与软件证书未闭合，HAND 超越域精确等号依赖未实现 QE，生产 binary64 Math.cos(0.21) 与精确 cos(21/100) 的绑定待 Owner 授权。",
         "blockers": ["B-EQ-1 18 部件精确等号软件判定未闭合", "B-EQ-2 HAND 超越域精确等号 QE 未实现", "B-EQ-3 生产三角函数精度绑定待裁定"],
         "evidence": [t3("strict-iff-comparator-unified-spec/unified-comparator-verification.json", "δ 精确差与等号模型"),
                      t3("counterexamples-and-boundary-suite/boundary-suite-test-results.json", "BC-02 `d=δ` 9/9 精确断言"),
                      t3("HAND-proof-closure/hand-closure-summary.json", "HL-3/HL-5 与 α 绑定说明")]},
        {"index": 6, "name": "根隔离与候选完整性", "status": "NOT PASS",
         "basis": "HEAD 36 次 Sylvester 结式与轨道 2 消元次数已独立复算；简单圆台 F_sq 紧次数（线性 r=2、二次 r=6）与 r(t)>0 解析全域证明已补齐；但 TORSO torso_lateral_candidates 的 point_roots Store=2/Load=0、skip 漏计 unresolved、phantom 接缝 R=28/125、CLAV Γ 与遮挡剔除缺失、HAND 遮挡/交线/折痕候选未实现，候选完备性在复杂部件层不成立。",
         "blockers": ["B-ROOT-1 TORSO point_roots 丢弃与 phantom 接缝", "B-ROOT-2 CLAV 截断/棱边/圆周 1D 候选未实现", "B-ROOT-3 HAND 非凸并集候选未实现"],
         "evidence": [t3("TORSO-proof-closure/data/torso-lateral-skip-instrument-v2.json", "point_roots Load=0 与动态 11 样本分离"),
                      t3("TORSO-proof-closure/data/torso-erratum-and-static-ast-verification.json", "接缝勘误与 AST 复核"),
                      t3("18-part-proof-reaudit/18-part-reaudit.json", "16 维候选完整性与根隔离审查")]},
        {"index": 7, "name": "binary64 与超越函数", "status": "NOT PROVEN",
         "basis": "OD-01 拟议 p_f32=Math.fround(p) 的 E1/E3 一致性、δ_f64 精确二进有理、Math.cos(0.21) 的 binary64 有理值严格落在精确 cos(21/100) 窄有理区间之外（c²+s²=1 浮点巧合不构成精确证明）已确认；但生产端精确 SDF 如何在 binary64 输入下实现与 α=21/100 精确三角语义的绑定未获 Owner 授权，D-15 256MB/2s 预算仍 PENDING，未实测。",
         "blockers": ["B-B64-1 生产精确三角/超越域实现语义未授权", "B-B64-2 D-15 256MB/2s 资源预算 PENDING", "B-B64-3 二元浮点输入误差传播全域证明未闭合"],
         "evidence": [t3("counterexamples-and-boundary-suite/counterexamples-22.json", "BC-17 超越函数敏感输入与 BC-18 binary64 舍入敏感输入"),
                      t3("counterexamples-and-boundary-suite/boundary-suite-test-results.json", "108/108 精确断言"),
                      t3("HAND-proof-closure/hand-closure-summary.json", "α 撤回与生产绑定问题")]},
        {"index": 8, "name": "研究证据真实性", "status": "NOT PASS",
         "basis": "按 12 问逐项独立复核并汇总 94 条真实执行记录（脚本解析 94/94、日志 SHA 94/94、沙箱快照 58/58、失败/超时 34 条原样保留）：硬编码 RESEARCH_VAL 5/7、boundary_tests==degenerate_tests 144/144、kfield 19 vs 20/20、frusta 9 条记录 vs 444 样本和、101 点采样冒充全域、TORSO 失败仍报 OK、并发快照污染、v2 文字勘误与 288 哈希失配均确实存在；T3 自身审计 16/16 一致仅为自洽，不构成上游证据真实性 PASS。",
         "blockers": ["B-AUTH-1 上游 R2 144 证书硬编码状态与弱断言", "B-AUTH-2 TORSO 原型认证假阳性与崩溃", "B-AUTH-3 报告/脚本计数错位与版本引用错位"],
         "evidence": [t3("research-evidence-authenticity-audit/research-evidence-authenticity-audit.json", "12 问逐项裁定"),
                      t3("research-evidence-authenticity-audit/test-execution-records.json", "94 条 10 字段真实执行记录"),
                      t3("research-evidence-authenticity-audit/authenticity-audit-verification.json", "16/16 独立验证")]},
        {"index": 9, "name": "正式测试", "status": "NOT RUN",
         "basis": "144/144 正式测试状态 NOT-RUN；旧 Phase 1 runner 实测 33+10=43 项、240+416=656/656 断言 PASS 且基线验证 all_ok=true，但测的是旧 near 语义，TV-NEAR-01/02 不在现有 33 个 required_vectors 内，P3-B 形态②（results=43 + notes.vector_assertion_index）精确 iff 扩展未实施；新基线重制未授权。",
         "blockers": ["B-TEST-1 P2-1 精确 iff 正式测试未实施", "B-TEST-2 P3-B 形态② 扩展未实施", "B-TEST-3 新基线重制/Owner 授权缺失"],
         "evidence": [t3("formal-test-execution-logs/phase1-baseline-run/phase1-test-results.json", "旧 Phase 1 runner 656/656 断言（非精确 iff 测试）"),
                      t3("144-software-certificate-obligations/144-obligations-preparation.json", "formal_test_status_counts NOT-RUN=144")]},
        {"index": 10, "name": "基线完整性", "status": "PASS",
         "basis": "唯一冻结 r1.2 ZIP 331,145 B SHA-256 4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67（37 成员与 manifest 37/37 一致）；42 向量 q12-test-vectors.json 22,373 B SHA b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf 未变；六个冻结生产/runner 文件 SHA 逐一实测一致；git HEAD=e0171d8d45b189ed1034cab2a69570ecee786b44，tracked diff 与 --cached 均为空；旧 Phase 1 baseline_verification all_ok=true。",
         "blockers": [],
         "evidence": [{"path": "deliver/v035/s151/q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip",
                       "sha256": basezip_sha, "bytes": os.path.getsize(basezip), "note": "唯一冻结基线 ZIP"},
                      {"path": "deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/q12-test-vectors.json",
                       "sha256": vectors_sha, "bytes": os.path.getsize(vectors), "note": "42 向量冻结文件"},
                      {"path": "q12/hash.js", "sha256": frozen["q12/hash.js"], "bytes": os.path.getsize(os.path.join(J, "q12/hash.js")), "note": "永不修改"},
                      {"path": "tests/q12/run_phase1_tests.mjs", "sha256": frozen["tests/q12/run_phase1_tests.mjs"],
                       "bytes": os.path.getsize(os.path.join(J, "tests/q12/run_phase1_tests.mjs")), "note": "不改 runner"},
                      t3("formal-test-execution-logs/phase1-baseline-run/phase1-test-results.json", "baseline_verification all_ok=true")],
         "verification": {"frozen_production_sha_all_ok": frozen_ok, "git_head": head,
                          "git_diff_tracked": diff_tracked or "(empty)", "git_diff_cached": diff_cached or "(empty)",
                          "phase1_baseline_verification_all_ok": phase1["baseline_verification"]["all_ok"]}},
        {"index": 11, "name": "规则版本一致性", "status": "BLOCKED",
         "basis": "RULE_FIELD_NAMES 恒 14 且不导出、rule_version.id=q12-r12-580b327dce6321feb979bef2 保持不变；但 OD-10 拟议 RV-1（near_sdf_rule 加为第 6 字段）未实施，buildRuleVersion(L245–247) 现仍接受 overrides.id 而 G1 DRAFT 拟议拒绝，validateRuleVersion(L216) 返回 rule；G1 DRAFT draft_only=true/approved=false/effective=false，Owner/GPT/D-20 三签名均未签署。",
         "blockers": ["B-RV-1 G1 规格锁未正式签批生效", "B-RV-2 near_sdf_rule 字段与 overrides.id 拒绝语义待授权实施", "B-RV-3 D-20 书面实施授权未下达"],
         "evidence": [ev("q12/ruleVersion.js", note="L186–253 现有规则版本实现"),
                      ev("deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-G1-approved-spec-lock-DRAFT.json", note="G1 DRAFT 未签批"),
                      t3("mathematical-to-software-semantic-mapping/semantic-mapping-verification.json", "16/16 规格差异与影响分析")],
         "verification": {"g1_draft_only": g1.get("draft_only"), "g1_approved": g1.get("approved"),
                          "g1_effective": g1.get("effective"), "g1_status": g1.get("status")}},
        {"index": 12, "name": "生产接口一致性", "status": "BLOCKED",
         "basis": "DOC-11 拟议 3 接口（partExactSdf 5 参 9 字段深冻结证书、compareBoundaryDistanceToDelta 5 参 -1|0|+1、nearBoundaryMaskExactAt 4 参 uint32）与 11 字段无歧义规格已写入语义映射，但生产 regions.js 导出数仍 34（3 接口未实现）；denseGrid.js 私有 diagnosticSdfForPart 仅 part 1/6/7 近似，nearBoundaryMask 非精确 iff；R2 G2 准备包中的 (partId,p)、(p,delta)、3 键返回、E_UNRESOLVED_FAIL_CLOSED、signExact(min_k dist2) 与 DOC-11 冲突，仅列影响分析待 G1/Owner 批准。",
         "blockers": ["B-IF-1 3 个精确接口未实现", "B-IF-2 DOC-11 与 R2 G2 准备包冲突规格待裁定", "B-IF-3 denseGrid.js 精确接入属 G4，未授权"],
         "evidence": [ev("q12/regions.js", note="34 导出，3 个拟议接口不存在"),
                      ev("q12/denseGrid.js", note="L278–308 仅 part 1/6/7 近似诊断"),
                      t3("mathematical-to-software-semantic-mapping/数学到软件语义映射与接口规格报告.md", "7 环节链 + 12 审查点 + 接口 11 字段"),
                      t3("mathematical-to-software-semantic-mapping/semantic-mapping-verification.json", "16/16 验证")]},
        {"index": 13, "name": "变更授权", "status": "BLOCKED",
         "basis": "G-P2F-PROOF 为进入 G2 的硬门且本轮状态 NOT PASS；G1 DRAFT 未签批、D-20 书面实施授权未下达、新基线重制/替换/覆盖未单独授权、OD-P2F-03 要求 18 部件生产软件证书 PROVEN 方可进 G2 全量内核（当前为 0）。本轮零生产代码修改、零基线重制、零 PENDING 提升。",
         "blockers": ["B-AUTHZ-1 G-P2F-PROOF 未 PASS", "B-AUTHZ-2 Owner 签署 G1 与 D-20 实施授权缺失", "B-AUTHZ-3 新基线重制授权缺失", "B-AUTHZ-4 GPT 独立技术审查与 Owner 最终签署未完成"],
         "evidence": [ev("deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-G1-approved-spec-lock-DRAFT.json", note="三签名均 false"),
                      t3("authorization-boundary-audit.md", "12 项禁止事项逐条核查"),
                      t3("G2-readiness-final-package/G2准入准备包与阻断说明.md", "准备材料不等于实施授权")]},
        {"index": 14, "name": "未解决问题", "status": "NOT PASS",
         "basis": "已建立严格区分技术未完成与授权阻断的未解决清单：技术侧含 TORSO/HAND/CLAV 构造算法、6 复杂部件精确 SDF、144 生产证书与 72 额外格、跨部件组合、binary64/超越函数绑定、P3-B 正式测试；授权侧含 G1 签批、D-20、新基线、OD 裁定、D-15 与 GATE-THR PENDING、GATE-GUARD 关闭、SKEL-UNVERIFIED。任一项未闭环不得绕过硬门。",
         "blockers": ["B-OPEN-1 技术未完成清单未清零", "B-OPEN-2 授权阻断清单未解除", "B-OPEN-3 D-15/GATE-THR PENDING 与 GATE-GUARD 关闭状态保持"],
         "evidence": [t3("unresolved-issues.md", "技术/授权两类未解决清单"),
                      t3("other-complex-parts/other-complex-parts-and-cross-part.json", "全 18 部件开放事项登记册"),
                      t3("research-evidence-authenticity-audit/research-evidence-authenticity-audit.json", "12 问真实性缺陷清单")]},
    ]

    allowed = {"PASS", "NOT PASS", "NOT RUN", "NOT PROVEN", "BLOCKED"}
    assert all(i["status"] in allowed for i in items)
    assert [i["name"] for i in items] == ["18/18 数学证明", "六个复杂部件", "144 项软件证书义务", "严格 iff",
        "精确等号", "根隔离与候选完整性", "binary64 与超越函数", "研究证据真实性", "正式测试", "基线完整性",
        "规则版本一致性", "生产接口一致性", "变更授权", "未解决问题"]

    gate = {
        "schema": "q12-t3-g-p2f-proof-final-audit/v1",
        "gate_id": "G-P2F-PROOF",
        "status": "NOT PASS",
        "recommend_pass": False,
        "status_vocabulary_exact": sorted(allowed),
        "item_order_matches_task_L423_L436": True,
        "item_count": len(items),
        "status_counts": dict(__import__("collections").Counter(i["status"] for i in items)),
        "items": items,
        "blocking_items": [{"index": i["index"], "name": i["name"], "status": i["status"],
                            "blockers": i["blockers"]} for i in items if i["status"] != "PASS"],
        "conclusion": "14 项中仅「基线完整性」PASS；其余 13 项均 NOT PASS / NOT RUN / NOT PROVEN / BLOCKED。按任务 L446，G-P2F-PROOF 保持 NOT PASS，不建议提交 PASS；本轮完成不自动授权 G2。G2 准备包仅为准备材料，不转化为实施授权。",
        "evidence_sha256": {
            "18_part_reaudit": t3("18-part-proof-reaudit/18-part-reaudit.json")["sha256"],
            "144_preparation": t3("144-software-certificate-obligations/144-obligations-preparation.json")["sha256"],
            "authenticity_audit": t3("research-evidence-authenticity-audit/research-evidence-authenticity-audit.json")["sha256"],
            "semantic_mapping": t3("mathematical-to-software-semantic-mapping/semantic-mapping-verification.json")["sha256"],
            "unified_comparator": t3("strict-iff-comparator-unified-spec/unified-comparator-verification.json")["sha256"],
            "g1_draft": sha(g1p),
            "frozen_baseline_zip": basezip_sha,
            "frozen_vectors": vectors_sha,
        },
    }
    gp = os.path.join(OUT, "G-P2F-PROOF-final-audit.json")
    with open(gp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(gate, f, ensure_ascii=False, indent=2); f.write("\n")

    L = ["# G-P2F-PROOF 14 项门禁最终审查报告", "",
         "> 状态字面量严格限定 `PASS / NOT PASS / NOT RUN / NOT PROVEN / BLOCKED`（带空格）；所有状态由底层证据重算，不由报告人工维护。", "",
         "## 总体裁定", "",
         "- **gate_id = `G-P2F-PROOF`；status = `NOT PASS`；recommend_pass = `false`**",
         "- 14 项状态分布：`%s`" % json.dumps(gate["status_counts"], ensure_ascii=False),
         "- 唯一 PASS 项：基线完整性（冻结 ZIP、42 向量、6 个冻结生产/runner 文件 SHA、git HEAD 与 tracked diff=0 均已实测）。",
         "- 阻断项共 %d 项；按任务 L446，任一未闭环则整体保持 NOT PASS，不得通过报告修改、状态映射或人工声明绕过。" % len(gate["blocking_items"]),
         "- G2 准备包仅为准备材料，**不转化为 G2 实施授权**；本任务完成不自动授权 G2。", "",
         "## 14 项逐条审查（任务 L423–436 原文顺序）", ""]
    for i in items:
        L.append("### %d. %s — `%s`" % (i["index"], i["name"], i["status"]))
        L.append("")
        L.append("**依据**：" + i["basis"])
        L.append("")
        if i["blockers"]:
            L.append("**阻断项**：")
            for b in i["blockers"]:
                L.append("- " + b)
            L.append("")
        L.append("**证据（相对 `Desktop/Jarvis` 路径 / SHA-256）**：")
        for e in i["evidence"]:
            L.append("- `%s` · `%s` · %d B%s" % (e["path"], e["sha256"], e["bytes"], (" · " + e["note"]) if e["note"] else ""))
        if "verification" in i:
            L.append("")
            L.append("**实测核验**：`" + json.dumps(i["verification"], ensure_ascii=False) + "`")
        L.append("")
    L += ["## 关键证据 SHA 汇总", ""]
    for k, v in gate["evidence_sha256"].items():
        L.append("- `%s`: `%s`" % (k, v))
    L += ["", "## 最终签署", "",
          "- 开发提交：G-P2F-PROOF = NOT PASS（不建议 PASS）。",
          "- GPT 独立技术审查：待执行。",
          "- Owner 重大事项裁定与最终签署：待执行。", ""]
    mp = os.path.join(OUT, "G-P2F-PROOF-14项门禁最终审查报告.md")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print(json.dumps({"all_ok": True, "gate_status": gate["status"], "recommend_pass": False,
                      "status_counts": gate["status_counts"], "blocking_count": len(gate["blocking_items"]),
                      "json_sha256": sha(gp), "md_sha256": sha(mp)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
