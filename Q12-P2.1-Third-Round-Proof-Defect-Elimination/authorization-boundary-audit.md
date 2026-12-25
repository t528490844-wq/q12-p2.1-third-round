# 授权边界与禁止事项逐条核查报告（任务 L464–478）

> 结论：**本轮不存在任何未经授权的修改**。所有核查均由脚本从磁盘文件与 git 实测重算。

## 一、冻结基线实测

| 路径 | 预期 SHA-256 | 实测 SHA-256 | 字节 | 结果 |
|---|---|---|---:|---|
| `q12/ruleVersion.js` | `8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4` | `8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4` | 10560 | OK |
| `q12/regions.js` | `655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2` | `655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2` | 23460 | OK |
| `q12/denseGrid.js` | `10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a` | `10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a` | 21550 | OK |
| `q12/hash.js` | `8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657` | `8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657` | 7948 | OK |
| `tests/q12/run_phase1_tests.mjs` | `e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4` | `e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4` | 73695 | OK |
| `jarvis/ui/shapes/abstract_humanoid.js` | `144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092` | `144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092` | 32060 | OK |

- 冻结 ZIP：`deliver/v035/s151/q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip` · 331,145 B · `4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67`
- 42 向量：`deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/q12-test-vectors.json` · 22,373 B · `b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf`
- git HEAD：`e0171d8d45b189ed1034cab2a69570ecee786b44`；`git diff --numstat` = `(空)`；`git diff --cached --numstat` = `(空)`。
- G1 DRAFT：`draft_only=True, approved=False, effective=False`；Owner/GPT/D-20 三签名均未签署。

## 二、12 项禁止事项逐条核查

### 1. G2 全量内核实现 — 未突破

- 核查事实：regions.js 导出数仍 34（3 个拟议精确接口不存在）；denseGrid.js 仍为 part 1/6/7 近似诊断；无 G2 内核代码写入。
- 绑定 SHA：`655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2`

### 2. Phase 2、Phase 3、Phase 5 启动 — 未突破

- 核查事实：本轮仅数学研究、证明修订、研究原型、验证工具、规格澄清与准入材料；无阶段启动动作或阶段产物。
- 绑定 SHA：`e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4`

### 3. S1.6 启动 — 未突破

- 核查事实：无 S1.6 目录、标签或授权记录变更；长期状态 S1.6 关闭保持不变。
- 绑定 SHA：`e0171d8d45b189ed1034cab2a69570ecee786b44`

### 4. 未经授权的生产代码修改 — 未突破

- 核查事实：6 个冻结生产/runner 文件 SHA 逐一实测全部一致（见下表）；git tracked diff 与 --cached 均为空。
- 绑定 SHA：`e0171d8d45b189ed1034cab2a69570ecee786b44`

### 5. 未经授权的 Schema、校验器、样例和冻结接口变更 — 未突破

- 核查事实：part-exact-sdf-certificate.schema.json 为本轮研究规格澄清（research_only=true, production_files_modified=false），未修改 q12/schema 或校验器；RULE_FIELD_NAMES 恒 14 且不导出。
- 绑定 SHA：`2accc38306b81163902e7e84b7c44e86e389cbd04bdfffa0f18fce984b451899`

### 6. 重制、覆盖或替换 r1.2 冻结基线 — 未突破

- 核查事实：冻结 ZIP 331,145 B SHA 4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67 未变；42 向量 q12-test-vectors.json 22,373 B SHA b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf 未变；旧 Phase 1 baseline_verification all_ok=true。
- 绑定 SHA：`4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67`

### 7. 修改 Owner 已裁定事项 — 未突破

- 核查事实：P2-1 路线、18 部件精确 SDF 严格 iff、禁 P2-2/近似/CONDITIONAL/epsilon、binary64 实际语义、TV-NEAR-01/02 期望、GATE-THR PENDING、GATE-GUARD 关闭、D-15 PENDING、OD-P2F-01=A、OD-P2F-05=A0、α=21/100 全部原样继承；撤回 R2 重复裁定请求 C-α-01/OD-P2F-α。
- 绑定 SHA：`839af8678e2607df6b03901416f8310293f5851b98e34495b8142b288190308c`

### 8. 修改 q12/hash.js — 未突破

- 核查事实：SHA 8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657 与基线完全一致（永不修改）。
- 绑定 SHA：`8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657`

### 9. 扩大生产模块白名单 — 未突破

- 核查事实：白名单仍仅 ruleVersion.js/regions.js/denseGrid.js/hash.js，未新增生产模块（new_production_modules_allowed=false）。
- 绑定 SHA：`655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2`

### 10. 把 PENDING 阈值提升为 PASS — 未突破

- 核查事实：GATE-THR PENDING、D-15 256MB/2s PENDING、GATE-GUARD 关闭；144 证书 144/144 NOT-PROVEN、正式测试 144/144 NOT-RUN、研究验证 60 VERIFIED/84 PARTIAL 未提升。
- 绑定 SHA：`432417fa862050633e47b354ab6f9313fd113d7c156eea68b237a898717138c7`

### 11. 绕过 G-P2F-PROOF — 未突破

- 核查事实：14 项门禁仅基线完整性 PASS，整体 G-P2F-PROOF=NOT PASS、recommend_pass=false，阻断项全部列出（见 G-P2F-PROOF-final-audit/）。
- 绑定 SHA：`fa906f513157c3edd2862c757199a3960ad3d8fd9ab6d2c5690a4a30e48040bc`

### 12. 将研究结果直接合入生产环境 — 未突破

- 核查事实：T3 所有研究脚本、原型与测试均在 T3 目录内或 fakeJ 沙箱运行，未合入 q12/、jarvis/ 或 tests/ 生产路径。
- 绑定 SHA：`10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a`

## 三、发现生产实现必须改变时的处理

本轮发现以下生产语义冲突仅提交问题与影响分析，等待 Owner 授权：
1. DOC-11 拟议 3 个精确接口与 R2 G2 准备包签名/返回/错误码冲突（见 `G2-readiness-final-package/G2准入准备包与阻断说明.md` §四）；
2. `buildRuleVersion` L245–247 现接受 `overrides.id`，与 G1 DRAFT 拟议拒绝语义冲突；
3. `denseGrid.js` L391 精确 near 接入属 G4；runner 与新基线属 G5；均不在本轮权限内。
