# Q-12 Phase 1 · Owner 正式裁定记录（P2-1 与 G1 规格前置收口）

> 文档编号：`DOC-01`（交付清单第 1 份）  
> 任务 ID：`Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH`  
> 任务标题：`Q-12 Phase 1 · Owner裁定整合、G1规格草案与P2-1精确SDF前置研发方案`  
> 开始工作参考时间：`2026-12-24 23:25:05 GMT+8`（UTC `2026-12-24T15:25:05Z`）  
> 交付性质：**纯本地设计、裁定落实记录与数学/软件证书前置研究**。不含任何生产代码修改、不含测试运行器修改、不含任何新冻结基线文件/ZIP 落盘、不含云端上传、不含代码实施授权。  
> 唯一冻结基线（原字节原 SHA 保持不变）：`Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip`，331,145 B，SHA-256 `4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67`。

---

## 0. 状态图例与权限声明（全文强制）

| 标签 | 严格含义 |
|---|---|
| **Owner 已裁定（SIGNED-BY-OWNER-DIRECTION）** | 本任务书 §一、§二明确给出的 Owner 裁定方向；原样记录、不重问、不改写、不改变。注意：本文件是 Owner 裁定在工程文档中的**记录载体**，本身不代替未来 Owner 手写/签署的外部门禁文件。 |
| **GPT 择优提案（GPT-BEST-CHOICE-PROPOSAL）** | 依 Owner 技术原则“非重大技术细节由 GPT 按择优原则独立裁定”，由本包提出的具体工程参数、命名、模型与算法参数；**尚未获 GPT 独立审查签字**，绝不写成“Owner 已签”或“GPT 已批准”。 |
| **PROVEN（数学层）/ PROVEN-IV / CONDITIONAL / NOT-PROVEN** | 数学命题或数学算法设计层的状态分级（沿用 P2 附件 B/D 口径）。**数学设计层 PROVEN 绝不等于生产 JS 软件已实现、已通过软件证书或已通过验收测试**。 |
| **TESTED-RESEARCH-PROTOTYPE** | 本包 `scripts/` 下纯标准库研究脚本对有限样本/有限向量执行过的研究性验证（结果见 `research-data/*.json`）。它是研究证据，不是生产测试运行结果。 |
| **NOT-RUN / NOT-IMPLEMENTED / NOT-PROVEN（软件层）** | 新增生产函数、G1–G6 测试、软件级根隔离/等号/ transcendental 常数证书当前的真实状态。本包新增测试设计一律标 `NOT-RUN`。 |

**核心权限声明**：
1. 本包**不代 Owner 签署** `approved-spec-lock.json`，**不代 GPT 出具审查通过意见**。随包交付的 `Q12-P1-G1-approved-spec-lock-DRAFT.json` 文件名含 `-DRAFT`，内部 `draft_only = true`、`status` 为未批准未签署状态，Owner 签名与 GPT 审查签名字段均为显式未签（`signed:false`/`passed:false` 配显式 `null` 凭证字段并附原因字符串，非隐式默认值）。
2. **流程顺序锁定**：本包本地产出交付 → **GPT 独立审查** → **Owner 裁定/签署**（含 G1 规格锁定签署与未来 D-20 书面实施授权）→ 才允许讨论进入 G0～G6。完成本任务后**立即停止**，绝不自行开始 G0～G6 代码实施。
3. **DeepSeek 定位更正**：DeepSeek 仅作为**辅助协作者**，**不再是独立审批门**。本文件及全包以本条规定替换 FPL-06（`Q12-P1-实施顺序与门禁.md` L23–26、L34、L89、L101、L209）中的独立 `Gate-DS` 门禁表述，并替换 `q12-phase1-p2-math-proof-final/final-open-issues.md` L62 中“通过后交 DeepSeek 整理正式工程方案，再由 Owner 最终审阅决定”的旧流程表述。新版流程中 DeepSeek 的输出如需参考，只能作为审查输入附件或辅助建议，**不构成任何门禁通过条件，也不替代 GPT 独立审查**。

---

## 1. Owner 正式裁定总表（§一与§二锁定内容原样落实）

### 1.1 §一 正式裁定（3 项核心方向 + 技术原则）

| 裁定项 | Owner 裁定原文要义（不改写实质） | 本包落实位置与直接后果 |
|---|---|---|
| **OD-08 = P2-1** | 18 部件全部采用精确 SDF；统一严格 iff：`near_bit = 1 ⇔ d_P(p) <= δ`；**不允许保守 L/U 回退、三态或近似冒充精确**。 | 文件 `DOC-05`（18 部件 12 要素能力矩阵）、`DOC-06`（六复杂部件专项）、`DOC-07`（12 部件软件证书）、`DOC-08`（严格 iff 比较器）、`DOC-11`（模块接口）。直接否决 FPL-04 §2.3 的 `partDistanceBoundL` 回退分支、`C-4-C` 三态、`E_SDF_PART_NOT_CERTIFIED` 降级返回 0 及任何保守 L/U 置位方案。 |
| **OD-06 = iii+i** | 保留 binary64 实际计算规则（`sphereSdf` + `nearBoundaryDiagnostic` 原语层不动）；修订新基线 NEAR-01 期望；合成球纯函数夹具与真实身体几何测试分开；**原 r1.2 冻结包保持原字节原 SHA**。 | 文件 `DOC-09`。纯合成球夹具显式标记 `synthetic_sphere_pure_sdf`，走原 binary64 `sphereSdf` 实际规则，NEAR-01 的 `expected.near_boundary` 在新基线中勘误为 `false`（NEAR-02 保持 `false`，`member`/`mask_unchanged` 均不变）；真实身体几何 near 另建来源/坐标/距离/Oracle 独立测试轨道。新基线只设计、**未获基线重制授权前绝不生成或落盘新 ZIP/冻结 JSON**。运行器必须从批准的新基线 JSON 读取期望，**严禁硬编码 `expected=false`**。 |
| **技术原则** | 正确性、完整性、可验证性、长期维护质量优先；**非重大技术细节由 GPT 按择优原则独立裁定**；不反复向 Owner 提普通工程选项；**重大语义、冻结基线、总体路线、项目授权范围仍属 Owner**。 | 本包所有普通工程细节（函数命名、`near_sdf_rule` 字符串字面量、精确几何模型 R-DEC 选择、内部数据结构与错误码细化）统一标 **GPT 择优提案**，集中列入 G1 DRAFT JSON 的 `gpt_best_choice_proposals` 区，并给出择优理由，不占用 Owner 裁定带宽；凡涉及冻结基线重制、D-01～D-21/D-02_base 政策改动、Phase 1 范围扩大（如新增生产模块文件、Phase 3 `verdict`）的事项一律保留为 Owner 权限并默认不越权。 |

### 1.2 §二 OD-01～OD-12 与其余锁定项（在新修订文件中生效，不覆盖 FPL 原包）

| 编号 | Owner 锁定裁定 | 规范代码 / 精确语义 | 替换的 FPL/P2 旧占位或旧倾向 | 是否需 G1 签署后才生效于生产 |
|---|---|---|---|---|
| OD-01 | **`p_f32`**（`C-1-A`） | near 评估坐标为 `Math.fround` 后无损提升 double 的坐标（`denseGrid.js` L219–224 的 `flat` 元素），解释为精确 dyadic 有理数。 | 替换 OD-01 候选 `p_raw` / `cell_center`（FPL-03 §2.1）。 | 是（接口坐标处理写入 G1） |
| OD-02 | **域外 near 恒 0 表示未评估**（`C-2-A`） | 在 `attributeDense`（E1）中，域外粒子 `domainValid[p]=0` 时 `nearBoundaryMask[p]=0`（“未评估”哨兵语义，**不是**“已计算且距离远”），且**不执行 SDF**（L356–363 `continue` 在前）。纯点级 E3 接口不依赖网格域。 | 替换 `C-2-B`（域外也计算 near）与 `C-2-C`（新增 `nearEvalValid` 有效位数组）。 | 是 |
| OD-03 | **`Uint32Array` 逐部件位掩码**（`C-3-A`） | mode=1 为 `Uint32Array(N)`，第 `b-1` 位（`part_id=b∈1..18`）为 `1<<(b-1)`，bit 18..31 恒 0；mode=0 为 `null` 不分配。无独立 `exists`/`any_near` 存储键（派生布尔按需表达式计算）。 | 替换 `C-3-B`/`C-3-C` 布尔数组或新增 `Uint8Array` 提案。 | 是 |
| OD-04 | **`C-4-A`** | 18 部件统一严格 iff，不允许任何回退、三态或近似。 | 替换 `C-4-B`（混合回退）、`C-4-C`（三态）、`C-4-D/E`。 | 是 |
| OD-05 | **`C-5-A`** | 几何基准为真实 `regionContains` 所对应的闭域（含边界，`<=`/`>=` 闭不等式），内部距离为正幅值（带符号 SDF 内负外正、边界 0，near 只用到边界欧氏距离 `d_P(p)` 的幅值）。解析实数闭域精确模型见 `DOC-08` PEM-1（GPT 择优提案）。近似 SDF（如旧 `diagnosticSdfForPart` 的 `0.965`/`0.86` 经验式）不得称精确 SDF。 | 替换 `C-5-B`（非 `regionContains` 闭域基准）以及 FPL-04 把近似式或保守 L 当精确 SDF 的旧设计。 | 是（解析闭域模型 PEM-1 由 GPT 择优提案、G1 锁定确认） |
| OD-06 | **`iii+i`** | 见 §1.1 与 `DOC-09`。合成球纯夹具与真实身体几何测试分离；新基线修订 NEAR-01 期望；原 r1.2 不动；测试期望读自批准的新基线 JSON。 | 替换 `i`（未分离夹具）、`ii`（改比较公式重冻）及任何硬编码 `expected=false` 写法。 | 新基线重制须 Owner **另行明文授权**（D-20 / 基线冻结权限） |
| OD-07 | **`C-7-A`** | Phase 1 不新增 `verdict`：`attributeDense` 返回对象 11 顶层键不变且 `verdict` 键不存在，`summary` 19 键不变且不含 `verdict`。Phase 3 指标 `verdict` 保持 `NOT-IMPLEMENTED`，严禁启动 Phase 3。 | 替换任何在 Phase 1 返回或 `summary` 中预加 `verdict` 键的设计。 | 是 |
| OD-08 | **`P2-1`** | 18 部件全部精确 SDF + 严格 iff，见 §1.1。 | 替换 `P2-2`（12 精确+6 回退）、`P2-3`（固定深度细分+触底规则）作为生产路线的候选地位（仅历史追溯）。 | 是（受 OD-P2F-03 门禁约束） |
| OD-09 | **最小必要导出白名单、不新增回退/未定数组** | 保留 `regions.js` 现有 34 导出、`ruleVersion.js` 32、`denseGrid.js` 18、`hash.js` 8 不变；仅拟新增 3 个纯函数导出（`partExactSdf`、`compareBoundaryDistanceToDelta`、`nearBoundaryMaskExactAt`），**`【拟议设计】` 待 G1 白名单锁定**。不新增 `nearFallbackMask`/`nearIndeterminateMask`/`nearEvalValid` 逐粒子数组，`attributeDense` 保持 11 顶层键、`summary` 19 键、`stats` 6 键、`run_metadata` 9 键。 | 替换 FPL-04 §2.2–2.3 与 FPL-03 L192–202 的 `partDistanceBoundL`、`partNearMaskAt`（返回 L/U 回退掩码）、`partNearIndeterminateAt`、`nextUpDouble/nextDownDouble` 公开导出、`FB-1/FB-2` 回退标识及第 12 顶层键提案。 | 是 |
| OD-10 | **`RV-1`** | `region_versions` 新增专用子键 `near_sdf_rule`；`RULE_FIELD_NAMES` 保持 14 字段不变；不使用 `overrides.id`（派生 `id` 完全由 `canonicalRuleKey` 计算）。与 D-18 = `M-VER-2` 联合绑定。 | 替换 `RV-2`（复用旧子键）与 `RV-3`（不升版，违反 D-02c/D-18）。 | 是 |
| OD-11 | **`P3-B 形态②`** | `results` 保持 **43** 条；`REQUIRED_TV` **33** 条、`REQUIRED_T` **10** 不变；GUARD/NEAR-01/NEAR-02 在 T-05 统一断言；采用公共 `assertFullAttributeEntry` 与固定结构的 `notes.vector_assertion_index`；必需计数与非必需审计分离。 | 替换 `P3-A`（44/46 条结果）、`P3-B-形态①`（44 条）与 `P3-C`（保留非等价 oracle 的外部脚本路线）。 | 是 |
| OD-12 | **现有证据目录保留、未经后续明确授权不得清理** | 既有公开/本地证据目录一律保留；不提前做清理、不做未授权 404 测试。WorkBuddy 只准备本地文件与 `.txt` 逐字节镜像；若未来需要线上送审，仅由用户自己的 Trae 非覆盖同步至 `*.traesite.cn`，用后清理须待 Owner 对具体目录的明确授权指令并实测 404。 | 与“用后清除”总隐私原则的关系见 §4.2 明确协调。 | 流程常锁 |

### 1.3 D-18、OD-P2F-01～05 裁定（与上表同等约束）

| 编号 | Owner 锁定裁定 | 精确落实与版本替换说明 |
|---|---|---|
| **D-18** | **`M-VER-2`** | 用 `form_constants_sha256` 绑定映射，**不扩充 `RULE_FIELD_NAMES`**（实测 14 字段已包含 `form_constants_sha256`，见 `ruleVersion.js` L162–167）。在 `ruleVersion.js` 内部（不导出）维护冻结绑定表 `NEAR_SDF_RULE_BINDINGS`：将 `region_versions.near_sdf_rule` 映射到允许的几何常量绑定 `{ form_constants_sha256: "82da3b384f38223768c7d45358ae6523c77a776358521de291b1f7fa80c990d8", geometry_model: "R-DEC-ANALYTIC-CLOSURE-V1" }`（GPT 择优提案），`validateRuleVersion` 对未知 `near_sdf_rule` 或 `form_constants_sha256` 绑定不匹配一律 fail-closed 抛 `E_RULE_VERSION_MISMATCH`。`near_boundary_band_u` 不重复锁死进绑定表，因为它本身已是 14 规则字段之一并自动进入 `canonicalRuleKey` 与派生 `id`，这样可保持 runner L981 `buildRuleVersion({near_boundary_band_u: ...+1e-15})` 池化缓存失效测试不被提前拒绝（详细协调见 `DOC-02` OD-10 与 `DOC-11` §4）。不改 D-18 原始定义文本，仅在本修订中落实其 M-VER-2 选择。 |
| **OD-P2F-01** | **路线 A** | 与 OD-08 = P2-1 自动一致：18 部件全精确路线，不选路线 B（L/U 超集/子集/三态）。P2 `final-open-issues.md` L31 的“待 Owner 决定”在本包中被 Owner 裁定关闭（路线 A 选定；实施仍需门禁）。NP-13“路线 B 不满足冻结严格 iff”为 **PROVEN 假命题事实**，保持不变。 |
| **OD-P2F-02** | **精确等号判定目标** | 目标为数学上严格的 `d_P(p) = δ` 判定（`d<δ / =δ / >δ` 精确三分）；**禁止 epsilon、禁止容差吞并、禁止未经证明的固定方向舍入 tie 规则或 tie-break 规则**。对应 P2 NP-01；`DOC-08` 给出 Sturm–Tarski 精确代数判定方案与显式有限终止预算；六复杂部件中 palm 超越域的定量非零下界常数等软件证书未完成前如实标 `NOT-PROVEN`。 |
| **OD-P2F-03** | **批准前置研究与软件证书工作；全部 18 部件能力证明完成前不进入 G2 全量内核实现** | 明确区分“前置研发/数学证明/软件证书研究与纯研究原型”（本任务即属此类，且可继续由 Owner 后续授权开展）与“G2 全量生产内核实现”。**硬性阻断门 `G-P2F-PROOF`**：在 18/18 部件的精确算法候选完备性 + 比较器软件级精确性/终止性证书全部完成并经 GPT 独立审查、Owner 书面确认前，**禁止进入 G2 全量内核实现**。当前 12 部件算法设计层 PROVEN 但软件证书未闭环、6 复杂部件整体能力状态 `NOT-PROVEN`（详见 `DOC-05`/`DOC-13`），故当前 G2 门禁状态为 **`BLOCKED-BY-OD-P2F-03`**。 |
| **OD-P2F-04** | **`not_applicable`** | P2-1 不使用 HAND 保守下界 `L` / `K_safe = 59` 回退，因此 P2 路径 B 下 `L_palm` 对 `‖rotY(±0.21)_binary64‖` 偏差 `<0.003` 的依赖**在 P2-1 生产 near 中不适用**。注意边界：这只是“该保守回退条件不用于 P2-1 路线”，**不等于** palm 在精确路线下的旋转矩阵代数化/三角常数证书问题消失——精确 SDF 仍需处理 `c₀ = cos α` 的代数化（palm 隐式方程只含 `c₀²` 时可用 `c₀²` 有理多项式？详见 `DOC-06`：因为 `s₀` 交叉项在椭球 `q_x²/a² + q_z²/c²` 中当旋转对称截断或坐标混合时含 `c₀ s₀`，需完整分析）与超越域精确符号判定！NP-10/NP-14 作为**旧路径 B 的 CONDITIONAL 项保留历史记录**，不因 `not_applicable` 被改写为 PROVEN。 |
| **OD-P2F-05** | **A0** | 不加 `nearFallbackMask`、不加 `nearIndeterminateMask`、不加任何回退/未定/有效位平行数组或 `run_metadata` 子键（`run_metadata` 严格保持实测 9 键）。替换 FPL-04 `FB-1/FB-2` 与三态平行数组候选。 |

---

## 2. 版本差异与替换登记（不覆盖旧包，仅在本包新文件中生效）

| 序号 | 旧文件与位置（原字节保留，仅历史追溯） | 旧表述 / 旧提案 | 本包替换后的有效口径 | 替换依据 |
|---|---|---|---|---|
| V-01 | `q12-p1-final-engineering-plan-package/Q12-P1-模块接口与实施设计.md`（SHA `067847b0…`）L37–49 | `partExactSdf(partId,x,y,z) -> number`（有限 double）；6 复杂部件标 `EXACT_UNAVAILABLE` 抛 `E_SDF_PART_NOT_CERTIFIED` | `partExactSdf` 返回**精确带符号边界距离证书对象**（含精确 `boundary_distance_sq` 有理或孤立实代数根表示、精确内外/边界符号），绝不因 6 复杂部件未证而设计成“近似/回退替代生产”；生产 near 位直接由精确比较器给出，不经 binary64 距离舍入 | OD-08=P2-1、OD-04=C-4-A、OD-P2F-05=A0；裸 `number` 距离在 `d=δ+2^-70` 处舍入为 `δ` 的反例（`DOC-08` §2） |
| V-02 | 同上 FPL-04 L51–125 | `partDistanceBoundL`、`partNearMaskAt`（按能力表选 `partExactSdf` 或 `partDistanceBoundL`）、`partNearIndeterminateAt`、三态未定掩码 | 全部从生产设计退役（不进入 `exports_whitelist`）；改由 `compareBoundaryDistanceToDelta`（精确 `-1/0/+1`）与 `nearBoundaryMaskExactAt`（纯 18 位 uint32）承担纯点级内核 | OD-04=C-4-A、OD-08=P2-1、OD-09 最小白名单、OD-P2F-04 `not_applicable`、OD-P2F-05 A0 |
| V-03 | 同上 FPL-04 L105 及 `FPL-06` L107 | 新错误码候选 `E_SDF_UNAVAILABLE`、`E_SDF_PART_NOT_CERTIFIED` | 二者**不再列入 G1 错误码白名单**（退役）；规则版本失败复用既有 `E_RULE_VERSION_MISMATCH`；坐标/部件号复用既有 `E_INVALID_COORD`/`E_INVALID_PART_ID`/`E_INVALID_GEOMETRY`；仅拟新增 1 个内部代数不变量 fail-closed 错误码 `E_NEAR_SDF_INVARIANT_VIOLATION`（GPT 择优提案，进 G1 白名单后才可用） | P2-1 禁止能力不可用回退；fail-closed 绝不静默置 0 |
| V-04 | 同上 FPL-04 L60、L195 | `nextUpDouble`/`nextDownDouble` 作为 `regions.js` 导出候选 | 不作为公开导出（OD-09 最小白名单仅 3 个导出）；`nextUpDouble/nextDownDouble` 作为 FIA 证书内部原语或 `DOC-08` 精确比较器的内部步骤，在 `DOC-07` 中给出精确定义与单测规格 | OD-09 最小必要导出白名单 |
| V-05 | `Q12-P1-实施顺序与门禁.md`（SHA `3e4a020e…`）L23–26、L34、L89、L101、L209 | `Gate-DS`（DeepSeek 独立工程方案复核门）列为 G1 前置或待豁免门禁 | `Gate-DS` 不再是独立门禁（`gate_enabled=false`）；DeepSeek 仅辅助协作；唯一独立审查门为 **GPT 独立审查（Gate-GPT）**，最终批准/签署权属 **Owner（Gate-Owner）** | 任务 §流程锁定（本包最高优先级流程裁定） |
| V-06 | `q12-phase1-p2-math-proof-final/final-open-issues.md` L62 | “交 GPT 集中独立审查，通过后交 DeepSeek 整理正式工程方案，再由 Owner 最终审阅决定” | 改为：本包交付 → GPT 独立审查 → Owner 决定/签署。FPL 整理若需更新由后续获授权任务完成，DeepSeek 不承担独立门禁或必经审批环节 | 同上 |
| V-07 | FPL-03 `Q12-P1-OD-01-OD-12最终处理矩阵.md`（SHA `78c77150…`）与 FPL-09 `待Owner裁定事项清单.md`（SHA `a0449d01…`） | OD-01～OD-12、OD-P2F-01～05 全部标“待 Owner 裁定 / 未裁定” | 上述 OD 项已全部按 §1.1–1.3 锁定；本包**不重开、不重新询问**。FPL-09 剩余未在本任务书中裁定的纯流程/签名凭证事项（如有）仅保留程序性跟踪，不再把已锁定 OD 写成待选项 | Owner 本任务 §一、§二正式裁定 |
| V-08 | `Q12-P1-模块接口与实施设计.md` L121 与 `Q12-P1-实施顺序与门禁.md` L121 | G2 修改文件白名单“**仅 `q12/regions.js`**”；`ruleVersion.js` 不改 | 因 OD-10=RV-1 与 D-18=M-VER-2 要求在 `ruleVersion.js` 写入 `DEFAULT_REGION_VERSIONS.near_sdf_rule`、`validateRuleVersion` 绑定校验及内部绑定表，**`q12/ruleVersion.js` 必须在 G2/G3 获批修改文件白名单中显式增加**（G2 阶段修改文件集合提案：`{q12/regions.js, q12/ruleVersion.js}`）。`q12/hash.js` 永久禁止修改，`q12/denseGrid.js` 仅 G4 可改，运行器仅 G5 可改 | OD-10=RV-1、D-18=M-VER-2（FPL-03 L404 自己也要求改 `region_versions`，仅 FPL-06 白名单漏列 `ruleVersion.js`，此处修正其内部不一致） |
| V-09 | P2 `final-open-issues.md` L31–35 | OD-P2F-01～05 标“待 Owner 决定” | 分别锁定为：路线 A / 精确等号判定目标（禁 epsilon 等）/ 批准前置研究且 18 部件证明完成前禁入 G2 全量内核 / `not_applicable` / `A0` | 任务 §二 |
| V-10 | P2 路径 B 相关 `L_palm` `K_safe=59` 条件（NP-10、NP-14） | HAND 16/17 `L` 整体 `CONDITIONAL`（条件为 binary64 三角矩阵范数偏差 `<0.003`） | **仅对 P2-1 路线判定 `not_applicable`**；历史路径 B 下 `L_palm` 的 `CONDITIONAL` 数学事实不篡改、不重写为 PROVEN；P2-1 精确路线的 HAND 能力状态另在 `DOC-05`/`DOC-06` 独立评定 | OD-P2F-04 裁定 + P2 证据保留铁律 |

---

## 3. 本任务权限边界逐条确认（§十一）

### 3.1 本任务已执行（允许范围内）

- 撰写本包 14 份固定文件名设计/研究/裁定记录文件 + `README.md` + `package-manifest.json` + `SHA256SUMS.txt` + `text-mirror/`（14 份逐字节 `.md.txt` / `.json.txt` 镜像）+ 研究核验脚本与自检脚本（均在新目录 `deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/` 内）。
- 在本包 `scripts/` 中编写**纯研究用** Python 标准库精确有理/Sturm/Sturm–Tarski/FIA/二次域脚本与只读 Node 事实探针脚本，并在本包 `research-data/` 写入研究验证 JSON（`kind` 字段全部标明 `research_*_not_production_test`）。
- 只读读取 `q12/` 四个模块、运行器、`abstract_humanoid.js`、r1.2 冻结基线目录与 ZIP、Phase 0 Manifest、P2 包、FPL 包，并用 Node 只读运行 `attributeDense`/`buildRuleVersion`/`validateRuleVersion`（不写任何文件到 `deliver/v035/s151/` 其他目录）。

### 3.2 本任务严格未做（禁止事项逐项确认）

1. **未修改任何生产代码**：`q12/ruleVersion.js`、`q12/regions.js`、`q12/denseGrid.js`、`q12/hash.js` 字节与 SHA-256 保持冻结值（见 §5 实测表）；`denseGrid.js` 仍保留原 L278–308 近似诊断函数，未在运行时替换。
2. **未修改测试运行器与 Schema**：`tests/q12/run_phase1_tests.mjs` 字节未变；未新增/修改任何 JSON Schema；未运行 `run_phase1_tests.mjs`（避免其写盘覆盖既有 `phase1-test-results.json`），本包所有新测试设计均标 `NOT-RUN`。
3. **未重制、未覆盖、未落盘任何新冻结基线**：原 r1.2 ZIP（331,145 B，`4f06165a…`）与 r1.2 目录 `q12-test-vectors.json`（22,373 B，`b796fa53…`）及 `SHA256SUMS.txt` 均未改动；`DOC-09` 的新基线仅以**文本规则、字段差异表、确定性序列化配方与内存干跑记录**描述，明确声明**未落盘、未获基线重制授权**。运行器设计严格从新基线 JSON 读取期望，不硬编码 `expected=false`。
4. **未改原始证据、未清理公开证据目录**：既有证据目录与线上 Trae 站点（如 `37rkdiy1yhb2fvbr8lg` 上的 WEB-01 索引包、P2 相关 Trae 站点等）均**未清理、未下线、未做未经授权的 404 测试**；遵守 OD-12。
5. **未把 `NOT-PROVEN` 改为 `PROVEN`**：六复杂部件总体精确 SDF 软件/算法能力保持 `NOT-PROVEN`（部分子命题或子结构给出 PROVEN 数学引理并明确区分范围）；12 部件算法设计层 PROVEN 与生产软件证书未闭环严格分列；PENDING（M-CO、肩候选、S 对、guarded、性能预算等）保持 PENDING，不转 PASS。
6. **未代签任何文件、未启动 G0～G6、未启动 Phase 2/3/5/S1.6**：G1 DRAFT JSON 中 Owner 签署与 GPT 审查均为未签显式状态；D-20 书面实施授权未取得。
7. **未做 Git commit/tag、未改 Git HEAD**：Git HEAD 保持 `e0171d8d45b189ed1034cab2a69570ecee786b44`，tracked `git diff --stat` 为 `0 B`。
8. **未向任何云端上传数据**：绝对未调用 WorkBuddy 静态站部署（`workbuddy_sites_deploy` 等）或任何非 Trae 云；本包完全在本地磁盘生成。`text-mirror/` 仅供未来需要时交用户自己的 Trae 处理，WorkBuddy 不代为上传。

---

## 4. 流程、证据与隐私铁律

### 4.1 后续法定流程链（本包交付后立即停在此处）

```
[本包本地产出 + 自检 + 逐字节 .txt 镜像]  ← 当前唯一完成的位置
        │  （WorkBuddy 不部署、不上传；如需送审，由 Owner 让自己的 Trae 非覆盖同步至 *.traesite.cn）
        ▼
[GPT 独立审查 Gate-GPT] ──不通过──> 按审查意见在原权限边界内补正，重新独立审查
        │ 通过（真实书面审查文件 + SHA-256，禁止代签）
        ▼
[Owner 裁定 / 签署 Gate-Owner]
   ├─ 确认 G1 DRAFT 中 GPT 择优提案的最终取舍（PEM-1、命名、错误码等）
   ├─ 另行签署是否授权“基线重制”（仅重制新的 r1.3 基线包与 ZIP，旧 r1.2 永不覆盖）
   └─ 签署正式 approved-spec-lock.json + D-20 书面实施授权
        │
        ▼
[进入后续阶段仍受 OD-P2F-03 硬门禁约束]
   G0（基线/环境核对）→ G1 签署已前置确认 → 数学与软件证书前置研究闭环（18/18 部件能力证明 + GPT/Owner 核验）
   → G-P2F-PROOF 门禁通过 → 才允许 G2 全量内核实现 → G3 → G4 → G5（Run Fixed-A/B）→ G6（验收，仍须 Owner 批准）
```

### 4.2 Owner 绝对隐私原话与 OD-12 的协调解释

- **Owner 隐私原话（永久遵守，逐字记录）**：
  > 这是trae的上传方式，我的任何不能上传到其他地方，绝对隐私  
  > 我的项目我的数据，绝对隐私，上传后使用后会被清除，不允许留有公开数据
- **执行细则**：
  1. WorkBuddy 永不作为上传/发布执行者；云端承载只可能是用户自己的 Trae（`*.traesite.cn`），且属临时承载。
  2. **OD-12（本任务 Owner 锁定方向）** 规定：“现有证据目录保留、未经后续明确授权不得清理”。这与“临时上传、用后清除”不矛盾：它禁止的是**自动、擅自、未获本次明确指令的清理/下线/404 测试**；任何未来清理必须由 Owner 针对具体目标目录给出明确授权指令后，由用户自己的 Trae 执行清理，并做 GET 实测 404 闭环。当前既有证据目录（含 Trae 线上站与本地证据目录）一律保留原状。
  3. 本包自身不发起任何线上同步；若 Owner 后续要求送 GPT 线上审查，由 Owner 指示 Trae 非覆盖增量同步本包目录（含 `text-mirror/` 与 `SHA256SUMS.txt`），避免覆盖同名历史文件。

---

## 5. 本包编制期间实测的只读基线与环境指纹（FACT / 只读核验）

以下来自 `scripts/verify_node_facts.mjs` 只读运行输出（`research-data/node-facts-verification.json`）及 Python 只读哈希核验：

| 对象 | 字节数 | SHA-256 / 实测值 |
|---|---:|---|
| `q12/ruleVersion.js` | 10,560 | `8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4` |
| `q12/regions.js` | 23,460 | `655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2` |
| `q12/denseGrid.js` | 21,550 | `10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a` |
| `q12/hash.js` | 7,948 | `8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657` |
| `tests/q12/run_phase1_tests.mjs` | 73,695 | `e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4` |
| `jarvis/ui/shapes/abstract_humanoid.js` | 32,060 | `144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092` |
| 冻结基线 ZIP `Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip`（位于 `deliver/v035/s151/q12-phase0-baseline-lock/baseline/`） | 331,145 | `4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67` |
| r1.2 `q12-test-vectors.json`（位于 `deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/`） | 22,373 | `b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf`（无 BOM，922 处 CRLF，Python `json.dumps(ensure_ascii=False, indent=2)` 转 CRLF 加末尾 CRLF 逐字节复现 = True） |
| **Phase 0 Baseline Lock ZIP**（独立对象，**不是** r1.2 基线 ZIP） | 50,303 | `d86117b10591e93c1768f7f27042806d50bcd76cf89052e586b6f778f5bb6128`（实测路径 `C:/Users/SHAONVDEMENG/Documents/Trae-CN/temp_20261219_02/Q12-Phase0-Baseline-Lock.zip`） |
| `Q12-Phase0-Manifest.json`（`deliver/v035/s151/q12-phase0-baseline-lock/`） | 141,632 | `fb45152b4d92bc7a4ec62deb8468f124d732d4079a2e212156b7b60e4c36784f` |
| P2 主报告 `q12-phase1-p2-math-proof-final/P2-math-proof-final.md`（本地当前版） | 88,640 | `f925681624c678cdbe6f84679f0826e806991be68dcfd46887c552b7da34cbd2` |
| FPL-01 `Q12-P1-正式工程方案-FINAL.md` | — | `2c57da4d5b866cd5002c9fc7ab6fd4cd5723962ea87673df51831417b84d5941` |
| FPL-03 `Q12-P1-OD-01-OD-12最终处理矩阵.md` | — | `78c771505259e199e9d9340d873786917a6bc31d2ede4913abc1fcc2834447ba` |
| FPL-04 `Q12-P1-模块接口与实施设计.md` | — | `067847b02a480c2ada429c9a718ebb5988c5c84529e3c3513063f4b90b9f5caa` |
| FPL-05 `Q12-P1-测试与验收追踪矩阵.md` | — | `cf618bc6e1c190bbb15b849bb39f2678c38ce4b242b6d2480843a983f2a69608` |
| FPL-06 `Q12-P1-实施顺序与门禁.md` | — | `3e4a020eef9f7fac4785b57cf24ba83fbd95f56cd9839f35641334a376aea4ea` |
| Git 状态（只读 `git rev-parse HEAD` / `git diff --stat`） | — | HEAD = `e0171d8d45b189ed1034cab2a69570ecee786b44`；tracked diff = `""`（0 B，未改任何受控文件） |
| Node / V8 只读运行环境 | — | `v22.23.4` / V8 `12.4.254.21-node.57` |

---

## 6. 本包 14 份交付文档导航（固定文件名，一个不多一个不少）

| 编号 | 固定文件名 | 本文件核心职责 |
|---|---|---|
| DOC-01 | `Q12-P1-Owner-Adjudication-Record.md` | 本文件：Owner 正式裁定原样记录、权限边界、流程链、版本替换登记、实测指纹 |
| DOC-02 | `Q12-P1-OD-01-OD-12-已裁定矩阵.md` | OD-01～OD-12 逐项已裁定矩阵（含 C-x-y / EV-31 双标签映射、依赖、实施与测试影响、原 FPL 位置对照） |
| DOC-03 | `Q12-P1-OD-P2F-01-05-合并裁定表.md` | OD-P2F-01～05 与 D-18(M-VER-2)、OD-04/08/09 合并裁定表及 P2 NP 项的新状态映射（不改写历史 NP 状态） |
| DOC-04 | `Q12-P1-G1-approved-spec-lock-DRAFT.json` | G1 规格锁定 **DRAFT** JSON：无隐式默认值、无未替换占位字符串、Owner/GPT 签署区显式未签；区分 Owner 已裁定值与 GPT 择优提案 |
| DOC-05 | `Q12-P1-18部件精确SDF能力矩阵.md` | 18 个部件逐个 12 要素能力卡（含几何精确参数与来源 SHA、精确方法、分支完备性、证书需求、Oracle、状态） |
| DOC-06 | `Q12-P1-六复杂部件数学研究报告.md` | HEAD、CLAV、SHELL、INNER、HAND_L/R 完整数学专项（含本次新推导的次数 36 / 26 / 2066 / 7978 精确上界与证明、palm 超越域精确零判据、LICQ 证明） |
| DOC-07 | `Q12-P1-12部件软件证书计划.md` | 12 个已有数学算法部件的 12 类软件证书义务逐项计划（含 `Math.hypot` 非正确舍入 64,436/200,000 实测证据、FIA、`nextUp/nextDown`、精确等号、独立 Oracle 与负向变异） |
| DOC-08 | `Q12-P1-严格iff比较器规范.md` | 统一严格 iff 比较器完整规范（PEM-1 模型、Sturm–Tarski 精确符号、显式分离度预算与终止证明、`fl(d)=δ` 反例、纯球 binary64 精确 tie 族与非 dyadic 不可能性定理） |
| DOC-09 | `Q12-P1-TV-NEAR-01-02-iii+i基线修订设计.md` | `iii+i` 纯球夹具与真实身体几何双轨设计、新基线/ZIP/Manifest/SHA/版本号设计（不落盘）与旧/新差异报告 |
| DOC-10 | `Q12-P1-P3-B测试实施设计.md` | P3-B 形态②完整设计：公共 `assertFullAttributeEntry`、T-05 统一断言、`notes.vector_assertion_index` 固定结构、43/33/10 不变、必需与非必需分离、全部新增测试标 `NOT-RUN` |
| DOC-11 | `Q12-P1-模块接口白名单与规则版本设计.md` | 基于 5 个真实文件的接口、最小 3 导出白名单、`near_sdf_rule` 与 M-VER-2 绑定、派生 `rule_version.id` 实测值、11/19/6/9 键与 `hash.js` 保护、与 FPL-04 差异 |
| DOC-12 | `Q12-P1-P2-1研发依赖与门禁计划.md` | P2-1 研发依赖图、G0～G6 与前置证书研究阶段门禁（含 `G-P2F-PROOF` 18 部件证明完成硬门、GPT/Owner 门禁、文件与导出白名单门禁） |
| DOC-13 | `Q12-P1-剩余技术风险与证明缺口.md` | 剩余技术风险登记册（含 R-P2-1-DEG-01 高次数 Sturm 性能风险、palm 超越测度常数、HEAD/躯干遮挡完备性、NP-12 性能预算 NOT-RUN 等）与证明缺口关闭条件 |
| DOC-14 | `Q12-P1-交付自检与SHA256清单.md` | 交付自检结果表、交叉一致性核验、14 份交付物固定文件名与哈希说明、保护对象未改动证明、真实工作时长核验记录 |

---

## 7. 结论（诚实状态收口）

- Owner 对 OD-01～OD-12、OD-P2F-01～05、D-18=M-VER-2 及 §一原则的裁定已全部**原样整合**进本包新文件；FPL 原包与 P2 历史包原字节保留，所有冲突处均通过本文件 §2 的版本替换表显式留痕。
- P2-1 是一个**方向已由 Owner 锁定、但实施前置条件远未满足**的工程路线：18 部件全部严格 iff 不允许任何近似回退。12 个非复杂部件已有数学算法层 PROVEN 与有限样本研究原型验证，但 12 类软件证书尚未完成；6 个复杂部件虽有半代数/超越代数精确参考判定在理论上有限步可终止（Tarski–Seidenberg / 本包显式代数次数上界与 Lindemann–Weierstrass 零判据），其**低复杂度可实施算法完备性、软件证书与生产实现仍为 `NOT-PROVEN` / `NOT-IMPLEMENTED`**。
- 依 OD-P2F-03，**当前严禁进入 G2 全量内核实现**。本包交付后即停，等待 GPT 独立审查与 Owner 后续决定。
