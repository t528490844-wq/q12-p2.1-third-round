# Q12 Phase 1 · Owner 裁定整合、G1 规格草案与 P2-1 精确 SDF 前置研发方案（交付包说明）

- **包 ID**：`Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH`
- **任务标题**：Q-12 Phase 1 · Owner 裁定整合、G1 规格草案与 P2-1 精确 SDF 前置研发方案
- **开始参考时间**：`2026-12-24 23:25:05 GMT+8`（UTC `2026-12-24T15:25:05Z`）
- **当前交付性质**：**纯本地、只读生产代码、离线数学研究与设计文档交付**。交付完成后立即停止，提交 **GPT 独立审查**，随后由 **Owner 裁定并签署**。本包不启动 G0～G6 代码实施，不上传云端，不修改冻结基线。
- **流程链**：本地产出交付 → GPT 独立审查（非重大技术细节按择优原则裁定）→ Owner 裁定与签署（`approved-spec-lock.json` 与 D-20 书面实施授权）。DeepSeek 仅作辅助协作者，`Gate-DS` 独立门已退役（`Q-FLW-01` 关闭）。

---

## 1. 目录结构与 14 份固定交付文档导航

| 编号 | 文件名 | 内容摘要 |
| :--- | :--- | :--- |
| DOC-01 | `Q12-P1-Owner-Adjudication-Record.md` | Owner 正式裁定记录（`OD-01..12`、`D-18`、`OD-P2F-01..05`）与权限/隐私边界 |
| DOC-02 | `Q12-P1-OD-01-OD-12-已裁定矩阵.md` | `OD-01`～`OD-12` 逐项裁定值、代码标签与影响面矩阵 |
| DOC-03 | `Q12-P1-OD-P2F-01-05-合并裁定表.md` | `OD-P2F-01`～`05` 与历史 NP 项合并对照表及机器断言 |
| DOC-04 | `Q12-P1-G1-approved-spec-lock-DRAFT.json` | G1 规格锁**未签署草案**（`draft_only=true`、`approved=false`；109 项 T-05 静态清单与 `vector_assertion_index` 模板；所有 `null` 均在 13 条 `explicit_null_paths` 内） |
| DOC-05 | `Q12-P1-18部件精确SDF能力矩阵.md` | 18 部件精确 SDF 能力矩阵与 18 张完整 12 要素能力卡（12 部件设计层 `PROVEN`、6 复杂部件 `NOT-PROVEN`） |
| DOC-06 | `Q12-P1-六复杂部件数学研究报告.md` | HEAD、CLAV、TORSO、HAND 专项研究（含精确系数、结式次数上界、HEAD 伪零点、HAND 非凸性、`K_palm` 定理、`GAP-CPLX-01..10`） |
| DOC-07 | `Q12-P1-12部件软件证书计划.md` | 12 类软件证书 `SC-01..12` 义务规范、7 组负向变异 `MUT-1..7` 与 12×12 覆盖矩阵 |
| DOC-08 | `Q12-P1-严格iff比较器规范.md` | 严格 iff 定义、逐候选符号聚合定理、二次域 `Surd` 与 `K_palm` 判号、舍入反例、dyadic tie 族、非 dyadic tie 不可能性定理与有限终止证明 |
| DOC-09 | `Q12-P1-TV-NEAR-01-02-iii+i基线修订设计.md` | `OD-06=iii+i` 精确差值证明（NEAR-01 超额 `3/2^57`，新期望 `false`）、新基线字段变更白名单、非覆盖重制与授权协议、`P-BASE-1` 元数据协调 |
| DOC-10 | `Q12-P1-P3-B测试实施设计.md` | P3-B 形态②实施细节：`assertFullAttributeEntry`、GUARD/NEAR 专用函数、T-05 精确 109 断言顺序与区间、`vector_assertion_index`（5 顶层键、entry 13 键）、外部后验核验与 Run Fixed-A/B 隔离 |
| DOC-11 | `Q12-P1-模块接口白名单与规则版本设计.md` | 3 个新增导出（`regions.js` 34→37）详细契约、M-VER-2 私有 `NEAR_SDF_RULE_BINDINGS` 与拒绝 `overrides.id`、`denseGrid.js` L44/L391 替换、错误码与 FPL-04 差异表 |
| DOC-12 | `Q12-P1-P2-1研发依赖与门禁计划.md` | 流程链、`P-R&D`（PR-1～PR-4）、`G-P2F-PROOF` 硬门禁（`OD-P2F-03` 阻断 G2）、正式 G1 签署前置条件、G0～G6 文件白名单与快照回滚规程 |
| DOC-13 | `Q12-P1-剩余技术风险与证明缺口.md` | 22 项风险登记（含严重度、证据与缓解）与 `GAP-CPLX-01..10` / `SC` 追踪映射 |
| DOC-14 | `Q12-P1-交付自检与SHA256清单.md` | 其余 13 份交付物与 README 的实测大小/SHA-256、外部冻结基线与源码锚点核验、自检结果与真实经过分钟数（相对参考开始时间） |

### 配套目录与清单文件

- `scripts/`：离线数学验证脚本（Python，使用标准库 `fractions` 精确有理算术）、Node 只读源码事实核验脚本、确定性 G1 草案生成脚本，以及包级构建与交叉自检脚本 `build_and_verify_package.py`。
- `research-data/`：各验证脚本输出的精确证书与核验结果 JSON（如 20/20 HAND 非凸证书、HEAD 伪零点证书、合成球 tie 族、Sturm–Tarski 对照核验等）。
- `text-mirror/`：14 份交付文档的**逐字节纯文本镜像**（13 个 `.md.txt` + 1 个 `.json.txt`），与原文件字节数、SHA-256 完全一致，便于不支持直接读取特定后缀的审查环境直接下载阅读。不存在 `.md.txt.txt` 这类多余后缀。
- `cross-check-results.json`：包级自检脚本输出的全部交叉检查布尔结果汇总（含 `all_cross_checks_ok`）。
- `package-manifest.json`：包清单（列出交付文档、镜像、README、脚本、研究数据与 `cross-check-results.json` 的路径、字节数与 SHA-256；按非循环约定**不含自身与 `SHA256SUMS.txt`**，由 `self_reference_policy` 字段说明）。
- `SHA256SUMS.txt`：UTF-8 无 BOM、**LF** 换行的哈希清单，格式为 `<64位hex><两个空格><正斜杠相对路径>`，覆盖 `package-manifest.json` 全部条目**外加 `package-manifest.json` 自身**，不列入 `SHA256SUMS.txt` 自身。

---

## 2. 一键本地自检与离线数学复核方法

以下命令全部在本地离线执行，不访问网络、不修改任何生产代码或冻结基线文件。工作目录可任意，使用绝对路径即可。

### 2.1 运行包级交叉自检（推荐第一步）

在 Git Bash 或终端中运行：

```bash
python -X utf8 -I "C:/Users/SHAONVDEMENG/Desktop/Jarvis/deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/scripts/build_and_verify_package.py"
```

该脚本执行以下检查（全部只读外部基线与源码；包内仅规范化本包自身文本换行、生成/更新 DOC-14、镜像、`cross-check-results.json`、`package-manifest.json` 与 `SHA256SUMS.txt`）：

1. 14 份固定文件名存在性、非空、UTF-8 无 BOM、统一 LF 换行；常见占位标记扫描（正则词边界匹配，自检脚本自身与 DOC-14 中的规则描述不会误判）。
2. DOC-04 JSON 严格核验：`draft_only/effective/approved` 布尔状态正确；递归扫描所有 `null` 路径与 `explicit_null_paths`（13 条）**精确相等**；`OD` 与 `OD-P2F` 裁定值与 DOC-01 一致；`planned_T05_assertion_total_static == len(checklist) == 109`；`vector_assertion_index` 区间与 checklist 的 GUARD/NEAR 序号精确对应且互不重叠，共享隔离序号为 `76..89`；重跑 `generate_g1_draft.py` 验证生成字节与当前 DOC-04 **逐字节一致**（若不一致立即恢复原字节并判定自检失败）。
3. DOC-10 第 8 节 26 行表格与 DOC-04 前 26 项 checklist `(seq_planned, vector_id, target)` 逐行一致；DOC-10 的 13 键 entry 列表与模板实测一致；跨文档关键数学常数一致性（如 DOC-06 与 DOC-08 均使用正确的 `(1 - X²)` 乘法规约项，无错误符号残留）。
4. 离线复跑快速数学核验脚本（椭球、圆台、复杂代数比较器、Sturm–Tarski 预算、HEAD 伪零点、HAND 非凸、Sturm–Tarski Node 事实脚本）并核对输出 JSON 的 `all_ok`（或对应通过字段）为真；核验研究 JSON 与 DOC-05/06/07 中引用的 SHA 一致。
5. 冻结 r1.2 ZIP（331,145 B，SHA `4f06165a…`）、`q12-test-vectors.json`（22,373 B，SHA `b796fa53…`）、Phase 0 Baseline Lock ZIP 独立对象（50,303 B，SHA `d86117b1…`）、6 个生产/测试源码文件 SHA 与 Git HEAD（`e0171d8d45b189ed1034cab2a69570ecee786b44`，`git diff --stat` 0 B）只读核验。
6. 全盘扫描确认**未落盘任何新基线文件**：不存在大小为 `22,374` 或 SHA 为 `d5ee34ac…` 的文件，不存在新基线 ZIP（如 `Q12-Engineering-Readiness-r1.3*.zip`）或未经重制授权的新基线目录。
7. 用当前墙钟时间相对参考开始时间 `2026-12-24T15:25:05Z` 计算真实经过分钟数（断言 `>= 60` 分钟），生成 DOC-14；生成逐字节镜像并清理过期镜像与 `__pycache__`；写 `cross-check-results.json`、`package-manifest.json`、`SHA256SUMS.txt`；最后**独立回读** `SHA256SUMS.txt` 逐行重算哈希，断言 0 失败、无自身引用，输出最终汇总并返回退出码 `0`。

### 2.2 单独运行数学与 Node 事实核验脚本

如需单独复核某项研究结论（均在包目录下运行，脚本内部通过自身绝对路径定位模块）：

```bash
# Python 精确数学核验（均输出或更新本包 research-data/ 下对应证书 JSON）
python -X utf8 -I scripts/verify_ellipsoid_exact.py
python -X utf8 -I scripts/verify_frusta_exact.py
python -X utf8 -I scripts/verify_complex_algebra_and_comparator.py
python -X utf8 -I scripts/verify_sturm_tarski_and_budget.py
python -X utf8 -I scripts/verify_head_spurious_point.py
python -X utf8 -I scripts/verify_hand_capsule_nonconvexity.py

# Node 只读源码事实核验（不修改 q12/ 或 tests/）
node scripts/verify_node_facts.mjs
node scripts/check_math_hypot_rounding.mjs
```

注意：单独重跑上述脚本会按各自脚本逻辑重写 `research-data/` 下对应的输出 JSON。若某脚本输出包含运行时长等浮动字段，其文件哈希可能变化；运行包级自检脚本 `build_and_verify_package.py` 会重新同步 `package-manifest.json` 与 `SHA256SUMS.txt`（但 DOC-05/06/07 正文中硬编码引用的证据哈希若因浮动字段改变而变化，包级自检会报告“正文引用哈希与当前文件哈希不一致”提醒——这属于保护引用一致性的设计，不是错误隐藏）。当前交付状态下，所有正文引用哈希与磁盘文件实测哈希均已核对一致。

---

## 3. 关键结论速览（供审查者快速抓重点）

1. **裁定已整合、不重问**：`OD-08 = P2-1`（18 部件全精确 SDF，`near_bit = 1 ⇔ d_P(p) <= δ`，无回退/三态/近似冒充）；`OD-06 = iii+i`（保留 binary64 规则，新基线 `TV-NEAR-01` 的 `near_boundary` 改 `false`、`TV-NEAR-02` 保持 `false`，纯球夹具与真实身体几何测试分离，r1.2 冻结包不动）。`D-18 = M-VER-2`、`OD-P2F-04 = not_applicable`、`OD-P2F-05 = A0` 均已落实。
2. **能力分层诚实结论**：
   - **12 部件**（椭球 7 + 圆台 5）仅达到**算法设计层 `PROVEN`**；其生产 JS 代码未编写（`NOT-IMPLEMENTED`），12 类软件证书与 144 个部件-证书单元格当前全部 **`NOT-PROVEN`**。
   - **6 复杂部件**（HEAD、CLAV、TORSO_SHELL、TORSO_INNER、HAND_L、HAND_R）总体能力为 **`NOT-PROVEN`**（外部点逐原语 `∨` 化简等局部定理已证，内部遮挡与低维接缝/交线完备性等 `GAP-CPLX-01..10` 未闭环）。
3. **前置研究新成果（本包新增可复现证据）**：
   - HEAD 精确因式分解揭示裸 `{P_head<=0}` 含孤立伪零点 `(0, 111/100, 1/100)`（高于头顶极点 `1.04`），给出精确闭域限制 `{-1<=jy<=1 且 P_head<=0}` 与证书。
   - HAND 10 段 `taperedCapsuleContains` 段实例 **20/20 证明非凸**（`t=1` 内凹折痕），给出纯有理中点见证并 20/20 通过真实 JS 函数复核。
   - 证明比较器无需在代数数之间求全局最小值（固定阈值逐候选符号聚合定理）；证明根隔离二叉树深度与总节点数硬上界；给出非 dyadic 精确 tie 不可能性定理与 12 tie + 24 邻点合成球精确族。
   - 精确复核 `TV-NEAR-01` 的 `|sdf| - δ_f64 = +3/2^57 > 0`（即 NEAR-01 新期望为 `false` 的严格数学证明）。
4. **当前硬阻断状态**：`OD-P2F-03` 硬门 `G-P2F-PROOF` **未通过**（`BLOCKED`），G2 全量内核实现严禁启动。全部拟议测试状态为 **`NOT-RUN`**；真实身体测试为 `DESIGN_ONLY_NOT_RUN`；NP-12 性能目标（2s/256MB）为 `NOT-RUN` / 未验证。
5. **零越权声明**：DOC-04 是未签署草案（未代 Owner 签、未代 GPT 签）；未落盘任何新基线 JSON 或 ZIP；生产四模块、运行器、`abstract_humanoid.js`、r1.2 冻结基线与原始证据 0 字节修改；未清理任何公开证据目录；未上传任何云端。

---

## 4. 权限边界与送审路径（交给 GPT 独立审查的方法）

### 4.1 权限红线（永久有效）

- **绝对隐私**：项目与数据只能由用户自己的 **Trae** 临时上传到 `*.traesite.cn`（使用后由用户指令 Trae 清除，不留公开数据）。**严禁** WorkBuddy 上传或部署到 WorkBuddy 静态站（`workbuddy_sites_deploy` / `*.workbuddy.cc` / `*.workbuddy.host`）或任何非指定第三方云。
- **交付形式**：按 Owner 偏好，不使用 ZIP 作为交付件；直接提供可读 `.md`、`.json` 与 `.txt` 镜像文件。
- **冻结与未授权动作**：不改生产代码/测试运行器/向量/Schema；不重制或覆盖冻结基线；不代签 `approved-spec-lock.json`；不改写 PENDING 或 `NOT-PROVEN`；不做 Git commit/tag；不清理公开证据目录（`OD-12`）；不开启 Phase 2/3/5 或 S1.6。

### 4.2 推荐送审路径

1. **首选（纯本地送审）**：直接把本目录路径与 `SHA256SUMS.txt` 交给 GPT（或复制整个未压缩目录到审查工作区）。GPT 先运行 `build_and_verify_package.py` 或独立执行 `SHA256SUMS.txt` 逐行哈希核验，再按 DOC-01 → DOC-04 → DOC-05/06 → DOC-08/07 → DOC-09～13 顺序审查，并对 `gpt_best_choice_proposals` 中非重大技术细节逐项给出择优裁定。
2. **次选（仅当 Owner 指示线上送审时）**：由用户自己的 **Trae** 把本目录（不含 `__pycache__`）**非覆盖**同步到 `*.traesite.cn` 的临时独立目录（14 份交付文档同步上传对应的 `text-mirror/*.txt` 以便直接匿名 HTTP 读取）；WorkBuddy 不代为上传。GPT 审查完成后，若该临时站不再需要公开保留，由用户指示 Trae 清理下线并实测确认（注意与 `OD-12` 保护的既有公开证据目录区分开：既有公开证据目录未经专门批准不清理）。
