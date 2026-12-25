# -*- coding: utf-8 -*-
"""Build T3 mathematical-to-software semantic mapping (7 stages, 12 review points, 11 fields per interface).

Pure offline research deliverable builder. Reads production/upstream files read-only to compute SHA-256 anchors.
Writes ONLY inside T3/mathematical-to-software-semantic-mapping/.
"""
import os, json, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
MAP_DIR = os.path.dirname(HERE)
T3 = os.path.dirname(MAP_DIR)
S151 = os.path.dirname(T3)
J = os.path.dirname(os.path.dirname(os.path.dirname(S151)))

REF = {}


def _reg(key, abs_path, anchor=""):
    if not os.path.isfile(abs_path):
        raise FileNotFoundError("missing evidence file: " + abs_path)
    h = hashlib.sha256()
    with open(abs_path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    rel_j = os.path.relpath(abs_path, J).replace("\\", "/")
    rel_t3 = os.path.relpath(abs_path, T3).replace("\\", "/") if abs_path.startswith(T3 + os.sep) else None
    REF[key] = {
        "path_from_jarvis_root": rel_j,
        "path_from_T3_root": rel_t3,
        "sha256": h.hexdigest(),
        "bytes": os.path.getsize(abs_path),
        "anchor_note": anchor,
    }
    return key


def rj(key, rel_j, anchor=""):
    return _reg(key, os.path.join(J, rel_j.replace("/", os.sep)), anchor)


def rt(key, rel_t3, anchor=""):
    return _reg(key, os.path.join(T3, rel_t3.replace("/", os.sep)), anchor)


# --- Production source anchors (read-only; SHA must match frozen baseline) ---
rj("SRC_ruleVersion", "q12/ruleVersion.js", "冻结 SHA 8e32cc76…；L162-167 RULE_FIELD_NAMES=14；L186-217 validateRuleVersion；L223-253 buildRuleVersion")
rj("SRC_regions", "q12/regions.js", "冻结 SHA 655421d7…；34 导出；L249 regionContains；L284 bodyMaskAt；L439 sphereSdf；L444 nearBoundaryDiagnostic")
rj("SRC_denseGrid", "q12/denseGrid.js", "冻结 SHA 10588c92…；L279-308 私有近似诊断；L318 attributeDense；L356-363 域外 continue；L391 当前近似 near")
rj("SRC_hash", "q12/hash.js", "冻结 SHA 8e5d1365…；永不修改")
rj("SRC_runner", "tests/q12/run_phase1_tests.mjs", "冻结 SHA e25b9d42…；G5 才允许改；不硬编码 expected")
rj("SRC_abstract_humanoid", "jarvis/ui/shapes/abstract_humanoid.js", "SHA 144ab6df…4092；32,060 B；源码几何常量基准")

# --- Upstream spec & G1 DRAFT anchors ---
UP = "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/"
rj("DOC07", UP + "Q12-P1-12部件软件证书计划.md", "SC-01..SC-12 义务定义；L19/L62/L76 全 NOT-PROVEN / NOT-IMPLEMENTED / NOT-RUN")
rj("DOC08", UP + "Q12-P1-严格iff比较器规范.md", "严格 iff 比较器规范（L193 -0/+0 sign=0 表述已作勘误登记）")
rj("DOC11", UP + "Q12-P1-模块接口白名单与规则版本设计.md", "拟议设计唯一接口基准：3 导出签名、9 字段证书、校验顺序、M-VER-2、G4 接入")
rj("G1_DRAFT", UP + "Q12-P1-G1-approved-spec-lock-DRAFT.json", "draft_only=true, approved=false；OD-01..OD-12 与 OD-P2F-03 硬阻断")

# --- T3 spec & audit anchors ---
rt("T3_SCHEMA", "strict-iff-comparator-unified-spec/part-exact-sdf-certificate.schema.json", "DOC-11 9 字段 additionalProperties:false；rational/algebraic_sq 判别联合")
rt("T3_UCV", "strict-iff-comparator-unified-spec/unified-comparator-verification.json", "统一比较器机器核验 all_ok=true（tie 36/36、聚合 363/363、20 变异拒绝）")
rt("T3_SPEC_MD", "strict-iff-comparator-unified-spec/Q12-T3-严格iff比较器统一规格.md", "统一伪代码与等价性证明；接口签名回归 DOC-11")
rt("T3_144_JSON", "144-software-certificate-obligations/144-obligations-preparation.json", "144 格全 formal_software_certificate_status=NOT-PROVEN, formal_test_status=NOT-RUN, 待生产实施授权")
rt("T3_144_STATUS_MD", "144-software-certificate-obligations/144-状态口径统一与字段词典.md", "统一状态词典与五层级口径")
rt("T3_144_72", "144-software-certificate-obligations/complex-6-extra-72-obligations.json", "6 复杂部件额外 72 格硬门义务（不计入 144）")
rt("T3_REAUDIT_JSON", "18-part-proof-reaudit/18-part-reaudit.json", "18 部件 16 维审查 + 125 节点命题引理 DAG")
rt("T3_REAUDIT_VER", "18-part-proof-reaudit/reaudit-dag-verification.json", "T3_verify_18part_reaudit_dag_r3 独立验证 all_ok=true")

# --- Research implementation & result snapshots (immutable wrapper snapshots where volatile) ---
R2 = "deliver/v035/s151/Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/"
UP_DATA = UP + "research-data/"
rj("SRC_exact_frustum_py", R2 + "10-RESEARCH-VALIDATION/vendor/exact_frustum.py", "研究级圆台精确算法；L125-157 根数对账、L189-196 point_roots 读取；L168 的 101 点 r>0 assert 由解析最小值证明替代")
rj("SRC_p2_exact_alg_py", R2 + "10-RESEARCH-VALIDATION/vendor/p2_exact_algorithms.py", "研究级椭球 Lagrange/Sturm/奇异分支算法")
rj("SRC_torso_exact_py", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/scripts/vendor_torso/torso_exact.py", "T3 vendor torso_exact.py 取证副本：L1238 denominator zero raise、L1162 torso_lateral_candidates、L1341/1363 skip、point_roots Load=0")
rj("R2_cert_144", R2 + "09-144-SOFTWARE-CERTIFICATES/certificates-144.json", "R2 144 证书原始记录（math_proof PROVEN 144 为旧口径，软件证书口径已统一）")
rj("R2_torso_ver_src", R2 + "10-RESEARCH-VALIDATION/q12_exact_prototype.py", "R2 TORSO 原型 q12_exact_prototype.py：torso_near L1129-1209 ast.Try=0，status=OK 假阳性入口")

ftl = os.path.join(T3, "formal-test-execution-logs")
import glob
saved_lookup = {}


def _index_saved():
    for mp in sorted(glob.glob(os.path.join(ftl, "*.meta.json"))):
        with open(mp, encoding="utf-8") as f:
            m = json.load(f)
        for k, info in m.get("saved_artifacts", {}).items():
            bn = os.path.basename(k)
            saved_lookup.setdefault(bn, []).append((m["id"], info))


_index_saved()


def _snap_abs(info):
    # run_single_logged.py stores os.path.relpath(dst, ROOT) where ROOT is the T3 package root
    return os.path.join(T3, info["saved_relative_to_pkg_root"].replace("/", os.sep))


def _find_snap(basename, prefer_id_substr=None):
    cands = saved_lookup.get(basename, [])
    if prefer_id_substr:
        for rid, info in cands:
            if prefer_id_substr in rid and os.path.isfile(_snap_abs(info)):
                return _snap_abs(info)
    for rid, info in reversed(cands):
        if os.path.isfile(_snap_abs(info)):
            return _snap_abs(info)
    raise KeyError("no saved snapshot for " + basename)


for key, bn, pref, note in [
    ("SNAP_ellipsoid_ver", "ellipsoid-verification.json", "UP_verify_ellipsoid_exact_sbxfix", "沙箱重跑 V-ELL 通过快照（包装器 saved_artifacts）"),
    ("SNAP_frusta_ver", "frusta-verification.json", "UP_verify_frusta_exact", "5 汇总记录采样合计 444 + 4 命名 tie（共 9 条顶层 parts 记录）"),
    ("SNAP_node_facts", "node-facts-verification.json", "UP_verify_node_facts_sbxfix", "Node 事实核验通过快照"),
    ("SNAP_kfield", "kfield-oracle-verification.json", "R2_verify_kfield", "check_count=19（R2 文字写 20/20）"),
    ("SNAP_palm_k", "palm-k-verification.json", "R2_verify_palm_exact", "check_count=16；'exact' 键为 inside 布尔值"),
    ("SNAP_cmp_ucv", "unified-comparator-verification.json", "OWNT3_spec7_unified_comparator_verify", "统一比较器 36/36 tie、363/363 聚合、20 变异拒绝"),
    ("SNAP_torso_wit_v2", "torso-prototype-defect-witnesses-v2.json", "OWNT3_fix26", "8 次完整 TORSO near 运行：3 认证 status=OK 假阳性 + 2 分母零未捕获崩溃 + 3 对称面 fail-closed"),
    ("SNAP_torso_phantom", "torso-phantom-seam-certified-counterexample.json", "OWNT3_fix28", "phantom R=28/125 接缝认证假阳性单见证（含 spy）"),
    ("SNAP_torso_skip_v2", "torso-lateral-skip-instrument-v2.json", "OWNT3_fix27", "point_roots Load=0 静态证明 + 11 样本动态 skip_cont=0"),
    ("SNAP_torso_erratum", "torso-erratum-and-static-ast-verification.json", "T3_verify_torso_erratum_and_static_ast", "4 接缝精确 Fraction 复核、v2 文字勘误与 AST 核验"),
    ("SNAP_torso_cl", "torso-closure-summary.json", None, ""),
]:
    if key == "SNAP_torso_cl":
        rt("T3_TORSO_SUM", "TORSO-proof-closure/data/torso-closure-summary.json", "TORSO 11 项闭环与原型缺口 summary")
    else:
        p = _find_snap(bn, pref)
        _reg(key, p, note)

rt("T3_HEAD_SUM", "HEAD-resultant-degree-proof/head-closure-summary.json", "HEAD 次数与闭环 summary")
rt("T3_HEAD_FULL_BND", "HEAD-resultant-degree-proof/head-full-boundary-exact-verification.json", "HEAD 全边界精确核验 v2（OWNT3_fix5 产出 all_ok=true）")
rt("T3_HEAD_SYM_VER", "HEAD-resultant-degree-proof/head-symmetry-axis-drift-verification.json", "HEAD D-H-SYM 修正验证 v2（OWNT3_fix18 产出 all_ok=true）")
rt("T3_CLAV_SUM", "CLAV-boundary-set-proof/clav-closure-summary.json", "CLAV 集合与几何闭环 summary（editorial cleanup 后）")
rt("T3_HAND_SUM", "HAND-proof-closure/hand-closure-summary.json", "HAND 8 项闭环 summary")
rt("T3_OTHER_JSON", "other-complex-parts/other-complex-parts-and-cross-part.json", "§4.5/§4.6 与开放事项登记册")
rt("T3_PHASE1_BASE", "formal-test-execution-logs/phase1-baseline-run/phase1-test-results.json", "Phase 1 原 runner 未改基线实测：33 TV + 10 T = 656/656 断言 PASS（旧 near 语义，非 P2-1）")

# ============================================================================
# 1. Seven-stage chain
# ============================================================================
STAGES = ["数学定义", "算法命题", "研究实现", "软件接口规格", "软件证书", "正式测试", "生产代码位置"]

chains = []


def add_chain(cid, title, pids, stages7, closed_links, open_links, ref_keys, overall):
    assert list(stages7.keys()) == STAGES, "stage keys order mismatch"
    chains.append({
        "chain_id": cid, "title": title, "part_ids": pids,
        "stages": stages7,
        "closed_links": closed_links, "open_links": open_links,
        "evidence_refs": ref_keys, "overall_status": overall,
    })


add_chain("MAP-ELL-7", "7 个椭球部件（4 DELT_L,5 DELT_R,10 ELBOW_L,11 ELBOW_R,14 WRIST_L,15 WRIST_R,18 PELVIS）", [4, 5, 10, 11, 14, 15, 18], {
    "数学定义": "R-DEC 解析闭椭球 Ω_P={p: Σ_i (x_i-c_i)²/s_i <= 1}（s_i=r_i² 为源码精确十进制有理数），边界 ∂Ω_P 为拓扑边界 Q=1；d_P(p)=dist(p,∂Ω_P)>=0（无符号）；distance_sign∈{-1,0,+1} 为侧向符号；near ⇔ d_P(p)<=δ。来源：regions.js L91-103, L264-265, L270-275, L143-150（ellipsoidQ/pelvisQ）；抽象常量 abstract_humanoid.js。",
    "算法命题": "椭球 Lagrange 分组通分多项式 P(λ)、去极点平方自由化 P_clean、奇异分支（组内 d_i=0 精确判零且 S_j>=0）、重根平方自由核保留切触点；对完备有限候选集判 sign(d_k²-δ²)，聚合规则 -1 if any<0 else 0 if any=0 else +1 与 min_k 比较严格等价（命题见 18-part-reaudit.json P04/P05/...-CAND, -TIE, -IFF；DOC-07 SC-01..03）。候选完备性仅用 KKT 必要性+紧集极值存在性（引理 G-2），不用 KKT 充分性。",
    "研究实现": "R2 vendor/p2_exact_algorithms.py（ellipsoid_exact_near_from_d2，L278-302 奇异分支）与研究验证脚本 verify_ellipsoid_exact.py；V-ELL-01 真最近点 (4/3,±√5/3,0) 距离 √(2/3)、V-ELL-06 重根 λ=-2 等通过（快照 ellipsoid-verification.json all_ok=true）。注意原型输出为 near 布尔/内部结构，未生成 DOC-11 9 字段 Schema 证书对象，且 V-ELL 之外随机验证曾暴露粗采样 Oracle 漏窄盆地的教训（DOC-07 §1.3）。",
    "软件接口规格": "回归 DOC-11（本包 semantic_mapping 完全采用）：partExactSdf(partId,x,y,z)（4 个形参，不 fround，9 字段深冻结证书，inside_or_on===distance_sign<=0，boundary_distance_sq 为 rational 或 algebraic_sq）；compareBoundaryDistanceToDelta(partId,x,y,z,delta)（5 参，不 fround，delta 任意有限 number>0 不锁 {δ_dec,δ_f64}，返回整数 -1/0/+1）；nearBoundaryMaskExactAt(x,y,z,rule)（4 参，先 validateRuleVersion 再 Math.fround 并查溢出，不查网格域，返回低 18 位 uint32）。校验/错误码顺序见 §3 接口表。",
    "软件证书": "DOC-07 SC-01..SC-12 对应本组 7×12=84 格软件证书义务：L1 研究证据存在 84/84；L2 研究验证通过 60/144 总盘中的椭球格（逐格见 144-obligations-preparation.json five_level_separation）；L3 准备完成 84/84；L4 生产软件证书完成 0/84（formal_software_certificate_status=NOT-PROVEN）；依赖生产未授权一律标‘待生产实施授权’。",
    "正式测试": "formal_test_status=NOT-RUN（144/144）。现有 Phase 1 runner 33 TV+10 T=656/656 PASS 测的是 O-3 归属与旧近似 near 语义，不含 TV-NEAR-01/02，更不是椭球精确 iff 证书测试。批准的新基线向量测试（含 TV-NEAR-01 near=false、P3-B 形态②）须待 G5 授权后执行。",
    "生产代码位置": "当前未实现（regions.js 导出数 34，不存在 partExactSdf 等 3 个导出）。未来 G2（且仅当 G-P2F-PROOF 全部 PASS + GPT 审查通过 + Owner 签 G1 + D-20 书面授权）：q12/regions.js 内新增 3 个导出与私有精确核（导出数 34→37），ruleVersion.js 按 RV-1/M-VER-2 修改（导出数恒 32，RULE_FIELD_NAMES 恒 14）。G4 才改 denseGrid.js L391 接入（另需 G4 授权）；hash.js 永不改。",
}, ["数学定义（R-DEC 与源码常量核对）", "算法命题（研究级候选完备性经 T3 复审）", "研究实现（Python 原型公式核验）"], [
    "生产 JS 内核与 9 字段 Schema 证书未实现（L4=0）", "软件级 Sturm/根隔离/0 不可达证明未签发", "正式 iff 测试未执行（NOT-RUN）", "G1 未签、D-20 未授权、G-P2F-PROOF=NOT PASS"
], ["SRC_regions", "SRC_abstract_humanoid", "DOC07", "DOC11", "SRC_p2_exact_alg_py", "SNAP_ellipsoid_ver", "T3_144_JSON", "T3_REAUDIT_JSON", "T3_PHASE1_BASE"], "RESEARCH_MATH_CLOSED__SOFTWARE_NOT_PROVEN")

add_chain("MAP-FRU-5", "5 个平端圆台部件（2 NECK,8 ARM_UPPER_L,9 ARM_UPPER_R,12 FOREARM_L,13 FOREARM_R）", [2, 8, 9, 12, 13], {
    "数学定义": "R-DEC 闭平端圆台 Ω_P={p: t(p)∈[0,1] 且 ρ²(p)<=r(t)²}，源码 frustumFlatContains L120-129 的 t 不 clamp（L123 t<0||t>1 直接 false），r(t) 为二次 Bezier rA(1-t)²+2rMid·t(1-t)+rB·t²（NECK 退化为线性 r=9/100-(2/125)t；ARM_UPPER r=1/25+(3/250)t-(7/500)t²；FOREARM r=11/250+(1/125)t-(9/500)t²）。r(t) 在 [0,1] 严格正（解析最小值：NECK min=37/500@t=1、ARM min=19/500@t=1、FORE min=17/500@t=1，非 101 点采样）。d_P(p)=min(dist 侧面 t∈[0,1], dist 底圆盘 D_0, dist 顶圆盘 D_1)。",
    "算法命题": "侧面驻点 F(t)=U(t)+wV(t) 精确 deg U=1,deg V=0（NECK 线性母线）或 deg U=3,deg V=1（ARM/FOREARM 二次母线）；ρ²∈ℚ 使有理超集 F_sq=U²-ρ²V² 紧次数 deg F_sq=2（NECK；DOC-07/DOC-11 的 ≤4 为非紧上界）或 =6（ARM/FOREARM）。F_sq Sturm 超集隔离 + 域 K=ℚ(w)（w=√ρ²，w²=ρ²）上平方自由 F 根计数对账 total_K_cnt == 隔离区间数+有理根数 + point_roots 显式循环，加上下闭圆盘最近点公式，构成完备候选集（P{02,08,09,12,13}-CAND/-ROOT/-TIE/-IFF）。",
    "研究实现": "R2 vendor/exact_frustum.py frustum_exact_near L71-220：L108-157 超集 Sturm 隔离与 K 域根数对账，L125-132 收集 point_roots、L189-196 显式循环求符号（point_roots 确实被读取，区别于 TORSO 原型丢弃），L200-202 Sturm–Tarski 判 t 域符号。缺口：① L168 用 101 个采样点 assert r(i/100)>0（已由 T3 解析顶点+端点最小值证明补足数学依据，但原型代码该行仍是有限采样断言）；② 返回 (near,best_info,tp,rho2,L2) 而非 Schema 证书，frustum_contains_exact 另在 L223；③ exact_frustum.py 在 T3 另查 L1310-1313 对应模块的 ip_squarefree 模素数检查若 False 则 UNRESOLVED_NON_SQUAREFREE_RESULTANT 过保守 bailout（True 由 Gauss 引理保证可靠，False 可能因 p|disc 过保守；不会假放行）。",
    "软件接口规格": "同 DOC-11 三接口标准。圆台 δ 合法域为任意有限 binary64 δ>0（含 δ_dec=4330127018922193/10^18、δ_f64=624037069724317/2^57 及 buildRuleVersion 允许的 band_u+1e-15）；原语 compareBoundaryDistanceToDelta 与 partExactSdf 不 fround，E3 nearBoundaryMaskExactAt 先 fround。侧面精确切触/等号在 K 域 Sturm–Tarski 判 s=0，禁 Math.hypot/sqrt 浮点比较。",
    "软件证书": "5×12=60 格：144 义务中 L1=60、L2 研究验证通过部分（总计 60 格 L2 分布于圆台/椭球子集，逐格以 144-obligations-preparation.json 为准）、L3=60、L4=0（全 NOT-PROVEN）、L5=0。frusta-verification.json 顶层 parts 为 9 条记录（4 命名 tie + 5 部件汇总记录），5 汇总 random_and_structured_points_tested 相加 88+89+89+89+89=444、decimal_oracle_mismatches=0——444 是采样点合计而非 444 条顶层 case 列表。",
    "正式测试": "NOT-RUN（60 格全 NOT-RUN）。research-data 中 neck_binary64_delta_cap_tie_-1/+1 等属离线研究验证；生产 JS 正式测试未授权未执行。",
    "生产代码位置": "当前生产仅 regions.js L120 frustumFlatContains 与 L257/L268-269/L272-273 调用点（浮点归属谓词，非 SDF）。G2 拟在 regions.js 加私有圆台精确核并导出 3 接口；当前未实施。",
}, ["数学定义（源码 L120-129 常数与 t 域逐项核对）", "算法命题（紧次数与 K 域对账证明）", "研究实现（Python 公式级核验，附 101 点 assert 限定）"], [
    "原型 101 点采样 assert 与过保守非平方自由 bailout 在软件规格中须替换为精确解析/gcd 判据", "生产 JS 与 SC 证书未实现", "正式测试 NOT-RUN", "G-P2F-PROOF=NOT PASS"
], ["SRC_regions", "DOC07", "DOC11", "SRC_exact_frustum_py", "SNAP_frusta_ver", "T3_144_JSON", "T3_REAUDIT_JSON"], "RESEARCH_MATH_CLOSED__SOFTWARE_NOT_PROVEN")

add_chain("MAP-HEAD-1", "HEAD（part 1）", [1], {
    "数学定义": "源码 headContains（regions.js L155-163）：椭球中心 c=(0,0.9,0.01)，rx=49/400=0.1225, ry=0.14, rz=31/250=0.124，jaw 宽度因子 J(v) Piece I（v∈[0,1/4]，升幂系数 [612/625,96/625,-144/625,-128/625]）与 Piece II（v∈[1/4,1]，J=1）。接缝 v=1/4 处 J=1,J'=0（C¹ 连续），但 J''_I(1/4)=-96/125 ≠ J''_II=0（二阶导跳变），接缝曲线必须显式作候选保留。∂Ω_1 为解析闭域拓扑边界（OD-05，不含 glow）。",
    "算法命题": "轨道 1：统一 Lagrange 结式 Piece I 5×5 Sylvester 紧次数 1·8+4·7=36（K=1·R 插值核验 37 节点），Piece II 次数 6；轨道 2：8×8 消 r + 14×14 消 w 得 deg R≤128/32（142 节点形式核验）。角度方程去分母 (1+τ²)² 后 E_θ 精确闭式系数 [-2bΔz,4a(Δx-a)+4b²,0,4a(Δx+a)-4b²,2bΔz]，紧次数一般 4（Δz=0 时 ≤3；R2 写 ≤2 为假）。D-H-SYM 对称面：因 rx<rz（A0=7497/62500 < B0=√? 半轴平方 B0 值以 9486/78125 计）严格凸 f(u)=A²+(B²-A²)u²-2BΔz·u+Δz² 修正顶点 u_c=clamp(B·Δz/(B²-A²),-1,1)（R2 L64 误用 B0²、L66 凹性断言为假）。",
    "研究实现": "T3 head-full-boundary-exact-verification.json v2（SHA 见 references）all_ok=true，unique_global_min_proved_exact_intervals=true（两测试点 d² 区间宽约 1.22e-31 / 5.85e-32）；head-symmetry-axis-drift-verification.json v2 all_ok=true（fix18 exit 0）。注意 head-lagrange36-corrected-verification.json 因 L358-359 漏减 pu,pv 已发 head-lagrange36-erratum.json，整体 all_core_checks_ok 不作引用（仅次数/插值/根数/K=R 局部结论保留）。原型未把修正后的完整结式+对称面内核整合成无缺口端到端生产实现。",
    "软件接口规格": "统一 DOC-11 三接口。HEAD 在 G-P2F-PROOF 未 PASS 前属于 DOC-11 §3.2 L110 所列‘未接入’复杂部件：不得在运行时返回默认 near=False 或回退值；在获准接入前公开入口不存在（G2 未完成前不导出）。一旦实现，边界点 cmp=-1、distance_sign=0。",
    "软件证书": "不在 144 简单部件计数内；承担 6 复杂部件额外 72 格义务中的 12 格（complex-6-extra-72-obligations.json，counted_in_144=false, hard_gate_blocking=true），正式软件证书全 NOT-PROVEN。",
    "正式测试": "NOT-RUN（生产正式 iff 测试未执行）。",
    "生产代码位置": "当前 regions.js L155 headContains、L256 regionContains case 1；denseGrid.js L282 仅球近似 sphereSdf(...,0.1225) 作旧诊断（不是真实椭球+jaw 边界距离）。G2 未授权。",
}, ["数学定义与几何接缝 C¹/非 C² 事实", "轨道 1/轨道 2/E_θ 次数与 D-H-SYM 修正数学命题", "修正脚本离线精确验证（限定证据范围）"], [
    "修正内核端到端集成与全分支软件候选完备性证书未完成", "SC 义务 12 格 NOT-PROVEN", "正式测试 NOT-RUN"
], ["SRC_regions", "T3_HEAD_SUM", "T3_HEAD_FULL_BND", "T3_HEAD_SYM_VER", "T3_144_72", "DOC11"], "MATH_CORE_CLOSED__INTEGRATION_AND_SOFTWARE_NOT_PROVEN")

add_chain("MAP-CLAV-3", "CLAV（part 3）", [3], {
    "数学定义": "源码 regions.js L258-263：Ω_3=Ω_L∪Ω_R，左右两个 frustumFlatContains 圆台共用圆心 a=(0,23/40,0)，b_R=(29/125,117/250,1/250), b_L=(-29/125,117/250,1/250)，rA=29/500,rMid=59/1000,rB=3/50（r(t)=29/500+t/500 线性，t 不 clamp，t∈[0,1]）。端盖平面不共面，交线过公共圆心方向 (0,4,107)，D_L∩D_R 为半长 ra=29/500 的整直径弦。",
    "算法命题": "一般闭集恒等式（不要求凸、int A 与 int B 可相交）：int(A∪B)=int A∪int B∪I₀，∂(A∪B)=[(∂A\\int B)∪(∂B\\int A)]\\I₀，其中 I₀=(∂A∩∂B)∩int(A∪B)；\\I₀ 唯一用于反向证明第 2 步（半平面 A={y≥0},B={y≤0} 与 q=(0,0) 证明不可省）。等价无凸性半代数判据 q∈∂Ω_3 ⇔ q∈(∂Ω_L∪∂Ω_R) ∧ ¬(q∈int(Ω_L∪Ω_R))。候选须含交线/棱边曲线极值并精确剔除内部遮挡点。",
    "研究实现": "T3 CLAV 报告（editorial-cleanup 后 MD SHA 5b618313…，summary SHA 0a032460…）与 clav-set-verification.json（all_ok=true）核验布尔恒等式、q₀=(0,577/1000,107/2000)（t_L=t_R=0，ρ² 比 ra² 小 1991/4000000）证伪 R2 L36 伪蕴含、t=0,k=4 圆周点 in_int_other=true 证伪‘公共圆周一律属 ∂Ω’、156 侧面试点 8 内部遮挡/148 外逃（有限采样不证明 P=∅，P 非空）。R2 原型未实现 Γ 交线候选与内部遮挡剔除（PARTIAL_PROTOTYPE_ONLY），故 P03-CONSTRUCT 未证。",
    "软件接口规格": "统一 DOC-11 三接口；CLAV 属 6 复杂部件，在 G-P2F-PROOF 全 PASS 且获授权前不接入生产导出。未来内部精确谓词用精确半代数/构造性候选判 int Ω，不得用浮点 regionContains 替代精确边界短路。",
    "软件证书": "复杂 72 格中的 12 格（CLAV SC-01..SC-12）全 NOT-PROVEN，正式测试 NOT-RUN，计入硬门但不计入 144。",
    "正式测试": "NOT-RUN。",
    "生产代码位置": "当前 regions.js L258-263 regionContains case 3（两个浮点圆台 OR）；denseGrid.js diagnosticSdfForPart 对 part 3 返回 null（不置位）。G2 未授权。",
}, ["几何定义（t 不 clamp、交线弦）", "闭集拓扑恒等式与无凸性边界判据（数学层已证）"], [
    "无通用 QE 的构造性快速候选算法（Γ 交线极值+遮挡剔除）在原型未实现", "Bézout 12 漏截断 1D 候选，非全局次数上界", "软件证书与正式测试未闭环"
], ["SRC_regions", "T3_CLAV_SUM", "CLAV_md_ref", "T3_144_72", "T3_REAUDIT_JSON"], "SET_THEORY_CLOSED__CONSTRUCTIVE_AND_SOFTWARE_PARTIAL")

# add CLAV md reference cleanly after creation below
_reg("CLAV_MD", os.path.join(T3, "CLAV-boundary-set-proof", "CLAV-集合边界与几何闭环证明报告.md"), "CLAV 清理后报告（SHA 5b618313…）")
chains[-1]["evidence_refs"].append("CLAV_MD")
chains[-1]["evidence_refs"] = [x for x in chains[-1]["evidence_refs"] if x != "CLAV_md_ref"]

TORSO_COMMON = "原型端到端已证伪：phantom 接缝 R=28/125（仅 yseam=9/50=0.18 处错，Rs=17/100+27/500=28/125 vs 真实 17/100，偏差精确 27/500；其余 3 接缝 y=-3/25,1/50,17/50 的 Rs 与真实 R 精确相等；v2 JSON code_logic_defects[0] 中 y=0.02 旧错误文案以独立勘误 JSON 覆盖，原 JSON 字节不改）导致 fix28 单见证点 p=[0.1976470588235294,0.185,0.06535529411764705], δ=0.02 与 fix26 三个不同点（δ=0.012）共 4 个不同坐标点出现 status='OK', near=True, cmp=-1 而独立 Fraction 区间认证真值 near=False, cmp=+1（均 d_lb>δ）。另有 tau=1/4,yoff=0 与 tau=1/3,yoff=0 两次未捕获 AssertionError('denominator zero inside candidate interval')（vendor/torso_exact.py L1238 raise；q12_exact_prototype.py torso_near L1129-1209 ast.Try=0），返回异常崩溃而非白名单结构化状态。torso_lateral_candidates（L1162 定义）中 point_roots Store=2/Load=0 静态丢弃已证；动态 11 个 sys.settrace 样本 skip_cont=0、L1321 死分支执行 0 次、n_isolated_point_roots=0，未动态触发丢根/skip 漏计（严格区分静态证明与动态样本）。"

for cid, pid, nm, extra in [
    ("MAP-TORSO-6", 6, "TORSO_SHELL", "part 6 壳带 ρ∈[0.93,1.0]（L78-82 torsoShellContains），边界含内外两层面与 y 截断/曲顶面；壳厚与非凸环带使内部遮挡与分支组合复杂。"),
    ("MAP-TORSO-7", 7, "TORSO_INNER", "part 7 内实体 ρ<=0.86 且 y∈[-0.285,0.470]（L84-88 torsoInnerContains）；ymin=-0.285 不是 torsoR 四个 knot（-0.12,0.02,0.18,0.34）之一，底盖平面横切 seg 5；ymax=0.47 范围内仍含 yseam=0.18，故同样受 phantom Rs=28/125 缺陷污染；part 7 特有 INNER 切换环未闭环。"),
]:
    add_chain(cid, nm + "（part %d）" % pid, [pid], {
        "数学定义": "源码 regions.js L41-56 torsoR 分段（4 个内 knot 处 C¹ 连续、二阶导跳变）与 L78-88 " + nm + " 闭谓词。" + extra + " R-DEC 下精确边界为分段代数曲面拼接与截断面并集的拓扑边界；d_P(p)=dist(p,∂Ω_P)。",
        "算法命题": "11 项专项（高次消元、变量统一化、分式 tie、对称面分支、面片拼接覆盖完整性、INNER 切换环、最坏情况位宽、重根与偶数重根、消元伪根、退化多项式、全局候选完整性）逐项见 TORSO-proof-closure 报告。纯数学层 RCF/半代数可判定性保证存在性，但构造性候选完备、分式 tie 精确判号与对称面分支整合未形成无未证假设的软件级闭环；P-CONSTRUCT/集成命题未证。torso_top_curved 仅凭 best_ub==δ² 返回 cmp=0 被 T3 统一规格明确判定不等价（cmp=0 要求真实等号证明）。",
        "研究实现": TORSO_COMMON,
        "软件接口规格": "统一 DOC-11 三接口。内部不变量破坏或不可判定时只能按 G1 批准白名单 fail-closed（拟议 E_NEAR_SDF_INVARIANT_VIOLATION 须 G1 批准，未批准前不能由 G2 擅自新增；绝不可抛未白名单化裸 AssertionError，更不可 status='OK' 返回错 near）。目前复杂部件在生产不存在入口。",
        "软件证书": "复杂 72 格中对应 part %d 的 12 格全 NOT-PROVEN（hard_gate_blocking=true，counted_in_144=false），生产实现 NOT-IMPLEMENTED，待生产实施授权。" % pid,
        "正式测试": "NOT-RUN（生产正式测试未执行）。研究级原型测试有 5 次非 OK 非崩溃未闭环（2 崩溃+3 对称面 UNRESOLVED）与 4 个认证假阳性反例（3 点+δ 组合记录见 witnesses-v2 与 fix28）。",
        "生产代码位置": "当前 regions.js L78/L84 与 L266-267；denseGrid.js L283-292 对 part 6/7 用 (rho-0.965)*0.2 / (rho-0.86)*0.14 粗略径向近似诊断（非真实 SDF）。G2/G4 均未授权。",
    }, ["R-DEC 几何与 knot 位置核对", "数学层半代数可判定性（存在性）", "原型反例取证与 AST 静态复核（已完成日志化运行）"], [
        "phantom 接缝公式源码实现错误（数学定义转代码错位）未在生产/原型修复授权内闭环",
        "point_roots 丢弃与 L1238 分母零未捕获异常未修复（原型研究范围）",
        "11 项中构造性候选完备性、INNER 切换环、分式 tie 与全局端到端证明仍 PARTIAL/OPEN",
        "软件证书 NOT-PROVEN、正式测试 NOT-RUN、G-P2F-PROOF NOT PASS",
    ], ["SRC_regions", "T3_TORSO_SUM", "SNAP_torso_wit_v2", "SNAP_torso_phantom", "SNAP_torso_skip_v2", "SNAP_torso_erratum", "SRC_torso_exact_py", "R2_torso_ver_src", "T3_144_72"], "REFUTED_PROTOTYPE_AND_PARTIAL_PROOF__NOT_PROVEN")

for cid, pid, nm in [("MAP-HAND-16", 16, "HAND_L"), ("MAP-HAND-17", 17, "HAND_R")]:
    add_chain(cid, nm + "（part %d）" % pid, [pid], {
        "数学定义": "源码 handSolidContains（regions.js L229-245）11 子原语并集（掌部椭球+手指/拇指锥形胶囊 taperedCapsuleContains），旋转角 α：L/R 对应源码 rotY 符号（part 16 s=-1、part 17 s=+1），R-DEC 下 α=21/100（撤回 R2 对 α 的重复裁定请求；源码 0.21 精确=21/100）。锥形胶囊段 rB<rA 时 t=1 赤道内凹折痕，hand-capsule-nonconvexity-certificate.json 证 20/20 段实例（每手 10 段）均为非凸闭集，非凸包、非 Frustum∪B(A)∪B(B)。part 17 满足 HR-1 镜像 Ω_17=M(Ω_16)（M(x,y,z)=(-x,y,z)）：rotY(-lx,lz,+α) 首坐标取负而其余不变，椭球 Q 与胶囊 ex² 只含平方项。",
        "算法命题": "超越域 K=ℚ(cos α, sin α)：α=21/100 非零有理数，由 Lindemann–Weierstrass 定理 cos α 超越，trdeg_ℚ K=1（不假装 K 是二次或有理域）。HL-1 结构零判定 + HL-2 有理 Taylor 区间非零符号 oracle 替代未证的显式 η_rat 下界（非零元有限步排除 0 只证步数存在性上界；T3 补显式速率 r_b<=2·M_rot·|α|^N/N!）。HL-3 RCF QE 在 K 上可判定性 PROVEN（存在性层，软件未实现 QE）。HL-5 Lipschitz 椭球归约带内遇 UNRESOLVED_PALM_TIE 时 fail-closed。构造性软件级候选完备、掌面/胶囊交线与多解排序、以及 K 域精确代数数的工程化求值仍未闭环。",
        "研究实现": "palm-k-verification.json check_count=16, all_ok=true（注意源码 verify_palm_exact.py L86 的 'exact' 键实为 inside 布尔值）；kfield-oracle-verification.json check_count=19, all_ok=true（R2 文字写 20/20 计数错位）。既有 36/36 胶囊段 oracle 与 20/20 非凸研究用例按任务要求仅作辅助证据，不提升全域证明状态。原型整体状态 PARTIAL，存在 Lipschitz 归约带内未消除的 tie/未决风险与未实现的 K 域精确比较器。",
        "软件接口规格": "统一 DOC-11 三接口。超越常数 cos α, sin α 在数学层为 K 中精确元素；生产 binary64 若使用 Math.cos(0.21)/Math.sin(0.21) 不再是精确 cos(21/100)——R-DEC 下只允许两种获授权路径之一（A：精确三角区间/代数常数实现；B：经 Owner 修订几何模型明确以 binary64 Math.cos 值为几何定义，当前未选）。该常数/接口绑定与授权问题保留至 G1/Owner 裁定，不由 G2 猜测。",
        "软件证书": "复杂 72 格中 part %d 的 12 格全 NOT-PROVEN（含 CERT-HAND-TRIG-ETA / K_palm Sturm 域内不可约性与误差界软件证书未闭环），硬门阻断。" % pid,
        "正式测试": "NOT-RUN（生产正式测试未执行）。",
        "生产代码位置": "当前 regions.js L229 handSolidContains、L276-277 regionContains case 16/17；denseGrid.js 对 part 16/17 的 diagnosticSdfForPart 返回 null（不置位）。HR-1 镜像定理只搬运数学性质，不消除原型未实现分支，也不授权生产修改。",
    }, ["源码闭域与 11 子原语几何核对", "超越域 trdeg=1 与 Lindemann–Weierstrass 基础", "HL-3 QE 可判定性（存在性）与 HR-1 镜像代数恒等式"], [
        "构造性精确候选完备算法与 QE 软件实现缺失",
        "η_rat/K_palm 软件级证书与精确 trig 常数在 binary64 中的计算语义授权未闭合",
        "原型 PARTIAL、36/36 与 20/20 仅辅助、软件证书 NOT-PROVEN、正式测试 NOT-RUN",
    ], ["SRC_regions", "T3_HAND_SUM", "SNAP_palm_k", "SNAP_kfield", "T3_144_72", "T3_OTHER_JSON"], "TRANSCENDENTAL_PARTIAL__NOT_PROVEN")

add_chain("MAP-XPART-COMB", "跨部件组合与整体 near 掩码（全部 18 部件与 19–24 非身体位）", list(range(1, 19)), {
    "数学定义": "每个部件 b 的边界距离 d_b(p)=dist(p,∂Ω_b) 只相对自身闭域边界 ∂Ω_b 定义，不因另一部件 c 的几何遮挡而改变 ∂Ω_b（单部件内部互遮挡仅用于多原语并集部件如 CLAV/HAND 自身的 ∂Ω_b 求法）。E3 点级精确 near 掩码 M_exact(p,rule)=⋃_{b=1..18, d_b(p)<=δ} {bit (b-1)}（低 18 位 uint32，高 14 位 0）；网格归属 m(p) 仍为 O-3 bodyMaskAt 语义（OD-05），与 near 正交。19–24 为粒子/辅助类位（BODY_PART_COUNT=18，PART_NAMES L33-38），partExactSdf/compare 拒绝 partId 19–24（抛 E_INVALID_PART_ID）。",
    "算法命题": "整体严格 iff 为逐部件独立合取：bit b=1 ⇔ d_b(p)<=δ（对每个 b∈1..18 同时成立），**不能先求全局唯一最近点 q* 所属部件再只判该部件 near**（若点 p 同时离部件 4 和部件 5 的边界都 <=δ，掩码必须同时置两位的或关系；反之若全局最近点离 δ 较远，另一点靠近另一部件边界的情形也证明按全局 argmin 掩码错误）。18 个单部件各自正确不自动推出跨部件归属、规则版本一致、E1/E3 坐标口径一致或域外行为正确（§4.6 七方面详审见 other-complex-parts 报告）。",
    "研究实现": "当前 denseGrid.js computeNearBoundaryMask（L297-308）对 part 1 球近似、part 6/7 ρ 线性近似做 |sdf|<=band 判近，其余 15 部件 diagnosticSdfForPart 返回 null 不置位——只是局部近似 OR，不满足 P2-1 全 18 部件逐位精确 iff。T3 spec7 统一比较器验证对合成多部件掩码与单部件 cmp 聚合一致性作了规格级测试（all_ok=true），但不是生产代码。",
    "软件接口规格": "组合调用顺序（G4 拟议，未授权）：attributeDense 先 validateRuleVersion（L320）→ preValidateAndFlattenPos（L324，Math.fround 存 flat）→ 逐粒子 L355-363 若网格域外则 domainValid=0, geomMask=0, status=3, near=0 continue（OD-02）→ 域内 L391 调 nearBoundaryMaskExactAt(x,y,z,rule)（内部再 validateRuleVersion+fround，幂等）→ 只写 nearBoundaryMask[p]，不碰 voxelMask/geomMask/summary/stats。E3 纯点接口 nearBoundaryMaskExactAt 本身不查网格域（域外点调用 E3 仍正常返回几何 near 位，只有 attributeDense 的网格域外留 0）。",
    "软件证书": "SC-11（组合/跨部件行为）与 SC-12（回归/确定性等）逐格见 144 义务；跨部件组合专项当前无生产证书，状态 NOT-PROVEN。",
    "正式测试": "NOT-RUN（E1==E3 域内逐位相等、域外 near=0、多部件同时 near 的 OR 测试均未在 G4 后正式运行）。",
    "生产代码位置": "denseGrid.js L318-430 attributeDense（L347 mode 0 nearBoundaryMask=null；L391 写入点）；regions.js bodyMaskAt L284-295 与 primaryFromMask（ruleVersion.js L93-97，m=0→255，否则 ctz32(m&SEMANTIC_MASK)+1）。",
}, ["单部件 d_P 与组合 OR 掩码的形式定义", "E1/E3 域内外差异与 p_f32 幂等关系推导"], [
    "当前生产 denseGrid near 为近似诊断且未接精确核（G4 授权缺失）", "18 部件生产内核未证", "组合正式测试 NOT-RUN"
], ["SRC_denseGrid", "SRC_regions", "SRC_ruleVersion", "T3_OTHER_JSON", "T3_UCV", "DOC11", "G1_DRAFT"], "SPEC_DEFINED__PRODUCTION_AND_AUTHORIZATION_NOT_READY")

add_chain("MAP-RULE-DELTA", "规则版本、阈值 δ 与缓存/版本一致性（RV-1 / M-VER-2 / D-15）", [], {
    "数学定义": "near 阈值 δ 是连续正实数参数；在 binary64 接口上合法 δ 为任意有限 number 且 δ>0（含 -0 之外的 0 被排除：0<=0 非法，-0 亦非法）。δ_dec=(√3/2)·0.005=4330127018922193/10^18 与 δ_f64=624037069724317/2^57（hex 0x1.1bc779ef0d4e8p-8）之差精确为 δ_f64-δ_dec=143209886741/549755813888000000000000000000=+2.6049726646488124e-19（R2 写 1.7e-18 错误）。Owner 裁定 OD-10=RV-1：near_sdf_rule 放 region_versions 第 6 子键，RULE_FIELD_NAMES 恒 14。",
    "算法命题": "比较器只用精确 dyadic 值 δ 的平方 δ² 与各候选精确距离平方 d_k² 比较（等价于 d_k 与 δ 比较，因 d_k>=0, δ>0 平方在 [0,∞) 严格单调）；δ 不绑定进 NEAR_SDF_RULE_BINDINGS（否则 runner 池化缓存测试 band_u+1e-15 会误被拒），而经 RULE_FIELD_NAMES 内 region_versions 之外的 near_boundary_band_u 进入 canonicalRuleKey 使缓存失效键正确变化。",
    "研究实现": "T3 unified-comparator-verification.json（all_ok=true）验证 δ_f64/δ_dec 精确差值、任意正有限 δ 输入语义与 tie/非 tie 判号；ruleVersion.js 当前未实现 RV-1（DEFAULT_REGION_VERSIONS 仍 5 键），buildRuleVersion L245-247 仍接受 overrides.id。",
    "软件接口规格": "nearBoundaryMaskExactAt 第 1 步 validateRuleVersion(rule)：拟议在 L213 region_versions 类型检查后、L214 form_constants 正则后插入 near_sdf_rule 在私有 NEAR_SDF_RULE_BINDINGS 白名单且 form_constants_sha256 匹配（不符抛 E_RULE_VERSION_MISMATCH），E_GUARDED_DISABLED 仍在 L190 优先；buildRuleVersion 拟首行拒绝非普通对象 overrides 与任何 hasOwnProperty('id')（抛 E_RULE_VERSION_MISMATCH），id 恒由 'q12-r12-'+sha256(canonicalRuleKey)[:24] 派生。当前 override.id 接受行为是既有事实、拟议拒绝是未生效设计。",
    "软件证书": "规则版本绑定相关软件证书（SC 义务依赖项）未签发；G1 DRAFT approved=false。",
    "正式测试": "NOT-RUN（拟议 G3 测试 seq 65 E_GUARDED_DISABLED 优先、seq 109 overrides.id 拒绝、δ+1e-15 合法且 canonicalRuleKey 改变等均为设计测试，未在修改后代码上运行）。",
    "生产代码位置": "ruleVersion.js L152-158 DEFAULT_REGION_VERSIONS（当前 5 键）、L162-167 RULE_FIELD_NAMES（14 键）、L186-217 validateRuleVersion、L223-253 buildRuleVersion、L255 DEFAULT_RULE_VERSION；denseGrid.js L167-185 池化 resetPooledGrid/canonicalRuleKey。",
}, ["δ 精确差值与二进有理表示数学事实", "M-VER-2 绑定与不锁 δ 的逻辑一致性"], [
    "G1 未签署（draft_only=true）", "RV-1/M-VER-2/overrides.id 拒绝未在生产实施", "D-15 256MB/2s 预算保持 PENDING"
], ["SRC_ruleVersion", "SRC_denseGrid", "T3_UCV", "DOC11", "G1_DRAFT"], "SPEC_DEFINED__NOT_IMPLEMENTED_G1_UNSIGNED")

# ============================================================================
# 2. 12 review points (exact order from task L259-270)
# ============================================================================
REVIEW_NAMES = [
    "数学中的实数运算与实际 binary64 运算。",
    "精确等号与浮点比较。",
    "平方距离与真实距离的关系。",
    "根隔离和根恢复。",
    "比较器的输入输出。",
    "规则版本。",
    "网格归属。",
    "部件归属。",
    "内外分类。",
    "阈值和 PENDING 状态。",
    "异常输入和失败行为。",
    "组合部件的调用顺序。",
]
review_raw = [
    ("R-DEC 把源码十进制常数（如 0.21, 0.004330127018922193 的几何定义 δ 解析值 (√3/2)h 与 binary64 常数区分）当作精确实代数运算；坐标 p 按接口层级取 dyadic 有理数：partExactSdf/compareBoundaryDistanceToDelta 取原传入 binary64 精确有理值（不 fround），nearBoundaryMaskExactAt 与 attributeDense E1 先 Math.fround 得 p_f32（OD-01=p_f32）。",
     "生产 regionContains/ellipsoidQ/frustumFlatContains/torsoR/bodyMaskAt 用 JS Number binary64 逐步舍入计算（浮点 t、浮点 ρ²、浮点 r²）。source 常数如 δ_dec 与 fl((√3/2)·0.005) 不同；HAND 的 α=21/100 对应精确三角函数值 cos(21/100), sin(21/100) 超越（trdeg K=1），而 Math.cos(0.21) 只是某个 binary64 数，二者不相等。",
     "若生产直接拿浮点 t 或 Math.cos 值代入精确公式，会把舍入误差当成几何本身（几何漂移）；反之在边界 O(ulp) 带内浮点 regionContains 与精确 R-DEC 闭谓词可能不一致。",
     "T3 固定：数学模型唯一采用 R-DEC-ANALYTIC-CLOSURE-V1 常数精确十进制有理解释；输入坐标精确化按接口分别固定（原语不 fround、E3 先 fround）。HAND 三角常数在 binary64 软件中的实现路径（精确区间常数 vs 修改模型绑 Math.cos 值）未获授权，列为 G1/Owner 阻断项，禁止 G2 自选。",
     "E_NEAR_SDF 原语/E3 坐标口径、inside_or_on 与浮点 regionContains 的边界差异声明",
     ["SRC_regions", "SRC_ruleVersion", "T3_HAND_SUM", "T3_SPEC_MD", "G1_DRAFT"], "SPEC_UNIFIED__TRIG_BINARY64_BINDING_NEEDS_OWNER_G1"),

    ("数学层等号是精确代数/有理等号：d_P(p)=δ（cmp=0）、Q(p)=1（椭球边界）、d_k²=δ²、p∈∂Ω（d_P=0）。距离平方 d_k² 与 δ² 在 K 上用精确符号/Sturm–Tarski 判 0，零 epsilon（eps_boundary=eps_pos=null）。",
     "binary64 浮点比较 fl(d)<=δ 会因舍入把 d=δ+2^-70 舍入成 fl(d)=δ（研究证据 consolidated-verification 与 T3 反例库 R-CMP-ROUND-01），Math.hypot 在 200,000 随机样本中非正确舍入 64,436 例（32.218%）。源码 validateRuleVersion L208 强制 eps_boundary===null && eps_pos===null。",
     "DOC-08 L193 曾把边界点写成 -0/+0 sign=0 混淆；R2 G2 写 cmp=+0 边界短路后又返回 signExact(min dist²)∈{0,1} 自相矛盾；TORSO torso_top_curved 用 best_ub==δ²（上界等号非真实等号）判 cmp=0。",
     "T3 统一规格铁律：δ>0 时 p∈∂Ω ⇔ d_P(p)=0 ⇒ cmp=-1, near=true, distance_sign=0；cmp=0 仅在精确证明 d_P(p)=δ 时返回（仅 best_ub==δ² 不允许）；比较用整数 cmp∈{-1,0,+1}，禁止用 distance_sign 或 fl(d) 判 near。",
     "compareBoundaryDistanceToDelta 输出值、partExactSdf.distance_sign 与 inside_or_on、边界短路",
     ["T3_SPEC_MD", "T3_UCV", "T3_SCHEMA", "SRC_ruleVersion", "DOC08"], "SPEC_UNIFIED_VERIFIED_RESEARCH__PRODUCTION_NOT_IMPLEMENTED"),

    ("d_P(p) 定义为到闭集拓扑边界 ∂Ω_P 的欧氏距离（无符号、非负）：内部点 p∈int Ω 的边界距离也是正数 d_P(p)>0（除 p 在边界上），而带符号距离 signed_sdf 在内部为负。boundary_distance_sq = d_P(p)²>=0。",
     "binary64 下 sqrt(d²) 与直接距离可能有 1 ulp 舍入差；d² 在 K 域是精确代数数（可能非有理，如 V-ELL-01 d²=2/3 或有理/非有理情形）。比较 d_P<=δ 在 δ>0 时严格等价于比较 d_P²<=δ²（无需开方近似）。",
     "若把 d_P 误当‘到实心区域的最近点距离’（内部点恒为 0），所有内部点都会被判 near=true（灾难性误判）；若把 distance_sign 当作 sign(d_P)，内部点 distance_sign=-1 就永远 <=0。R2 曾写 signExact(min_k dist²)（非负）误作 distance_sign。",
     "明确分离三个量：① d_P(p)=dist(p,∂Ω_P)>=0（无符号边界距离，内部非零）；② distance_sign=-1/0/+1（侧向符号，内/边界/外）；③ cmp=sign(d_P-δ)∈{-1,0,+1}（near 判据 cmp<=0）。boundary_distance_sq 只编码无符号 d_P²。",
     "partExactSdf.distance_sign、boundary_distance_sq、inside_or_on；compareBoundaryDistanceToDelta",
     ["T3_SCHEMA", "T3_SPEC_MD", "T3_UCV", "DOC11"], "SPEC_UNIFIED__SCHEMA_VERIFIED"),

    ("对实代数多项式在 ℚ 或有序域 K（如 ℚ(w) 或 K_trig）上用平方自由分解 + Sturm/Sturm–Tarski 序列精确计数与隔离实根；候选恢复必须映射回原域原方程并校验原方程符号，去重保留切触重根对应的几何点。",
     "生产 JS 无内置任意精度有理 Sturm，须用 BigInt 分数/多项式实现；node_budget/depth_cap 只能作防御性中止条件，触发时若未证完备必须 fail-closed 抛白名单错误，不可返回部分根列表当作完备。",
     "原型缺陷已实证：① TORSO torso_lateral_candidates 的 point_roots Store=2/Load=0（静态丢弃有理点根）；② 有理超集 F_sq 或平方自由模素数检查有伪根/过保守根（模 p False 不蕴含 ℚ 非平方自由，而 True 由 Gauss 引理保证可靠）；③ T3 发现 TORSO 伪根残差 E1 类问题（见 TORSO 报告）。exact_frustum.py 正确做了 K 域根数对账 total_K_cnt==区间数+有理根数与 point_roots 循环。",
     "统一根枚举不变量：任何超集隔离后必须在原域 K 上判根数与符号过滤并对账（总数守恒）；point_roots 必须纳入候选（不可只写不读）；去重按几何点/距离值精确等价合并，绝不漏切触点；根隔离预算耗尽抛未决错误不伪装 PASS。",
     "compareBoundaryDistanceToDelta 不变量与失败状态、软件证书 SC-03/04/05",
     ["SRC_exact_frustum_py", "SNAP_torso_skip_v2", "T3_TORSO_SUM", "T3_REAUDIT_JSON", "DOC07"], "ALG_SPEC_UNIFIED__TORSO_PROTO_DEFECT_PROVEN_SOFTWARE_OPEN"),

    ("compareBoundaryDistanceToDelta 输入 (partId,x,y,z,delta)，输出 sign_exact(d_P(p)-δ)∈{-1,0,+1}；partExactSdf 输入 (partId,x,y,z)，输出 9 字段证书；nearBoundaryMaskExactAt 输入 (x,y,z,rule)，输出 uint32。",
     "JS 函数参数为 Number（double）；BigInt 只用于内部精确分子/分母运算；返回 uint32 用 >>>0 保证无符号 32 位（bit 31 不置位故最高有效位为 bit 17=0x20000，自然非负）。证书对象含字符串分子/分母避免 JSON 精度丢失，深冻结递归 Object.freeze。",
     "R2 G2 接口冲突：partExactSdf(partId,p) 返回 {distance_sign,cmp,proof_kind} 3 键、nearBoundaryMaskExactAt(p,delta)、δ 限 {δ_dec,δ_f64}；R2 144 output_semantics 写 3 键 partExactSdf。T3 spec7 已机器验证 G2 3 键对象被统一 Schema 拒绝（20 个负向变异全拒），36/36 tie 与 363/363 聚合通过。",
     "唯一接口规格锁定为 DOC-11（T3_SCHEMA + T3_SPEC_MD）：partExactSdf 9 字段且 additionalProperties=false（无 cmp/proof_kind 顶层字段），compare 返回原始整数 -1|0|+1（不是对象），δ 任意有限 binary64>0，nearBoundaryMaskExactAt 4 参 (x,y,z,rule)。R2 G2 写法仅作冲突影响分析登记，不改上游冻结文件。",
     "全部 3 个拟议导出的类型、合法输入域、输出值",
     ["T3_SCHEMA", "T3_SPEC_MD", "T3_UCV", "SNAP_cmp_ucv", "DOC11"], "SPEC_UNIFIED_AND_RESEARCH_VERIFIED__PRODUCTION_ABSENT"),

    ("rule_version 标识几何与 near 规则代数身份；Owner 裁定 OD-10=RV-1、D-18=M-VER-2：near_sdf_rule 字符串放在 DEFAULT_REGION_VERSIONS.region_versions 内（5→6 子键），RULE_FIELD_NAMES 保持 14 且不导出。",
     "当前 ruleVersion.js DEFAULT_REGION_VERSIONS 为 5 键（L152-158），无 near_sdf_rule；DEFAULT_RULE_VERSION.id='q12-r12-580b327dce6321feb979bef2'（代码加载时派生）；validateRuleVersion 目前只校验 near_boundary_band_u 为有限正数（L210-212），不查 M-VER-2 绑定；buildRuleVersion L245-247 允许 overrides.id 覆盖派生 id。",
     "若不加 M-VER-2 绑定校验，调用方可传入旧 5 键 region_versions（无 near_sdf_rule）但手填自定义 near 行为；若允许 overrides.id，run_metadata.rule_id 可被伪造。另一方面若把 δ（near_boundary_band_u）也绑死进 NEAR_SDF_RULE_BINDINGS，会破坏 runner L981 附近 δ+1e-15 池化缓存合法测试。",
     "拟议规格（DOC-11 §4.2-4.5，待 G1 签署）：DEFAULT_REGION_VERSIONS 增 near_sdf_rule='q12-p2-1-exact-sdf-strict-iff-v1'；私有 NEAR_SDF_RULE_BINDINGS 只绑 form_constants_sha256（外加文档锚定 regions.js 字节数/SHA 与 abstract_humanoid.js SHA），不绑 δ；validateRuleVersion 在 L216 return 前加白名单校验（E_RULE_VERSION_MISMATCH），E_GUARDED_DISABLED 仍 L190 优先；buildRuleVersion 拒绝 overrides 含 id。",
     "validateRuleVersion、buildRuleVersion、nearBoundaryMaskExactAt、attributeDense",
     ["SRC_ruleVersion", "DOC11", "G1_DRAFT", "T3_UCV"], "OWNER_RV1_LOCKED__CODE_CHANGE_G1_AND_D20_BLOCKED"),

    ("网格归属采用 r1.2 既定 O-3 体素中心归属：粒子在网格域内时映射到体素 (ix,iy,iz)，体素代表点 c=(OX+(ix+0.5)h, ...)，geomMask 为该体素语义位掩码（带 EVALUATED 缓存位内部管理，输出 geomMask 为语义掩码）。",
     "denseGrid.js attributeDense L219/324 preValidateAndFlattenPos 对输入坐标做 Math.fround 存 flat（p_f32）；L355 axisCellIndex 求体素下标；L356-363 域外判定为半开区间 [-0.5,0.5)×[-0.4,1.1)×[-0.3,0.3)，域外 domainValid=0, geomMask=0, primary=255, particleStatus=3, near=0 并 continue；域内 L372 bodyMaskAt([cx,cy,cz]) 经 readOrComputeVoxel 写/读 voxelMask[idx]（含 EVALUATED 位缓存）。",
     "混淆网格归属 m(c)（体素中心近似）与点级 near(p_f32)（粒子实际点）：near 位挂在粒子输出数组 nearBoundaryMask[p]（按粒子 p 坐标算），不写 voxelMask 的 near 位，也不改变 geomMask。若错误地用体素中心 c 算 near 或在 voxelMask 里缓存 near，会把 δ 随体素偏移错置。",
     "T3 固定：near 始终对粒子自身点 p（E1 为 p_f32，E3 为 fround(x,y,z)）求值，绝不以体素中心 c 替代粒子点；OD-02 域外 near=0 表示未评估（不表示几何 far），故纯 E3 接口不查网格域而 attributeDense 在 L356-363 短路。",
     "nearBoundaryMaskExactAt（不查网格域）与 attributeDense（网格域外留 0、域内 E1==E3）",
     ["SRC_denseGrid", "SRC_ruleVersion", "DOC11", "G1_DRAFT"], "OD_RULES_LOCKED__G4_NOT_AUTHORIZED"),

    ("部件归属（primaryGeom 与 geomMask）是 O-3 闭域归属布尔并集：m(p)={b∈1..18: p∈Ω_b 按源码谓词}；primaryFromMask(m) 取最低置位语义部件（ctz+1），m&SEMANTIC_MASK=0 时 primary=255。",
     "ruleVersion.js L65-74 partIdToBitPosition/partIdToMask 合法域为 1..24（返回 1<<(partId-1)>>>0），而 partExactSdf/compare/regionContains 的 partId 合法域是 1..18（19–24 是粒子/非实体位，抛 E_INVALID_PART_ID）。primaryFromMask L93-97 内部 m&SEMANTIC_MASK（0x0003FFFF）后用 ctz32（L84-90 对 0 抛 E_INVALID_MASK）。bodyMaskAt L291-293 若 (m&MUTEX_MASK)===MUTEX_MASK（0x60 即 part 6 与 part 7 同时置位）抛 E_CORRUPT_VOXEL_MASK。",
     "把 partIdToMask 的 1..24 域误套到 partExactSdf 会允许 19–24；把 near 位当作归属位传给 primaryFromMask 会产生错误 primary（例如内部点离边界远但外部另一部件归属）；near 位绝不能与 geomMask 混合求 primary。",
     "T3 固定：near 掩码只用 bit 0..17（高 14 位恒 0），独立存于 nearBoundaryMask，不参与 primaryFromMask/geomMask；精确 SDF 系 3 接口严格 partId∈1..18。",
     "partIdToMask、primaryFromMask、bodyMaskAt、regionContains、partExactSdf 合法输入域",
     ["SRC_ruleVersion", "SRC_regions", "DOC11"], "EXISTING_FACT_VERIFIED__SPEC_SEPARATION_FIXED"),

    ("解析闭域拓扑三分划：ℝ³ = int Ω_P ⊔ ∂Ω_P ⊔ int(ℝ³\\Ω_P)，对应 distance_sign=-1/0/+1，inside_or_on = (distance_sign<=0)（即 p∈int Ω 或 p∈∂Ω）。near 与内外无关：只要 d_P(p)<=δ，无论 p 在部件内部还是外部，该部件 near 位均为 1。",
     "生产 regionContains/ellipsoidContains/frustumFlatContains 返回 binary64 浮点不等式 <= 闭谓词（ellipsoidQ/frustumFlatContains 对坐标本身不先 assertFinite3，直接由 regionContains L253 assertFinite3 兜底）。浮点计算在 ∂Ω 的 O(ulp) 邻域可能与精确 R-DEC 内外分类差一位。",
     "两个典型错误：① 用 regionContains(p)==false 过滤掉外部靠近边界的点（外部近边界点必须 near=true）；② 用 regionContains(p)==true 过滤掉内部点只留壳带（内部但离边界 <=δ 的点也必须 near=true）。DOC-11 §3.3 L122/L127 明确禁止用 regionContains 预过滤 near。",
     "T3 固定：partExactSdf.inside_or_on 是精确 R-DEC 闭域成员（数学上等于 Ω_P 闭谓词，但在精确代数计算下求值），不依赖浮点 regionContains 结果；near 判据只用 cmp<=0，绝不乘 inside_or_on 或 !inside_or_on 因子。",
     "inside_or_on、distance_sign、nearBoundaryMaskExactAt 精确语义与不变量",
     ["T3_SCHEMA", "T3_SPEC_MD", "SRC_regions", "DOC11"], "SPEC_UNIFIED__SOFTWARE_PROOF_OPEN"),

    ("阈值 δ 是几何 near 带宽参数；Owner 已裁定默认 band 公式与档位（near_boundary_band_u=0.004330127018922193≈(√3/2)h），但 D-15（256MB 内存与 2s 时间预算）与 NP-12（N=250,000 规模性能）属于未实测设计目标，状态 PENDING。",
     "ruleVersion.js L30 NEAR_BOUNDARY_BAND_U=0.004330127018922193（binary64）；validateRuleVersion L210-212 允许任何有限正 number 的 near_boundary_band_u；validateRuleVersion 不校验性能预算。",
     "把设计目标 256MB/2s 写成 PASS/PROVEN，或把 δ_dec（精确十进制 √3/2·h）与 δ_f64（binary64 常数）混用导致差值 2.60497e-19 在 d=δ 精确等号点翻转符号。R2 曾写差值为 1.7e-18（错误）。",
     "T3 固定：① 比较阈值一律取调用时实际传入 δ（或 rule.near_boundary_band_u）的精确 binary64 dyadic 值，不用十进制近似替换 binary64 数；② δ_f64-δ_dec=+143209886741/549755813888000000000000000000 作为精确常数记录；③ D-15/NP-12 与 GATE-THR 一律保持 PENDING（门禁状态不用 PASS 表述）。",
     "delta 合法输入域、rule.near_boundary_band_u 读取、阈值 PENDING 声明",
     ["SRC_ruleVersion", "T3_UCV", "T3_SPEC_MD", "G1_DRAFT"], "THRESHOLD_SPEC_FIXED__D15_PENDING_UNCHANGED"),

    ("在完全精确且完备的理论算法下，合法输入（partId∈1..18、有限 x,y,z、有限 δ>0）必产生有限确定结果（无随机、无超时丢根），不存在‘数学上不可判定’的正常输入分支。",
     "JS 异常为抛出 Q12Error（e.code 字段为字符串）；现有 5 个复用码：E_INVALID_PART_ID、E_INVALID_COORD、E_INVALID_GEOMETRY、E_RULE_VERSION_MISMATCH、E_GUARDED_DISABLED；拟议新增仅 1 个 E_NEAR_SDF_INVARIANT_VIOLATION（fail-closed 向上抛，严禁 catch 后默认 near=0/1）。退役码 E_SDF_UNAVAILABLE/E_SDF_PART_NOT_CERTIFIED 禁用。R2 G2 写的 E_UNRESOLVED_FAIL_CLOSED 不在 DOC-11 白名单。",
     "原型已发生两类反面事实：① TORSO torso_exact.py L1238 裸 raise AssertionError('denominator zero inside candidate interval') 且 torso_near ast.Try=0 → 未捕获崩溃而非 Q12Error；② TORSO phantom 接缝在 status='OK' 下返回错误 near=True（伪正常成功比崩溃更危险）；③ 平方自由模素数检查 UNRESOLVED_* 分支若调用方忽略 status 只看 near 默认字段会有风险（上层 torso_near 对 status!='OK' 归 unresolved 是安全的）。",
     "T3 统一校验顺序与错误码表（§3 每接口 11 字段写死）：partId→x,y,z→delta/rule 校验顺序固定；E_GUARDED_DISABLED 在 validateRuleVersion 内最先（L190-192）。任何内部不变量失败只能抛经 G1 批准的 fail-closed 错误码并保证合法输入可达率=0（须软件证书证明），绝不静默降级、绝不 catch 吞掉。",
     "全部 3 拟议接口与 validateRuleVersion/buildRuleVersion 的失败状态和约束",
     ["DOC11", "SNAP_torso_wit_v2", "SNAP_torso_erratum", "SRC_torso_exact_py", "SRC_ruleVersion"], "SPEC_UNIFIED__NEW_ERR_CODE_AND_UNREACHABLE_PROOF_PENDING_G1"),

    ("数学上 near 掩码是 18 个独立部件谓词的布尔合取/按位 OR（交换律、结合律，与部件计算先后无关）；单部件距离 min 只对该部件候选集求，不对跨部件候选混求单一 min 后赋多部件位。",
     "attributeDense 逐粒子循环 L352-392 顺序执行；G4 拟议在 L391 对每粒子调用一次 nearBoundaryMaskExactAt(x,y,z,rule)（内部对 b=1..18 升序调私有 _compareBoundaryExactCore 并置位，复用模块级 DataView 零逐粒子对象分配；规则校验可 WeakMap 缓存已冻结 rule）。在 G4 前绝不调用，mode=0 时 nearBoundaryMask 为 null 一次内核也不跑。",
     "R2 G2 伪代码在 cmp=-1 边界短路后又 return {cmp,...} 造成不可达/结构冲突；比较器规格早期伪代码在循环内调用公开 partExactSdf（逐粒子构造 9 字段冻结证书+十进制字符串，违反 DOC-11 L97 性能禁令）。T3 已在本轮把比较器规格伪代码改为调用私有 _compareBoundaryExactCore（不构造公开证书对象）并把 E3 函数名统一为 nearBoundaryMaskExactAt。",
     "T3 固定调用顺序：attributeDense: validateRuleVersion → 坐标预校验/fround → 体素域判定（域外 continue 不触发 near 核）→ 域内 nearBoundaryMaskExactAt（或私有零分配核）→ 写 nearBoundaryMask[p]。nearBoundaryMaskExactAt: validateRuleVersion → 有限性校验+fround 溢出校验 → _nearMaskExactAtCore → b=1..18 逐位判 cmp<=0。partExactSdf 仅供审计/单测，禁止在 E1 循环调用。",
     "nearBoundaryMaskExactAt、_nearMaskExactAtCore、_compareBoundaryExactCore、attributeDense、partExactSdf 约束",
     ["DOC11", "SRC_denseGrid", "T3_SPEC_MD", "T3_UCV"], "CALL_ORDER_SPEC_UNIFIED__G4_IMPLEMENTATION_BLOCKED"),
]
assert len(review_raw) == 12

review_points_12 = []
for i, (nm, tup) in enumerate(zip(REVIEW_NAMES, review_raw), 1):
    math_s, bin_s, gap_s, fix_s, aff, refs, st = tup
    review_points_12.append({
        "index": i, "review_point": nm,
        "math_semantics": math_s, "software_binary64_semantics": bin_s,
        "mismatch_and_historical_defect": gap_s, "t3_unified_rule": fix_s,
        "affected_interfaces": aff, "evidence_refs": refs, "status": st,
    })

# ============================================================================
# 3. Interfaces — exact 11 fields per interface
# ============================================================================
F11 = ["类型", "维度", "单位", "合法输入域", "输出值", "失败状态", "精确语义", "不变量", "对应数学证明", "对应测试", "未来生产实现约束"]
interfaces = []


def add_iface(iid, name, mod, line, kind, f11, refs, ambiguities_removed="无残留歧义（T3 已按 DOC-11/源码事实固定）"):
    assert list(f11.keys()) == F11, "interface %s 11-field keys mismatch" % iid
    for k in F11:
        assert isinstance(f11[k], str) and len(f11[k].strip()) > 0, "empty field %s in %s" % (k, iid)
    interfaces.append({
        "interface_id": iid, "name": name, "module": mod, "source_or_spec_anchor": line,
        "kind": kind, "specification_11_fields": f11,
        "ambiguity_resolution_note": ambiguities_removed, "evidence_refs": refs,
    })


COMMON_P_IN = "partId 为 JS Number 且 Number.isInteger(partId) 且 1<=partId<=18（拒绝布尔值、非整数、0、19–24 粒子位）；x,y,z 均为 typeof === 'number' 且 Number.isFinite（NaN/±Infinity 拒绝）"
COMMON_DELTA_IN = "delta 为 typeof === 'number' 且 Number.isFinite(delta) 且 delta>0（0 与 -0 均拒绝；范围不限于 {δ_dec,δ_f64} 二元集合）"

add_iface("IF-PRO-01", "partExactSdf(partId, x, y, z)", "q12/regions.js（拟议新增导出，当前不存在）", "DOC-11 §2.1 L33、§3.1 L70-97；T3_SCHEMA", "proposed_DOC11_DRAFT_NOT_EFFECTIVE", {
    "类型": "纯同步函数；4 个参数：partId 为整数 Number，x,y,z 为 binary64 Number。返回深冻结普通对象（递归 Object.freeze），不是 number 距离值，也不是布尔值。",
    "维度": "输入为 1 个部件标量编号 + 3 维空间坐标标量 (x,y,z)；输出证书对象为 9 个固定顶层字段的扁平记录（其中 input_coord 长度 3，boundary_distance_sq 为判别联合子对象）。",
    "单位": "坐标 x,y,z 与边界距离 d_P(p) 均以模型长度单位 u 量纲；boundary_distance_sq 存的是 d_P(p)²（量纲 u²，非负）；part_id 无量纲编号；distance_sign 无量纲离散符号。",
    "合法输入域": COMMON_P_IN + "。坐标口径：不执行 Math.fround，直接使用传入有限 binary64 数的精确 IEEE-754 dyadic 有理值。部件必须属于 18 个身体部件；复杂 6 部件在 G-P2F-PROOF 未 PASS 前整体未接入、模块不导出/不可调用。",
    "输出值": "严格 9 字段且 additionalProperties=false：schema='q12-part-exact-sdf-certificate/v1'；part_id=partId；input_coord=[x,y,z] 冻结副本；geometry_model='R-DEC-ANALYTIC-CLOSURE-V1'；near_sdf_rule='q12-p2-1-exact-sdf-strict-iff-v1'（绑定值）；distance_sign∈{-1,0,+1}（-1 内点、0 边界、+1 外部，绝不是 sign(d_P) 也非 cmp）；inside_or_on 布尔；boundary_distance_sq={kind:'rational',n,d}（n 非负十进制整数字符串最简分子，d>0 十进制正整数字符串最简分母，d=0 对应 n='0'）或 {kind:'algebraic_sq',polynomial_numerator:[升幂整数字符串...],isolating_interval:{lo_num,lo_den,hi_num,hi_den}}；certificate_method 非空字符串。",
    "失败状态": "partId 非法抛 Q12Error('E_INVALID_PART_ID')；x/y/z 非有限或非 number 抛 Q12Error('E_INVALID_COORD')；内部代数/候选对账/根隔离预算等不变量失败抛 Q12Error('E_NEAR_SDF_INVARIANT_VIOLATION')（拟议新错误码，须 G1 批准；合法输入下该错误须证明可达性为 0）。禁止 try/catch 后返回默认距离或回退证书。",
    "精确语义": "表示部件闭域 Ω_P（R-DEC-ANALYTIC-CLOSURE-V1）拓扑边界距离与侧向关系：令 d_P(p)=dist(p,∂Ω_P)>=0，则 boundary_distance_sq 精确编码 d_P(p)²；distance_sign=-1 ⇔ p∈int Ω_P，0 ⇔ p∈∂Ω_P，+1 ⇔ p∉Ω_P（即 p∈int(ℝ³\\Ω_P)）；inside_or_on 精确表示 p∈Ω_P（闭域成员，内部或边界）。本函数输出与任何阈值 δ 无关（δ 只在 compare 接口出现）。",
    "不变量": "① 恒等式 inside_or_on === (distance_sign <= 0)；② 恒有 d_P² >= 0 且当 distance_sign===0 时 boundary_distance_sq 精确为 0（n='0'）；③ 当 distance_sign!==0 时 d_P²>0；④ input_coord 深度等于 [x,y,z] 原 binary64 位模式；⑤ 对象及嵌套对象/数组全部 Object.isFrozen；⑥ 顶层键集合恰等于 Schema required 9 键；⑦ 与 compareBoundaryDistanceToDelta 在任意合法 δ 下满足 sign(d_P²-δ²) 一致。",
    "对应数学证明": "闭集拓扑三分划与边界距离定义（T3 统一规格 §等价性证明、T3_REAUDIT_JSON 各部件 Pxx-BND/Pxx-IFF 节点）；椭球/圆台候选完备性（R1/T3 复审命题 G-2 KKT 必要性+紧集存在性）；6 复杂部件构造性完备尚未全部闭合（见 T3_REAUDIT_JSON）。",
    "对应测试": "现有：T3 unified_comparator_spec_verify.py（run OWNT3_spec7_unified_comparator_verify 与 T3_spec_verify_unified_comparator_final，子进程 exit 0，all_ok=true）对 Schema 与 20 个负向变异（含 R2 3 键对象）做规格级拒绝测试；但生产函数级测试不存在、状态 NOT-RUN。未来 G3 须测 9 字段精确键集、深冻结、rational/algebraic_sq 两分支、inside_or_on 恒等式、partId=0/19/NaN 拒绝等。",
    "未来生产实现约束": "只允许在 G2 阶段（前提 G-P2F-PROOF 全 PASS + GPT 审查 + Owner 签 G1 + D-20 书面授权）在 q12/regions.js 实现并导出（导出数 34→37）；禁止新增生产模块文件；hash.js 永不改。**禁止在 attributeDense E1 逐粒子循环中调用本函数**（对象/字符串/深冻结分配开销，DOC-11 L97）。",
}, ["T3_SCHEMA", "DOC11", "T3_SPEC_MD", "T3_UCV", "T3_REAUDIT_JSON"])

add_iface("IF-PRO-02", "compareBoundaryDistanceToDelta(partId, x, y, z, delta)", "q12/regions.js（拟议新增导出，当前不存在）", "DOC-11 §2.1 L34、§3.2 L99-111；T3_SPEC_MD §7", "proposed_DOC11_DRAFT_NOT_EFFECTIVE", {
    "类型": "纯同步函数；5 个 Number 参数；返回原始 JS 整数 number（值严格为 -1、0 或 +1 之一），不返回对象、不返回布尔值。",
    "维度": "输入标量部件号 + 3 维点坐标 + 1 个标量阈值；输出 1 维离散三值整数（3 值序数标量）。",
    "单位": "x,y,z 与 delta 均为长度单位 u；比较的是无量纲符号 sign(d_P(p)[u] - delta[u])；内部计算用 d_P²[u²] 与 delta²[u²]（因 d_P>=0、delta>0 等价）。",
    "合法输入域": COMMON_P_IN + "；" + COMMON_DELTA_IN + "。坐标与 delta 均不执行 Math.fround，按原 binary64 精确 dyadic 有理值解释。复杂 6 部件在授权前保持未接入。",
    "输出值": "精确整数 -1|0|+1：-1 ⇔ d_P(p)<δ（near 真）；0 ⇔ d_P(p)=δ（near 真，cmp<=0）；+1 ⇔ d_P(p)>δ（near 假）。调用方判 near 的唯一公式是 result <= 0（或 result !== 1），严禁取 distance_sign 混用。",
    "失败状态": "按严格顺序抛 Q12Error：① partId 非 1..18 整数 → E_INVALID_PART_ID；② x,y,z 非有限 number → E_INVALID_COORD；③ delta 非有限 number 或 delta<=0（含 -0）→ E_INVALID_GEOMETRY；④ 内部候选/对账不变量失败 → E_NEAR_SDF_INVARIANT_VIOLATION（拟议新码，未获 G1 批准不得擅自加入生产码表；合法输入必须证明不可达）。绝不使用 E_UNRESOLVED_FAIL_CLOSED 或退役的 E_SDF_*。",
    "精确语义": "cmp = sign_exact(d_P(p) - δ)。执行顺序：①-③ 参数校验；④ 精确边界短路：仅当精确代数谓词证明 p∈∂Ω_P（不可用浮点 regionContains 代替）时直接返回 -1（因 δ>0 故 0<δ）；⑤ 调私有精确候选符号聚合核：对完备真实边界候选距离平方集合 {d_k²} 求 s_k=sign_exact(d_k²-δ²)，若任一 s_k<0 返回 -1，否则任一 s_k===0 返回 0，否则返回 +1。",
    "不变量": "① cmp<=0 ⇔ d_P(p)<=δ（严格 iff，无 epsilon、无近似、无回退）；② p∈∂Ω 且 δ>0 ⇒ cmp=-1（不是 0）；③ 输出值域 ⊆ {-1,0,1}；④ 与 partExactSdf 一致性：boundary_distance_sq 值换算后满足 sign_exact(d²-δ²)===cmp（内部私有核实现时不需真的构造公开证书对象）；⑤ 纯函数无副作用、同输入同输出（确定性）。",
    "对应数学证明": "T3 统一规格等价性定理（候选集完备+所有保留候选皆为真实边界点 ⇒ min_{q∈S}d(q)=d_P 与符号聚合定理 any(<0)/any(=0)/all(>0) 等价于 min 比较）；K 域平方单调等价引理（a,b>=0 ⇒ a<b⇔a²<b²）；L-DYADIC-DELTA 与 LEM-MIN-OF-CMP（18-part-reaudit.json shared_lemmas）。",
    "对应测试": "研究规格层：OWNT3_spec7_unified_comparator_verify（exit 0，tie 36/36、聚合 363/363、变异拒绝 20/20，unified-comparator-verification.json all_ok=true）及 T3_spec_verify_unified_comparator_final（exit 0）。生产正式测试：NOT-RUN（未实现）。未来 G3 必测边界点 cmp=-1、d=δ+2^-70 舍入陷阱、δ=0/-0/NaN/Inf 拒绝优先级、partId=19 拒绝、4 个已证 TORSO 原型假阳性点在新精确核下 cmp=+1。",
    "未来生产实现约束": "G2 白名单仅 regions.js/ruleVersion.js（G-P2F-PROOF PASS + G1 签署 + D-20 后）；内部热路径调私有零分配核，禁止逐粒子调公开 partExactSdf 或 BigInt 字符串解析重复构造常数（常数 Fraction 模块级初始化一次）。禁止 fround 参数。",
}, ["T3_SPEC_MD", "T3_UCV", "T3_SCHEMA", "DOC11", "T3_REAUDIT_JSON"])

add_iface("IF-PRO-03", "nearBoundaryMaskExactAt(x, y, z, rule)", "q12/regions.js（拟议新增导出，当前不存在）", "DOC-11 §2.1 L35、§3.3 L113-128；G1_DRAFT OD-01/02/03", "proposed_DOC11_DRAFT_NOT_EFFECTIVE", {
    "类型": "纯同步函数；参数 (x: Number, y: Number, z: Number, rule: 冻结规则版本对象)；返回无符号 32 位整数 Number（uint32）。",
    "维度": "3 维点坐标标量 + 1 个规则版本对象；输出 1 个 32 位无符号整字（仅 bit 0..17 语义有效，bit 18..31 恒 0）。",
    "单位": "输入 x,y,z 单位 u；阈值取 rule.near_boundary_band_u（单位 u，转精确 dyadic 值）；输出位掩码无量纲（第 b 位对应 part_id=b，位权 1<<(b-1)）。",
    "合法输入域": "① rule 必须通过 validateRuleVersion(rule)（含 OD-10 生效后的 M-VER-2 near_sdf_rule 绑定；boundary_guard_enabled=true 被拒）；② x,y,z 为有限 number（typeof number 且 Number.isFinite），且 Math.fround(x/y/z) 后仍有限（不溢出为 ±Infinity）。坐标口径为 E3 的 p_f32（先 fround）。**不检查网格域**（不校验点是否落在 [-0.5,0.5)×[-0.4,1.1)×[-0.3,0.3) 内）。",
    "输出值": "uint32 值 mask（0<=mask<=0x0003FFFF，经 >>>0），对 b=1..18 第 (b-1) 位为 1 当且仅当 cmp_b=sign_exact(d_b(q)-δ_rule)<=0，其中 q=(Math.fround(x),Math.fround(y),Math.fround(z))，δ_rule=rule.near_boundary_band_u 的精确 dyadic 值。与点在内/外无关。",
    "失败状态": "① validateRuleVersion 抛 E_GUARDED_DISABLED（boundary_guard_enabled===true 或 ===1，优先触发）或 E_RULE_VERSION_MISMATCH（未知/缺失 near_sdf_rule、form_constants 不匹配、其余 14 字段非法等），不替换默认 rule；② x/y/z 非有限 number 或 fround 后 ±Infinity 抛 E_INVALID_COORD（注意顺序：先 validateRuleVersion 后坐标校验）；③ 内部核不变量失败抛经批准的 E_NEAR_SDF_INVARIANT_VIOLATION（fail-closed 向上传播，绝不返回部分掩码）。",
    "精确语义": "E3 纯点公开接口：对 p_f32 点 q 逐部件独立计算 d_b(q)<=δ_rule 的真值并按位置位。它是 G4 后 attributeDense 在网格域内逐粒子写入 nearBoundaryMask[p] 的同一语义函数（E1==E3，DOC-11 L38/L128），但纯点函数本身不做网格域过滤；网格域外留 0 只由 attributeDense L356-363 负责（OD-02）。",
    "不变量": "① (mask & ~0x0003FFFF) === 0（高 14 位恒 0）；② 对每 b：((mask>>>(b-1))&1)===1 ⇔ d_b(q)<=δ_rule；③ 返回类型为 Number 且 Number.isInteger、>=0；④ 不修改 rule、不写任何全局可变缓存状态（WeakMap 规则校验缓存若经批准仅缓存纯校验结论）；⑤ 不使用 regionContains 预过滤或屏蔽；⑥ mode 0 下本纯函数仍按数学语义返回掩码（mode 0 不分配 near 数组是 attributeDense 层行为，DOC-11/OD-03），调用方不得在纯函数内自行按 mode 0 清零——需核对：DOC-11 §3.3 未把 near_boundary_mode===0 列为 nearBoundaryMaskExactAt 短路条件，故纯点函数恒按 band 计算，由调用方 attributeDense L347 决定是否需要数组。",
    "对应数学证明": "逐部件严格 iff 定理的按位合取定义与组合 OR 交换律；fround 在 E1（输入已 fround）上的幂等性（fround(fround(x))=fround(x)）；规则版本绑定函数正确性（M-VER-2 规格命题）。",
    "对应测试": "生产正式测试 NOT-RUN。研究规格验证：T3 统一比较器规格验证与 spec7（exit 0）覆盖掩码逐位与比较器一致性模型；未来 G3/G4 必测 fround 敏感点（x 与 Math.fround(x) 距离跨 δ）、fround 溢出如 1e300（number 有限但 fround→Infinity）抛 E_INVALID_COORD、域外纯点调用返回非零掩码而 attributeDense 同点留 0、mode 0 attributeDense nearBoundaryMask===null。",
    "未来生产实现约束": "G2 在 regions.js 实现（导出数 34→37），G4 才允许 denseGrid.js L391 调用它替换 computeNearBoundaryMask（删除私有 diagnosticSdfForPart/computeNearBoundaryMask，denseGrid 导出数保持 18）。热路径用私有 _nearMaskExactAtCore 零对象分配，WeakMap 缓存校验需属 G1 批准的内部实现；禁止新增 forbidden_arrays（nearFallbackMask 等）。",
}, ["DOC11", "G1_DRAFT", "T3_SPEC_MD", "SRC_ruleVersion", "SRC_denseGrid"], "mode 0 行为已按 DOC-11 §3.3/§5.1 消歧：纯函数算 near 位，attributeDense 层 mode 0 返回 null")

add_iface("IF-PRI-01", "_nearMaskExactAtCore(qx, qy, qz, bandDelta) 与 _compareBoundaryExactCore(partId, qx, qy, qz, deltaFrac)", "q12/regions.js 内部私有非导出函数（拟议，尚未实现）", "DOC-11 §3.3 L119-120（非导出，不占导出白名单）", "proposed_private_nonexport_helper", {
    "类型": "模块内部私有纯函数（不 export）：_nearMaskExactAtCore 返回 uint32；_compareBoundaryExactCore 返回整数 -1|0|+1。",
    "维度": "_nearMaskExactAtCore 3 个已 fround 坐标 + 1 个精确阈值；_compareBoundaryExactCore 1 个部件号 + 3 个坐标 + 1 个精确 dyadic 分数阈值；输出分别为 1 个 uint32 或 1 个三值整数。",
    "单位": "qx,qy,qz 单位 u；deltaFrac 为精确二进有理数（单位 u，用 BigInt num/den 或模块级预分解结构表示）；内部比较平方（u²）。",
    "合法输入域": "调用方已保证 qx,qy,qz 为有限 fround 后 Number、partId∈1..18、deltaFrac 为精确正 dyadic（>0）；内部函数不重复做公开参数错误码格式化。",
    "输出值": "_compareBoundaryExactCore 返回 sign_exact(d_P(q)-δ)；_nearMaskExactAtCore 返回 Σ_{b: cmp_b<=0} 2^(b-1) 的 uint32。",
    "失败状态": "只向调用方传播内部不变量异常（如 Sturm 对账不符），由公开包装函数转为批准的 Q12Error fail-closed 码；不自行返回默认 near。",
    "精确语义": "与公开 compare/nearBoundaryMaskExactAt 的非校验部分完全一致，省去重复 validateRuleVersion 与重复二进制分数解析，供公开接口与（G4 获批后的）E1 热路径共用。",
    "不变量": "零逐粒子对象分配（模块级复用 DataView/预建 BigInt 常数表）；b=1..18 固定升序聚合；所有算术精确（BigInt），无 Math.hypot/sqrt 浮点近似判 near。",
    "对应数学证明": "同 IF-PRO-02/03 的聚合与严格 iff 定理；去重校验不改变纯函数输出的函数扩展性引理。",
    "对应测试": "通过公开接口间接测试（白盒内部测试可在 G3 以模块内测试钩子或源码审计验证导出列表不含下划线私有名）；当前 NOT-RUN（未实现）。",
    "未来生产实现约束": "禁止 export（保证 regions.js 导出数精确为 37 而非更多）；nextUpDouble/nextDownDouble 若用于 FIA 也只能私有且位级精确。",
}, ["DOC11"])

add_iface("IF-PRI-02", "nextUpDouble / nextDownDouble（私有原语，不导出）", "q12/regions.js 内部私有函数（如 G1 批准 FIA 需要）", "DOC-11 §2.4 L62、§3.4 L130-132", "proposed_private_nonexport_helper_optional", {
    "类型": "私有纯函数 f(number): number（IEEE-754 binary64 位模式运算）；不导出。",
    "维度": "1 个 binary64 标量输入 → 1 个 binary64 标量输出。",
    "单位": "与输入坐标/距离同单位（浮点位级后继运算，无量纲缩放常数）。",
    "合法输入域": "有限 binary64 number（调用方保证已排除 NaN；私有约定输入非 NaN）。",
    "输出值": "nextUpDouble(x)：严格大于 x 的最小 binary64 数；nextDownDouble(x)：严格小于 x 的最大 binary64 数。特别地 nextUpDouble(+0)=Number.MIN_VALUE（位模式 0x1，2^-1074），nextDownDouble(-0)=-Number.MIN_VALUE（位模式 0x8000000000000001）；跨越 ±Infinity 时按 IEEE 后继定义（nextUpDouble(+Infinity)=+Infinity 或按私有有限域约定处理，若采用后者须在 G1 写明）。",
    "失败状态": "私有内部函数不对合法有限输入抛错；若收到 NaN 按私有约定返回 NaN 或抛 E_INVALID_COORD（G1 固定一种后不得再改）。",
    "精确语义": "严格位级 IEEE-754 相邻浮点数步进，用于区间运算向外取整，保证舍入区间包含精确数学值。",
    "不变量": "对非极值有限 x：nextDownDouble(x)<x<nextUpDouble(x) 且开区间 (nextDownDouble(x),nextUpDouble(x)) 内不存在其他 binary64 数；nextUpDouble 与 nextDownDouble 互逆（在非边界点 nextDownDouble(nextUpDouble(x))===x）；严禁 x+Number.EPSILON*x。",
    "对应数学证明": "IEEE-754 binary64 编码有序性引理（符号-尾数位整数映射在正数段单调、负数段反序）与 ULP 步进公式。",
    "对应测试": "未来 G3 单元测试：±0、MIN_VALUE、最小正规数 2^-1022 两侧、1.0、2^k 边界、最大有限数、±Infinity；当前 NOT-RUN。",
    "未来生产实现约束": "用模块级单例 ArrayBuffer(8)+DataView 或 BigUint64Array 共享缓冲，绝不每次 new ArrayBuffer；不加入导出列表（OD-09）。",
}, ["DOC11"])

add_iface("IF-EX-01", "validateRuleVersion(rule)", "q12/ruleVersion.js（既有导出，当前存在）", "q12/ruleVersion.js L186-217（L190-192 guard，L193 fail，L216 return rule）", "existing_production_unchanged", {
    "类型": "同步函数；1 个对象参数；成功返回传入的同一对象引用 rule（L216 `return rule`，不返回 boolean true，也不返回副本）。",
    "维度": "输入 1 个规则版本对象（预期含 14 个 RULE_FIELD_NAMES 字段及派生 id）；输出为该对象本身（引用同一性 ===）。",
    "单位": "字段各自单位：h_u 与 origin_u 单位 u，dims 无量纲网格计数，near_boundary_band_u 单位 u，其余为字符串/布尔/枚举/哈希。",
    "合法输入域": "非 null 且 typeof==='object' 的 rule；boundary_guard_enabled 不为 true/1；enc==='R3-01'；h（若定义）===h_u；h_u===0.005；origin_u 为长度 3 数组精确等于 [-0.5,-0.4,-0.3]；dims 精确等于 [200,300,120]；occupancy_rule==='O-3'；boundary_rule_mode==='strict_float32_actual_half_open'；boundary_guard_enabled===false；eps_boundary===null 且 eps_pos===null；near_boundary_mode∈{0,1}；near_boundary_band_u 为有限正 number；region_versions 为非数组对象；form_constants_sha256 匹配 /^[0-9a-f]{64}$/；metric_registry_version 为非空字符串。当前**不要求** near_sdf_rule 键。",
    "输出值": "原对象 rule（===rule，truthy）；不修改 rule 字段。",
    "失败状态": "抛 Q12Error：rule 非对象或任一字段不符（除 guard 外）→ code='E_RULE_VERSION_MISMATCH'；最优先特判：rule 为对象且 boundary_guard_enabled===true 或 ===1 时先抛 code='E_GUARDED_DISABLED'（L190-192 先于其他字段检查，如 rule.enc 错但同时 guard=true 则抛 E_GUARDED_DISABLED）。",
    "精确语义": "按当前 v1 r1.2 规则字段逐项严格相等性校验器；检查顺序固定（guard 最先），因此多错并存时抛出的错误码由源码顺序唯一决定。",
    "不变量": "成功当且仅当上述合取条件全真；纯函数（除抛异常外无副作用）；eps 字段恒 null；14 字段之外的额外自有属性（如 id）不影响返回但 id 本身不在本函数校验范围内。",
    "对应数学证明": "规格枚举判定器之程序正确性（逐行一一对应 L186-216 条件表）；D-18 拟议扩展的绑定不变量（未生效）。",
    "对应测试": "已由 Phase 1 现有 runner 覆盖（T3 日志化运行 PROD_run_phase1_tests_baseline_unchanged，子进程 exit 0，required 33 TV + 10 T = 656/656 断言 PASS，含 T 验收错误码测试）；但拟议 near_sdf_rule 校验尚未实现故对应新测试 NOT-RUN。",
    "未来生产实现约束": "G2 在 G1 签署+D-20 后于 L216 return 之前插入 M-VER-2 的 near_sdf_rule ∈ NEAR_SDF_RULE_BINDINGS 与 form_constants_sha256 匹配检查（复用 fail→E_RULE_VERSION_MISMATCH），不改 L190-192 guard 优先级；RULE_FIELD_NAMES 恒 14 不导出；ruleVersion.js 导出数恒 32。",
}, ["SRC_ruleVersion", "T3_PHASE1_BASE", "DOC11"])

add_iface("IF-EX-02", "buildRuleVersion(overrides = {})", "q12/ruleVersion.js（既有导出，当前存在）", "q12/ruleVersion.js L223-255（L236 region_versions 合并，L240-242 复制，L245-247 id 分支）", "existing_production_unchanged", {
    "类型": "同步工厂函数；0 或 1 个可选参数 overrides（默认 {}）；返回深冻结规则版本普通对象（冻结 origin_u, dims, region_versions 及顶层对象本身）。",
    "维度": "输入覆盖字典（最多 14 个已知规则字段键 + id 键）；输出对象含 RULE_FIELD_NAMES 的 14 个字段 + 派生属性 id（共 15 个自有键）。",
    "单位": "同 validateRuleVersion 各字段单位（h_u、origin_u、near_boundary_band_u 为 u）。",
    "合法输入域": "当前源码事实：默认 overrides={}；Object.assign 合并 overrides.region_versions（若传 null 则回退默认 5 键）；L240-242 只从 RULE_FIELD_NAMES 中非 region_versions 的键复制自有属性覆盖默认值（未知键忽略）；随后调 validateRuleVersion(merged)（因此 near_boundary_mode、band 等覆盖须通过校验）。当前 L245-247 **接受** overrides.id !== undefined 作为返回对象 id（不抛错）。注意若传 overrides=null，L236 `overrides.region_versions` 会抛原生 TypeError（当前无首行类型保护）。",
    "输出值": "冻结后的 merged 对象：id 为 overrides.id（若显式提供且 !==undefined），否则 'q12-r12-'+sha256Hex(utf8Bytes(canonicalRuleKey(merged))).slice(0,24)。当前 DEFAULT_RULE_VERSION（无覆盖）id='q12-r12-580b327dce6321feb979bef2'。",
    "失败状态": "merged 未过 validateRuleVersion 时抛对应 Q12Error（E_RULE_VERSION_MISMATCH 或 E_GUARDED_DISABLED）；当前若 overrides 为 null/undefined 以外的原始类型，JS 属性访问行为依 JS 规范（null 触发 TypeError）；未来拟议改为非普通对象抛 E_RULE_VERSION_MISMATCH。",
    "精确语义": "基于默认 r1.2 规则与合法覆盖构造缓存键唯一的规则对象；缓存兼容比较（canonicalRuleKey）只取 14 个 RULE_FIELD_NAMES 字段，不含 id（L170-178）。",
    "不变量": "返回对象 Object.isFrozen(merged)===true 且 origin_u/dims/region_versions 均冻结；ruleCachePayload(merged) 恰含 14 键；canonicalRuleKey 不受 overrides.id 影响（仅受 14 字段影响）。",
    "对应数学证明": "规范 JSON canonicalJson 键排序序列化（L143-148）确定性 + SHA-256 摘要绑定（FORM_CONSTANTS_SHA256 L150）保证同字段同派生 id。",
    "对应测试": "Phase 1 基线 runner 实测 PASS（T3 PROD_run_phase1_tests_baseline_unchanged exit 0，含池化缓存与 δ+1e-15 测试）；拟议 overrides.id 拒绝测试 seq 109 当前 NOT-RUN（未实施）。",
    "未来生产实现约束": "G2 拟议（DOC-11 §4.5）：首行加 overrides 非普通对象/数组拒绝（E_RULE_VERSION_MISMATCH）与 hasOwnProperty('id') 拒绝（E_RULE_VERSION_MISMATCH）；DEFAULT_REGION_VERSIONS 加 near_sdf_rule（5→6 键）使默认派生 id 自动改变（G1 签署前不把预测 hex 当既成事实）；导出数保持 32。",
}, ["SRC_ruleVersion", "DOC11", "T3_PHASE1_BASE"])

add_iface("IF-EX-03", "partIdToBitPosition(partId) 与 partIdToMask(partId)", "q12/ruleVersion.js（既有导出，当前存在）", "q12/ruleVersion.js L65-74", "existing_production_unchanged", {
    "类型": "同步纯函数；输入 1 个参数 partId；分别返回整数 Number（0..23）与无符号 32 位掩码 Number（2 的幂，uint32）。",
    "维度": "标量部件编号 → 标量位下标 / 标量 32 位单比特掩码。",
    "单位": "无量纲部件序号与位位置（1-based part_id 对 0-based bit_position）。",
    "合法输入域": "Number.isInteger(partId) 且 1<=partId<=24（**注意是 1..24 而非 1..18**：partIdToBitPosition L66 明确允许 19–24 粒子/辅助类编号）。",
    "输出值": "partIdToBitPosition 返回 partId-1；partIdToMask 返回 (1 << partIdToBitPosition(partId)) >>> 0（例如 partId=18 返回 0x00020000=131072，partId=24 返回 0x00800000）。",
    "失败状态": "partId 非整数或 <1 或 >24 时抛 Q12Error('E_INVALID_PART_ID', ...)。",
    "精确语义": "实现 R3-01 位编号约定：part_id b ↔ bit_position b−1 ↔ mask_bit 1u<<(b−1)（绝不使用历史 r2_1 的 1<<partId 错位编号，L61 历史字段仅对照禁止计算用）。",
    "不变量": "对合法 b：partIdToMask(b) === (1 << (b-1)) >>> 0 且 (partIdToMask(b) & (partIdToMask(b)-1)) === 0（单比特）；partIdToBitPosition(partIdToMask(b)) 不成立（参数域不同，勿反调）。",
    "对应数学证明": "24 部件注册表 PART_REGISTRY（L49-63）与 R3-01 双射映射表的一一对应定义。",
    "对应测试": "Phase 1 runner 向量与 T 测试已覆盖（基线 run 656/656 PASS，exit 0）。",
    "未来生产实现约束": "不得修改；但调用精确 SDF 的代码不能借用 partIdToMask 的 1..24 域来放宽 partExactSdf/compare 的 1..18 域限制。",
}, ["SRC_ruleVersion"])

add_iface("IF-EX-04", "primaryFromMask(m) 与 ctz32(m)", "q12/ruleVersion.js（既有导出，当前存在）", "q12/ruleVersion.js L84-97", "existing_production_unchanged", {
    "类型": "同步纯函数；输入 1 个 Number（按位运算转 uint32）；ctz32 返回 0..31 整数，primaryFromMask 返回 0..255 中特定值（255 或 1..18）。",
    "维度": "32 位掩码字 → 标量整数（位序号或主部件编号）。",
    "单位": "无量纲掩码位图与部件编号。",
    "合法输入域": "ctz32(m)：任意可经 ToUint32 转换的 m，但 (m>>>0)!==0（否则抛错）；primaryFromMask(m)：任意 m，内部自动 m&SEMANTIC_MASK。",
    "输出值": "ctz32 返回最低置位下标 c∈[0,31]；primaryFromMask 令 s=(m & SEMANTIC_MASK)>>>0，若 s===0 返回 255，否则返回 ctz32(s)+1（范围 1..18，跳过保留位与非身体位）。",
    "失败状态": "ctz32(0)（含 m=0x80000000? 否，0x80000000>>>0 非 0；仅 m>>>0===0 时）抛 Q12Error('E_INVALID_MASK', ...)；primaryFromMask 内部已判 s!==0 故不会触发 ctz32(0) 异常。",
    "精确语义": "从 18 位身体语义掩码中取最低位身体部件作为主归属（O-3 多部件重叠时的优先级规则），无身体归属时记 255（非部件编号）。",
    "不变量": "primaryFromMask 结果恒 ∈ {255}∪[1..18]；返回值要么 255（此时 (m&0x3FFFF)===0），要么 b 满足 (m & (1<<(b-1)))!==0 且对所有 1<=j<b 有 (m & (1<<(j-1)))===0。",
    "对应数学证明": "位图最低位提取与 SEMANTIC_MASK=0x0003FFFF 掩码投影的算术性质。",
    "对应测试": "Phase 1 基线 runner 实测 PASS（656/656，含归属与主部件一致性断言）。",
    "未来生产实现约束": "永不修改其语义；严禁把 near 掩码或含 EVALUATED 位未掩码的值直接当 geomMask 语义解释（函数内已 &SEMANTIC_MASK 防御）。",
}, ["SRC_ruleVersion", "T3_PHASE1_BASE"])

add_iface("IF-EX-05", "regionContains(partId, c)", "q12/regions.js（既有导出，当前存在）", "q12/regions.js L249-281（L250-253 校验，L256-278 switch）", "existing_production_unchanged", {
    "类型": "同步纯函数；参数 partId: Number，c: 长度 3 的 Number 数组（也兼容有 [0],[1],[2] 下标的类数组，但 assertFinite3 要求数组形式见源码）；返回严格布尔值 true/false。",
    "维度": "1 个部件编号 + 3 维点坐标向量 → 1 个布尔值。",
    "单位": "c 的坐标分量单位 u。",
    "合法输入域": "Number.isInteger(partId) 且 1<=partId<=18；assertFinite3(c,'E_INVALID_COORD') 要求 c 为长度 3 且每个元素 typeof==='number' 且 Number.isFinite 的坐标。",
    "输出值": "布尔值：当前 binary64 浮点谓词下 c 是否属于第 partId 个闭区域（switch 分发到 headContains、frustumFlatContains×2（part 3 OR）、ellipsoidContains、torsoShellContains、torsoInnerContains、handSolidContains、pelvisContains）。",
    "失败状态": "partId 非 1..18 整数抛 Q12Error('E_INVALID_PART_ID')；c 非长度 3 有限 number 数组抛 Q12Error('E_INVALID_COORD')。",
    "精确语义": "源码 R3-01 的 18 个浮点区域闭谓词 OR 定义（归属语义来源）。闭谓词用 <=（含等号归属闭域），无 epsilon。数学模型 R-DEC 是这些闭谓词的解析闭集化，但在边界 O(ulp) 邻域内 binary64 中间舍入可能与精确有理判据不同。",
    "不变量": "返回值恒为 boolean（switch 各分支均返回比较表达式布尔值，part 3 为两布尔 ||）；纯函数无副作用；对固定 partId 和精确 c 确定性。",
    "对应数学证明": "与几何原语 frustumFlatContains L120-129（t 不 clamp，t<0||t>1 false）、ellipsoidContains L101-103（ellipsoidQ<=1）、torsoShell/Inner L78-88、handSolidContains L229-245 的源码定义等价性（逐行转录核对）。",
    "对应测试": "Phase 1 runner 42 向量库中 33 个 required_vectors 与 T 测试覆盖归属/掩码行为（T3 实测 656/656 PASS，exit 0）；但精确 R-DEC 等号点与浮点 regionContains 一致性的 SC-01 软件证书测试 NOT-RUN。",
    "未来生产实现约束": "OD-05 裁定 regionContains 闭域布尔谓词一行不改（L46 DOC-11）；精确 near 内核**不得**用 regionContains 预过滤 near 位或替代精确边界短路（DOC-11 L106/L122）。",
}, ["SRC_regions", "T3_PHASE1_BASE", "DOC11"])

add_iface("IF-EX-06", "ellipsoidQ / ellipsoidContains / frustumFlatContains / taperedCapsuleContains（闭域浮点原语）", "q12/regions.js（既有导出，当前存在）", "q12/regions.js L91-103（ellipsoidQ/Contains）、L105-129（checkSegment/frustumFlatContains）、L132-140（taperedCapsuleContains）", "existing_production_unchanged", {
    "类型": "同步浮点几何谓词原语：ellipsoidQ 返回 Number（Q 值），其余三个返回 boolean。",
    "维度": "ellipsoidQ/ellipsoidContains 输入 x,y,z 3 个标量 + center 3 数组 + radii 3 数组；frustum/tapered 输入 x,y,z + A 3 数组 + B 3 数组 + 半径标量（rA,rMid,rB 或 rA,rB）。",
    "单位": "x,y,z,center,A,B 单位 u；radii/rA/rMid/rB/radius 单位 u；ellipsoidQ 输出 Q 无量纲（归一化平方和）；frustum 的 t 无量纲。",
    "合法输入域": "ellipsoidQ 要求 c、radii 为长度 3 数组、元素有限 number 且 radii>0，否则抛 E_INVALID_GEOMETRY（L92-96）——注意 ellipsoidQ/ellipsoidContains **不直接校验 x,y,z 有限性**（若 x=NaN 则 Q=NaN，NaN<=1 为 false）；frustumFlatContains/taperedCapsuleContains 经 checkSegment 校验 A,B 有限、L2>0 有限、半径有限>0（否则 E_INVALID_GEOMETRY，L105-115），t 分母 L2>0 保证不除零。",
    "输出值": "ellipsoidQ：dx²+dy²+dz²（binary64）；ellipsoidContains：Q<=1 布尔；frustumFlatContains：计算 t=((x-Ax)dx+...)/L2，若 t<0||t>1 立即 false（**t 不 clamp**），否则 r=rA(1-t)²+2·rMid·t(1-t)+rB·t² 且 ex²+ey²+ez²<=r²；taperedCapsuleContains：t **clamp** 到 [0,1]（L135 `t = t<0?0:(t>1?1:t)`），r=rA+(rB-rA)t，返回距离轴段平方<=r²。",
    "失败状态": "几何参数（中心/轴端点/半径/L2）非法抛 Q12Error('E_INVALID_GEOMETRY')；NaN 坐标不抛错而是因比较为 false 返回 false（ellipsoidQ 返回 NaN）。",
    "精确语义": "区分两类圆端/平端几何：frustumFlatContains 是**平端**变径圆台（端面在 t=0,1 平面截断，外部轴向超出 t∉[0,1] 直接 false，不把最近点投到圆心延长线帽上）；taperedCapsuleContains 是**圆端**胶囊（t clamp 到端点圆心，轴向超出端面部分由半球/圆球距离决定）。两者不可互换（R2 曾混淆胶囊与圆台端面）。",
    "不变量": "在合法几何参数与有限坐标下：frustumFlatContains 为 true 必有 0<=t<=1 与 ρ²<=r(t)²；taperedCapsuleContains 为 true 必有 clamp 后 0<=t<=1 与距离²<=r(t)²；r(t) 对二次 Bezier 在非负半径下非负（本模型四族参数已解析证明 min r>0）。",
    "对应数学证明": "欧氏投影与二次 Bezier 母线展开 r(t)=rA+(2(rMid-rA))t+(rA-2rMid+rB)t²（T3 build_18part_reaudit.py 已用精确 Fraction 核对 r_c,r_b,r_a 与 L²）；闭集并集与平截几何定义。",
    "对应测试": "Phase 1 归属向量基线测试 PASS（656/656）；浮点原语与精确 R-DEC 边界距离的差分测试 NOT-RUN（待 G2/G3）。",
    "未来生产实现约束": "保持导出签名与行为不变；精确 near 内核应从同一 SOURCE_FORM_CONSTANTS/源码常量表达式派生精确参数，禁止复制独立魔法数字导致漂移（DOC-11 L334）。",
}, ["SRC_regions", "T3_REAUDIT_JSON"])

add_iface("IF-EX-07", "bodyMaskAt(c, rule = null) 与 exactPointMask(p)", "q12/regions.js（既有导出，当前存在）", "q12/regions.js L284-300", "existing_production_unchanged", {
    "类型": "同步纯函数（除规则互斥异常外无副作用）；bodyMaskAt 2 参（第二参可选默认 null），exactPointMask 1 参；均返回 uint32 Number。",
    "维度": "3 维点/体素中心坐标向量 → 18 位身体语义位图（0..0x0003FFFF）。",
    "单位": "c/p 坐标单位 u；返回掩码无量纲。",
    "合法输入域": "c（或 p）满足 assertFinite3（长度 3 有限 number），否则 E_INVALID_COORD；rule 参数当前任意（包括 null、伪造对象）均被忽略。",
    "输出值": "m = 按 b=1..18 固定顺序若 regionContains(b,c) 则 OR 上 partIdToMask(b)，再 &SEMANTIC_MASK 后的 uint32；exactPointMask(p) 直接返回 bodyMaskAt(p)（rule 缺省 null）。",
    "失败状态": "c 非有限 3 向量抛 Q12Error('E_INVALID_COORD')；若结果 m 满足 (m & MUTEX_MASK)===MUTEX_MASK（MUTEX_MASK=0x60，即 TORSO_SHELL bit 0x20 与 TORSO_INNER bit 0x40 同时置位）抛 Q12Error('E_CORRUPT_VOXEL_MASK')（L291-293）。",
    "精确语义": "bodyMaskAt 计算当前点 c 的 O-3 语义归属掩码（不含 EVALUATED 位）；rule 形参虽在签名中但函数体未调用 validateRuleVersion(rule) 也未读取 rule（源码事实，调用方须知情，不能把自定义 rule 传给 bodyMaskAt 期待改变几何或互斥行为）。exactPointMask 是诊断用粒子点闭谓词归属（E(p)），不替代默认体素中心归属 geomMask（L297 注释）。",
    "不变量": "0 <= 返回值 <= 0x0003FFFF（(m & ~SEMANTIC_MASK)===0）；(m & MUTEX_MASK)!==MUTEX_MASK（凡正常返回绝不同时含 bit 5 与 bit 6）；返回纯函数结果与 rule 实参无关。",
    "对应数学证明": "源码区域谓词布尔 OR 与 N-1 互斥不变量（torsoShell rho∈[0.93,1] 与 torsoInner rho<=0.86 几何不交，ρ 单值使二者不能同时真）。",
    "对应测试": "Phase 1 runner 基线测试覆盖 bodyMaskAt 与互斥性（T3 PROD_run_phase1_tests_baseline_unchanged 实测 656/656 PASS，exit 0）；显式‘bodyMaskAt 忽略 rule 参数’的契约测试未单列为证书测试。",
    "未来生产实现约束": "签名与行为保留（DOC-11 §2.2 L46 不改 bodyMaskAt）；若未来想启用 rule 校验属接口行为变更，须单独提影响分析由 Owner 批准，本轮不修改。near 计算绝不写 bodyMaskAt。",
}, ["SRC_regions", "SRC_ruleVersion", "T3_PHASE1_BASE"])

add_iface("IF-EX-08", "sphereSdf(x, y, z, center, radius) 与 nearBoundaryDiagnostic(sdfValue, bandU = NEAR_BOUNDARY_BAND_U)", "q12/regions.js（既有导出，当前存在）", "q12/regions.js L439-446", "existing_production_unchanged", {
    "类型": "同步浮点函数：sphereSdf 5 参返回 Number（可负可正可为 NaN）；nearBoundaryDiagnostic 1~2 参返回 boolean。",
    "维度": "sphereSdf：3 维坐标标量 + 3 维中心数组 + 标量半径 → 标量有符号近似距离；nearBoundaryDiagnostic：1 个 SDF 标量 + 1 个可选带宽标量 → 1 个布尔值。",
    "单位": "x,y,z,center 分量、radius、sdfValue、bandU 均为长度单位 u；sphereSdf 返回值为长度 u。",
    "合法输入域": "sphereSdf 源码不校验参数（NaN 坐标或负 radius 会算出 NaN 或其他数）；nearBoundaryDiagnostic 对任意 sdfValue、bandU 调用，内部先判 typeof sdfValue==='number' && Number.isFinite(sdfValue)。bandU 默认常量 NEAR_BOUNDARY_BAND_U=0.004330127018922193。",
    "输出值": "sphereSdf：Math.hypot(x-center[0], y-center[1], z-center[2]) - radius（binary64 浮点值）；nearBoundaryDiagnostic：Math.abs(sdfValue) <= bandU（仅当 sdfValue 为有限 number 时可能 true，否则恒 false）。",
    "失败状态": "不主动抛 Q12Error（参数非法或 NaN 时 nearBoundaryDiagnostic 安全返回 false，sphereSdf 可能返回 NaN）。",
    "精确语义": "仅用于 OD-06=iii+i 纯球夹具 synthetic_sphere_pure_sdf 与旧近似诊断展示：对有符号近似距离 sdf 做浮点绝对值 <= 浮点带宽比较。它**不是** P2-1 无符号边界距离 d_P 的精确 iff（且对称 abs 语义与单侧距离语义在内部深区表现不同，不能混用）。",
    "不变量": "若 sdfValue 非有限或 bandU 为负，nearBoundaryDiagnostic 返回 false；sphereSdf 对精确球几何的误差受 Math.hypot 舍入（实测非正确舍入比例显著）与减法抵消影响。",
    "对应数学证明": "球解析 SDF 公式 ||p-c||-R 的 binary64 浮点近似；P2-1 比较器规格明确将其与精确 d_P 区分。",
    "对应测试": "Phase 1 基线 runner 中纯球夹具 T-05/T 测试已 PASS（656/656，exit 0）；这不证明它满足 18 部件精确 iff。",
    "未来生产实现约束": "OD-06 iii+i 与 DOC-11 §2.2 L41-45：**必须保留导出且行为不变**（不能退役，否则破坏纯球夹具轨道和导出数 34→37 计数）；但 denseGrid.js 在 G4 移除对其 import，精确 near 绝不调用它。",
}, ["SRC_regions", "DOC11", "T3_PHASE1_BASE"])

add_iface("IF-EX-09", "diagnosticSdfForPart(partId,x,y,z) 与 computeNearBoundaryMask(x,y,z,rule)（当前私有近似诊断）", "q12/denseGrid.js（非导出私有函数，当前存在）", "q12/denseGrid.js L278-308", "existing_private_production_approximation", {
    "类型": "模块内部私有函数（未 export）：diagnosticSdfForPart 返回 Number 或 null；computeNearBoundaryMask 返回 uint32 Number。",
    "维度": "partId + 3 坐标 → 标量近似 SDF 或 null；3 坐标 + rule → 1 个 32 位掩码。",
    "单位": "输入 x,y,z 单位 u；返回近似 SDF 标称单位 u，但 part 6/7 乘了经验系数 0.2/0.14 仅为径向诊断尺度（不是真实欧氏边界距离尺度保证）。",
    "合法输入域": "当前由 attributeDense 内部以有限 p_f32 坐标和合法 rule 调用；diagnosticSdfForPart 对任意 partId 走 switch。",
    "输出值": "diagnosticSdfForPart：仅 partId=1 返回 sphereSdf(x,y,z,[0,0.9,0.01],0.1225)（把非球 HEAD 近似成半径 0.1225 球）；partId=6 返回 (rho-0.965)*0.2（rho 为 null 则返回 null）；partId=7 返回 (rho-0.86)*0.14；**其余 15 个部件全返回 null**。computeNearBoundaryMask：对 b=1..18 若 sdf!==null 且 nearBoundaryDiagnostic(sdf,rule.near_boundary_band_u) 则 OR 上 (1<<(b-1))>>>0。",
    "失败状态": "自身不抛业务异常（依赖内部 sphereSdf/torsoRho 行为）。",
    "精确语义": "纯演示/诊断近似 OR：既不是到真实 ∂Ω_b 的距离，又遗漏 15/18 部件位（连 part 4,5 等简单椭球都返回 null 不置位）。它不满足 Owner 裁定的 P2-1（near_bit=1 ⇔ d_b(p)<=δ 对全部 18 部件精确成立）。",
    "不变量": "返回掩码高 14 位为 0；对 partId∉{1,6,7} 永不因诊断函数置位（恒 0 子集）；不修改归属数组。",
    "对应数学证明": "无精确 iff 证明（近似启发式，非 P2-1 定理对象）。",
    "对应测试": "Phase 1 旧 runner 未要求 18 部件精确 near，故旧基线 PASS 不覆盖本缺陷。",
    "未来生产实现约束": "按 DOC-11 §2.4 L64 与 §5.1 L254：G4 接入时（须 G-P2F-PROOF PASS、G1 签署、D-20 与 G4 阶段授权）连同 L391 一起替换为 nearBoundaryMaskExactAt 并删除这两个私有函数；因从未导出，删除后 denseGrid.js 导出数仍 18。本轮未修改。",
}, ["SRC_denseGrid", "DOC11"])

add_iface("IF-EX-10", "attributeDense(pos, originPart, rule = buildRuleVersion(), options = {})", "q12/denseGrid.js（既有导出，当前存在）", "q12/denseGrid.js L318-430（L320 validate，L324 fround，L347 near 分配，L356-363 域外，L391 near 写入，L396-425 返回）", "existing_production_unchanged", {
    "类型": "同步主入口函数；参数 pos（粒子位置可迭代/数组结构，经 preValidateAndFlattenPos 展开）、originPart（来源部件编号数组/可规范化输入）、rule（默认 buildRuleVersion()）、options（可选配置对象）；返回包含 11 个顶层键的普通对象。",
    "维度": "输入 N 个粒子（n 可变，测试规模如 N=250,000）；内部网格 N_CELLS=7,200,000 体素（200×300×120）；输出 11 个顶层字段：voxelMask(Uint32Array 7.2M), geomMask(Uint32Array n), domainValid(Uint8Array n), particleStatus(Uint8Array n), primaryGeom(Uint8Array n), originPart(内部副本), exactMask(Uint32Array n 或 null), nearBoundaryMask(Uint32Array n 或 null), stats(6 键), summary(19 键), run_metadata(9 键)。",
    "单位": "pos 与 origin_u/h_u 坐标单位 u；n 为粒子数计数；stats/summary 为计数与比值；arrays_bytes 单位为字节（公式 N_CELLS*4 + n*8 + (exactMask?n*4:0) + (nearBoundaryMask?n*4:0)）。",
    "合法输入域": "rule 通过 validateRuleVersion（且 L321 二次 guard 检查）；pos 经 preValidateAndFlattenPos 全量预校验（非有限坐标/NaN/Inf 在任何网格写入前拒绝）；originPart 经 normalizeOriginPart 校验并复制（绝不写调用方 originPart）；options.voxelMask 若提供必须 instanceof Uint32Array 且 length===N_CELLS，否则抛 E_INVALID_VOXEL_BUFFER；options.near 由 rule.near_boundary_mode 控制（0 或 1）。",
    "输出值": "11 键对象。当前事实：near_boundary_mode===0 时 nearBoundaryMask 为 null（OD-03）；===1 时为 Uint32Array(n)，L391 当前写入私有 computeNearBoundaryMask 近似诊断值。域内 geomMask 为体素中心 O-3 归属（缓存读/写 voxelMask 带 EVALUATED 位，输出掩码为语义值），域外 geomMask=0、domainValid=0、primaryGeom=255、particleStatus=3、nearBoundaryMask[p]=0。",
    "失败状态": "validateRuleVersion 错误码（E_GUARDED_DISABLED / E_RULE_VERSION_MISMATCH）；坐标非法 Q12Error（预校验失败保证 no_grid_write=true）；voxelMask 类型/长度不符 E_INVALID_VOXEL_BUFFER；内部谓词互斥异常 E_CORRUPT_VOXEL_MASK。未来精确接入后若内核抛 E_NEAR_SDF_INVARIANT_VIOLATION 应 fail-closed 整体失败向上抛（严禁 catch 默认 near=0）。",
    "精确语义": "OD-01/02/03/05 下的网格归属与可选 near 数组载体：OD-01 E1 坐标用 p_f32（flat 中已是 fround 值）；OD-02 网格域外 near=0 表示未评估（不是证明 far）；OD-03 near 是每粒子一个 32 位字低 18 位部件位（bit 18..31 恒 0），mode 0 为 null；OD-05 near 绝不反向影响 geomMask/归属/primary/status/summary。当前 near 数值内容仍是近似诊断而非 P2-1 精确 iff（实现缺口，不是裁定改变）。",
    "不变量": "顶层键数恒 11（禁增 nearFallbackMask/nearIndeterminateMask/nearEvalValid 或 verdict）；summary 恒 19 键、stats 恒 6 键、run_metadata 恒 9 键；mode 0 nearBoundaryMask===null 且零 near SDF 调用；域外粒子 nearBoundaryMask[p]===0 且 voxelMask[idx] 不被域外下标访问（ix/iy/iz 越界在 L356 拦截）；near 写入不改变 voxelMask/geomMask/summary 的任何字节。",
    "对应数学证明": "O-3 体素中心映射与缓存一致性（readOrComputeVoxel L374、resetPooledGrid canonicalRuleKey 失效键 L170-178）；E1 与 E3 一致性证明（仅当 G4 接入后 L391 对域内调用 nearBoundaryMaskExactAt 且 x,y,z 已是 p_f32 时 fround 幂等，E1[p]==E3(q) 对域内 p 成立）。",
    "对应测试": "当前未改生产代码上已由 T3 日志化执行 PROD_run_phase1_tests_baseline_unchanged 实测：子进程 exit_code=0, timed_out=false, duration_s=8.3514s；33 个 required_vectors（240 断言）+10 个 required_t（416 断言）=43/43 项、656/656 断言 PASS，phase1_acceptance_criteria_met=true；基线 ZIP 37/37 成员核验 all_ok=true。注意该 PASS 只证明旧 Phase 1 规格与基线未破坏，**不证明** P2-1 精确 iff（TV-NEAR-01/02 不在该 33 向量内，精确 near 测试 NOT-RUN）。",
    "未来生产实现约束": "严格分阶段白名单：G2 只准改 regions.js 与 ruleVersion.js（本文件 denseGrid.js 在 G2 **不能改**）；G4 才准在获 G1 签署、D-20、G-P2F-PROOF PASS 及 G4 授权后把 L391 改为 nearBoundaryMaskExactAt(x,y,z,rule)、L44 import 调整并删两个私有近似函数（导出数保持 18、键数 11/19/6/9 与 arrays_bytes 公式不变、P-BASE-1 保持 L417 baseline_zip_sha256 为 r1.2 ZIP 锚点）；G5 才准改 runner 与接入经批准的新基线。",
}, ["SRC_denseGrid", "SRC_ruleVersion", "DOC11", "G1_DRAFT", "T3_PHASE1_BASE"])

# ============================================================================
# 4. Interface conflicts & impact analysis (no upstream/frozen file edited)
# ============================================================================
conflicts = [
    {"conflict_id": "IC-01", "topic": "partExactSdf 签名与返回结构",
     "upstream_or_r2_claim": "R2 G2 准备包与 R2 certificates-144.json output_semantics：partExactSdf(partId, p) 返回 {distance_sign, cmp, proof_kind} 3 键；R2 L9 附近写 distance_sign=sign(d)",
     "t3_unified_spec": "DOC-11 标准：partExactSdf(partId, x, y, z)（恰 4 个形参：partId, x, y, z），返回 9 字段深冻结合同对象（无顶层 cmp/proof_kind，distance_sign 为内外侧向 -1/0/+1）",
     "verification": "T3 unified-comparator-verification.json 实测 G2 3 键对象被 Schema 拒绝（20 负向变异全拒）",
     "action_and_authority": "修正研究准备伪代码与 G2 申请模板以回归 DOC-11（不改 DOC-11 原文）；G2 代码仍须 G1 签署+D-20。",
     "status": "SPEC_RESOLVED_IN_T3__UPSTREAM_HISTORICAL_FILES_UNCHANGED"},
    {"conflict_id": "IC-02", "topic": "nearBoundaryMaskExactAt 参数个数与顺序",
     "upstream_or_r2_claim": "R2 G2：nearBoundaryMaskExactAt(p, delta)（2 参数组）",
     "t3_unified_spec": "nearBoundaryMaskExactAt(x, y, z, rule)（4 个形参），rule 经 validateRuleVersion 取 near_boundary_band_u，内部 fround",
     "verification": "DOC-11 L35/L113-128 原文核对",
     "action_and_authority": "统一采用 4 参签名；拒绝 G2 草案中的 2 参写法；G1 签署时写入正式 approved-spec-lock。",
     "status": "SPEC_RESOLVED_IN_T3__G1_SIGNATURE_PENDING"},
    {"conflict_id": "IC-03", "topic": "compareBoundaryDistanceToDelta 参数个数与 δ 合法域",
     "upstream_or_r2_claim": "部分 R2 草案写 compareBoundaryDistanceToDelta(partId, p, delta)，且 144 格 input_domain 限定 δ∈{δ_dec, δ_f64}（T3 实测 144/144 格含该限定）",
     "t3_unified_spec": "5 个标量形参 (partId, x, y, z, delta)，δ 合法域为任意有限 binary64 number 且 δ>0（含 band_u+1e-15），按精确 dyadic 值解释",
     "verification": "R2 144 字段实测 144/144 限定 δ 二元集；DOC-11 L34/L105 与 T3 144 input_domain 对照",
     "action_and_authority": "T3 144 准备材料 input_domain 已写明通用 δ>0 域并保留对 R2 历史限定的审计注记；生产签名待 G1 锁定。",
     "status": "SPEC_RESOLVED_IN_T3__PRODUCTION_PENDING"},
    {"conflict_id": "IC-04", "topic": "distance_sign 与 cmp 混用 / 边界点返回值",
     "upstream_or_r2_claim": "R2 伪代码 boundary 短路 cmp=-1 后又有 return {cmp...}；distance_sign 写 signExact(min_k dist²)（恒 >=0）；DOC-08 L193 写 -0/+0 sign=0；部分文本把边界点写 cmp=0",
     "t3_unified_spec": "distance_sign=-1/0/+1（内/边界/外，(0,0) 与 (0,+1) 对不可达：boundary 点 distance_sign=0 但 δ>0 时 cmp=-1）；cmp=sign_exact(d_P-δ)，边界短路返回整数 -1；cmp=0 只在精确 d=δ 时",
     "verification": "T3 unified-comparator-verification.json 可达 7 对真值表与 363 聚合断言通过",
     "action_and_authority": "以 T3 规格与 Schema 为唯一口径；DOC-08/R2 历史文件只读不改，出具勘误登记。",
     "status": "SPEC_RESOLVED_AND_VERIFIED"},
    {"conflict_id": "IC-05", "topic": "失败状态与错误码白名单",
     "upstream_or_r2_claim": "R2 G2 使用 E_UNRESOLVED_FAIL_CLOSED；FPL-04 旧提案 E_SDF_UNAVAILABLE/E_SDF_PART_NOT_CERTIFIED；TORSO 原型抛裸 AssertionError('denominator zero...') 或 UNRESOLVED 字符串",
     "t3_unified_spec": "复用 5 既有码（E_INVALID_PART_ID, E_INVALID_COORD, E_INVALID_GEOMETRY, E_RULE_VERSION_MISMATCH, E_GUARDED_DISABLED）+ 拟议唯一新增 E_NEAR_SDF_INVARIANT_VIOLATION（proposed_new，fail-closed 不可吞）；退役两码禁用",
     "verification": "DOC-11 §6.1-6.3 与 G1_DRAFT error_codes_whitelist；T3 AST 实测 torso_near ast.Try=0 与 L1238 Raise",
     "action_and_authority": "E_NEAR_SDF_INVARIANT_VIOLATION 仍须 Owner/G1 正式批准且软件证书证明合法输入下可达率为 0，否则不得进入生产。",
     "status": "SPEC_DEFINED__NEW_ERROR_CODE_APPROVAL_AND_UNREACHABLE_PROOF_OPEN"},
    {"conflict_id": "IC-06", "topic": "导出数量与私有核位置张力",
     "upstream_or_r2_claim": "DOC-04/DOC-11 §2.3 写 regions.js 导出数 34→37（3 新导出全在 regions.js）；G1 DRAFT modules_and_files_whitelist / FPL 某些条目曾提议将部分函数作私有非导出",
     "t3_unified_spec": "按 OD-09 最小必要导出与 DOC-11 §2.3 固定：regions.js 恰新增 3 个公开导出（34→37）；_nearMaskExactAtCore、_compareBoundaryExactCore、NEAR_SDF_RULE_BINDINGS、nextUp/Down 均私有非导出；ruleVersion.js 恒 32、denseGrid.js 恒 18、hash.js 恒 8（总 92→95）",
     "verification": "DOC-11 L27-56 与 ruleVersion.js 实测 32 导出",
     "action_and_authority": "G1 签署稿必须明确最终 export whitelist；若 Owner 改选把部分公开函数私有化，须同步修订 expected_namespace_export_counts（当前未改任何源码）。",
     "status": "T3_CHOICE_DOC11_37_EXPORTS__OWNER_G1_FINAL_CONFIRMATION"},
    {"conflict_id": "IC-07", "topic": "原型 E1/近邻短路在精确等号上的伪 cmp=0",
     "upstream_or_r2_claim": "TORSO torso_top_curved 等处仅凭 best_ub==δ²（距离上界等于 δ²）或数值残差判 cmp=0",
     "t3_unified_spec": "cmp=0 必须证明 d_P(p)=δ 精确等号（如精确有理相等或 Sturm–Tarski 区间根处符号精确为 0）；仅凭区间上界等号不能证 cmp=0",
     "verification": "T3 TORSO 11 项报告与统一规格 §等价性证明",
     "action_and_authority": "研究原型算法规格修正建议已给出；原型源码作为历史证据快照保留，生产未实现。",
     "status": "SPEC_RULE_SET__PROTOTYPE_FIX_NOT_REQUIRED_FOR_PRODUCTION_GATE_WITHOUT_NEW_PROOF"},
]

# ============================================================================
# Assemble & self-check
# ============================================================================
summary = {
    "interfaces_total": len(interfaces),
    "proposed_public_interfaces": sum(1 for i in interfaces if i["kind"] == "proposed_DOC11_DRAFT_NOT_EFFECTIVE"),
    "review_points_count": len(review_points_12),
    "mapping_chains_count": len(chains),
    "chain_stage_count": len(STAGES),
    "interface_11_fields_all_present": True,
    "production_code_modified": False,
    "all_three_proposed_exports_present_in_production_now": False,
}

data = {
    "schema": "q12-t3-mathematical-to-software-semantic-mapping/v1",
    "scope_note": "研究规格统一与源码事实映射；所有【拟议设计】均未生效、未实施。生产代码 0 字节修改。接口语义唯一基准为 DOC-11 + G1 裁定方向，R2/FPL-04 冲突写法仅作影响分析登记。",
    "chain_stages_order": STAGES,
    "summary": summary,
    "mapping_chains": chains,
    "review_points_12": review_points_12,
    "interface_11_field_names": F11,
    "interfaces": interfaces,
    "interface_conflicts_impact_analysis": conflicts,
    "references": REF,
}


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", "<br>")


md = []
md.append("# 数学语义到未来软件接口完整映射与接口规格报告（T3）\n")
md.append("> **性质声明**：本报告统一研究规格与软件接口映射，**不构成 G1 批准、不授权 G2/G4 实施**。当前生产 `q12/ruleVersion.js`、`regions.js`、`denseGrid.js`、`hash.js` 与 runner 的 SHA-256 与行号行为均保持原样；3 个拟议接口在当前生产代码中**不存在**。所有证据引用 SHA-256 均由本构建脚本现场读取计算并写入 `semantic-mapping.json` 的 `references`。\n")
md.append("## 0. 汇总与消歧原则\n")
md.append("- 映射链覆盖组数：**%d**（含 7 椭球、5 圆台、HEAD、CLAV、TORSO_SHELL、TORSO_INNER、HAND_L、HAND_R、跨部件组合、规则版本与阈值）。" % len(chains))
md.append("- 接口规格条数：**%d**（拟议公开 3 个 + 拟议私有核/原语 %d 个 + 现有生产公开/私有接口 %d 个）；每个接口严格 **11 个必填字段**。" % (
    len(interfaces),
    sum(1 for i in interfaces if i["kind"].startswith("proposed_private")),
    sum(1 for i in interfaces if i["kind"].startswith("existing")),
))
md.append("- **命名消歧三条铁律**：`distance_sign ∈ {-1,0,+1}` 是内外侧向符号（内 `-1`/边界 `0`/外 `+1`），绝不是 `sign(d_P)`；`cmp = sign_exact(d_P(p) - δ) ∈ {-1,0,+1}` 是距离减阈值的比较结果，`near ⇔ cmp <= 0`（边界点 `δ>0` 时 `cmp=-1` 而非 `0`）；`d_P(p)=dist(p,∂Ω_P)` 是无符号边界距离（内部点也 `>0`，不是到实心区域的 0 距离）。")
md.append("- **坐标口径消歧**：`partExactSdf` 与 `compareBoundaryDistanceToDelta` 为底层原语/审计接口，**不 `Math.fround`**（按传入 binary64 精确 dyadic 值）；`nearBoundaryMaskExactAt` 是 E3 点级公开接口，先 `validateRuleVersion` 再 `Math.fround`（`p_f32`，与 E1 `flat` 一致），fround 溢出为 `±Infinity` 抛 `E_INVALID_COORD`。\n")

md.append("## 1. 七环节映射链（数学定义 → 算法命题 → 研究实现 → 软件接口规格 → 软件证书 → 正式测试 → 生产代码位置）\n")
for c in chains:
    md.append("### %s · %s\n" % (c["chain_id"], c["title"]))
    md.append("- **适用 part_id**：%s" % (", ".join(map(str, c["part_ids"])) if c["part_ids"] else "全局规则参数（不绑定具体单一 part）"))
    md.append("- **总体状态**：`%s`" % c["overall_status"])
    md.append("\n| 环节 | 精确映射与证据定位 |")
    md.append("| --- | --- |")
    for st in STAGES:
        md.append("| **%s** | %s |" % (st, esc(c["stages"][st])))
    md.append("\n- **已闭环环节**：%s。" % "；".join(c["closed_links"]))
    md.append("- **未闭环/阻断环节**：%s。" % "；".join(c["open_links"]))
    md.append("- **证据引用键（SHA-256 见附录 references 表）**：%s\n" % ", ".join("`%s`" % k for k in c["evidence_refs"]))

md.append("## 2. 12 项语义审查点逐项核对（按任务 L259–270 原序）\n")
md.append("| # | 审查点 | 数学语义 | 实际 binary64 / 软件语义 | 差异与历史缺陷 | T3 统一规则 | 状态 |")
md.append("| ---: | --- | --- | --- | --- | --- | --- |")
for r in review_points_12:
    md.append("| %d | %s | %s | %s | %s | %s | `%s` |" % (
        r["index"], esc(r["review_point"]), esc(r["math_semantics"]), esc(r["software_binary64_semantics"]),
        esc(r["mismatch_and_historical_defect"]), esc(r["t3_unified_rule"]), r["status"]))
md.append("")

md.append("## 3. 接口逐一规格（每项严格 11 字段）\n")
for it in interfaces:
    md.append("### %s · `%s`\n" % (it["interface_id"], it["name"]))
    md.append("- **所在模块 / 状态**：`%s`（`%s`）" % (it["module"], it["kind"]))
    md.append("- **源码/规格锚点**：%s" % it["source_or_spec_anchor"])
    md.append("- **消歧说明**：%s\n" % it["ambiguity_resolution_note"])
    md.append("| 字段 | 规格内容 |")
    md.append("| --- | --- |")
    for k in F11:
        md.append("| **%s** | %s |" % (k, esc(it["specification_11_fields"][k])))
    md.append("\n- **证据引用键**：%s\n" % ", ".join("`%s`" % k for k in it["evidence_refs"]))

md.append("## 4. 历史规格冲突影响分析（只出分析，不擅自改冻结/上游文件）\n")
md.append("| ID | 议题 | 历史冲突写法 | T3 统一口径 | 机器/原文核验 | 处理与权限路径 | 状态 |")
md.append("| --- | --- | --- | --- | --- | --- | --- |")
for cf in conflicts:
    md.append("| %s | %s | %s | %s | %s | %s | `%s` |" % (
        cf["conflict_id"], esc(cf["topic"]), esc(cf["upstream_or_r2_claim"]), esc(cf["t3_unified_spec"]),
        esc(cf["verification"]), esc(cf["action_and_authority"]), cf["status"]))
md.append("")

md.append("## 5. 附录：证据引用键、相对路径与 SHA-256 全表\n")
md.append("| 引用键 | 相对路径（相对 Jarvis 根） | 字节数 | SHA-256 | 锚点说明 |")
md.append("| --- | --- | ---: | --- | --- |")
for k in sorted(REF.keys()):
    v = REF[k]
    md.append("| `%s` | `%s` | %d | `%s` | %s |" % (k, v["path_from_jarvis_root"], v["bytes"], v["sha256"], esc(v["anchor_note"])))
md.append("")

with open(os.path.join(MAP_DIR, "semantic-mapping.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
with open(os.path.join(MAP_DIR, "数学到软件语义映射与接口规格报告.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(md))

print(json.dumps({"summary": summary, "refs_count": len(REF)}, ensure_ascii=False))
