# -*- coding: utf-8 -*-
"""Clean CLAV editorial self-talk (with archived originals + log) and build TORSO closure report/JSON."""
import hashlib
import json
import os

T3 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CLAV = os.path.join(T3, "CLAV-boundary-set-proof")
TORSO = os.path.join(T3, "TORSO-proof-closure")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def rel(p):
    return os.path.relpath(p, T3).replace("\\", "/")


def clean_clav():
    md_p = os.path.join(CLAV, "CLAV-集合边界与几何闭环证明报告.md")
    js_p = os.path.join(CLAV, "clav-closure-summary.json")
    hist = os.path.join(CLAV, "history_superseded")
    os.makedirs(hist, exist_ok=True)
    md_bak = os.path.join(hist, "CLAV-report-pre-editorial-cleanup.md")
    js_bak = os.path.join(hist, "clav-closure-summary-pre-editorial-cleanup.json")
    if not os.path.exists(md_bak):
        with open(md_bak, "wb") as f:
            f.write(open(md_p, "rb").read())
    if not os.path.exists(js_bak):
        with open(js_bak, "wb") as f:
            f.write(open(js_p, "rb").read())
    before_md_sha = sha256_file(md_bak)
    before_js_sha = sha256_file(js_bak)

    lines = open(md_p, encoding="utf-8").read().split("\n")
    # Replace 1-based lines 34..47 inclusive (self-talk derivation) with rigorous final text
    new_block = [
        "  两情形均得 `q ∈ (∂A \\ int B) ∪ (∂B \\ int A)`；又由 `q ∉ int(A∪B)` 与定理 S1 得 `q ∉ I₀`，故 `q ∈ [(∂A\\int B)∪(∂B\\int A)] \\ I₀`，正向 `(⊆)` 成立（同时直接蕴含推论 `∂(A∪B) ⊆ (∂A\\int B)∪(∂B\\int A)`，即未减 `I₀` 的右端是真实边界的超集）。",
        "",
        "  **反向 `(⊇)` 严格证明**：设 `q ∈ [(∂A\\int B) ∪ (∂B\\int A)] \\ I₀`。不妨 `q ∈ ∂A \\ int B`（`q ∈ ∂B \\ int A` 情形对称）。",
        "  1. 因 `A` 为闭集，`∂A ⊆ A`，故 `q ∈ A ⊆ A∪B`。",
        "  2. 已知 `q ∉ int B` 与 `q ∉ I₀`；又 `q ∈ ∂A` 蕴含 `q ∉ int A`（因 `∂A ∩ int A = ∅`）。由定理 S1 的 `int(A∪B) = int A ∪ int B ∪ I₀`，三者合并即得 `q ∉ int(A∪B)`。",
        "  3. `A∪B` 为闭集，闭集边界等于该集合减去其内部，故 `q ∈ (A∪B) \\ int(A∪B) = ∂(A∪B)`。",
        "  **排除 `I₀` 条件的唯一使用位置**：仅在反向证明第 2 步，由 `q ∉ int A ∧ q ∉ int B ∧ q ∉ I₀` 经定理 S1 推出 `q ∉ int(A∪B)`；正向证明与其余步骤均未使用 `q ∉ I₀`。",
        "",
        "  **`\\ I₀` 不可省略的证明（半平面共享内墙反例）**：取闭半平面 `A = {(x,y) : y ≥ 0}`、`B = {(x,y) : y ≤ 0}`。两者均为闭集（满足一般集合命题全部前提，不要求有界性、凸体光滑面或非退化体积）。则 `A∪B = ℝ²`，`int(A∪B) = ℝ²`，真实边界 `∂(A∪B) = ∅`；而 `∂A = ∂B = {y=0}`，故 `I₀ = (∂A∩∂B) ∩ int(A∪B) = {y=0}`。点 `q = (0,0)` 同时满足 `q ∈ ∂A \\ int B`（`int B = {y<0}` 不含 `q`）、`q ∈ ∂A ∩ ∂B` 与 `q ∈ I₀`，且 `q ∉ ∂(A∪B)`。因此不带 `\\ I₀` 的表达式 `(∂A\\int B)∪(∂B\\int A)` 等于整条直线 `{y=0}`，严格大于真实空集边界。",
        "",
        "  因此，对任意闭集 `A, B ⊆ ℝⁿ`，边界精确恒等式为 `∂(A∪B) = [(∂A\\int B) ∪ (∂B\\int A)] \\ I₀`，其中 `I₀ = (∂A∩∂B) ∩ int(A∪B)`，且 `int A` 与 `int B` 不要求互斥。",
        "",
        "  **正向 `(⊆)` 汇总重述**：",
    ]
    assert "这是一个惊人的精确结论" in lines[37], lines[37][:80]
    out_lines = lines[:33] + new_block + lines[47:]
    # Remove redundant "继续完成严格证明：" duplicated re-proofs right after? Keep them as a clean second explicit enumeration is fine; check text
    txt = "\n".join(out_lines).replace("  继续完成严格证明：\n", "")
    with open(md_p, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)

    js = json.load(open(js_p, encoding="utf-8"))
    js["halfplane_counterexample"] = (
        "闭半平面 A={y≥0}, B={y≤0}：并集 A∪B=ℝ²，∂(A∪B)=∅，int(A∪B)=ℝ²；原点 q=(0,0) 满足 q∈∂A\\int B "
        "（int B={y<0} 不含 q），同时 q∈∂A∩∂B 且 q∈I₀。该例同时证伪 R2 的伪蕴含 q∈∂A\\int B ⇒ q∉∂A∩∂B 与 "
        "q∈∂A\\int B ⇒ q∉I₀，并严格证明：若右端不写 \\I₀，则 (∂A\\int B)∪(∂B\\int A) 含整条共享内墙直线 {y=0}，不等于真实边界 ∅。"
    )
    with open(js_p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(js, f, ensure_ascii=False, indent=1)

    log = {
        "reason": "Editorial cleanup only: remove conversational self-exploration prose in CLAV proof lines 34-47 and summary halfplane note; mathematical conclusion (exact boundary identity, uniqueness of I0 usage, counterexamples) unchanged and strengthened.",
        "before_md_sha256": before_md_sha,
        "after_md_sha256": sha256_file(md_p),
        "before_summary_sha256": before_js_sha,
        "after_summary_sha256": sha256_file(js_p),
        "archived_originals": [rel(md_bak), rel(js_bak)],
    }
    with open(os.path.join(CLAV, "editorial-cleanup-log.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    return log


def build_torso():
    D = os.path.join(TORSO, "data")
    ra = json.load(open(os.path.join(D, "torso-res-audit-summary.json"), encoding="utf-8"))
    er = json.load(open(os.path.join(D, "torso-erratum-and-static-ast-verification.json"), encoding="utf-8"))
    ph = json.load(open(os.path.join(D, "torso-phantom-seam-certified-counterexample.json"), encoding="utf-8"))
    w2 = json.load(open(os.path.join(D, "torso-prototype-defect-witnesses-v2.json"), encoding="utf-8"))
    ins = json.load(open(os.path.join(D, "torso-lateral-skip-instrument-v2.json"), encoding="utf-8"))
    insw = json.load(open(os.path.join(D, "torso-inner-switch-and-smoothness.json"), encoding="utf-8"))
    pr = json.load(open(os.path.join(D, "torso-pseudo-root-residual-check.json"), encoding="utf-8"))
    bo = json.load(open(os.path.join(D, "torso-pseudo-root-branch-origin.json"), encoding="utf-8"))

    # Collect branch origin summary for sample_round2
    bo_rows = []
    cases = bo["cases"] if isinstance(bo["cases"], list) else []
    for c in cases:
        brs = c.get("branch_results", [])
        bo_rows.append({"query": c.get("query"), "seg": c.get("seg"), "branch_count": len(brs),
                        "branch_summary": [str(b)[:260] for b in brs[:2]]})

    ev = {}
    for fn in sorted(os.listdir(D)):
        if fn.endswith(".json") and fn != "torso-closure-summary.json":
            p = os.path.join(D, fn)
            ev[rel(p)] = sha256_file(p)
    # Add upstream R2 read-only source SHA anchors
    r2_base = os.path.join(os.path.dirname(T3), "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")
    ev["R2_READ_ONLY/q12_exact_prototype.py"] = sha256_file(os.path.join(r2_base, "q12_exact_prototype.py"))
    ev["R2_READ_ONLY/vendor/torso_exact.py"] = sha256_file(os.path.join(r2_base, "vendor", "torso_exact.py"))
    ev["R2_READ_ONLY/results/torso-symmetry-verification.json"] = sha256_file(os.path.join(r2_base, "results", "torso-symmetry-verification.json"))
    ev["../HEAD-resultant-degree-proof/... (not used)"] = None
    del ev["../HEAD-resultant-degree-proof/... (not used)"]

    summary = {
        "schema": "q12-t3-torso-closure-summary/v1",
        "task_scope": "Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04 §4.3 (part 6 TORSO_SHELL & part 7 TORSO_INNER shared torsoR geometry)",
        "overall_mathematical_research_status": "PARTIAL_NOT_CLOSED_FOR_CONSTRUCTIVE_ALGORITHM_AND_SOFTWARE_IFF",
        "pure_algebraic_decidability_R_QE": "PROVEN (semi-algebraic over Q for R-DEC algebraic torsoR model after polynomialization; Tarski-Seidenberg / RCF QE gives finite exact decision of d_P(p) <= delta)",
        "constructive_candidate_complete_algorithm_status": "NOT-PROVEN at prototype/software level (uncaught errors, omitted point_roots, wrong phantom seam candidate, symmetry planes unresolved, exact ties unresolved)",
        "production_software_certificate_status": "NOT-PROVEN",
        "production_implementation_status": "NOT-IMPLEMENTED (待生产实施授权)",
        "formal_test_status": "NOT-RUN",
        "resultant_degrees_exact": [
            {k: q[k] for k in ("query_name", "seg", "deg_t_E1", "deg_u_E1", "deg_t_C", "deg_u_C", "sylvester_bound_deg_u", "deg_res_exact_Q", "k_u_stripped", "k_R_stripped", "deg_cur_after_strip", "deg_squarefree_exact_Q", "integer_gcd_degree", "sturm_distinct_real_roots_of_sf_in_open_0_1", "factor_identity_res_eq_scalar_u_k_R_k_cur", "sf_squarefree_verified_by_exact_gcd")}
            for q in ra["queries"]
        ],
        "inner_switch_lemma": {
            "status": "PROVEN (corrected mathematical equivalence); prototype symbolic implementation NOT-IMPLEMENTED",
            "correct_equivalence": insw["I1_switch_ring_corrected"]["correct_equivalence"],
            "s0_root_count_open_0_1": insw["I1_switch_ring_corrected"]["sturm_root_count_in_open_0_1"],
        },
        "prototype_defects_verified": er["torso_prototype_defects_verified"],
        "runtime_certified_counterexamples": {
            "fix26_status_OK_near_true_mismatches_count": 3,
            "fix26_uncaught_denominator_assertion_runs": 2,
            "fix28_single_witness_delta_0_02": {
                "p_float": ph["p_float"], "p_hex": ph["p_hex"], "delta_float": ph["delta_float"],
                "true_d_lower_bound_sqrt": ph["true_d_lower_bound_sqrt_float_approx"],
                "prototype_status": ph["torso_near_status"], "prototype_near": ph["torso_near_near"], "prototype_cmp": ph["torso_near_cmp"],
                "counterexample_confirmed": ph["counterexample_confirmed"],
            },
        },
        "evidence_files_sha256": ev,
    }
    sp = os.path.join(D, "torso-closure-summary.json")
    with open(sp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)

    # Build Markdown report with 11 sections
    lines = []
    lines.append("# TORSO（TORSO_SHELL part_id=6 / TORSO_INNER part_id=7）§4.3 十一项闭环与原型缺口审计报告\n")
    lines.append("任务：`Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04`（§4.3）。模型：`PEM-1` + `R-DEC-ANALYTIC-CLOSURE-V1`。本报告所有 R2 原型源码仅只读引用，未修改任何生产代码或 R2 文件。\n")
    lines.append("## 0. 总体判决与状态分层\n")
    lines.append("- **纯代数可判定性（数学存在性）**：对 R-DEC 实代数躯干模型，多项式化后所有成员/边界不等式与距离平方比较均为实代数半代数条件，Tarski–Seidenberg / 实闭域量词消元（QE）保证精确可判定、有限步终止。此为存在性定理，**不等于**给出了一个已验证完备且高效运行的候选枚举算法。")
    lines.append("- **构造性候选完备算法与原型 `status=\"OK\"` 严格 iff**：**未闭环（NOT-PROVEN / 存在已证伪运行路径）**。本轮用零 R2 导入的独立精确区间 B&B 参考（`scripts/independent_torso_ref.py`）与 AST/运行时行级取证，取得 **3 个不同空间查询点在端到端 `status=\"OK\"` 下返回 `near=True, cmp=-1` 而独立参考精确证明真实 `near=False, cmp=+1` 的认证反例**（fix26 中 `tau=1/4, yoff=+1/200`、`tau=1/4, yoff=-1/200`、`tau=1/3, yoff=+1/200`）。其中第一个查询点又在独立进程 fix28 中以不同阈值 `δ = 0.02` 复跑再次证伪（原型 `delta` 下 `near=True`、真实距离下界 `> 0.02211`），并通过 spy 精确定位两笔假 near 票全部来自 phantom 接缝 `R=28/125`。此外还捕获 **2 次未捕获 `AssertionError: denominator zero inside candidate interval` 直接崩溃**与对称平面 `UNRESOLVED_SYMMETRY_BRANCH` fail-closed。")
    lines.append("- **生产层**：生产软件证书 `NOT-PROVEN`，生产实现 `NOT-IMPLEMENTED`（待生产实施授权），P2-1 精确 iff 正式测试 `NOT-RUN`。Phase 1 runner 旧近似 near 诊断（`656/656` 断言通过）不构成 P2-1 精确 iff 证书。\n")
    lines.append("机器可读摘要：`data/torso-closure-summary.json`（SHA-256 见包根 `SHA256SUMS`）。核心勘误与 AST 复核 JSON：`data/torso-erratum-and-static-ast-verification.json`（SHA-256 `" + er["sha256"] if "sha256" in er else "" )
    lines.pop()
    lines.append("机器可读摘要：`data/torso-closure-summary.json`。核心勘误与 AST 复核证据：`data/torso-erratum-and-static-ast-verification.json`（SHA-256 `" + sha256_file(os.path.join(D, "torso-erratum-and-static-ast-verification.json")) + "`，执行记录 `formal-test-execution-logs/T3_verify_torso_erratum_and_static_ast.meta.json`，子进程退出码 0，`all_ok=true`）。\n")

    lines.append("## 一、§4.3 逐项（1～11）审查结果\n")
    lines.append("### 1. 高次消元（次数推导、精确次数与剥离因子）\n")
    lines.append("- 对 `torsoR` 两个分式段：段 2（`y ∈ [0.18,0.34]`，`r = 17/100 + 27/500 · S^{9/10}`，`S = smoothstep(0.18,0.34,y)`）与段 5（`y ∈ [-0.3,-0.12]`，`r = 17/200 + 73/1000 · t^{17/20}`，`t = smoothstep(-0.3,-0.12,y)`），经统一化变量 `u` 与 Möbius 变换后消元驻点方程得二元多项式 `E1(t,u)` 与约束 `C(t,u)`。")
    lines.append("- 精确次数表（直接取自 `torso-res-audit-summary.json`，精确 `ℚ` Bareiss 结式 `res_t(E1,C)(u)`，非引用估计）：\n")
    lines.append("| 查询 | 段 | deg_t E1 | deg_u E1 | deg_t C | deg_u C | Sylvester 上界 | 实测 deg_u Res | 剥 u 幂次 k_u | 剥 R_int 幂次 k_R | 剥后 cur 次数 | 整数 gcd(res,res') 次数 | 开 (0,1) 平方自由核 Sturm 实根数 |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for q in ra["queries"]:
        lines.append(f"| {q['query_name']} | {q['seg']} | {q['deg_t_E1']} | {q['deg_u_E1']} | {q['deg_t_C']} | {q['deg_u_C']} | {q['sylvester_bound_deg_u']} | {q['deg_res_exact_Q']} | {q['k_u_stripped']} | {q['k_R_stripped']} | {q['deg_cur_after_strip']} | {q['integer_gcd_degree']} | {q['sturm_distinct_real_roots_of_sf_in_open_0_1']} |")
    lines.append("\n- Sylvester 矩阵按 `u` 消元时，`C` 的 `deg_t=3` 行移 `deg_u E1` 次（54 或 102）、`E1` 的 `deg_t=8` 行移 `deg_u C` 次（10 或 20），单行列式项 `u` 次数上界 `54·3 + 8·10 = 242`（段 2）与 `102·3 + 8·20 = 466`（段 5），且实测 `deg Res` 恰为 `242 / 466`（上界紧）。")
    lines.append("- 因子恒等式 `res = scalar · u^{k_u} · R_int(u)^{k_R} · cur` 在 4 组上精确成立（`factor_identity_res_eq_scalar_u_k_R_k_cur=true`），其中 `R_int(u)` 为端盖半径相关分母因子（其有理根 `u = -r0/rc < 0` 不在 `(0,1)` 内，故开区间 `(0,1)` 根数不受 `u` 与 `R_int` 因子影响）。")
    lines.append("- 重要澄清：`sf_divides_stripped_cur_exact = false` 不是恒等式矛盾：`sf` 是**未剥 `u,R_int` 的原始结式**的平方自由核，天然含有 `cur` 已被剥去的因子；若要对 `cur` 本身做平方自由根计数，须对 `cur` 计算精确 `ℚ` gcd（对原始 `res_int` 的整数 gcd 次数 `52/108/142/278` 已由精确算法验证，`sf_squarefree_verified_by_exact_gcd=true`）。\n")

    lines.append("### 2. 变量统一化\n")
    lines.append("- 数学上，段 2 的有理指数 `9/10` 以 `w^{10} = S(y)^9` 统一化（`p=10, q=9`），段 5 的 `17/20` 以 `w^{20} = t(y)^{17}` 统一化（`p=20, q=17`），将超越/非整幂曲线驻点化为代数簇交点，再在 Möbius 目标区间映射 `M_target` 下转为 `u ∈ (0,1)` 的有理参数化。")
    lines.append("- 统一化只在**目标分支域与分母非零域**内是双射/满射：消元 `Res_t` 的根只保证存在公共根 `t~`，不保证 `t~` 落在目标 `t ∈ [0,1]`（或段内 `t`）分支。必须对恢复的每个候选显式验证原方程 `E1(t*,u*)=0`、目标分支方程与定义域截断（`ymin, ymax, top_cut`）。原型未完成这一验证（见第 10、11 项）。")
    lines.append("- `torso-frac-Nd-version-check.json`、`torso-frac-selfcheck-two-versions.json` 与 `torso-cur-factor-identity-verify.json` 提供了统一化多项式版本一致性及因子恒等式核验（见 `data/` 对应 JSON 的实测字段）。\n")

    lines.append("### 3. 分式 tie（精确 `d = δ` 与 `ℚ(u)` 判号）\n")
    lines.append("- **数学层**：在消去重根后的单根区间上，以 Sturm–Tarski 计算 `TaQ(H_δ, P_sf)` 可精确判定 `d_k² − δ²` 的符号（无需把 `u` 近似为浮点数，无需 epsilon）；对非平方自由多项式先做精确 `ℚ` 因子分解（整数本原 `gcd(P,P')`）。")
    lines.append("- **原型层（未闭环）**：`vendor/torso_exact.py` L1310–1313 使用 `ip_squarefree_check(res_int)`（字段名 `squarefree_mod_prime`，模单素数平方自由测试）。由 Gauss 引理本原整系数分解可证：若模 p 平方自由则 `P` 在 `ℚ` 上必平方自由（True 可靠）；但若素数 p 整除判别式，模 p 测试会报 False 而 `P` 在 `ℚ` 上其实平方自由（False 可过保守），原型此时直接返回 `UNRESOLVED_NON_SQUAREFREE_RESULTANT` 而不做精确 `ℚ` gcd 分解（尽管 T3 已实证精确整数 gcd 可在数十至数百秒完成）。")
    lines.append("- 区间符号路径 L1338–1371：80 次二分后仍跨 `delta2` 时计 `unresolved` 并令 `status=\"UNRESOLVED_NEAR_TIE\"`（L1404–1409 将 `near`/`cmp` 置为基于已判候选的暂定值并附状态非 OK；上层 `torso_near` 检查 `status != \"OK\"` 归入 unresolved 返回 `near=None`，这一点上层行为已核实正确）。\n")

    lines.append("### 4. 对称面分支\n")
    lines.append("- `vendor/torso_exact.py` L1187–1191 对 `px==0` 或 `pz==0`（非轴线情形）无条件返回 `UNRESOLVED_SYMMETRY_BRANCH`；轴线 `px==0 and pz==0` 也仅在保守侧曲面下界 `D·rmin > δ` 时短路返回，否则 L1185 同样 `UNRESOLVED_SYMMETRY_BRANCH`。")
    lines.append("- R2 `verify_torso_symmetry.py` 的独立 1D 脚本验证结果为 `check_count=45, all_ok=true`（见 `10-RESEARCH-VALIDATION/results/torso-symmetry-verification.json`），但其自身 `note` 明确写明只覆盖多项式段 1/3/4（45 个检查），**分式段 2/5 在原型中仍为 `UNRESOLVED_SYMMETRY_BRANCH_FRAC`**。")
    lines.append("- 本轮运行时实测（`torso-prototype-defect-witnesses-v2.json`）：`tau=0`（`pz=0`）的三个查询点（`yoff=0, ±1/200`）全部返回 `status='UNRESOLVED:side_c1_seg1_UNRESOLVED_SYMMETRY_BRANCH;...'`，`near=None, cmp=None`。故对称面严格 iff **未闭环**（fail-closed 未输出错误方向，但无法给出 near 判定）。")
    lines.append("- 附带新发现：当 `px, pz` 非零但为通用非对称点时，分母区间零根断言可未捕获崩溃（见第 8、11 项）。\n")

    lines.append("### 5. 面片拼接覆盖完整性（接缝半径候选重大错误）\n")
    lines.append("- 源码 `regions.js` `torsoR(y)`（L41–56）有 5 段、4 个内部 knot：`y ∈ {-3/25=-0.12, 1/50=0.02, 9/50=0.18, 17/50=0.34}`，精确 `R` 值依次为 `79/500 (0.158), 7/50 (0.14), 17/100 (0.17), 28/125 (0.224)`；外加端点 `y=-3/10`（`R=17/200`）与 `y=1/2`（`R=49/250`）。4 个内部 knot 处函数值与一阶导数均连续（`C¹` 已证，`torso-inner-switch-and-smoothness.json` `all_ok=true`），全局 `min R = 17/200`、`max R = 28/125`。")
    lines.append("- **接缝水平圆环（深度方向 `depth=31/50` 的椭圆截面）是边界 `∂Ω` 的合法组成面片拼接线，必须作为候选覆盖**。原型 `q12_exact_prototype.py` `torso_near` L1155–1167 用硬编码 `if/elif` 计算 `Rs`：\n")
    lines.append("| yseam | 原型 Rs 精确值 | 源码真实 R(yseam) | 偏差 |")
    lines.append("| --- | --- | --- | --- |")
    for r in er["seam_source_exact_check"]:
        lines.append(f"| {r['yseam']} ({r['yseam_float']}) | {r['qp_Rs_exact']} | {r['regions_R_exact']} | {r['diff_Rs_minus_R']} |")
    lines.append("\n- **只有 `yseam = 0.18` 错**：L1160–1161 `elif yseam >= F(9,50): Rs = F(17,100) + F(27,500)` 漏乘平滑权重（在左端点本应加 `0`），直接把段 2 常数项与增量相加得到 `28/125 = 0.224`（这是 `y=0.34` 处的半径）。其余三个接缝精确相等。")
    lines.append("- **`torso-prototype-defect-witnesses-v2.json` 内部文字勘误（不静默改原 JSON）**：该 JSON 的 `code_logic_defects[0].code_fact` 仍残留进程启动前旧字符串，误称 `yseam=0.02` 也不等（写 `Rs≈0.14152`）；同一 JSON 的 `seam_radius_source_check[1]` 与本节独立 `Fraction` 复算均证明 `yseam=0.02` 处 `Rs = R = 7/50` 精确相等。该字段以 `data/torso-erratum-and-static-ast-verification.json` 的勘误为准，原 JSON 字节与 SHA 保持不动。\n")

    lines.append("### 6. INNER 切换环（I-1 修正）\n")
    lines.append("- 源码 `torsoInnerContains`（`regions.js` L84–88）为 `torsoSolidDiagnostic ∧ rho <= 0.86 ∧ y ∈ [-0.285, 0.470]`；在 `y ∈ [-0.285,0.47] ⊂ [-0.3,0.5]` 且 `rho <= 0.86 < 1` 内，`torsoSolidDiagnostic` 的非平凡条件仅剩 `y <= torsoTop(x)`。其中 `torsoTop(x) = 0.5 - 0.075·smoothstep(0.035,0.26,|x|)`。")
    lines.append("- **R2 I-1 代数符号错误**：R2 L39–41 两次移项符号不一致，写成 `p(s) <= 0`；正确为 `T(x) >= 47/100 ⇔ p(s) = 10s³ - 15s² + 2 >= 0`（由 `3s²-2s³ <= 2/5` 等价于 `-10s³+15s²-2 <= 0`）。R2 L41 还写 `|x| >= x0` 与自身 L27/L48 的 `|x| <= x0` 矛盾（反例 `x=0`：`T(0)=1/2 >= 0.47` 而 `0 < x0`）。")
    lines.append("- **修正后严格等价链（已证）**：在定义域内令 `s = (|x|-0.035)/(0.26-0.035)`（`s∈[0,1]` 当 `|x|∈[0.035,0.26]`；`|x|<=0.035` 时 `T=0.5>=0.47` 自动属于内部平台区），`T(x) >= 47/100 ⇔ s <= s₀ ⇔ |x| <= x₀`。`p'(s) = 30s(s-1) < 0` 在 `(0,1)` 严格减，`p(0)=2>0, p(1)=-3<0`，Sturm 在 `(0,1)` 恰 **1 个实根** `s₀`；精确有理隔离区间宽度 `1/1208925819614629174706176`，`s₀ ≈ 0.43293107714773177`，对应 `x₀ ≈ 0.13240949235823965` 且精确证 `x₀ < 3/20`。切换环（顶盖曲面 `y=T(x)` 与平底 `y=0.47` 的交线，即 `|x|=x₀` 处的空间闭曲线）已给出精确代数定义；但原型未实现该切换环专用驻点/交线候选求解（见 `torso-inner-switch-and-smoothness.json`）。")
    lines.append("- SHELL（`rho ∈ [0.93,1.0]`）与 INNER（`rho <= 0.86`）几何互斥已证（mask 位 `0x20 | 0x40 = 0x60`）。注意 INNER 轴线侧曲面下界 `4629509/10⁸ ≈ 0.04629509 > δ_default ≈ 0.004330127` 仅对默认阈值 `δ` 成立，且不能替代底盖距离判断（靠近 `y=-0.285` 的轴点可距底盖很近）。\n")

    lines.append("### 7. 最坏情况位宽与预算\n")
    lines.append("- 次数维数有精确上界（`Res` 次数 242/466，剥因子后 `cur` 180/340），R2 T-6 给出了基于 `bits(p)` 的系数位宽形式增长界。但对 `res` 做精确整数 PRS gcd 在本轮实测中单段耗时 `35.07s / 423.96s / 2.62s / 34.73s`，平方自由化与 Sturm 又耗 `34.94s / 401.68s`（见 `torso-res-audit-summary.json` 实测字段）——仅是离线离线证明脚本开销，已直接否定 R2 关于“原型可在 5s 内完成分式段精确判定”的可行性直觉。")
    lines.append("- D-15 的 **256MB / 2s 预算按 Owner 铁律保持 PENDING**：本轮未做任何生产 BigInt/算法实测，不得自行冻结或宣称达标。`node_budget`、`depth_cap` 与有界循环仅保证不无限死循环，不保证在预算内得出非未决的严格 iff 结果。\n")

    lines.append("### 8. 重根、偶数重根与退化多项式\n")
    lines.append("- 实测非平方自由结式非常严重：原始结式（剥离 `u,R_int` 后 `cur` 次数 180/340）的整数 `gcd(res,res')` 次数分别达 **52 / 108 / 142 / 278**（对应重根重数远大于 1，含偶重根与切触重根）。这说明“直接对非平方自由 `res` 做单根区间假设”在多数样本上即失效，必须显式做 `ℚ` 平方自由核分解，并在平方自由核区间内恢复重根处的切触驻点（切触驻点本身也是合法驻点候选，**不能因是重根而丢弃**——剥掉 `u^{k_u}` 等纯虚假因子不等于剥掉重驻点，须保留平方自由核全部实根）。")
    lines.append("- **分母为零未捕获崩溃（本轮新增实测缺陷 `D-T-PROTO-UNCUGHT-DENOM-ASSERT`）**：`vendor/torso_exact.py` L1236–1238 检查 `AN, D2AN` 在候选开区间内是否有根，若有则直接 `raise AssertionError(\"denominator zero inside candidate interval\")`（精确行号经 AST 验证为 **L1238**）。而 `q12_exact_prototype.py` 的 `torso_near`（L1129–1209）经 AST 检查 **`ast.Try` 节点数为 0**，完全不捕获该异常。")
    lines.append("  - 运行时实证：fix26 的 `tau=1/4, yoff=0`（运行 50.34s）与 `tau=1/3, yoff=0`（运行 58.35s）两个查询点均以 `torso_near_exception = 'AssertionError: denominator zero inside candidate interval'` 异常终止，`torso_near_status/near/cmp` 全为 `None`——即未按接口契约返回结构化 fail-closed 状态而是使调用进程崩溃。根因是 Möbius/参数分母零点落入候选开区间端点退化情形，本应细分区间排除端点零点或显式归入结构化未决状态，而非 `raise`。\n")

    lines.append("### 9. 消元伪根\n")
    lines.append("- 数学机制：`Res_t(E1, C)(u*) = 0` 只断言存在公共根 `(t~, u*)`，其中 `t~` 可能属于 `S(t) = u*^p` 的**非目标分支**（例如 `t~ ∉ [0,1]` 或不满足目标逆函数分支），或因乘分母清分母而引入极点伪根。")
    lines.append("- T3 精确残差证明（`torso-pseudo-root-residual-check.json`，方法：Decimal 20000 网格提候选区间 → 精确有理端点异号与不交 + 精确 Sturm 锚点鸽巢 → 精确二分 `u` 到 `2^-100` → 精确 `S(t)` 区间不变量恢复 `t*` → 精确 `Fraction` 区间 Horner 判 `E1(t*,u*)` 排除 0）：`all_pigeonhole_ok = true`、`any_nonzero_residual_certified = true`。在 `sample_round2` seg 2 的 3 个结式开区间根中有 **1 个**、seg 5 的 1 个根中有 **1 个**，被精确区间算术证明在目标分支 `[0,1]` 上 `E1(t*,u*)` 残差严格非零——它们是**铁证如山的消元伪根**。")
    lines.append("- `torso-pseudo-root-branch-origin.json` 进一步表明 `sample_round2` seg 2 中 `M_target` 目标分支仅 1/3 相容而另一分支 3/3 相容，坐实伪根来自越界分支。候选恢复必须设置**原方程残差精确判零闸门 + 目标分支闸门 + 分母非零闸门 + 段域/顶切域闸门**四道关；原型的区间符号路径没有执行 `E1(t*,u*)=0` 的精确零点核验（仅靠距离区间判号）。\n")

    lines.append("### 10. 分支切换与全局候选完整性（含 `point_roots` 丢弃与 `skip` 漏计）\n")
    lines.append("- **`D-T-PROTO-POINT-ROOTS-OMITTED`（静态 AST 无条件证明）**：`vendor/torso_exact.py` L1314 `intervals, point_roots = isolate_unit_int(res_int)`。`isolate_unit_int`（L795–887）只在 `l < u` 时把区间放进 `intervals`，有理点根单独返回在 `point_roots`。模块级唯一定义 `torso_lateral_candidates`（`co_firstlineno = 1162`）的 AST 统计中，**`point_roots` 的 `Load` 次数 = 0**（`Store` 2 次）；L1318 `if l == u:` 分支（body 首行 L1321）在 11 个 `sys.settrace` 追踪运行中执行次数均为 **0**（死分支，最大执行次数 `max_eq_if_body_executions = 0`）。因此，只要分式段结式在 `(0,1)` 内存在有理根，其对应驻点就被**无条件丢弃**。")
    lines.append("  - **诚实区分静态证明与动态触发**：在 `torso-lateral-skip-instrument-v2.json` 的 11 个实测追踪样本中，`n_isolated_point_roots` 均为 0，`skip_continue_executions` 也均为 0，`status_OK_despite_omission_proved` 在这 11 个样本上为 `false`。我们**不声称**在这 11 个样本里动态撞上了非零有理根丢弃；丢根结论来自 **AST 静态完备性证明**（代码从不读取 `point_roots`）。")
    lines.append("- **`D-T-PROTO-SKIP-NO-COUNTER`（静态代码路径缺陷，动态样本未触发如实记录）**：分式段细化循环 L1338–1342 若 `eval_candidate_distance_sq_frac` 返回 `None`（区间含极点等），置 `decided = 'skip'` 后 L1363 `continue`，**不增加 `unresolved` 计数器**（`unresolved` 只在 L1329、L1371 自增）。若其他候选均已判且 `cut_unresolved == 0`，函数保持 L1173 初始化的 `status = 'OK'` 并在 L1411–1414 仅用剩余 `cmps` 输出 `near/cmp`（此时 `proof` 字段还写着 `'resultant_uniformizer_exact_roots_interval_sign'`），把静默丢弃候选伪装成完备精确判定。")
    lines.append("- **`cut_unresolved` 处理核对**：L1398–1400 当域截断有效性 60 轮细化仍不能判定时，会把该候选按 `valid = True` 计入 `cmps` 但同时自增 `cut_unresolved` 并在 L1415–1416 设 `status = 'UNRESOLVED_CUT'`。上层 `torso_near` 对非 `OK` 状态归入 `unresolved` 返回 `near=None`，故顶层不会误信其 `cmp`；但直接调用 `torso_lateral_candidates` 的下游若只看 `near/cmp` 字段而不查 `status` 仍有风险（规格要求强制先查 `status`）。")
    lines.append("- 候选域检查的一个正向性质（用于理解上下界方向）：原型只对 `decided <= 0` 的候选做域截断检查（L1374）是**不会引入假 near 的安全方向**——漏查域归属的多余候选若给 `cmp=+1` 不会降低 `min(cmps)`；真正危险的是**多放进来的假 `<=0` 候选**（如 phantom 接缝圆）与**漏掉的真实 `<=0` 候选**（如丢 `point_roots`、`skip` 漏计）。")
    lines.append("- 唯一确定性终局正确兜底在数学上是半代数 QE，但原型没有实现完备的候选算法（把上述丢根/假接缝/伪根缺陷修完后仍需对通用严格 iff 与等号做独立证书）。\n")

    lines.append("### 11. 端到端已认证严格 iff 反例（最强软件级证伪证据）\n")
    lines.append("#### A. 单见证独立精确认证（`fix28`，`delta = float(0.02)`）\n")
    lines.append("- 查询部件 `part_id = 6`，坐标 `p_float = " + json.dumps(ph["p_float"]) + "`（hex `" + ", ".join(ph["p_hex"]) + "`，全部精确 binary64 dyadic），`delta = 0.02`（hex `" + ph["delta_hex"] + "`）。")
    lines.append("- 独立参考 `independent_torso_ref.py`（不导入任何 R2 模块，纯 `Fraction` 区间 B&B 严格下界 + 有理边界见证上界）认证真实边界距离下界：`d_P(p) > " + str(ph["true_d_lower_bound_sqrt_float_approx"]) + " > 0.02 = δ`（`reference_proves_true_cmp_plus1_and_near_false = true`），并通过稠密接缝采样 sanity 断言 `lb_d2 <= sampled_min_d2`（`sanity_lb_le_sampled_min = true`），故真实精确答案为 **`near = false, cmp = +1`**。")
    lines.append("- R2 原型 `qp.torso_near(6, p, δ)` 返回 **`status = 'OK', near = True, cmp = -1`**（耗时 `" + str(round(ph["torso_near_duration_s"], 2)) + "` s）。对 `qp._ellipse_circle_cmp` 的 spy 记录显示：两笔 `cmp <= 0` 投票全部来自 phantom 接缝圆调用 **`R = '28/125'`**（`c = '1'` 与 `c = '93/100'`）；而真实 `y = 0.18, R = 17/100` 接缝圆算出的 `min_cmp` 为 **`" + str(ph["true_boundary_circle_at_y018_R017_min_cmp_via_exact_circle_cmp"]) + "`**（大于 δ）！证据文件：`data/torso-phantom-seam-certified-counterexample.json`。\n")
    lines.append("#### B. 批量取证中的另外 3 个已认证 `status='OK'` 假阳性（`fix26`）与失败保留\n")
    for i, m in enumerate(w2["certified_runtime_mismatches"]):
        lines.append(f"- 反例 B-{i+1}：`p_float = {m['p_float']}`，`delta = {m['delta_float']}`；独立参考 `lb_d2` 对应距离下界 `" + str(m["ref_lb_sqrt_float"]) + f"` > δ，`certified_ref_near = {m['certified_ref_near']}, certified_ref_cmp = {m['certified_ref_cmp']}`；原型 `status = {m['torso_near_status']}, near = {m['torso_near_near']}, cmp = {m['torso_near_cmp']}`（耗时 {round(m['torso_near_duration_s'],2)} s）。")
    lines.append("- 同批失败/未决保留（绝不删除、不计入通过）：2 次未捕获 `AssertionError` 崩溃（见 §8）、3 次 `UNRESOLVED_SYMMETRY_BRANCH`（`tau=0` 对称面）。fix24 的旧 v1 脚本因把 `lateral_point` 第三参数误传绝对半径导致预筛池为 0（已归档为失败测试，不作证据）；fix23 旧 v1 instrument 因包装器签名/递归计数 bug 作废（已被 v2 取代，原 JSON 保留）。\n")

    lines.append("## 二、对 TORSO 结论的精确定性\n")
    lines.append("1. **可保留的数学结论**：`torsoR` 分段半径精确值与 `C¹` 拼接性质、I-1 切换环修正后的精确等价式 `T(x) >= 47/100 ⇔ |x| <= x₀`、结式次数精确上界/实测值 242/466 与剥后 180/340、伪根存在性的区间残差证明、半代数 QE 可判定性存在性。")
    lines.append("2. **被本轮证伪或降级的结论**：R2 `T-2/T-4` 所宣称的“原型/构造性恢复候选完备”在软件原型层不成立；R2 I-1 原文推导符号与区间方向错误（已由 T3 给出正确证明）；任何“TORSO 研究原型已验证严格 iff”的表述均被本节 §11 的 `status='OK'` 假阳性反例直接推翻。")
    lines.append("3. **修复方向（仅建议，不在本任务实施生产代码）**：研究原型须先修 `Rs` 接缝半径公式（统一调精确 `R(yseam)`）、读取 `point_roots` 并走精确代数恢复、去掉 `l==u` 死分支、对分母零点细分区间而非 `raise`、把 `skip` 计入 `unresolved`、以精确 `ℚ` gcd 替代单素数 bailout、把上界相等与精确等号分离；并通过独立参考重新做全域候选完备交叉认证。生产实现须待 `G-P2F-PROOF` 全部门通过、G1 签署、D-20 书面授权后另行进行。\n")

    lines.append("## 三、证据文件与 SHA-256 清单\n")
    lines.append("| 文件 | SHA-256 |")
    lines.append("| --- | --- |")
    for k, v in sorted(ev.items()):
        if k.startswith("R2_READ_ONLY"):
            lines.append(f"| `{k}`（只读引用，不在本包内） | `{v}` |")
        else:
            lines.append(f"| `{k}` | `{v}` |")
    mp = os.path.join(TORSO, "TORSO-11项闭环与原型缺口审计报告.md")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    return {"torso_summary_sha256": sha256_file(sp), "torso_md_sha256": sha256_file(mp)}


if __name__ == "__main__":
    clav_log = clean_clav()
    t = build_torso()
    print(json.dumps({"clav": clav_log, "torso": t}, ensure_ascii=False, indent=1))
