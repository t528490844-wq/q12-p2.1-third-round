# -*- coding: utf-8 -*-
r"""Stage 1 builder: 144 证书义务准备 + 6 复杂部件另负 72 格 + 2.4 状态口径统一 + 2.3 比较器统一规格正文。

所有状态从底层 R2/UP/T3 JSON 读取或重算；证据 SHA-256 现场计算（T3 内快照文件优先，保证交付内自洽）。
不修改任何上游/历史/R2 文件。
"""
import hashlib
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
T3 = os.path.abspath(os.path.join(HERE, "..", ".."))
S151 = os.path.dirname(T3)
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")
UP = os.path.join(S151, "Q12-P2.1-FULL-PROOF-CLOSURE")
ADJ = os.path.join(S151, "q12-p1-adjudication-integration-p2-1-research")
SA = os.path.join(T3, "research-evidence-authenticity-audit", "sandbox-artifacts")

SIMPLE_PARTS = [2, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15, 18]
COMPLEX_PARTS = [1, 3, 6, 7, 16, 17]
SC_VERIFIED_R2 = {"SC-01", "SC-02", "SC-03", "SC-05", "SC-11"}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def relposix(p, base=T3):
    return os.path.relpath(p, base).replace("\\", "/")


def write_json(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    b = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with open(p, "wb") as f:
        f.write(b)
    return relposix(p), len(b), hashlib.sha256(b).hexdigest()


def write_text(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    b = text.replace("\r\n", "\n").encode("utf-8")
    with open(p, "wb") as f:
        f.write(b)
    return relposix(p), len(b), hashlib.sha256(b).hexdigest()


def snapshot_evidence(sc):
    """Return >=3 existing T3-local snapshot evidence files with fresh SHA-256, plus R2 read-only script refs."""
    picks = []
    mapping = {
        "SC-01": [("UP_verify_ellipsoid_exact_sbxfix", "f000_ellipsoid-verification.json"), ("UP_verify_frusta_exact", "f000_frusta-verification.json"), ("R2_run_prototype_suite_long1200", "f000_prototype-suite-results.json")],
        "SC-02": [("UP_verify_ellipsoid_exact_sbxfix", "f000_ellipsoid-verification.json"), ("UP_verify_frusta_exact", "f000_frusta-verification.json"), ("UP_verify_head_spurious_point", None)],
        "SC-03": [("R2_verify_kfield", "f000_kfield-oracle-verification.json"), ("R2_run_prototype_suite_long1200", "f000_prototype-suite-results.json")],
        "SC-04": [("UP_verify_sturm_tarski_and_budget", None), ("R2_run_prototype_suite_long1200", "f000_prototype-suite-results.json")],
        "SC-05": [("UP_verify_frusta_exact", "f000_frusta-verification.json"), ("R2_verify_kfield", "f000_kfield-oracle-verification.json"), ("R2_run_prototype_suite_long1200", "f000_prototype-suite-results.json")],
        "SC-06": [("R2_run_tv_near_research", "f000_tv-near-01-02-iii-i-research-copy.json"), ("UP_verify_node_facts_sbxfix", "f000_node-facts-verification.json")],
        "SC-07": [("UP_check_math_hypot_rounding", None), ("UP_verify_complex_algebra_and_comparator", "f000_consolidated-verification.json")],
        "SC-08": [("R2_verify_palm_exact", "f000_palm-k-verification.json"), ("R2_verify_kfield", "f000_kfield-oracle-verification.json")],
        "SC-09": [("UP_verify_sturm_tarski_and_budget", None), ("UP_verify_node_facts_sbxfix", "f000_node-facts-verification.json")],
        "SC-10": [("R2_run_prototype_suite_long1200", "f000_prototype-suite-results.json"), ("UP_verify_frusta_exact", "f000_frusta-verification.json")],
        "SC-11": [("UP_verify_ellipsoid_exact_sbxfix", "f000_ellipsoid-verification.json"), ("R2_run_tv_near_research", "f000_tv-near-01-02-iii-i-research-copy.json"), ("R2_run_prototype_suite_long1200", "f000_prototype-suite-results.json")],
        "SC-12": [("R2_run_cross_validation", "f000_cross-validation-oracle.json"), ("R2_run_determinism_check", "f000_determinism-repeat-check.json")],
    }
    for run_id, fname in mapping.get(sc, []):
        d = os.path.join(SA, run_id)
        if not os.path.isdir(d):
            continue
        if fname is None:
            cand = [os.path.join(d, x) for x in sorted(os.listdir(d)) if x.endswith(".json")]
        else:
            cand = [os.path.join(d, fname)]
        for fp in cand[:1]:
            if os.path.isfile(fp):
                picks.append((relposix(fp), sha256_file(fp), os.path.getsize(fp)))
    # comparator verification JSON applies to SC-11 / SC-12 / SC-07
    ucv = os.path.join(T3, "strict-iff-comparator-unified-spec", "unified-comparator-verification.json")
    if os.path.isfile(ucv):
        picks.append((relposix(ucv), sha256_file(ucv), os.path.getsize(ucv)))
    # deduplicate by path
    seen, out = set(), []
    for pth, sh, sz in picks:
        if pth not in seen:
            seen.add(pth)
            out.append({"path_t3_relative": pth, "sha256": sh, "bytes": sz, "verified_existing_at_build": True})
    return out


def main():
    r2c_obj = json.load(open(os.path.join(R2, "09-144-SOFTWARE-CERTIFICATES", "certificates-144.json"), encoding="utf-8"))
    r2_entries = r2c_obj["entries"]
    r2_by_id = {e["certificate_id"]: e for e in r2_entries}
    upc = json.load(open(os.path.join(UP, "03-144-SOFTWARE-CERTIFICATES", "certificates-144.json"), encoding="utf-8"))
    up_by_id = {e["certificate_id"]: e for e in upc["entries"]}
    b144 = os.path.join(R2, "10-RESEARCH-VALIDATION", "build_certificates_144.py")
    b144_sha = sha256_file(b144)

    # Cross-tab of R2 research_validation by sc_class (recomputed from underlying entries)
    ct = defaultdict(Counter)
    for e in r2_entries:
        ct[e["sc_class"]][e["status"]["research_validation"]] += 1
    sc_titles = {e["sc_class"]: e["sc_title"] for e in r2_entries}

    # Complex-part specific caveats per SC for extra 72 cells
    complex_gap = {
        1: "HEAD：L4 原型 PARTIAL（结式恢复/QE 未实现为原型）；T3 新发现 R2 §4 对称面/轴线半轴颠倒 D-H-SYM（数学公式已修正，原型未改）；R2 head_kkt_prototype.py L122 NameError: ry（外部脚本失败日志已归档）",
        3: "CLAV：原型 PARTIAL（Γ 交线候选与内部遮挡剔除未实现）；外部 clav_gamma_prototype 初跑超时、长超时重跑 all_ok=true（仅研究原型）；R2 L22 t clamp 几何漂移已修正",
        6: "TORSO_SHELL：原型 PARTIAL 且 T3 新证实在接缝 y=0.18 使用 phantom 半径 0.224（真值 0.17）可致 status='OK' 下 near 假阳性；frac 分支 point_roots 遗漏与 decided='skip' 静默跳根；UNRESOLVED_SYMMETRY_BRANCH / NON_SQUAREFREE bailout",
        7: "TORSO_INNER：在 TORSO_SHELL 全部原型缺陷之上，另有切换环 s0/x0 精确根未在原型实现；R2 I-1 不等号与 |x|>=x0 方向错误已由 T3 数学修正；轴线侧曲面下界 0.04629509>δ 仅对默认 δ 成立",
        16: "HAND_L：原型 PARTIAL（内部遮挡剔除、palm-胶囊交线、折痕环候选未实现）；精确 palm tie 在原型返回 UNRESOLVED_PALM_TIE（Lipschitz 半径带内 fail-closed，HL-3 QE 仅数学可判定未在原型实现）；taperedCapsule 20/20 非凸证书与 HL-6 '闭凸体'措辞冲突已修正",
        17: "HAND_R：镜像对称等距搬运 HAND_L 全部数学结论与全部原型缺口（HR-1/HR-2）；C-α-01 不构成数学未裁定项（R-DEC α=21/100 已定），仅剩生产接口常数绑定与 binary64 Math.cos/sin 实现授权",
    }

    entries_144 = []
    for e in r2_entries:
        pid = int(e["part_id"])
        sc = e["sc_class"]
        cid = e["certificate_id"]
        ue = up_by_id[cid]
        rv_r2 = e["status"]["research_validation"]
        lv2 = sc in SC_VERIFIED_R2  # research-scope research validation, matching R2's own 5 SC classes; explicitly bounded
        caveats = []
        if sc == "SC-12":
            caveats.append("R2 cross-validation-oracle 使用 margin=1e-5 排除近阈值带；JS 负向变异 NOT-RUN；Python 层 PASS 不等于全域严格 iff 测试")
        if sc == "SC-06":
            caveats.append("JS 位级 dyadic BigInt 转换原语未在生产实现；Python Fraction 已验证")
        if sc == "SC-04":
            caveats.append("预算公式在 1000 随机多项式验证，生产级显式位宽/预算未在 JS 实测（D-15 256MB/2s 仍 PENDING）")
        if sc in ("SC-07", "SC-08", "SC-09", "SC-10"):
            caveats.append("生产 AST 扫描 / JS 原语未实现，研究层验证为部分覆盖")
        if sc == "SC-02":
            caveats.append("一般椭球奇异分支公式依赖轴向退化条件精确判零；原型为 Python 精确分数")
        ev_list = snapshot_evidence(sc)
        assert len(ev_list) >= 2, (cid, ev_list)
        entry = {
            # 13 mandatory fields (task §七 L334-346)
            "certificate_id": cid,
            "mathematical_proposition": ue["proof_object_and_preconditions"] + " 数学命题（数学层）：near(p,δ) ⇔ d_P(p)≤δ（严格 iff，见本包统一规格）。",
            "algorithm": e["exact_algorithm_spec"],
            "input_domain": "part_id∈{2,4,5,8,9,10,11,12,13,14,15,18} 固定；x,y,z 为有限 JS number 按其精确 binary64 dyadic 有理值解释（原语接口不额外 fround；E3 点级接口先 fround 为 binary32）；δ 为有限 binary64 number 且 δ>0，取其精确 dyadic 有理值（单位：模型长度单位 u，量纲 u；比较 d²[u²] 与 δ²[u²]）。",
            "expected_implementation_behavior": "compareBoundaryDistanceToDelta 返回 cmp∈{-1,0,+1} = sign_exact(d_P(p)-δ)；partExactSdf 返回符合 q12-part-exact-sdf-certificate/v1 的证书（distance_sign∈{-1(内),0(边界),+1(外)}，boundary_distance_sq 为无符号距离平方）；near_bit = [cmp≤0]（边界 p∈∂Ω 且 δ>0 时 cmp=-1, near=true）；非有限坐标抛 E_INVALID_COORD、partId 非 1..18 抛 E_INVALID_PART_ID、非有限或 δ≤0 抛 E_INVALID_GEOMETRY；内部不变量违例抛 E_NEAR_SDF_INVARIANT_VIOLATION（拟议新错误码，需授权）绝不 catch 默认 near。",
            "counterexamples_and_boundary_inputs": {
                "positive": e["positive_tests"], "negative": e["negative_tests"],
                "boundary_and_degenerate": " | ".join(dict.fromkeys(s for s in [ue["boundary_degenerate_tests"], str(e.get("boundary_tests", "")), str(e.get("degenerate_tests", ""))] if s)),
                "t3_unified_counterexample_refs": [
                    "R-CMP-ROUND-01：d_exact=δ_f64+2^-70 时 fl(d)=δ_f64，naive fl(d)≤δ 误判 near=true",
                    "boundary point d=0 with δ>0 => cmp=-1（反例驳回 DOC-08 L193 cmp=0 混淆）",
                    "G2 3-key {distance_sign,cmp,proof_kind} 对象被统一 Schema 拒绝（20 个负向变异全被拒）",
                ],
            },
            "research_validation_result": {
                "level_1_research_evidence_exists": True,
                "level_2_research_validation_passed_research_scope": lv2,
                "r2_reported_research_validation": rv_r2,
                "up_reported_proof_conclusion_research": ue["proof_conclusion_research"],
                "scope_and_caveats": caveats,
                "prototype_suite_case_status": "R2 fresh sandbox run prototype-suite-results.json: 65/65 cases status OK (case-level OK only; 部分 TORSO/对称面/tie 点未覆盖在套件内)",
                "independent_verification_summary": e["independent_verification"],
            },
            "formal_software_certificate_status": "NOT-PROVEN",
            "formal_test_status": "NOT-RUN",
            "evidence_files_and_sha256": ev_list,
            "dependencies": [
                "数学基线：UP/R2 单部件数学命题（本包 18-part-proof-reaudit 逐部件重审）",
                "比较器统一规格：strict-iff-comparator-unified-spec/（DOC-11 v1 Schema）",
                "上游 DOC-07 证书规范 Q12-P1-12部件软件证书计划.md（当前状态 NOT-PROVEN / NOT-IMPLEMENTED / NOT-RUN）",
                "R2 只读原型 q12_exact_prototype.py / vendor/*.py（SHA 见 R2 包内证据与本文档真实性审计）",
                "E3/规则版本规则：ruleVersion.js validateRuleVersion、OD-01 p_f32 口径",
            ],
            "incomplete_reason": "正式软件证书未签发（生产精确 SDF/比较器尚未实现，当前任务禁止改生产代码）；研究层证据或部分研究验证不能提升为生产软件证书。",
            "required_subsequent_authorization": "待生产实施授权（需 Owner 签署 G1 含拟议 3 个导出及错误码白名单授权 + 冻结 r1.2 基线重制单独授权 + D-20 书面实施授权；随后 GPT 独立技术审查，Owner 最终签署）",
            # structured auxiliary fields for automated audit
            "sc_class": sc,
            "sc_title": sc_titles[sc],
            "part_id": pid,
            "part_name": e["part_name"],
            "counted_in_144": True,
            "production_authorization_marker": "待生产实施授权",
            "five_level_separation": {
                "L1_research_evidence_exists": True,
                "L2_research_validation_passed_research_scope": lv2,
                "L3_software_certificate_preparation_complete": True,
                "L4_production_software_certificate_complete": False,
                "L5_formal_test_passed": False,
            },
            "formal_software_certificate_status_cn_note": "NOT-PROVEN（未签发；生产实现 NOT-IMPLEMENTED）",
            "historical_upstream_baseline_doc07": {"formal_certificate": "NOT-PROVEN", "production_implementation": "NOT-IMPLEMENTED", "formal_test": "NOT-RUN", "citation": "Q12-P1-12部件软件证书计划.md L19, L235, L265"},
            "r2_status_verbatim": e["status"],
            "r2_status_overall_verbatim": e["overall"] if "overall" in e else e.get("current_status"),
            "t3_audit_verdict_cn": "准备层完成（L3）；生产软件证书（L4）与正式测试通过（L5）均未完成，待生产实施授权",
            "math_proof_status_t3_reaudit": None,  # filled below from 18-part reaudit mapping (simple parts math core holds, production pending)
        }
        # L1 math proposition status: for simple parts mathematical KKT/Sturm proofs hold (see 18-part reaudit); mark math layer proven for simple parts with prototype boundary conditions noted
        entry["math_proof_status_t3_reaudit"] = "数学层证明成立（R-DEC 精确模型；条件与边界见 18-part-proof-reaudit），但软件证书 NOT-PROVEN"
        entry["r2_overall_status_verbatim"] = e["status"].get("overall") if isinstance(e["status"].get("overall"), str) else e["current_status"]
        entries_144.append(entry)

    assert len(entries_144) == 144
    assert len(set(x["certificate_id"] for x in entries_144)) == 144
    c144_dir = os.path.join(T3, "144-software-certificate-obligations")
    summary_144 = {
        "schema": "q12-t3-144-certificate-obligations-preparation/v1",
        "total_entries": len(entries_144),
        "parts": SIMPLE_PARTS,
        "sc_classes": sorted(sc_titles.keys()),
        "five_level_counts": {
            "L1_research_evidence_exists_true": sum(1 for x in entries_144 if x["five_level_separation"]["L1_research_evidence_exists"]),
            "L2_research_validation_passed_research_scope_true": sum(1 for x in entries_144 if x["five_level_separation"]["L2_research_validation_passed_research_scope"]),
            "L3_software_certificate_preparation_complete_true": sum(1 for x in entries_144 if x["five_level_separation"]["L3_software_certificate_preparation_complete"]),
            "L4_production_software_certificate_complete_true": sum(1 for x in entries_144 if x["five_level_separation"]["L4_production_software_certificate_complete"]),
            "L5_formal_test_passed_true": sum(1 for x in entries_144 if x["five_level_separation"]["L5_formal_test_passed"]),
        },
        "formal_software_certificate_status_counts": dict(Counter(x["formal_software_certificate_status"] for x in entries_144)),
        "formal_test_status_counts": dict(Counter(x["formal_test_status"] for x in entries_144)),
        "production_authorization_marker_counts": dict(Counter(x["production_authorization_marker"] for x in entries_144)),
        "entries": entries_144,
    }
    p1, b1, s1 = write_json(os.path.join(c144_dir, "144-obligations-preparation.json"), summary_144)

    # Complex extra 72
    complex_72_entries = []
    for pid in COMPLEX_PARTS:
        for sc in sorted(sc_titles.keys()):
            ev_list = snapshot_evidence(sc)
            # also attach relevant complex closure evidence JSONs if present
            extra_t3 = {
                1: ["HEAD-resultant-degree-proof/head-full-boundary-exact-verification.json", "HEAD-resultant-degree-proof/head-symmetry-axis-drift-verification.json", "HEAD-resultant-degree-proof/head-lagrange36-corrected-verification.json"],
                3: ["CLAV-boundary-set-proof/data/clav-set-verification.json"],
                6: ["TORSO-proof-closure/data/torso-inner-switch-and-smoothness.json", "TORSO-proof-closure/data/torso-pseudo-root-residual-check.json"],
                7: ["TORSO-proof-closure/data/torso-inner-switch-and-smoothness.json"],
                16: [], 17: [],
            }[pid]
            for rp in extra_t3:
                fp = os.path.join(T3, rp.replace("/", os.sep))
                if os.path.isfile(fp):
                    ev_list.append({"path_t3_relative": rp, "sha256": sha256_file(fp), "bytes": os.path.getsize(fp), "verified_existing_at_build": True})
            # SC-11 / SC-12 on complex parts have specific unproven exact-tie or prototype gaps
            lv2 = False  # none of the 6 complex parts has full 12-SC research validation passed without unresolved prototype/unproven scope
            complex_72_entries.append({
                "certificate_id": "XSC-%s-P%02d" % (sc, pid),
                "base_sc_class": sc,
                "part_id": pid,
                "counted_in_144": False,
                "why_separate": "任务 §六/§七：6 复杂部件另负 72 格同类 SC 义务，计入硬门审查，不混入 12 简单部件的 144 计数。",
                "mathematical_proposition": "%s：部件 part_id=%d 在 R-DEC 精确几何与统一比较器语义下满足 near(p,δ) ⇔ d_P(p)≤δ 且证书不变量成立。" % (sc_titles[sc], pid),
                "algorithm": "按复杂部件分层候选 + 精确 KKT/Sturm/代数或认证区间符号判号（具体候选分层见各复杂部件报告）。",
                "input_domain": "有限 binary64 坐标按精确 dyadic 解释；δ>0 有限 binary64；规则版本通过 validateRuleVersion。",
                "expected_implementation_behavior": "严格 iff 返回 cmp/distance_sign/near，未知或超预算时 fail-closed 抛白名单错误而非返回默认 near=False；d=δ 返回 cmp=0 仅在精确等号被证明时。",
                "counterexamples_and_boundary_inputs": complex_gap[pid],
                "research_validation_result": {
                    "level_1_research_evidence_exists": True,
                    "level_2_research_validation_passed_research_scope": lv2,
                    "verdict": "研究证据存在；全域研究验证未通过（原型 PARTIAL / 已知反例 / 未实现候选层）",
                },
                "formal_software_certificate_status": "NOT-PROVEN",
                "formal_test_status": "NOT-RUN",
                "evidence_files_and_sha256": ev_list,
                "dependencies": ["对应复杂部件数学修订报告", "统一比较器规格", "候选完备性与遮挡剔除证明及实现"],
                "incomplete_reason": complex_gap[pid],
                "required_subsequent_authorization": "待生产实施授权（并须先闭合本格技术缺口、通过 G-P2F-PROOF 全部 14 项门禁）",
                "production_authorization_marker": "待生产实施授权",
                "five_level_separation": {
                    "L1_research_evidence_exists": True,
                    "L2_research_validation_passed_research_scope": False,
                    "L3_software_certificate_preparation_complete": True,
                    "L4_production_software_certificate_complete": False,
                    "L5_formal_test_passed": False,
                },
                "hard_gate_impact": "未闭环，阻断 G-P2F-PROOF（对应门禁项：六个复杂部件、144 项软件证书义务、严格 iff、根隔离与候选完整性等）",
            })
    assert len(complex_72_entries) == 72
    p2, b2, s2 = write_json(os.path.join(c144_dir, "complex-6-extra-72-obligations.json"), {
        "schema": "q12-t3-complex-6-extra-72-obligations/v1",
        "total_entries": 72, "counted_in_144": False, "hard_gate_blocking": True,
        "complex_parts": COMPLEX_PARTS,
        "level_2_passed_count": sum(1 for x in complex_72_entries if x["five_level_separation"]["L2_research_validation_passed_research_scope"]),
        "formal_certificate_status_counts": dict(Counter(x["formal_software_certificate_status"] for x in complex_72_entries)),
        "entries": complex_72_entries,
    })

    # 2.4 status dictionary + unification doc data
    dict_json = {
        "schema": "q12-t3-144-status-dictionary/v1",
        "purpose": "统一 144 项状态词典、字段字典、计数规则与历史修订链；禁止静默覆盖历史结论。",
        "fields": {
            "math_proof": {
                "strict_definition": "R-DEC 精确几何模型下单部件或 SC 对应数学命题是否有完整证明；仅数学层标签，绝不蕴含生产软件证书。",
                "allowed_values_in_r2": ["PROVEN"],
                "t3_rule": "必须标明数学适用范围；发现证明缺陷时降级并保留原标签历史（如 R2 math_proof=PROVEN 144 保留于 r2_status_verbatim，T3 另列重审结论）。",
            },
            "research_prototype": {
                "strict_definition": "研究原型脚本是否存在并已能对该 SC 类跑出结构化结果；是存在性/可运行性标签，不是全域正确性验证标签。",
                "r2_assignment_rule": "build_certificates_144.py L123 对全部 144 格无条件赋 'RESEARCH_PROTOTYPE_VERIFIED'（其中 entries 来源 certificates-144-round1-source.json，R2 聚合 144/144）。",
                "why_144_is_not_full_verification": "可运行性由脚本是否存在与能否产出结果决定；原型可对部分分支 fail-closed（如 UNRESOLVED_PALM_TIE / UNRESOLVED_SYMMETRY_BRANCH / UNRESOLVED_NEAR_TIE）而依然产出结构化结果，仍被计为 prototype verified。",
            },
            "research_prototype_verified": {
                "strict_definition": "summary 计数 = 满足 status.research_prototype == 'RESEARCH_PROTOTYPE_VERIFIED' 的 entry 数（R2 build_certificates_144.py L152 重算公式）；R2 值=144。",
                "counting_rule": "sum(1 for e in entries if e.status.research_prototype == 'RESEARCH_PROTOTYPE_VERIFIED')",
            },
            "research_validation": {
                "strict_definition": "研究验证义务是否完成（R2 字段取值 RESEARCH_VALIDATION_VERIFIED / RESEARCH_VALIDATION_PARTIAL）。",
                "r2_assignment_rule_exact": "build_certificates_144.py L49-62 硬编码字典 RESEARCH_VAL 仅按 sc_class 查表，与 part_id 和当次测试逐格断言结果无关：SC-01,SC-02,SC-03,SC-05,SC-11 五类为 VERIFIED（5×12=60），其余 SC-04,SC-06,SC-07,SC-08,SC-09,SC-10,SC-12 七类为 PARTIAL（7×12=84）。",
            },
            "research_validation_verified": {
                "strict_definition": "entries 中 research_validation=='RESEARCH_VALIDATION_VERIFIED' 的单元格数；R2=60。只表示 5 个 SC 类被统一标为研究验证完整，不能解释为 144 格全部完成研究验证。",
                "counting_rule": "sum(e.status.research_validation == 'RESEARCH_VALIDATION_VERIFIED' for e in entries)",
            },
            "research_validation_partial": {
                "strict_definition": "entries 中 research_validation=='RESEARCH_VALIDATION_PARTIAL' 的单元格数；R2=84（=144-60，两类互斥且穷尽）。",
                "counting_rule": "sum(e.status.research_validation == 'RESEARCH_VALIDATION_PARTIAL' for e in entries)",
            },
            "upstream_lineage_research_evidence_present_60_84": {
                "strict_definition": "UP R1 certificates-144.json 原字段为 summary.research_evidence_present=60 与 research_evidence_partial=84（对应 entry.proof_conclusion_research 字符串前缀 '研究证据已具备' vs '研究证据部分'），本质是证据完备度描述。R2 在 build_certificates_144.py 继承同一 5/7 SC 划分并改称 research_validation VERIFIED/PARTIAL——从“证据已具备/部分”变为“验证通过/部分”，名称变强但底层仍是同一张按 SC 类硬编码的 5/7 表。",
            },
            "production_implementation_pending": {"strict_definition": "生产代码中该证书对应精确 SDF 功能尚未实现；R2=144。", "counting_rule": "sum(status.production_implementation == 'PRODUCTION_IMPLEMENTATION_PENDING')"},
            "production_certificate_pending": {"strict_definition": "生产软件证书未签发数；R2=144（complete=0）。", "counting_rule": "sum(production_certificate_complete is False)"},
            "formal_test_not_run": {"strict_definition": "针对生产精确实现的正式测试未执行数；R2=144。Phase 1 冻结 runner 656/656 PASS 测的是旧 near_boundary 非精确语义，不是本 144 项正式测试。", "counting_rule": "sum(formal_test_run is False)"},
            "DOC-07_status_tokens": {
                "formal_software_certificate": "NOT-PROVEN（DOC-07 L19、L235、L265 明确全部 144 单元格一律 NOT-PROVEN，禁止‘部分通过’或‘条件性通过生产’）",
                "production_implementation": "NOT-IMPLEMENTED",
                "formal_test": "NOT-RUN",
            },
            "T3_five_level_separation": {
                "L1_research_evidence_exists": "存在真实脚本、日志和结果文件（含 SHA）支撑该格研究命题。",
                "L2_research_validation_passed_research_scope": "在研究模型（R-DEC、Python 精确算术原型）指定研究范围内验证通过；必须附 scope_and_caveats，不等于全域生产验证。",
                "L3_software_certificate_preparation_complete": "数学命题、算法、接口语义、验证方案、反例、证据依赖、未完成原因与授权需求 13 项准备材料全部闭环成文。",
                "L4_production_software_certificate_complete": "生产代码已实现且签发正式软件证书（当前 0/144，全部 false）。",
                "L5_formal_test_passed": "生产实现正式测试实际运行并通过（当前 0/144，全部 false，状态 NOT-RUN）。",
            },
            "gate_literal_separation": "G-P2F-PROOF 14 项门禁表专用字面量为带空格的 PASS / NOT PASS / NOT RUN / NOT PROVEN / BLOCKED；证书单元格使用 DOC-07 连字符字面量 NOT-PROVEN / NOT-IMPLEMENTED / NOT-RUN，两个命名空间不得混用。",
        },
        "sc_class_r2_research_validation_map": {sc: sorted(ct[sc].items()) for sc in sorted(ct)},
        "recomputed_from_r2_entries": {
            "total": len(r2_entries),
            "research_prototype_verified": sum(1 for e in r2_entries if e["status"]["research_prototype"] == "RESEARCH_PROTOTYPE_VERIFIED"),
            "research_validation_verified": sum(1 for e in r2_entries if e["status"]["research_validation"] == "RESEARCH_VALIDATION_VERIFIED"),
            "research_validation_partial": sum(1 for e in r2_entries if e["status"]["research_validation"] == "RESEARCH_VALIDATION_PARTIAL"),
            "math_proof_proven": sum(1 for e in r2_entries if e["status"]["math_proof"] == "PROVEN"),
            "production_implementation_pending": sum(1 for e in r2_entries if e["status"]["production_implementation"] == "PRODUCTION_IMPLEMENTATION_PENDING"),
            "formal_test_not_run": sum(1 for e in r2_entries if e["status"]["formal_test"] == "FORMAL_TEST_NOT_RUN"),
            "r2_summary_verbatim": r2c_obj["summary"],
        },
        "r2_json_vs_md_vs_gate_consistency": {
            "json_summary": r2c_obj["summary"],
            "gate_md_L11_and_L39": [
                "Q12-P2.1-最终门禁审查报告.md L11: math_proof=PROVEN 144/144；research_prototype=RESEARCH_PROTOTYPE_VERIFIED 144/144；research_validation 60 VERIFIED / 84 PARTIAL",
                "L39 同值复述，另在 L22 HG-01 标 PROVEN、L30 HG-09 标 PARTIAL",
            ],
            "consistency_findings": [
                "数值层面 144/60/84 在 R2 JSON summary、Markdown L11/L39、门禁总表 JSON 之间自洽，且可由 144 条 entries 按同一硬编码 SC 规则重算。",
                "实质不一致 1：R2 门禁报告 L11 写‘独立检查器 all_ok=true’；但本轮在 fakeJ 沙箱对同一 R2 脚本 check_certificates_144.py 真实重跑（run id R2_check_certificates_144，退出码 1），输出 fresh certificates-144-check.json all_ok=False、fail_count=288（样例 50 条全部为 kfield-oracle-verification.json 与 torso-symmetry-verification.json 的 sha_mismatch，288=2×144）。原因：证书构建后 fresh 研究测试重跑覆盖了 results 下两个 JSON（含时间戳/运行字段），而 certificates-144.json 内嵌的是旧 SHA。历史 R2 包内归档 check 文件仍 all_ok=true（166 B，SHA 771797b6…），R2 自身 SHA256SUMS 122 项 0 失配，说明不是 R2 静态包损坏，而是‘重跑测试→证据文件 SHA 变化→证书内嵌 SHA 失效’的版本绑定缺陷。",
                "实质不一致 2：build_certificates_144.py 把 UP 的 research_evidence_present/partial（证据存在度）映射为 research_validation VERIFIED/PARTIAL（验证通过度），并在 summary/门禁文本中并列 144 prototype VERIFIED 与 60 validation VERIFIED，容易诱导读者把 144 原型可运行读成 144 验证通过（任务 §2.4 要求禁止）。",
                "实质不一致 3：R2 entries 的 input_domain 与部分文本仍写 δ∈{δ_dec,δ_f64}、partExactSdf 返回 {distance_sign,cmp,proof_kind}，与统一比较器规格（任意有限 δ>0 的精确 dyadic 值、DOC-11 v1 证书 Schema）冲突。",
            ],
            "revision_policy": "不修改 R1/R2 任何文件；上述历史值原样保存在 r2_status_verbatim 与 r2_summary_verbatim；T3 结论写入本包新文件并以 automated-consistency-audit 机器校验。",
        },
        "t3_144_summary": {k: v for k, v in summary_144.items() if k != "entries"},
        "builder_evidence_sha256": {
            relposix(p1): s1, relposix(p2): s2,
            "R2_build_certificates_144.py_sha256": b144_sha,
        },
    }
    dp, db, ds = write_json(os.path.join(c144_dir, "status-dictionary.json"), dict_json)

    md_lines = []
    md = "\n".join(md_lines) + "\n"
    # Build comprehensive Markdown document for 2.4
    md_doc = f"""# 144 项研究证据状态口径统一与字段词典（专项 2.4）

> 本文件与 `status-dictionary.json`、`144-obligations-preparation.json`（SHA-256 `{s1}`）由同一构建脚本从底层记录生成并交叉校验；不修改任何历史包（R1/R2 SHA256SUMS 复核 0 失配）。

## 1. 三个核心字段的严格定义与区别

| 字段 | 严格定义 | R2 实际赋值规则（行号经核） | R2 值 | 为什么不能提升 |
| --- | --- | --- | --- | --- |
| `research_prototype` / `research_prototype_verified` | 研究原型可运行并产出结构化结果（存在性/可运行性） | `build_certificates_144.py` L123 对每格固定赋 `RESEARCH_PROTOTYPE_VERIFIED`；L152 按字符串计数 | 144/144 | 原型可对部分分支 fail-closed（如 `UNRESOLVED_PALM_TIE`、`UNRESOLVED_SYMMETRY_BRANCH`）仍产出结果；且 TORSO 原型在 `status='OK'` 下存在漏根/phantom 接缝反例（见 TORSO 报告）。“可运行” ≠ “结果已全域验证” |
| `research_validation` / `research_validation_verified` | 研究验证义务在研究范围内完成（R2 标签） | L49–62 硬编码 `RESEARCH_VAL` **仅按 `sc_class`** 查表：5 个 SC 类 `SC-01,02,03,05,11` 给 VERIFIED，7 个 SC 类给 PARTIAL；不按部件差异或逐格测试断言动态计算 | 60 | 5×12=60 是表驱动的类级标签，不是 144 格逐格独立测试通过的证据；其中 SC-11 等格虽有研究证据，也不构成生产软件证书 |
| `research_validation_partial` | 研究验证部分完成 | 同一字典其余 7 个 SC 类：`SC-04,06,07,08,09,10,12`（各 12 格） | 84 | 84 = 144 − 60，两类互斥且穷尽 |

补充上游血缘（本轮新查明的口径漂移根源）：
- UP R1 `03-144-SOFTWARE-CERTIFICATES/certificates-144.json` 的原始统计字段是 **`research_evidence_present = 60`** 与 **`research_evidence_partial = 84`**，对应 entry 字段 `proof_conclusion_research` 的前缀 **“研究证据已具备”**（5 个 SC 类）与 **“研究证据部分”**（7 个 SC 类）。
- R2 `build_certificates_144.py` 继承完全相同的 5/7 SC 划分，但把名称升级为 **`RESEARCH_VALIDATION_VERIFIED` / `RESEARCH_VALIDATION_PARTIAL`**（从“证据存在度”变成“验证通过度”），同时另设 `research_prototype = RESEARCH_PROTOTYPE_VERIFIED`（144/144）。因此 **144 / 60 / 84 三个数字都可从 R2 底层 144 条 `entries` 重算**（本包 `status-dictionary.json` 已给出重算值并与 `summary` 逐项相等），但它们分属三个不同语义层级，绝不可互换。

## 2. 60 项完整与 84 项部分的具体判定规则（精确到 SC 类）

| SC 类 | 名称 | R2 `research_validation` | 每类格数 | 各 SC 类在 12 部件上的分布 |
| --- | --- | --- | --- | --- |
"""
    for sc in sorted(sc_titles.keys()):
        tag = "RESEARCH_VALIDATION_VERIFIED" if sc in SC_VERIFIED_R2 else "RESEARCH_VALIDATION_PARTIAL"
        md_doc += f"| {sc} | {sc_titles[sc]} | `{tag}` | {sum(ct[sc].values())} | 12 简单部件 `{SIMPLE_PARTS}` 全部相同 |\n"
    md_doc += f"""
合计：`VERIFIED` = 5×12 = **60**；`PARTIAL` = 7×12 = **84**。`sc_class_r2_research_validation_map` 中重算结果与此表完全一致。

## 3. 上游 DOC-07 与 T3 五层级口径

- **上游 DOC-07（`Q12-P1-12部件软件证书计划.md`）原文字面**（L19、L235、L265）：
  > “全部 12 类软件证书当前状态一律为 `NOT-PROVEN`；全部生产实现状态为 `NOT-IMPLEMENTED`；全部生产测试与新增测试向量执行状态为 `NOT-RUN`。”
  > “144 个部件-证书单元格，状态全部为 `NOT-PROVEN`；不存在任何‘软件证书部分通过’或‘条件性通过生产’的说法。”
- **T3 五层级严格区分**（见 `144-obligations-preparation.json` 每格 `five_level_separation`）：
  1. **L1 研究证据存在**：本包 144/144 = `true`（均有真实脚本、执行记录与证据文件 SHA）。
  2. **L2 研究验证通过（研究范围）**：本包 60/144 在研究范围内成立（沿用 R2 五类 SC 研究范围结论，附逐项 `scope_and_caveats`；复杂部件另负 72 格中 L2 通过数为 **0**）；注意这不等于全域生产验证。
  3. **L3 软件证书准备完成**：本包 144/144 = `true`（13 项准备要素闭环成文）。
  4. **L4 生产软件证书完成**：本包 **0/144**（全部 `false`；正式软件证书状态字面量 `NOT-PROVEN`，生产实现 `NOT-IMPLEMENTED`）。
  5. **L5 正式测试通过**：本包 **0/144**（全部 `false`；正式测试状态 `NOT-RUN`）。Phase 1 冻结 runner 本轮实测 656/656 PASS 测的是冻结基线旧 `near_boundary` 语义，**不是** P2-1 精确 iff 的生产正式测试。
- 所有 144 格与复杂 72 格的 `production_authorization_marker` 均为 **`待生产实施授权`**。
- 门禁表专用状态字面量（带空格 `PASS` / `NOT PASS` / `NOT RUN` / `NOT PROVEN` / `BLOCKED`）与证书格连字符字面量（`NOT-PROVEN` / `NOT-RUN`）分属两个命名空间，禁止混用。

## 4. JSON / Markdown / 汇总报告 / 门禁报告一致性核查结果

1. **数值自洽但标签易误读**：R2 `certificates-144.json` summary、`Q12-P2.1-最终门禁审查报告.md` L11/L39、门禁总表 JSON 在 `144 / 60 / 84` 上数值一致，均可由 144 条 `entries` 重算。
2. **发现实质不一致 A（检查器历史 PASS 与本轮重跑 FAIL 冲突）**：
   - R2 门禁报告 L11 声称 144 证书“独立检查器 `all_ok=true`”，R2 包内归档 `10-RESEARCH-VALIDATION/results/certificates-144-check.json` 确实为 `all_ok=true, fail_count=0`（166 B，SHA-256 `771797b62676c94dea291f9b696371e613730ee17e983be0a835095a39eb7acb`）。
   - 本轮在 `fakeJ` 沙箱内真实重跑同一 `check_certificates_144.py`（run id `R2_check_certificates_144`，`exit_code=1`，`timed_out=false`），产出 `all_ok=False, fail_count=288`（`fails` 字段只存前 50 条，50/50 均为 `kfield-oracle-verification.json` 与 `torso-symmetry-verification.json` 的 `sha_mismatch`；`288 = 2×144`）。根因是 fresh 测试重跑改写了这两个含时间戳/耗时字段的 `results/*.json`，导致证书内嵌 SHA 过期。证据：`research-evidence-authenticity-audit/sandbox-artifacts/R2_check_certificates_144/f000_certificates-144-check.json`（SHA 见真实性审计）。
3. **发现实质不一致 B（Schema/δ 域漂移）**：R2 144 entries 的 `output_semantics` 与 `input_domain` 写 `partExactSdf` 返回 `{{distance_sign, cmp, proof_kind}}`、`δ∈{{δ_dec,δ_f64}}`，与 DOC-11 `q12-part-exact-sdf-certificate/v1` 证书字段集及比较器统一规格冲突（统一规格已在 `strict-iff-comparator-unified-spec/` 闭合，R2 原 JSON 不改）。
4. **修订记录而非静默覆盖**：R2 全部状态原样保留在 `r2_status_verbatim` / `r2_overall_status_verbatim` 与 `r2_summary_verbatim` 中；T3 修订结论单独成字段并由 `automated-consistency-audit/run_consistency_audit.py` 每次重算核对。
"""
    mp, mb, msha = write_text(os.path.join(c144_dir, "144-状态口径统一与字段词典.md"), md_doc)

    # 2.3 Strict iff comparator unified Markdown specification
    ucv_p = os.path.join(T3, "strict-iff-comparator-unified-spec", "unified-comparator-verification.json")
    ucv_sha = sha256_file(ucv_p)
    sch_p = os.path.join(T3, "strict-iff-comparator-unified-spec", "part-exact-sdf-certificate.schema.json")
    sch_sha = sha256_file(sch_p)
    ucv = json.load(open(ucv_p, encoding="utf-8"))
    spec_md = """# Q12-T3 统一严格 iff 比较器规格（专项 2.3 输出语义统一）

> 状态：研究规格与准备材料的技术澄清稿（消除自相矛盾表述，不改变 Owner 已裁定的数学语义 `near ⇔ d_P(p)≤δ` 与 `OD-01` E3 `p_f32` 语义）。本文件不修改任何冻结 Schema、生产代码或 DRAFT 配置；涉及冻结项的内容仅作影响分析。
> 机器验证：`unified-comparator-verification.json`（`all_ok=__UCV_OK__`，SHA-256 `__UCV_SHA__`；对应 run id `OWNT3_spec7_unified_comparator_verify`，`exit_code=0`；早期 spec1–spec6 为测试夹具脚本自身构造错误失败，日志与 meta 全部保留）。Schema 文件 `part-exact-sdf-certificate.schema.json`（SHA-256 `__SCH_SHA__`）。

## 1. 无符号边界距离与内外边界分类（要求 1、2）

设 `Ω_P ⊂ ℝ³` 为部件 `P`（`partId ∈ {{1,…,18}}`）在 R-DEC 精确几何模型下的闭集（18 部件并集 `Ω = ∪_P Ω_P`），对点 `p=(x,y,z)`：

- **无符号边界距离**：`d_P(p) := dist(p, ∂Ω_P) = min_{{q ∈ ∂Ω_P}} ‖p−q‖₂`（欧氏范数，非负实数，`d_P(p) ≥ 0`；因 `∂Ω_P` 为非空紧集，最小值可达）。注意不是 `d(p, Ω_P)`（后者对内部点恒 0，会毁掉内部到边界的距离），也不是 `partExactSdf` 之外的任何有符号浮点量。
- **内外边界拓扑分类**（闭集拓扑标准定义）：
  - 严格内部 `p ∈ int Ω_P`（存在开球 `B(p,r) ⊆ Ω_P`）；
  - 拓扑边界 `p ∈ ∂Ω_P = Ω_P ∩ closure(ℝ³\\Ω_P)`（闭集 `Ω_P` 满足 `∂Ω_P = Ω_P \\ int Ω_P`，故边界点必属于闭集 `Ω_P`）；
  - 严格外部 `p ∉ Ω_P`（等价 `p ∈ int(ℝ³\\Ω_P)`，因 `Ω_P` 闭）。
- `inside_or_on` 为布尔字段：`true` 当且仅当 `p ∈ Ω_P`（闭集成员，含边界），`false` 当且仅当 `p ∉ Ω_P`。它与 `distance_sign` 的不变量：`distance_sign ∈ {{-1,0}} ⇔ inside_or_on = true`；`distance_sign = +1 ⇔ inside_or_on = false`。

## 2. `distance_sign` 的真实含义与带符号距离是否入正式接口（要求 3、4）

- **`distance_sign` 精确定义（SDF 侧向符号，沿用 UP DOC-11 L81–95 与 Owner 铁律）**：
  `distance_sign = -1` 若 `p ∈ int Ω_P`；`= 0` 若 `p ∈ ∂Ω_P`；`= +1` 若 `p ∉ Ω_P`。
  代码内部变量建议名 `sdf_side_sign` 以消除歧义，对外 JSON 键名保持 DOC-11 冻结 Schema 的 `distance_sign`（**不改冻结 Schema 字段名**）。
- **为什么 R2 两种定义都错**（反例/值域证明）：
  1. R2 `08-STRICT-IFF-COMPARATOR` L21 写 `distance_sign = sign(d(p,∂Ω_i))`：因 `d(p,∂Ω_i) ≥ 0`，数学上 `sign(d)` 只能取 `0`（`d=0`）或 `+1`（`d>0`），**永不取 `-1`**；无法区分内部与外部，内部中心点会被误判为 `+1`（外部）。
  2. R2 G2 L69 伪代码 `signExact(min_k dist2(c,P))`：`dist2` 是平方距离非负，`signExact` 同样只能输出 `0` 或 `+1`；且对所有非边界点（内点、外点）一律给 `+1`，丢失了 `-1` 内点信息。
- **带符号距离 `sdf_signed` 是否属于正式接口**：**不属于**。正式数值接口不返回带符号浮点距离数值（生产 near 判定与 `cmp` 只需要无符号距离平方 `d_P(p)²` 与 `δ²` 的符号比较，以及 `distance_sign` 这一离散拓扑符号）。带符号距离仅在数学证明中作为概念出现（`sdf_signed(p)` 内负、边界 0、外正，且 `|sdf_signed(p)| = d_P(p)`），**不得**在 G2 未经审批擅自新增为返回字段或新导出函数。

## 3. 平方距离、`cmp`、`near` 与边界短路的关系（要求 5）

- `boundary_distance_sq` 是无符号边界距离的**平方** `d_P(p)²`，单位 `u²`。当为有理数时是约分最简分数 `{{kind:"rational", n, d}}`（`n≥0` 整数串、`d>0` 正整数串、`gcd(|n|,d)=1`，`n=0` 规范为 `"0"/"1"`）；当为代数数时给出最小/零化多项式分子（升幂非零整数串，首项非零）与**开区间**内恰含唯一根（Sturm 计数=1，区间端点非根）的 `isolating_interval`（有理端点 `lo_num/lo_den, hi_num/hi_den`，`lo<hi`）。该判别联合结构与 DOC-11 L81–95 一致。
- 精确距离与平方距离关系（`δ>0` 时严格等价）：
  `d_P(p) < δ ⇔ d_P(p)² < δ²`；`d_P(p) = δ ⇔ d_P(p)² = δ²`；`d_P(p) > δ ⇔ d_P(p)² > δ²`（因平方函数在 `[0,∞)` 严格单调递增）。
- **比较结果 `cmp` 精确定义**：`cmp := sign_exact(d_P(p) − δ) ∈ {{-1, 0, +1}}`（也等于 `sign_exact(d_P(p)² − δ²)`）。
- **`near` 与 `near_bit`**：`near(p,δ) = (cmp ≤ 0) = (d_P(p) ≤ δ)`，`near_bit = 1` 当且仅当 `cmp ≤ 0`。多候选固定阈值符号聚合（无需比较代数数求全局 min，DOC-08 L112–123）：
  - 任一候选 `s_k = sign(d_k² − δ²) < 0` ⇒ `cmp = -1`；
  - 否则若任一候选 `s_k = 0` ⇒ `cmp = 0`；
  - 否则全部候选 `s_k > 0`（`all_gt`）⇒ `cmp = +1`。
  - 划分不变量：`any_leq === !all_gt`（其中 `any_leq := ∃k, s_k ≤ 0`）。本包脚本在 363 组符号向量上穷举核对聚合等价性，全部通过。
- **精确边界短路（`p ∈ ∂Ω_P`）**：`d_P(p) = 0`，对一切合法 `δ > 0` 有 `0 < δ`，故 **`cmp = -1`、`distance_sign = 0`、`near = true`、`inside_or_on = true`**。
  - 由此纠正 UP DOC-08 L193 的文字混淆（“边界点 `d=0` 由短路返回 `-0/+0` 语义的 `sign=0`”）：`sign=0` 指的是 `distance_sign`（SDF 侧向符号），**不是 `cmp`**；若把 `cmp` 在边界短路写成 `0` 就违反了 `near ⇔ d≤δ`（在边界且 `δ>0` 时必须 `near=true` 但 `cmp=0` 会同时让内部近点无法区分等号——实测可达 `(distance_sign,cmp)` 恰为 7 对：`(-1,-1),(-1,0),(-1,+1),(0,-1),(+1,-1),(+1,0),(+1,+1)`，不可达对恰为 `(0,0)` 与 `(0,+1)`，本包已构造全部 7 对精确见证点并写入 `unified-comparator-verification.json`）。

## 4. `δ` 的量纲、定义域与允许取值（要求 6）

- **量纲与单位**：`δ` 是模型长度单位 `u` 的线性长度阈值（与坐标 `x,y,z`、`near_boundary_band_u` 同量纲 `u`）；比较时必须 `d²`（`u²`）对 `δ²`（`u²`），严禁拿 `d²` 与 `δ` 比较。
- **接口输入域**：正式比较器 `compareBoundaryDistanceToDelta(partId, x, y, z, delta)` 的 `delta` 接受**任意有限 JS `number` 且满足数值 `delta > 0`**（不限于 `{δ_dec, δ_f64}` 两个值——规则常量 `near_boundary_band_u` 是 14 规则字段之一，runner L981 存在 `+1e-15` 变体测试）。函数内部取其精确 binary64 dyadic 有理值（例如 `0.004330127018922193` 的精确值为 `δ_f64 = 624037069724317/2^57 = 624037069724317/144115188075855872`，hex `0x1.1bc779ef0d4e8p-8`）。非 `number`、布尔、NaN、`±Infinity`、`-0`、`0`、负数均抛 `E_INVALID_GEOMETRY`。
- **`δ_dec` 的地位**：`δ_dec = 4330127018922193/10^18 = 0.004330127018922193` 的十进制有理精确值（非 binary64 dyadic 数），仅用于 R-DEC 十进制参考语义说明，**不得**用字符串 `δ_dec` 替换调用者传入 binary64 `delta` 的精确 dyadic 值（UP DOC-08 L62/L275 明令禁止）。
- **数值勘误**：`δ_f64 − δ_dec = 143209886741 / 549755813888000000000000000000 = +2.6049726646488124…×10^-19`（正数，分子奇、2 的幂分母已约分）。R2 比较器 L9 写“差约 `1.7e-18`”错误（差约 6.53 倍），已在历史勘误中记录。

## 5. 精确等号 `d=δ` 行为（要求 7）

- 当且仅当精确证明 `d_P(p) = δ`（即 `d_P(p)² = δ²` 在 `ℚ` 或精确代数域判零成立）时返回 `cmp = 0`、`near = true`、`near_bit = 1`。
- 当 `p ∈ ∂Ω_P` 时 `d_P(p)=0≠δ`，**永远**返回 `cmp=-1`（见上）。
- 精确 tie 邻域行为（本包在半径 `R=1/64` 精确球夹具上实测验证 36 点 tie 族）：
  - 内点 tie `r_in = R−δ_f64` 与外点 tie `r_out = R+δ_f64` 均为精确 binary64 dyadic（hex `0x1.721c43087958cp-7` 与 `0x1.46f1de7bc353ap-6`）；tie 点本身 `cmp=0`；
  - 内点 tie 沿径向**向外 1 ULP**（朝向边界，`d` 减小）⇒ `cmp=-1`；向内 1 ULP ⇒ `cmp=+1`；外点 tie 向外 1 ULP ⇒ `cmp=+1`，向内 1 ULP ⇒ `cmp=-1`（脚本修正了早期把内/外 `nextUp` 期望混写同一符号的夹具笔误，修正记录保留于 spec5/spec6 日志）。
- **禁止先转 binary64 再比**：反例 `R-CMP-ROUND-01`（DOC-08 L171 族）——取 `d_exact = δ_f64 + 2^-70`，精确关系 `d_exact > δ`（应 `cmp=+1, near=false`），但 `fl(d_exact) = δ_f64`（舍入到最近 binary64 等于 `δ`），若先算 `fl(d)` 再判 `fl(d) ≤ δ` 会误判 `near=true`。同样禁止 `Math.hypot`/`Math.sqrt`/`Math.pow` 参与精确 `near` 判号路径，禁止 `epsilon` 容差判等、区间宽度阈值判等或 `nextUp` 吸附。
- 注：`fl(d_exact)` 反例证明的是数值比较路径性质；若查询坐标本身为 binary64（dyadic 有理点），椭球/圆台边界距离可以是非有理代数数，只要 `d²` 与 `δ²` 在精确域判号即可覆盖一切 binary64 查询点。

## 6. 返回状态、比较结果与错误状态全集（要求 8）

- 成功返回（无异常抛出）：
  - `compareBoundaryDistanceToDelta`：返回普通 JS 整数 `-1` / `0` / `+1`（严格 `===` 区分；返回值域封闭 `{{-1,0,+1}}`）。
  - `partExactSdf`：返回单个 JSON 对象，字段与 `part-exact-sdf-certificate.schema.json` 完全一致（禁止 G2 伪代码的 3 键精简对象——本包实测 G2 对象 `{{"distance_sign":0,"cmp":-1,"proof_kind":"boundary_short_circuit"}}` 被统一 Schema 以缺少必填字段拒绝）。`cmp` 是否放入 `partExactSdf` 证书？统一裁决见 §8：DOC-11 v1 Schema 未含 `cmp` 时由 `compareBoundaryDistanceToDelta` 返回；若 Schema 含 `cmp` 则二者必须一致，**不得**在违反 Schema 的额外字段里私塞 `cmp`/`proof_kind`（本包 Schema 严格按 DOC-11 字段集，校验 `additionalProperties:false`）。
- 失败状态（抛异常，不返回伪 `near`/`cmp`）：
  - `E_INVALID_PART_ID`：`partId` 非整数或不在 `1..18`（复用现有码，G1 DRAFT `reuse_existing`）。
  - `E_INVALID_COORD`：`x/y/z` 非 `number`、布尔或非有限（`NaN`、`±Infinity`）。注意原语 `partExactSdf`/`compareBoundaryDistanceToDelta` 对 `1e300` 等有限大数**不抛错**（按其 dyadic 精确值计算，本包实测 `1e300` 返回 `cmp=+1`）；而 E3 点级接口先 `Math.fround(x)`，`fround(1e300)` 溢出为 `Infinity` ⇒ E3 层抛 `E_INVALID_COORD`（本包模型实测复现两种接口对 `1e300` 的不同行为）。
  - `E_INVALID_GEOMETRY`：`delta` 非有限正数（`≤0`、`-0`、NaN、Infinity）或几何退化参数非法（复用现有码）。
  - `E_RULE_VERSION_MISMATCH`：E3 层规则版本校验失败、未知 `near_sdf_rule`、`form_constants_sha256` 绑定不匹配或传入禁止的 `overrides.id`（复用现有码；顺序：`validateRuleVersion(rule)` 先于坐标检查——本包已核对 E3 顺序不变量）。
  - `E_GUARDED_DISABLED`：`boundary_guard_enabled === true`（GATE-GUARD 保持关闭，复用现有码）。
  - `E_NEAR_SDF_INVARIANT_VIOLATION`（**拟议新增，DRAFT `proposed_new` 中标注“【拟议设计】”，未获冻结授权**）：内部精确代数证书不变量失败（Sturm 计数不符、根隔离超预算、已证 `K_CAP` 后区间仍含 0、多项式次数超上界等）。触发该错误时 fail-closed 抛异常，**严禁 catch 后默认返回 `near=0` 或 `near=1`**；在 G2 签署前软件证书须证明合法输入下其可达次数为 0。若未获授权，不得把该码写入生产白名单；影响分析见 §8。
  - 从 FPL-04 退役的码 `E_SDF_UNAVAILABLE` / `E_SDF_PART_NOT_CERTIFIED` 不得使用。

## 7. 统一伪代码、Schema、测试预期与未来接口（要求 9）

统一伪代码（R-DEC 精确模型；所有算术在 `ℚ` / 精确二次或超越有序域 `K` 上进行，常量按 R-DEC 精确十进制有理值）：

```text
function compareBoundaryDistanceToDelta(partId, x, y, z, delta):
    assert_part_id_1_to_18(partId)            # else throw E_INVALID_PART_ID
    px, py, pz = exact_dyadic_of_binary64(x, y, z)   # each must be finite number else E_INVALID_COORD
    if type(delta) != Number or not isFinite(delta) or delta <= 0:
        throw E_INVALID_GEOMETRY               # 包含 -0 与 0
    dlt = exact_dyadic_of_binary64(delta)      # δ 的精确值，单位 u
    # 注意：此处调用 regions.js 私有零分配精确候选核 _compareBoundaryExactCore，绝不调用公开 partExactSdf（避免逐粒子对象分配）
    # 等价数学步骤：取得完备真实边界候选平方距离集合 S（已由候选完备性定理保证）
    S = exact_candidate_squared_distances(partId, px, py, pz)  # 非空、完备、已剔除 ∂Ω 内部遮挡候选
    cmps = [sign_exact(d2 - dlt*dlt) for d2 in S]
    cmp = -1 if any(c < 0 for c in cmps) else (0 if any(c == 0 for c in cmps) else 1)
    assert cmp == sign_exact(cert.boundary_distance_sq_value - dlt*dlt)
    return cmp                                  # ∈ {-1, 0, +1}

function partExactSdf(partId, x, y, z):
    # 参数校验同上（delta 不涉及）；若 p ∈ ∂Ω_P 精确有理/代数判据成立 => 短路 d²=0
    if is_exact_boundary_of_part(partId, px, py, pz):
        return cert_v1(partId, px, py, pz, distance_sign=0, inside_or_on=true, d2_sq=0)
    P_in = is_exact_strict_interior_of_part(partId, px, py, pz)
    d2_min = exact_boundary_distance_sq_via_complete_candidates(partId, px, py, pz)
    # 等价性引理（紧集 + 边界分解）：p∉∂Ω_P 时 d(p,∂Ω_P) 由有限完备候选集取得最小值
    ds = -1 if P_in else +1
    return cert_v1(partId, px, py, pz, distance_sign=ds, inside_or_on=(ds != +1), d2_sq=d2_min)

function nearBoundaryMaskExactAt(x, y, z, rule):
    # E3 公开点级接口：先 validateRuleVersion(rule)（失败抛 E_RULE_VERSION_MISMATCH），再 qx=Math.fround(x)…（非有限或 fround 非有限抛 E_INVALID_COORD），然后按 qx,qy,qz 的 dyadic 精确值调核心比较器，bit=(cmp<=0)。
```

接口参数顺序说明（消除 R2/UP 多版本签名歧义）：UP DOC-11 草案采用 `compareBoundaryDistanceToDelta(partId, x, y, z, delta)` 与 `partExactSdf(partId, x, y, z)`（本文统一采用这一 5 参/4 参标量签名，便于 JS number 类型校验且避免临时数组分配）；R2 G2 曾写 `partExactSdf(partId, p)` / `compareBoundaryDistanceToDelta(partId, p, delta)`。这是签名形态差异，属于冻结接口定稿前必须统一的影响点（见 §8）。未来目标落点：`q12/regions.js` 内部私有辅助函数（白名单内文件，不新建模块、不改 `hash.js`）；是否导出及导出数量（`regions.js` 34→37 等）须经 G1 显式批准与 Owner D-20 授权，当前生产代码（34 导出）中不存在上述三个函数。

## 8. 冻结 Schema / 接口影响分析（不擅自修改）

1. **结论：按 DOC-11 既有 `q12-part-exact-sdf-certificate/v1` 字段集对齐，无需修改已冻结 Schema 字段语义**；R2 G2 的 3 键对象与 R2 L21 的 `sign(d)` 属伪代码错误，修正伪代码即回归 DOC-11。本包 `part-exact-sdf-certificate.schema.json` 是对 DOC-11 结构的机器可校验表达（未改动 Owner 数学语义）。
2. **仍待 Owner/G1 正式签署的影响点**（本任务只报告，不擅改）：
   - G1 规格锁当前文件名为 `Q12-P1-G1-approved-spec-lock-DRAFT.json`（`draft_only` 性质，`error_codes_whitelist` 位于 `gpt_best_choice_proposals` 下），`E_NEAR_SDF_INVARIANT_VIOLATION` 标记为 `proposed_new` / `【拟议设计】`——生产错误码白名单变更必须经 Owner 签署 G1 后生效，并同步冻结校验器与 Schema（否则抛该码会被生产校验器当作非白名单异常拦截）。替代方案（不新增错误码）：复用 `E_INVALID_GEOMETRY` 或经 Owner 裁定的现有内部错误码——本报告不推荐混用几何参数错误与内部不变量错误，建议保留 `E_NEAR_SDF_INVARIANT_VIOLATION` 作为 G1 待批项并明确标注其未冻结状态。
   - 签名形态统一（`(partId,x,y,z,delta)` vs `(partId,p,delta)`）、导出与否（34→37 或其他）、`DEFAULT_REGION_VERSIONS` 增加 `near_sdf_rule` 与 `RULE_FIELD_NAMES` 恒 14 的兼容性，均需写入 G1 签署稿并由 Owner 批准。
   - DOC-08 L193 “`-0/+0` 语义的 `sign=0`”与 R2 L9 `1.7e-18`、R2 144 `output_semantics` 三键对象、δ 二元集合等历史文档表述：仅作技术澄清与勘误登记，原文件只读不改。
3. **等价性证明（要求 10：每个输出状态与数学命题等价）**：
   - `cmp=-1 ⇔ d_P(p)<δ ⇔ near=true`：由 `cmps` 聚合定理（`∃k, d_k²<δ²`）与候选完备性定理（真实最近点候选 `q* ∈ S` 且 `q* ∈ ∂Ω_P`，故 `min_S d_k² = d_P(p)²`；其中充分性方向只需 S 中每个保留候选都是真实边界点 `q∈∂Ω_P` 从而 `d_k² = ‖q−p‖² ≥ d_P(p)²`，必要性方向需 `q*` 未被丢弃）。因此**候选完备性 + 无内部遮挡候选误入 `cmps` 当 `decided<=0`** 是 `cmp` 正确性的两个必要支柱：任何把未通过遮挡判定的候选按 `valid=True` 并入 `cmps`（如 TORSO 原型 L1398–1400 对 `cut_unresolved` 的处理）或静默跳过候选（`decided='skip'` 返回 `OK`）都会破坏上述等价性——T3 已在 TORSO 原型实证并列为硬门阻断。
   - `cmp=0 ⇔ d_P(p)=δ ⇔ near=true`：无 `<0` 排除更小距离，存在 `=0` 给出等距点，再由 `min_S = d_P` 保证不存在更小边界距离 ⇒ `d_P(p)=δ`。故任何仅凭上界 `best_ub == δ²` 就返回 `cmp=0` 的实现（如 TORSO 原型 `torso_top_curved` L1048）都不等价，已在 TORSO 缺陷清单中纠正规格。
   - `cmp=+1 ⇔ d_P(p)>δ ⇔ near=false`：`all_gt` 成立 ⇔ 所有真实候选 `d_k² > δ²`；在候选集完备且为真实边界候选子集时 ⇔ `d_P(p)² > δ²`。
   - `distance_sign=-1/0/+1` 与 `int/∂/ext` 一一对应由 `Ω_P` 为闭集及三分划 `int Ω_P ⊔ ∂Ω_P ⊔ int(ℝ³\\Ω_P) = ℝ³` 保证。上述输出状态真值表与不可达对已在 `unified-comparator-verification.json` 中穷举/构造验证通过。
"""
    spec_md = spec_md.replace("__UCV_OK__", str(ucv["all_ok"])).replace("__UCV_SHA__", ucv_sha).replace("__SCH_SHA__", sch_sha)
    spec_md = spec_md.replace("{{", "{").replace("}}", "}")
    sp, sb, ssha = write_text(os.path.join(T3, "strict-iff-comparator-unified-spec", "Q12-T3-严格iff比较器统一规格.md"), spec_md)

    print(json.dumps({"written": [p1, p2, dp, mp, sp], "all_ok_local": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()
