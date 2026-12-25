# -*- coding: utf-8 -*-
import hashlib
import json
import os

T3 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(T3, "other-complex-parts")
os.makedirs(OUT, exist_ok=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def ev(rel_t3):
    return {"path_in_package": rel_t3, "exists": os.path.isfile(os.path.join(T3, rel_t3)),
            "sha256": sha(os.path.join(T3, rel_t3)) if os.path.isfile(os.path.join(T3, rel_t3)) else None}


S151 = os.path.dirname(T3)
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")

torso_sum = json.load(open(os.path.join(T3, "TORSO-proof-closure/data/torso-closure-summary.json"), encoding="utf-8"))
hand_sum = json.load(open(os.path.join(T3, "HAND-proof-closure/hand-closure-summary.json"), encoding="utf-8"))

evidence = [
    ev("TORSO-proof-closure/data/torso-closure-summary.json"),
    ev("TORSO-proof-closure/TORSO-11项闭环与原型缺口审计报告.md"),
    ev("TORSO-proof-closure/data/torso-phantom-seam-certified-counterexample.json"),
    ev("TORSO-proof-closure/data/torso-erratum-and-static-ast-verification.json"),
    ev("TORSO-proof-closure/data/torso-lateral-skip-instrument-v2.json"),
    ev("TORSO-proof-closure/data/torso-inner-switch-and-smoothness.json"),
    ev("HAND-proof-closure/hand-closure-summary.json"),
    ev("HAND-proof-closure/HAND-8项专项审查与证明闭环状态报告.md"),
    ev("HEAD-resultant-degree-proof/head-closure-summary.json"),
    ev("HEAD-resultant-degree-proof/head-symmetry-axis-drift-verification.json"),
    ev("CLAV-boundary-set-proof/clav-closure-summary.json"),
    ev("strict-iff-comparator-unified-spec/unified-comparator-verification.json"),
    ev("144-software-certificate-obligations/144-obligations-preparation.json"),
    ev("144-software-certificate-obligations/complex-6-extra-72-obligations.json"),
]
for r in evidence:
    assert r["exists"] and r["sha256"]

hand_r_mirror_proof = (
    "R-DEC 下令 M(x,y,z)=(-x,y,z)。源码 regions.js L195-197/L232：part 16 (s=-1) 的 palm 局部向量为 "
    "lx_L = x - (-1)p_x = x + p_x, lz = z - p_z，旋转角 -0.21；part 17 (s=+1) 在镜像点 x'=-x 处 "
    "lx_R = -x - p_x = -lx_L，旋转角 +0.21。由 rotY(x,z,a)=(x cos a + z sin a, -x sin a + z cos a) 得 "
    "rotY(-lx, lz, +a) = (-x_1, y_2) 其中 (x_1, y_2) = rotY(lx, lz, -a)（因 cos 偶、sin 奇，直接展开："
    "(-lx)cos a + lz sin a = -(lx cos a - lz sin a)，而 -lx sin a + lz cos a 两侧完全相同）。"
    "椭球成员 Q 仅含平方项，对第一分量取负不变；fingerSegs/thumb 端点的 x 坐标均带因子 s 且 A,B 同步变换，"
    "taperedCapsuleContains 的距离平方亦只含 ex²。故 Ω_{17} = M(Ω_{16}) 在 R-DEC 实代数模型中精确成立（HR-1 等距定理）。"
    "注意：该定理搬运的是几何与数学命题，不自动消除 HAND_L 原型中的未实现分支——若原型对两部件实现不同步，镜像对称本身也需在生产实现后验证。"
)

p7_items = {
    "part_id": 7, "name": "TORSO_INNER", "why_in_4_5": "六复杂部件 {1,3,6,7,16,17} 按四族组织为 HEAD{1}/CLAV{3}/TORSO{6,7}/HAND{16,17}；任务 4.1–4.4 以族名展开后，4.5‘其余两个复杂部件’对应各双成员族的第二成员 part 7（TORSO 族）与 part 17（HAND 族），同时 4.5 要求把开放事项扩展到全部 18 部件。",
    "geometry_exact": "torsoInnerContains (regions.js L84-88) = torsoSolidDiagnostic ∧ rho <= 86/100 ∧ y ∈ [-57/200, 47/100]；闭集等价于 {y ∈ [-57/200,47/100], y <= torsoTop(x), rho <= 86/100}。侧曲面尺度 c=86/100，底盖平面 y=-0.285（注意 -0.285 不是 torsoR 分段 knot），顶平盖 y=0.47 限制 T(x)>=0.47。",
    "inherited_torso_defects": ["D-T-SEAM-RADIUS-PHANTOM（y=0.18 在 [-0.285,0.47] 内，part 7 同样调用 L1160-1161 的 phantom Rs=28/125 而非 17/100）", "D-T-PROTO-POINT-ROOTS-OMITTED（分式段 2/5）", "D-T-PROTO-SKIP-NO-COUNTER（分式段 2/5）", "D-T-PROTO-UNCUGHT-DENOM-ASSERT（torso_exact.py L1238 raise AssertionError 未被 torso_near 捕获）", "D-T-PROTO-CMP0-UPPERBOUND（torso_top_curved 上界当精确等号）", "D-T-PROTO-NONSF-BAILOUT", "D-T-PROTO-SYMPLANE-UNIMPLEMENTED"],
    "part7_specific_open_items": [
        "INNER 切换环（y=T(x)=0.47 曲线，即 |x|=x0 处三维闭曲线，x0≈0.13240949）的精确代数方程在 T3 I-1 已修正并证明等价，但原型未实现切换环交线/驻点候选枚举，只依赖顶盖与平盖分离候选和截断 _valid_box",
        "INNER 底盖平面 y=-0.285 不是 torsoR 的 knot（真实 knot 为 -0.3 与 -0.12），该平面把最底分式段 5 从内部横切；横截面半径为 R(-0.285)（在 seg 5 幂函数分支内取值），原型对该非 knot 截断平面的边界圆候选依赖 _flat_cap_cmp 与 _valid_box 组合，未给出非 knot 截断圆候选完备性的生产级证明",
        "INNER 内部点内外分类 distance_sign（内部 -1）未在 lateral 距离函数中计算；torsoInnerContains 与精确 SDF 边界距离之间的连接未证书化",
        "轴线侧曲面保守下界 4629509/10^8 > δ_default 只对默认阈值 δ 成立，且不能替代对 y=-0.285 底盖距离的判定（已对任意 δ 断言 far 属错误推广，T3 明确限制适用范围）",
    ],
    "math_status": "纯代数 QE 可判定性存在性 PROVEN；切换环修正引理 PROVEN；构造性候选完备算法 NOT-PROVEN",
    "prototype_status": "PARTIAL_FAIL_CLOSED_AND_PROVEN_WRONG_CANDIDATE_RISK（继承 TORSO 原型缺陷，且 part 7 的 y=0.18 phantom 圆同样被传入）",
    "software_certificate_status": "NOT-PROVEN", "production_implementation_status": "NOT-IMPLEMENTED（待生产实施授权）", "formal_test_status": "NOT-RUN",
}

p17_items = {
    "part_id": 17, "name": "HAND_R", "geometry_exact": "handSolidContains(x,y,z,s=+1) (regions.js L229-246)：rotY(x-palm_x, z-palm_z, +0.21) 的 palm 椭球 ∪ 4 指×2 段 taperedCapsuleContains ∪ 拇指 2 段 taperedCapsuleContains（共 10 个胶囊段实例），不含指尖 glow 包络",
    "hr1_mirror_theorem": hand_r_mirror_proof,
    "inherited_hand_l_open_items": [
        "palm 精确 tie 在原型 HL-5 Lipschitz 归约中位于 [δ-r_b, δ+r_b] 半径带内时返回 UNRESOLVED_PALM_TIE（near=None, cmp=None fail-closed），未实现软件精确等号分支",
        "精确等号数学可判定性依赖 HL-3 的 K=ℚ(cos(21/100),sin(21/100)) 参数 RCF QE；QE 未在原型或软件中实现，未给出可执行预算内的软件证书",
        "内部遮挡剔除未实现：遇到子原语内部重叠返回 UNRESOLVED_INTERIOR_OVERLAP；非凸胶囊（10 段/手，20 段实例全部经精确有理非凸见证证非凸）的折痕圆环、非凸性导致的非光滑棱边与 palm-胶囊交线候选枚举在原型中未实现",
        "原型 kfield-oracle-verification.json 实际 check_count=19（R2 正文多处写 20/20，计数口径不一致）；36/36 胶囊 oracle 与 20/20 非凸证书只是辅助研究证据",
        "源码 `taperedCapsuleContains` 的闭集精确表达不等于凸包或两端球并球（非凸证书已证），HR-1 镜像等距只保证 part 17 与 part 16 同构，不提升二者软件成熟度",
    ],
    "alpha_semantics_status": "数学层 R-DEC α=21/100 已由 Owner R-DEC 原则确定，撤回 R2 OD-P2F-α / C-α-01 的重复数学裁定请求；剩余仅为 G1 常数/接口绑定与生产 binary64 Math.cos 还是精确三角区间实现的授权选择（未授权生产变更）",
    "math_status": "纯数学半代数/超越有序域 QE 可判定性架构 HL-1~HL-8 在 α=21/100 下 PROVEN；软件构造性候选完备与精确 tie 算法 NOT-PROVEN",
    "prototype_status": "PARTIAL（palm 16/16 检查 all_ok、胶囊 36/36 研究 oracle、非凸 20/20 证书、kfield check_count=19 为辅助证据；关键严格 iff 分支 fail-closed 或未实现）",
    "software_certificate_status": "NOT-PROVEN", "production_implementation_status": "NOT-IMPLEMENTED（待生产实施授权）", "formal_test_status": "NOT-RUN",
}

open_items_all18 = [
    {"scope": "part 1 HEAD", "category": "证明修正集成/原型未实现", "status": "PARTIAL", "detail": "T3 已证 deg R<=36（Piece I 紧 36、Piece II 6）、轨道 2 128/32 形式核验、全边界 v2 两查询点唯一全局最小区间证明；新发现 R2 L64/L66 轴线/对称面公式错误（D-H-SYM）与 E_θ 清分母次数 deg_τ<=4（非 2），T3 给出修正 1D 公式与精确反例，但修正后的对称面/轴线 1D 分支未集成进 R2 原型候选实现；原型只有 5 个区间 B&B 用例，结式恢复与 QE 未在原型实现", "evidence": "HEAD-resultant-degree-proof/head-closure-summary.json"},
    {"scope": "part 3 CLAV", "category": "原型候选完备未实现", "status": "PARTIAL", "detail": "一般闭集边界恒等式与 I0 排除唯一位置已严格证明；源码 t 不 clamp 漂移已纠正。但原型未实现 Γ 交线/共享端盖弦/圆周折痕的完整候选求解与内部遮挡剔除（遇重叠 fail-closed 或仅靠外部短路）；CL-6 QE 仅证数学可判定性未证软件实现", "evidence": "CLAV-boundary-set-proof/clav-closure-summary.json"},
    {"scope": "part 6/7 TORSO", "category": "原型错误与未实现分支", "status": "OPEN", "detail": "phantom 接缝 R=28/125 造成 3 个独立认证 status=OK near 假阳性；point_roots AST Load=0；skip 漏计 unresolved；2 次分母零未捕获 AssertionError；分式段对称面/精确 tie 未实现；INNER 切换环候选未实现", "evidence": "TORSO-proof-closure/data/torso-closure-summary.json"},
    {"scope": "part 16/17 HAND", "category": "超越域精确等号与遮挡交线未实现", "status": "PARTIAL", "detail": "palm 精确 tie 在 Lipschitz 带内 UNRESOLVED_PALM_TIE；QE 未实现；非凸胶囊遮挡剔除 UNRESOLVED_INTERIOR_OVERLAP；palm-胶囊交线与折痕候选未实现；HL-6 凸性措辞冲突已纠正为一般闭集公式", "evidence": "HAND-proof-closure/hand-closure-summary.json"},
    {"scope": "12 简单部件 (2,4,5,8,9,10,11,12,13,14,15,18)", "category": "数学命题与软件证书层级混淆", "status": "PARTIAL", "detail": "R-DEC 椭球/变径桶边界距离公式与 Sturm/二次域算法在数学研究层成立（研究原型 ellipsoid_exact_near / frustum_exact_near 可运行），但 frustum_exact_near 只返回 near 与下界信息，未在单一证书化接口中联合证明 distance_sign / inside_or_on；84 格研究验证为 PARTIAL（7 个 SC 类），60 格 VERIFIED 仅按硬编码 SC 表；cross-validation oracle 带 margin=1e-5 只测带外点", "evidence": "144-software-certificate-obligations/144-obligations-preparation.json"},
    {"scope": "144 项软件证书义务", "category": "NOT-PROVEN / NOT-RUN", "status": "NOT-PROVEN", "detail": "144 格正式软件证书均 NOT-PROVEN、生产实现 NOT-IMPLEMENTED、正式测试 NOT-RUN（待生产实施授权）；复杂 6 部件额外 72 格 SC 义务亦未闭环且计入硬门审查。R2 证书中 input_domain 将 δ 误限为 {δ_dec, δ_f64}，output_semantics 使用违反 DOC-11 Schema 的 3 键 partExactSdf 返回，boundary_tests 与 degenerate_tests 在 144/144 格完全雷同", "evidence": "144-software-certificate-obligations/status-dictionary.json"},
    {"scope": "规则版本与阈值", "category": "PENDING 状态", "status": "PENDING", "detail": "GATE-THR 未经逐对批准阈值保持 PENDING；GATE-GUARD 保持关闭；D-15 的 256MB/2s 预算保持 PENDING（待实测与 Owner 裁定）；RV-1 near_sdf_rule 字段值与 DEFAULT_REGION_VERSIONS 5→6 仅为拟议（G1 DRAFT draft_only=true 未签署）", "evidence": None},
    {"scope": "基线与正式测试", "category": "授权阻断", "status": "BLOCKED（授权）", "detail": "OD-06 iii+i 新基线重制未授权（TV-NEAR-01 新期望 near_boundary=false 仅内存干跑设计，原 r1.2 22,373 B 向量未动）；P3-B 形态② results=43（33 REQUIRED_TV+10 REQUIRED_T）与 notes.vector_assertion_index 在 G5 前未实施、正式新测试 NOT-RUN。Phase 1 旧 runner 本轮实测 43/43 项、656/656 断言 PASS 只证明旧非精确 near 诊断未回归", "evidence": None},
    {"scope": "生产导出与错误码", "category": "授权阻断/规格冲突", "status": "BLOCKED（授权）", "detail": "3 个拟议导出（partExactSdf, compareBoundaryDistanceToDelta, nearBoundaryMaskExactAt）在生产 regions.js 中不存在，导出数 34→37 未经 Owner 批准；E_NEAR_SDF_INVARIANT_VIOLATION 仍为 proposed_new（未冻结）；G2 文档 (partId,p) 签名与 3 键返回、nearBoundaryMaskExactAt(p,delta) 与 DOC-11 5 参/4 参及 (x,y,z,rule) 冲突，T3 统一规格选择回归 DOC-11，但是否改冻结/拟议接口须 G1 签署", "evidence": "strict-iff-comparator-unified-spec/unified-comparator-verification.json"},
    {"scope": "R2 研究证据真实性", "category": "证据链错位", "status": "NOT PASS", "detail": "R2 包内归档 certificates-144-check.json 为 all_ok=true，但在沙箱 fresh 重跑测试后执行 check_certificates_144.py 退出码 1、fail_count=288（全部 sha_mismatch 指向被重跑覆写的 kfield-oracle-verification.json 与 torso-symmetry-verification.json，因 elapsed_s 等运行时字段变化导致 SHA 与证书内嵌旧 SHA 不符；真实 R2 静态目录 1512 处引用当前仍 0 失配）。说明证书把易变结果文件 SHA 写死且检查器与重跑顺序非原子绑定", "evidence": None},
]

cross_part_7 = [
    {"aspect": "接触和交界", "finding": "源码显式设计部件间接触/嵌入（例如 HEAD 与 NECK 轴向嵌入测量 headNeckMeasure，regions.js L416-436 要求 ≥0.03u，仅作嵌入测量而非 near 距离）。不同部件闭集边界交线 Γ_{ab}=∂Ω_a∩∂Ω_b 属于交集点集，但单部件 d_P(p)=dist(p,∂Ω_{partId}) 的边界是 ∂Ω_{partId} 本身，不是并集外边界。位于两部件内部的交界线若不是某部件自身边界 ∂Ω_b 的一部分，不得计入部件 b 的候选；若属于自身边界棱边/面片拼接线，则必须在单部件内保留。", "not_implied_by_single_part": True},
    {"aspect": "重叠与遮挡", "finding": "严格区分两种遮挡：(a) 同一 part_id 内部子原语互遮挡（CLAV 两圆台、HAND palm 与胶囊）剔除的是 int(同部件其他子原语)，决定 ∂Ω_b；(b) 跨部件遮挡（其他 part_id 的内部）在计算单部件 d_P(p)=dist(p,∂Ω_b) 时绝不剔除 ∂Ω_b 的候选点——因为 Owner 裁定 OD-05 的边界是单部件解析闭域的拓扑边界 topological_boundary_dOmega，而不是全身并集外表面。若误做跨部件遮挡剔除，会把完全被另一部件包住但自身内部到自身边界有正距离的点算错。身体成员掩码 bodyMaskAt 则是闭集 OR（mask 各位独立，除 SHELL/INNER 的 MUTEX_MASK=0x60 外不互斥）。", "not_implied_by_single_part": True},
    {"aspect": "归属", "finding": "三层归属必须分开：① 网格体素中心归属 m(c)=bodyMaskAt(c,rule)（O-3，在体素中心而非粒子点求值，regions.js L284-295）；② 粒子点精确诊断归属 exactPointMask(p)（L298-300，仅诊断不替代默认 m(p)）；③ primaryFromMask(m)（ruleVersion.js L93-97：m&SEMANTIC_MASK==0 返回 255，否则 ctz+1，取最低位部件）。near 掩码与归属掩码正交：一个点可以 near 某部件 bit=1 却不属于该部件成员（在外部 δ 带内），也可以 member=1 而 near=0（在内部深处）。OD-02 规定网格域外 domainValid=0 时 near 恒 0 表示‘未评估’而非 far/cmp=+1，绝不能与纯点 nearBoundaryMaskExactAt 的语义混淆。", "not_implied_by_single_part": True},
    {"aspect": "边界连续性", "finding": "单部件 Ω_b 为闭集，但其边界在面片拼接处一般只具 C^0 或 C^1 而不具 C^2：精确核验 HEAD jaw 函数 J(v) Piece I 升幂系数 [612/625,96/625,-144/625,-128/625] 与 Piece II J=1 在接缝 v=1/4 处满足 J(1/4)=1、J'(1/4)=0（C¹ 连续），但二阶导 J''_I(1/4)=-96/125 而 J''_II=0（二阶导跳变，曲率不连续）。同理 torsoR 在 4 个内 knot 处 C¹ 但分段幂指数使二阶导跳变。曲率/二阶导跳变意味着最近点距离场在接缝附近的二阶结构（焦散/medial axis）可不连续，接缝曲线本身必须作为独立最近点候选面片保留，不能因 C¹ 光滑外观而略去。", "not_implied_by_single_part": True},
    {"aspect": "几何一致性", "finding": "数学证明建立在 R-DEC 模型（十进制字面量精确有理数、0.90/0.85 为实指数 9/10 与 17/20、rotY 角 α=21/100 精确三角值），而现有生产 regions.js 用 binary64 Math.pow、Math.cos/Math.sin 及浮点四则（仅作 regionContains 布尔闭谓词）以及 denseGrid.js 的近似诊断。即使单部件 R-DEC 数学证明完全正确，也不能不经误差包络证明就推出 binary64 浮点实现的边界点与 near 一致。另 HAND 指尖 glow 包络仅属诊断字段（inside_hand_glow_envelope=false，OD-05），跨部件组合时不得混入 Ω_16/17。", "not_implied_by_single_part": True},
    {"aspect": "组合后最近点候选", "finding": "整体 nearBoundaryMask 是 18 个独立的部件级二值判定向量（bit b-1 = [d_{Ω_b}(p) <= δ]），不存在跨部件共享的唯一最近点。若先合并求全局最近点 q*=argmin_{q∈∪∂Ω_b}||q-p|| 再只比较一次距离，会漏掉所有非全局最近但各自距离 <= δ 的部件（显式反例结构：部件 A 距 p 为 0.8δ、部件 B 距 p 为 0.2δ，则全局最近只属于 B，但 A 的 near bit 必须为 1）。因此组合候选必须是‘逐部件独立候选集求各自的 min s_k’后再把 18 个 cmp_b<=0 布尔值按位 OR 组装；跨部件最近点只在语义明确为‘距全身某边界的并集距离’时才适用，而那不是本任务的 OD-05 逐部件 d_P 定义。", "not_implied_by_single_part": True},
    {"aspect": "组合后严格 iff", "finding": "18 位掩码 M 满足整体严格 iff（bit b-1=1 ⇔ d_{Ω_b}(p_f32) <= δ_f64，或纯点原语对应坐标口径）当且仅当：(1) 每个部件的 cmp_b 均精确且候选完备；(2) 所有参与部件均无未决分支被吞掉（unresolved/skip/异常均不得静默转成 near=0 或 1）；(3) 坐标口径统一（E3 先 validateRuleVersion 再 Math.fround 后按 fround 坐标精确求值；纯原语接口不额外 fround）；(4) 掩码不变量成立（bit_position=b-1、低 18 位有效、高 14 位 bit 18..31 恒 0，mode=0 返回 null 是既有 denseGrid.js 事实，不改 hash.js 与 SEMANTIC_MASK）。由于任一复杂部件尚未实现精确 iff、144 格生产证书为 0，整体组合严格 iff 当前 NOT-PROVEN / NOT PASS。", "not_implied_by_single_part": True},
]

out_json = {
    "schema": "q12-t3-other-complex-parts-and-cross-part/v1",
    "part_7_TORSO_INNER": p7_items,
    "part_17_HAND_R": p17_items,
    "all_18_parts_open_items_register": open_items_all18,
    "cross_part_7_aspects": cross_part_7,
    "cannot_infer_whole_from_single_parts_proved": True,
    "evidence_files": evidence,
}
jp = os.path.join(OUT, "other-complex-parts-and-cross-part.json")
with open(jp, "w", encoding="utf-8", newline="\n") as f:
    json.dump(out_json, f, ensure_ascii=False, indent=1)

md = []
md.append("# §4.5 其余复杂部件（part 7 / part 17）与全 18 部件开放事项 + §4.6 跨部件组合审查\n")
md.append("任务：`Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04`。配套机器可读数据：`other-complex-parts-and-cross-part.json`。\n")
md.append("## 1. §4.5 口径说明：‘其余两个复杂部件’的身份\n")
md.append("六复杂部件集合为 `{1,3,6,7,16,17}`，分属四个几何族：HEAD `{1}`、CLAV `{3}`、TORSO `{6,7}`、HAND `{16,17}`。任务 §4.1–§4.4 以族标题展开后，§4.5 字面所称“其余两个复杂部件”指双成员族中尚未单列标题的两个成员：**part_id=7 `TORSO_INNER`**（TORSO 族第二成员）与 **part_id=17 `HAND_R`**（HAND 族第二成员）。本节先对二者做显式独立审查，再按 §4.5 后半句“不能只处理名称上被归类为六个复杂部件的内容”给出覆盖全部 18 部件与全局项的 PARTIAL / OPEN / CONDITIONAL / NOT-PROVEN / PENDING 登记册。\n")

md.append("## 2. part_id = 7 TORSO_INNER\n")
md.append(f"- **精确几何**：{p7_items['geometry_exact']}")
md.append(f"- **数学与原型状态**：数学 `{p7_items['math_status']}`；原型 `{p7_items['prototype_status']}`。")
md.append("- **继承 TORSO 族已证实原型缺陷**（详见 `TORSO-proof-closure/TORSO-11项闭环与原型缺口审计报告.md`）：")
for s in p7_items["inherited_torso_defects"]:
    md.append(f"  - `{s}`")
md.append("- **part 7 特有未闭环项**：")
for s in p7_items["part7_specific_open_items"]:
    md.append(f"  - {s}")
md.append(f"- **正式层状态**：软件证书 `{p7_items['software_certificate_status']}`、生产实现 `{p7_items['production_implementation_status']}`、正式测试 `{p7_items['formal_test_status']}`。\n")

md.append("## 3. part_id = 17 HAND_R\n")
md.append(f"- **精确几何**：{p17_items['geometry_exact']}")
md.append(f"- **HR-1 镜像等距定理严格核验**：{hand_r_mirror_proof}")
md.append(f"- **α 语义状态**：{p17_items['alpha_semantics_status']}")
md.append("- **未闭环缺口（与 part 16 同构但不因镜像而自动闭合）**：")
for s in p17_items["inherited_hand_l_open_items"]:
    md.append(f"  - {s}")
md.append(f"- **正式层状态**：数学 `{p17_items['math_status']}`；原型 `{p17_items['prototype_status']}`；软件证书 `{p17_items['software_certificate_status']}`；生产实现 `{p17_items['production_implementation_status']}`；正式测试 `{p17_items['formal_test_status']}`。\n")

md.append("## 4. 全 18 部件及全局 PARTIAL / OPEN / CONDITIONAL / NOT-PROVEN / PENDING 登记册\n")
md.append("| 范围 | 类别 | 原始/当前未闭环状态 | 具体未闭环事项 |")
md.append("| --- | --- | --- | --- |")
for o in open_items_all18:
    md.append(f"| {o['scope']} | {o['category']} | {o['status']} | {o['detail']} |")
md.append("\n补充：R2 把 18/18 数学证明标为 `PROVEN`，其中混入了后来被本轮证伪或降级的论证（R2 HEAD L64/L66 公式与 `deg E_θ ≤ 2`、CLAV CL-1 伪蕴含与 L22 clamp 漂移、TORSO I-1 符号错误与‘原型完备’暗示、HAND HL-6 ‘闭凸体’措辞、比较器 `sign(d)` 矛盾与 G2 3 键签名）。本轮保留 R2 原标签于 `r2_status_verbatim` 或原文引用中，不静默覆盖历史，同时在 T3 最终状态中按上述分层给出修正后结论。\n")

md.append("## 5. §4.6 跨部件组合七方面审查（不能由 18 单部件各自正确直接推整体正确）\n")
for i, c in enumerate(cross_part_7, 1):
    md.append(f"### {i}. {c['aspect']}\n{c['finding']}\n")
md.append("**组合结论**：单部件候选完备是整体逐部件掩码正确的**必要非充分条件**。除单部件正确外，整体严格 iff 还需要：正确的单部件拓扑边界口径（不做跨部件遮挡剔除）、逐部件独立判号后按位组装（不做全局唯一最近点筛选）、域内/域外与坐标口径统一（OD-01/OD-02）、规则版本与守卫顺序（先 `validateRuleVersion` 与 guarded 拒绝）、fail-closed 错误不被吞、位掩码不变量（bit b-1、高 14 位为 0）以及跨部件重叠区的真实几何验证。当前上述组合层证明与软件证书均**未闭环**。\n")

md.append("## 6. 绑定证据 SHA-256\n")
md.append("| 包内证据文件 | SHA-256 |")
md.append("| --- | --- |")
for e in evidence:
    md.append(f"| `{e['path_in_package']}` | `{e['sha256']}` |")

mp = os.path.join(OUT, "其余复杂部件与跨部件组合及开放事项审查.md")
with open(mp, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(md))
print(json.dumps({"json_sha256": sha(jp), "md_sha256": sha(mp)}, ensure_ascii=False))
