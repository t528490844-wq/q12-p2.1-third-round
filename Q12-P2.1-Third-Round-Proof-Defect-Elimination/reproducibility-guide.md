# 复现指南（Q12-P2.1 第三轮）

## 1. 环境与约定

- 工作目录基准 `C:/Users/SHAONVDEMENG/Desktop/Jarvis`；Python 3.13.14（`-B -X utf8 -I`，禁止生成 `__pycache__`），Node v22.23.4。
- 上游 R2/UP/EXT 测试在 `fakeJ` 沙箱 `C:/Users/SHAONVDEMENG/AppData/Local/Temp/q12t3sbx/fakeJ/` 中以只读镜像运行，绝不修改真实上游包或生产文件。
- **包装器语义**：`formal-test-execution-logs/run_single_logged.py` 自身恒返回 0（stdout 打印子进程结果 JSON）；子进程真实成败以 `<id>.meta.json` 的 `exit_code`、`timed_out` 与日志 JSON 的 `all_ok` 为准。
- **并发快照警告**：包装器的 `files_created`/`files_modified` 按 cwd 目录前后快照差集计算，并发运行会把其他进程写出的文件误归属本 run；引用产物以 `saved_artifacts` 单文件 SHA 与脚本自报结果为准。
- **串行执行**：对同一 `--pkg-dir` 的日志化运行必须串行，避免快照污染。

## 2. 标准运行模板

```bash
python -B -X utf8 -I "<T3>/formal-test-execution-logs/run_single_logged.py" \
  --id <RUN_ID> \
  --cwd "C:/Users/SHAONVDEMENG/Desktop/Jarvis" \
  --pkg-dir "<T3>/<SUBDIR>" \
  --timeout 120 \
  -- python -B -X utf8 -I "<T3>/<SUBDIR>/scripts/<SCRIPT.py>"
```
其中 `<T3> = C:/Users/SHAONVDEMENG/Desktop/Jarvis/deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination`。

## 3. 核心 run id 与预期耗时

| run_id | 内容 | 预期耗时（实测） | 结果判定 |
|---|---|---:|---|
| `T3_counterexamples_boundary_suite_run` | 22 类反例边界库 108 断言与 30 证据文件 SHA | 0.26s | exit=0, all_ok=true；与 _rerun_bytecheck 字节一致 |
| `T3_spec_verify_unified_comparator_final` | 严格 iff 统一规格 tie36/agg363/20 变异拒绝 | 0.14s | exit=0, all_ok=true |
| `T3_verify_18part_reaudit_dag_r3` | 18 部件 16 维 / 125 节点 DAG / 六列矩阵 | 0.08s | exit=0, 14/14 all_ok=true |
| `T3_verify_semantic_mapping` | 7 环节映射链 + 12 审查点 + 接口 11 字段 | 0.10s | exit=0, 16/16 all_ok=true |
| `T3_verify_torso_erratum_and_static_ast` | TORSO 接缝勘误 + AST Load=0 + L1238 raise | 0.11s | exit=0, all_ok=true |
| `T3_verify_authenticity_audit_r3` | 12 问真实性审计 + 94 条执行记录验证 | 0.15s | exit=0, 16/16 all_ok=true |
| `OWNT3_fix28_torso_phantom_seam_counterexample` | TORSO 认证假阳性单见证（δ=0.02） | 275.36s | exit=0, counterexample_confirmed=true（反例存在，非证明通过） |
| `OWNT3_fix26_torso_prototype_witnesses_v2` | TORSO 3 个认证假阳性 + 2 次崩溃 + 3 次对称面未决 | 878.64s | exit=0, 证伪原型，非证明通过 |
| `OWNT3_fix27_torso_lateral_skip_v2_fixed` | skip 漏计静态/动态 11 样本仪器 | 741.34s | exit=0, 动态 skip_cont=0（静态 AST 风险独立成立） |
| `PROD_run_phase1_tests_baseline_unchanged` | 旧 Phase 1 runner 33+10=43 项 / 656 断言 + 基线核验 | 8.35s | exit=0, 仅旧 near 语义，不等同 P2-1 精确 iff |
| `R2_check_certificates_144` | R2 144 证书 fresh 核查 | 0.26s | exit=1, fail_count=288（易变 SHA 绑定，非 R2 静态包损坏） |

## 4. 历史失败与保留

- `18-part-proof-reaudit/history_failed_runs/reaudit-dag-verification.run1_12of15.json`（exit=1，12/15）；
- `counterexamples-and-boundary-suite/history_failed_runs/run0_pre_fix_104of106/`（104/106）；
- `research-evidence-authenticity-audit/history_failed_runs/authenticity-audit-verification.run1_15of16.json`（15/16）；
- `formal-test-execution-logs/attempt1-failures/`、`*.meta.json` 中全部 34 条非零退出/超时记录与 `*_fixed` 重试链均原样保留。

## 5. 只读保护

- 历史交付包 R1 `Q12-P2.1-FULL-PROOF-CLOSURE/`、R2 `Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/` 与外部并行包只读，绝不覆盖或删除。
- `q12/hash.js`、r1.2 冻结 ZIP、42 向量、6 个冻结生产/runner 文件 SHA 与 git HEAD `e0171d8d45b189ed1034cab2a69570ecee786b44` 均保持不变。
- Python 始终 `-B`/`sys.dont_write_bytecode=True`，不泄漏新 `__pycache__`。
