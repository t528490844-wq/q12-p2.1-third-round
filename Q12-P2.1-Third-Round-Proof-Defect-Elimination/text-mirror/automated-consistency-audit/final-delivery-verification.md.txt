# 交付最终验证记录

- `all_ok = true`（6/6）
- `G-P2F-PROOF = NOT PASS`（不建议 PASS）；不存在未经授权的修改。
- 本验证为交付包内部结构与基线核验；内部一致性 PASS 不等同硬门 PASS。

| # | 检查项 | 结果 | 实测 |
|---:|---|---|---|
| 1 | all_24_required_deliverables_exist | PASS | {"missing": []} |
| 2 | gate_14_literals_and_not_pass | PASS | {"status_counts": {"NOT PASS": 6, "NOT PROVEN": 3, "NOT RUN": 1, "PASS": 1, "BLOCKED": 3}} |
| 3 | 12_numbered_delivery_declarations | PASS | {"declarations": 12} |
| 4 | frozen_baseline_and_production_unchanged | PASS | {"git_head": "e0171d8d45b189ed1034cab2a69570ecee786b44", "diff_empty": true, "zip_sha256": "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67", "vectors_sha256": "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79d |
| 5 | no_new_pycache_in_T3 | PASS | {"pycache_dirs": []} |
| 6 | automated_consistency_audit_10_of_10 | PASS | {} |
