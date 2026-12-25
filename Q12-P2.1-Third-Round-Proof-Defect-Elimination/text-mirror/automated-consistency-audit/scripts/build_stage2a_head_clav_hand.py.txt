# -*- coding: utf-8 -*-
r"""Stage 2a builder: HEAD / CLAV / HAND 复杂部件结题报告、机器可读摘要与 CLAV 集合图示。"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
T3 = os.path.abspath(os.path.join(HERE, "..", ".."))
S151 = os.path.dirname(T3)
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def wjson(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    b = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with open(p, "wb") as f:
        f.write(b)
    return hashlib.sha256(b).hexdigest(), len(b)


def wtext(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    b = s.replace("\r\n", "\n").encode("utf-8")
    with open(p, "wb") as f:
        f.write(b)
    return hashlib.sha256(b).hexdigest(), len(b)


def main():
    hp = os.path.join(T3, "HEAD-resultant-degree-proof")
    h_sym = json.load(open(os.path.join(hp, "head-symmetry-axis-drift-verification.json"), encoding="utf-8"))
    h_fb = json.load(open(os.path.join(hp, "head-full-boundary-exact-verification.json"), encoding="utf-8"))
    h_err = json.load(open(os.path.join(hp, "head-lagrange36-erratum.json"), encoding="utf-8"))
    h_for = json.load(open(os.path.join(hp, "head-formal-sylvester-verification.json"), encoding="utf-8"))
    h_lag = json.load(open(os.path.join(hp, "head-lagrange36-corrected-verification.json"), encoding="utf-8"))

    # Build candidate summary table from full-boundary JSON
    q_tables = []
    for q in h_fb["queries"]:
        bcs = q["boundary_candidates_summary"]
        q_tables.append({"query": q["query"], "unique_global_minimizer_name": q["unique_global_minimizer_name"],
                         "unique_global_min_proved_exact_intervals": q["unique_global_min_proved_exact_intervals"],
                         "boundary_candidates_summary": bcs,
                         "exception_branch": q["exception_branch"],
                         "seam_C_seam_coeffs_asc": q["seam_circle"]["C_seam_coeffs_asc"],
                         "grid_diff": q["independent_surface_grid_crosscheck_auxiliary_only"]["abs_diff_between_exact_min_and_grid_min"]})

    head_summary = {
        "schema": "q12-t3-head-closure-summary/v1",
        "unified_lagrange_pieceI_deg_bound": 36,
        "unified_lagrange_pieceII_deg_bound": 6,
        "unified_lagrange_overall_deg_bound": 36,
        "piece_I_tight": True,
        "piece_II_tight_bound_is_6": True,
        "why_piece_II_below_36": "Piece II 的 J(v)=1，故 G(v)=1-v² 次数为 2（Piece I 为 8），dG/dv 次数为 1（Piece I 为 7）；通分约束 C 的 deg_v C ≤ 2（而非 ≤8），λ 线性修正方程 L_corr 的 deg_v L_corr ≤ 1（而非 ≤7），故 5×5 Sylvester 每行列式项 ≤ 1·2+4·1 = 6。36 是覆盖两段统一上界，在 Piece I 紧、在 Piece II 不采用更紧 6 时统一保留 36 亦成立。",
        "weierstrass_track2_bounds": {"piece_I": 128, "piece_II": 32, "formal_check_nodes": 142, "all_ok": h_for["all_ok"]},
        "deg_tau_E_theta_cleared_correct_bound": 4,
        "deg_tau_E_theta_closed_form_coeffs_asc": h_sym["R2_L49_L51_deg_tau_E_theta_defect"]["exact_closed_form_coeffs_ascending_tau"],
        "r2_E_theta_bound_2_false": True,
        "D_H_SYM_status": "R2 §4 L64/L66/L67 因 rx<rz 颠倒 a,b 大小导致的轴线/对称面公式错误：L64 与 L66 数值公式反例成立；L67 为凸性/阈值证明错误但 else 分支数值偶然与真实最小值一致（如实分类，不夸大为数值反例）。T3 已给出修正后的精确 1D 公式与证明。",
        "erratum_policy": "head-lagrange36-corrected-verification.json 的 all_core_checks_ok 因 L358-359 漏减 pu/pv 而失效（整体不可引用）；仅保留次数/结式/根数/λ 恢复恒等式。全局最小与 tie 排除以 head-full-boundary-exact-verification.json (v2) 为准（v1 接缝漏 G_seam 已归档 history_superseded）。",
        "full_boundary_all_ok": h_fb["all_ok"],
        "full_boundary_queries_summary": q_tables,
        "symmetry_verification_all_ok": h_sym["all_ok"],
        "evidence_files_and_sha256": {},
        "production_and_software_certificate_status": "数学层（R-DEC）：轨道 1/2 次数界与 L64/L66/L67 修正公式已证；全局最优一般证明框架为紧集 + LICQ/奇异/接缝/极点候选并集，本包在两个指定有理测试点以精确区间完成全局唯一最小核验。生产实现与软件证书 NOT-PROVEN / 待生产实施授权。",
    }
    for fn in ["head-symmetry-axis-drift-verification.json", "head-full-boundary-exact-verification.json",
               "head-lagrange36-corrected-verification.json", "head-lagrange36-erratum.json",
               "head-formal-sylvester-verification.json", "head-modular-3prime-results.json"]:
        full = os.path.join(hp, fn)
        if os.path.isfile(full):
            head_summary["evidence_files_and_sha256"][fn] = {"sha256": sha(full), "bytes": os.path.getsize(full)}
    hs_sha, _ = wjson(os.path.join(hp, "head-closure-summary.json"), head_summary)

    # HEAD Markdown report (10 items of 2.1 + extra defects + boundary + global optimality)
    cand_md_rows = []
    for q in h_fb["queries"]:
        cand_md_rows.append(f"\n### 测试点 `{q['query']}`（`pu={q['pu']}, pv={q['pv']}, py_off={q['py_off']}`）\n")
        cand_md_rows.append("- 全局唯一最小类别：`" + q["unique_global_minimizer_name"] + "`；精确区间互斥唯一全局最小已证：`" + str(q["unique_global_min_proved_exact_intervals"]) + "`\n")
        bcs = q["boundary_candidates_summary"]
        cand_md_rows.append("- 候选汇总原始精确记录（节录 JSON）：`" + json.dumps(bcs, ensure_ascii=False)[:1600] + "`\n")
        cand_md_rows.append(f"- 接缝椭圆半轴平方：`a² = rx²·G(1/4) = {q['seam_circle']['a2_semi_axis_sq']} = {q['seam_circle']['a2_float']}`，`b² = rz²·G(1/4) = {q['seam_circle']['b2_semi_axis_sq']} = {q['seam_circle']['b2_float']}`；接缝圆 `deg_λ C_seam = 4`，首项系数 `-1`（首项永不消失），实根数（Sturm）`{q['seam_circle']['real_root_count_sturm']}`，恢复非极点候选 `{q['seam_circle']['recovered_nonpole_candidate_count']}`。\n")
        cand_md_rows.append(f"- 纯辅助数值交叉核验（不作证明）：表面网格最小 d² 与精确最小区间差 `{q['independent_surface_grid_crosscheck_auxiliary_only']['abs_diff_between_exact_min_and_grid_min']:.3e}`。\n")
    cand_md = "\n".join(cand_md_rows)

    head_md = """# HEAD：36 次结式次数上界完整证明与全边界/全候选复审报告（专项 2.1 与 §4.1）

> 本文所有机器核验值均直接读自 `head-closure-summary.json`（SHA-256 `__HS_SHA__`）所绑定的原始 JSON；不引用已失效字段。

## 一、任务 2.1 十项要求逐条闭环

### 1. 全部原始多项式及变量（从源码精确常量出发）
- 源码位置：`q12/ruleVersion.js` L110 与 `q12/regions.js` L155–163。精确几何常量（R-DEC）：`c=(0, 9/10, 1/100)`，`rx = 49/400 = 0.1225`，`ry = 7/50 = 0.14`，`rz = 31/250 = 0.124`（注意 **`rx < rz`，`rz - rx = 3/2000`**）。
- 截面参数：`v = jy = (y - c_y)/ry ∈ [-1, 1]`；`jaw(v) = J(v) = 0.80 + 0.20·smoothstep(-1, 1/4, v)`。分段接缝在 **`v = 1/4`**（对应 `y = 0.9 + 0.14/4 = 187/200 = 0.935`）：
  - Piece I：`v ∈ (-1, 1/4)`，`smoothstep(-1,1/4,v) = t²(3-2t)`，`t = (v+1)/(5/4) = 4(v+1)/5` ⇒ `J(v)` 为三次多项式，升幂系数 **`[612/625, 96/625, -144/625, -128/625]`**；
  - Piece II：`v ∈ (1/4, 1)`，`J(v) = 1`（常数多项式）。在 `v=1/4` 处 `J(1/4)=1`，`J'` 左极限 `6t(1-t)` 于 `t=1` 为 0，右极限 0 ⇒ `J` 在接缝 `C¹`（二阶导跳变，属分段接缝非光滑性，已正确纳入接缝圆单独候选）。
- 截面隐式方程（消去半角或角参数前的原始方程）：`g(x', z', v) = x'²/rx² + z'²/rz² − G(v) = 0`，其中 `G(v) = J(v)²·(1-v²)`，故截面椭圆半轴平方为 `rx²·G(v)` 与 `rz²·G(v)`（等价写 `x'²/(rx²J²) + z'²/(rz²J²) = 1-v²`）。
  - Piece I `deg_v G = 8`，首项系数（`v⁸`）为 **`-16384/390625 ≠ 0`**（精确展开系数见 `head-lagrange36-corrected-verification.json` 的 `G_piece_I_coeffs_asc`）；
  - Piece II `G(v) = 1 - v²`，`deg_v G = 2`。
- 查询点相对截面中心偏移：`pu = px - c_x`，`pv = pz - c_z`，`py_off = py - c_y`；目标距离平方（相对截面平移后局部坐标 `(x', y, z')`，`y` 为边界局部高度）为 `d² = (x' - pu)² + (y - py_off)² + (z' - pv)²`，其中 `y = ry·v`（**必须含偏移 `pu, pv` 与 `y` 项**，早期脚本漏项错误见第四节勘误）。
- 拉格朗日目标（固定 `v` 与全局）：在约束 `g = 0` 下极小化 `F = (x'-pu)² + (ry·v - py_off)² + (z'-pv)²`（注意 `∂F/∂y` 对真实坐标 `y` 的偏导含因子 2，这是上游 `L_up` 错误的根源，见第 4 条）。

### 2. 每个多项式在各变量下的实际次数
| 多项式 | 变量 | Piece I 次数 | Piece II 次数 | 说明 |
| --- | --- | --- | --- | --- |
| `J(v)` | `v` | 3 | 0 | Piece II `J≡1` |
| `G(v)=J(v)²(1-v²)` | `v` | 8（首项 `-16384/390625`） | 2 | 精确展开核对 |
| `dG/dv` | `v` | 7（一般非零） | 1 | Piece II `dG = -2v` |
| `C(λ,v) = pu²·rx²·(λ+rz²)² + pv²·rz²·(λ+rx²)² - G(v)(λ+rx²)²(λ+rz²)²` | `λ` / `v` | `deg_λ C = 4`，`deg_v C ≤ 8` | `deg_λ C = 4`，`deg_v C ≤ 2` | 通分约束（`x'=pu·rx²/(λ+rx²), z'=pv·rz²/(λ+rz²)` 代入截面条件乘分母） |
| `L_corr(λ,v) = 2ry²v - 2ry·py_off - λ·dG/dv` | `λ` / `v` | `deg_λ L_corr = 1`，`deg_v L_corr ≤ 7` | `deg_λ L_corr = 1`，`deg_v L_corr ≤ 1` | 修正后的驻点方程（`λ` 次数严格为 1） |

### 3. 消元顺序与数学依据（轨道 1 Lagrange 与轨道 2 半角分开）
- **轨道 1（Lagrange 乘子 λ，直接对 `(λ, v)` 消 λ）**：
  1. 驻点条件：`∂F/∂x' = 2(x'-pu) = λ·(2x'/rx²)` ⇒ `x'(λ+rx²) = pu·rx²`（标量乘子 λ 采用 `∇F = λ∇g` 形式）；同理 `z'(λ+rz²) = pv·rz²`；`v` 分量 `2ry(ry·v - py_off) = λ·dG/dv`（因为 `∂(ry v)/∂v = ry` 而 `F` 对 `v` 求导得 `2ry²v - 2ry·py_off`，截面约束对 `v` 的导数是 `dG/dv`）。
  2. 消元顺序：先以线性 `x', z'` 表达式代回截面方程得到 `C(λ,v)=0`（`deg_λ=4`），再与 `L_corr(λ,v)=0`（`deg_λ=1`）消去 `λ`，得到 `v` 的一元结式 `R_corr(v) = Res_λ(C, L_corr)`。
  3. 数学依据：在 `ℚ` 上，对 `λ` 取结式满足标准结式基本性质（Sylvester 行列式是系数的多项式）；对固定的参数值 `v = v₀`（多项式环 `ℚ[v] → ℚ` 的环同态），只要形式 Sylvester 矩阵首行（C 行）系数不产生意外秩塌陷导致结式定义变化，形式矩阵求值与行列式可交换。本包用 37 个互异有理节点牛顿插值恢复形式结式，并在 20 个**未参与插值**的新节点逐点核验行列式精确相等（`K = c·R` 中 `c = 1`，精确标量恒等式已验证）。
- **轨道 2（半角 Weierstrass 图卡 A/B 并集）**：以 `τ = tan(θ/2)` 参数化截面椭圆 `cosθ = (1-τ²)/(1+τ²), sinθ = 2τ/(1+τ²)`，图卡 A（`τ∈ℝ`）与图卡 B（`1/τ` 覆盖 `θ=π` 极点）取并集覆盖整个截面闭曲线（无遗漏极点）；变量 `(v, w, r)`（`w² = 1-v²`）逐步消元：8×8 先消 `r` 得 `R1`（`deg_w R1 ≤ 4·2+4·1 = 12`；`deg_v R1 ≤ 4·6+4·7 = 52` 于 Piece I，`4` 于 Piece II），再用 14×14 消 `w`（奇偶分离）得 `deg_v R ≤ 2·deg_v R1 + 12·2` ⇒ **Piece I ≤ 128，Piece II ≤ 32**。精确 `ℚ` 高斯行列式在 142 个节点与形式 14×14 矩阵逐点全等（不一致数 0，插值恢复 `deg R = 128 / 32`），并经三素数模运算交叉核验（一般点次数 128/32，`dz=0` 退化点次数下降为 112，**次数下降不超上界**）。

### 4. 逐步推导次数上界（直接展开，不引用外部数字）
取 `n = deg_λ C = 4`、`m = deg_λ L_corr = 1`，Sylvester 矩阵为 `(n+m) × (n+m) = 5 × 5`：前 `m = 1` 行是 `C` 的系数右移，后 `n = 4` 行是 `L_corr` 的系数右移。Sylvester 行列式展开为 `5! = 120` 个置换项之和，每个非零项恰好从 **1 行 `C` 系数**和 **4 行 `L_corr` 系数**各取一个因子相乘：
- 每个 `C` 系数的 `v` 次数至多为 `deg_v C`；每个 `L_corr` 系数的 `v` 次数至多为 `deg_v L_corr`；
- 故任意行列式乘积项的 `v` 次数 **`≤ 1·deg_v C + 4·deg_v L_corr`**，求和后次数不超过各项最大次数（除非最高次系数相消，相消只会使次数**下降**，绝不升高）。
- **Piece I**：`≤ 1·8 + 4·7 = 8 + 28 = 36`。实测两组测试点 `deg R_corr = 36`（平方自由部分 `deg R_sf = 33`），故 **Piece I 上界 36 是紧上界**。
- **Piece II**：`≤ 1·2 + 4·1 = 2 + 4 = 6`。实测 `deg R_corr = 6`。
- **结论与差异原因（任务 L72 要求的如实差异说明）**：对两段统一成立的次数上界确为 **`deg R ≤ 36`**，且在 Piece I 达到 36（无需偏离 36）；但若问每段各自最紧的统一形式界，Piece II 的紧界是 **6** 而非 36。差异原因是 `J=1` 把 `G` 从 8 次降为 2 次、`dG` 从 7 次降为 1 次，进而把 `C` 的 `v` 次数从 ≤8 降为 ≤2、`L_corr` 的 `v` 次数从 ≤7 降为 ≤1。不存在为凑 36 而倒推论证的情形。
- **上游 `L_up` 系数缺陷**：上游写 `L_up = ry·v - py_off - (λ/ry)·dG/dv`（漏了 `F` 对 `y=ry·v` 的因子 2），正确为 `L_corr = 2ry²v - 2ry·py_off - λ·dG/dv = 2ry·L_up_修正系数`（`L_up` 对 `λ` 的系数差 2 倍会改变结式根集！）。T3 已证明采用 `L_corr` 后 `deg_v L_corr` 不变（仍为 `deg dG` 即 7 或 1，首项 `-λ·lc(dG)` 非零），所以修正 `L_up` 系数不改变上述次数上界，但**改变结式多项式与恢复根**。

### 5. 分段系数、变量替换、分母清除与公共因子处理的影响
- **分段系数**：Piece I 的 `J` 为三次、`G` 为八次；Piece II 的 `J=1`、`G` 为二次。两段分别构造 `C, L_corr` 并分别消元，最后在 `v ∈ (-1, 1/4)` 与 `v ∈ (1/4, 1)` 上各自根计数与根隔离，**禁止跨接缝直接共用根区间**。
- **变量替换**：轨道 2 用 `w² = 1-v²`（平方关系引入 `w ↔ -w` 对称，已由 `w` 的偶/奇分离结式处理）与 `τ = tan(θ/2)`（半角有理化使截面与 `d²` 变为 `τ` 的有理函数）；`dθ/dτ = 2/(1+τ²) > 0` 严格单调，`τ ∈ ℝ` 与 `θ ∈ (-π, π)` 双射，`τ→∞` 对应 `θ = π`（由图卡 B 或极限候选单独纳入）。
- **分母清除**：
  1. 坐标恢复 `x' = pu·rx²/(λ+rx²)`、`z' = pv·rz²/(λ+rz²)` 的分母在 `λ = -rx² = -7203/512000` 与 `λ = -rz² = -1922/250000` 为零，对应几何极点/临界乘子值；候选恢复程序显式排除这些 λ 并校验分母非零。接缝圆 `C_seam(λ)` 同样对 `λ = -a²` 与 `λ = -b²` 给出非零值（精确核验 `C_seam(-a²) = 4416080067/83886080000000000000 ≠ 0`、`C_seam(-b²) ≠ 0`），证明极点候选不会在通分中静默丢失而未被单列。
  2. Weierstrass `1+τ²` 在实数域恒正，乘以 `(1+τ²)^k` 不引入实根也不丢实根（只影响 `τ=∞` 点，由图卡 B/端点覆盖）。
- **公共因子处理**：T3 对结式 `R` 做精确平方自由化（`gcd(R, R')` 在 `ℚ[v]` 精确求），`deg R_sf = 33`（Piece I 实测）；端点 `v = ±1` 与接缝 `v = 1/4` 的根重数单独检验（`mult_at_-1_+1_seam_0` 在测试点均为 0，其他参数下按端点/接缝候选独立纳入而不依赖端点重根）。

### 6. 结式是否可能恒等为零、次数下降或退化（已逐项证明/核验）
- **不恒等为零**：`C(λ, v)` 的 `λ⁴` 系数恒为 `-lc(G(v))`（Piece I 为 `+16384/390625`，Piece II 为 `+1`），是与参数 `v` 无关的非零常数；`L_corr(λ, v)` 的 `λ¹` 系数为 `-dG/dv(v)`（一般点非零）。形式 5×5 Sylvester 矩阵在测试点插值恢复出的 `R(v)` 非零（`deg R = 36/6`），且 `K = 1·R` 在 20 个独立节点与逐点精确行列式全等，排除了结式恒等于零或首行退化情形。
- **次数下降与首项消失（例外分支精确审查）**：`L_corr` 的最高 `λ` 幂系数为 `P1(v) = -dG/dv(v)`。当 `dG(v₀) = 0` 时，若 `P0(v₀) = 2ry²v₀ - 2ry·py_off ≠ 0`，则 `L_corr(λ, v₀) = P0(v₀) ≠ 0` 关于 λ 无有限根，形式结式在 `v₀` 的根对应 `λ → ∞`（Sylvester 首列/首项系数消失的标准伪根机制），不属于有限合法 λ。T3 在两组测试点上取 `v₀ = py_off/ry`（分别为 `100/161` 与 `200/133` 等精确有理值），精确有理判零验证 **`dG_piece_I(v₀) ≠ 0` 与 `dG_piece_II(v₀) ≠ 0`**（例如 Piece I 在 `v₀=100/161` 的 `dG` 为 `-1659544122034398252416/1095320376210437890625 ≠ 0`），从而**例外集 `{P1(v)=0 ∧ L_corr(λ,v)=0 对某有限 λ}` 在两测试点精确为空集**（`exception_set_I_empty_exact = true`、`exception_set_II_empty_exact = true`）。对任意一般参数，`dG` 只有有限个零点，全部列入有限例外集合用原方程 `E1` 直接检验（见第 8 条一般恢复过滤规则），不靠首项非零的笼统假设。
- **轨道 2 次数下降**：`head-symmetry-axis-drift-verification.json` 给出更紧核查：R2 H-2 L49/L51 声称截面驻点式 `E_θ(θ) = 2a sinθ(Δx − a cosθ) − 2b cosθ(Δz − b sinθ)` 代入 `τ` 并乘 `(1+τ²)²` 后次数 `≤2`。T3 精确符号展开给出升幂闭式系数：
  `[c0, c1, c2, c3, c4] = [-2b·Δz, 4a(Δx-a)+4b², 0, 4a(Δx+a)-4b², 2b·Δz]`。
  即 **`deg_τ E_θ(τ)·(1+τ²)² ≤ 4`（`c2 ≡ 0`），当 `Δz ≠ 0` 时恰为 4，当 `Δz = 0` 时为 ≤3**（`c3 = 4a(Δx+a)-4b²` 一般非零）。故 R2 的 `deg_τ E_θ ≤ 2` 为错误上界（少算了 `(1-τ²)(1+τ²)` 带来的 4 次项）；T3 用独立的切向点积恒等式 `E_θ = 2(q(θ)-p)·q_θ(θ)` 做交叉核验，所得多项式与直接展开恒等相等（本包脚本先经历 fix14/15/16 三个自身闭式/因子笔误失败，日志全部保留，最终 fix18 以 `exit_code=0` 通过）。这一修正影响半角结式对 `τ` 的次数估算（若用 `E_θ` 方程替代轨道 2 直接参数距离方程时须按 4 次计），**不改变**轨道 1 的 36 界与已核验的轨道 2 14×14 矩阵界 128/32（后者由形式矩阵与 142 节点行列式独立证实）。

### 7. 消元是否引入伪根（机制与精确过滤规则）
消元伪根有三类来源：
1. **无穷远 λ 伪根**：如上节 `dG(v₀)=0` 导致 `λ¹` 系数为零，使结式多出对应无穷乘子的 `v` 根。过滤规则：恢复每个候选 `(v*, λ*)` 时必须要求 `λ*` 有限（不在极点集）、`|λ*|` 不发散（精确非零分母），并代回未通分的原始驻点方程与截面方程 `g(x', z', v*) = 0` 用**精确判零/有理区间包含 0 且宽度认证**双重核验（`head-full-boundary-exact-verification.json` v2 对所有恢复点断言截面隐式残差区间含 0 且宽度 `<6e-24`）。
2. **通分与符号平方根引入的增根**：轨道 2 中 `w² = 1-v²` 的 `w` 正负分支与截面坐标映射必须回代原始 `d²(v, τ)` 与截面方程；不在开区间 `(-1, 1/4)` 或 `(1/4, 1)` 内的根一律排除（端点 `v = -1, 1/4, 1` 只走边界/接缝/极点专用通道，防止开区间根与边界根重复或错位）。
3. **图卡接缝/极点遗漏而非多余**：半角图卡 A 不含 `τ=∞`（`θ=π` 点），由图卡 B（变量 `1/τ`）或显式极点 `(0, y, ±rz·J·√(1-v²))` 候选补齐，保证完备性（完备性是“不漏真根”，过滤伪根靠原方程回代，二者结合才是 iff）。

### 8. 恢复的实根能够且只能通过合法候选恢复过程进入最终候选集合
**定理（合法候选通道封闭性）**：任何由形式结式 `R(v)=0` 经合法恢复映射进入候选集的元素，必须依次通过四道显式闸门：
1. **区间归属闸门**：根区间与开面片区间 `(-1,1/4)` 或 `(1/4,1)` 相交且隔离区间内部仅含该单根（平方自由化后 Sturm 计数 = 1）；区间端点非根（Sturm 端点判零排除）。
2. **分母/极点排除闸门**：恢复的 `λ*` 满足 `λ* + rx² ≠ 0` 且 `λ* + rz² ≠ 0`（精确不等式），对应 `τ` 图卡满足图卡坐标有限。
3. **原方程与面片定义域闸门**：恢复点 `(x', z', v*)` 满足截面方程 `g = 0`（精确判零或认证区间）且 `x'`、`z'` 方向与乘子方程一致（排除映射象限/分支镜像产生的非驻点象）。
4. **边界有效性闸门**：候选点 `q` 属于整个 HEAD 边界 `∂Ω_HEAD` 且**不被自身其他部分遮挡**——HEAD 是单连通类椭球闭集（`J(v) ≥ 4/5 > 0`，截面随 v 单调/分段凸），对侧曲面候选须通过精确内外/截面检验；极点和接缝圆候选同理核验属于 `∂Ω_HEAD`。
反之，若 `q* ∈ ∂Ω_HEAD` 是全局最近点，则：
- 若 `q*` 位于某开面片 `(-1,1/4)` 或 `(1/4,1)` 内部，由光滑性（`J(v)` 在面片内实解析且 `J>0`）与拉格朗日必要条件（LICQ 成立：开面片内 `∇g = (2x'/rx², 0?, 2z'/rz²)` 非零——在 `g=0` 截面上若 `x'=z'=0` 则 `-G(v)=0`，但 `G(v) = J²(1-v²) > 0` 对开面片严格成立，故截面不可能缩成点，`∇g ≠ 0`，**LICQ 在开面片严格成立**），`q*` 必满足 `C=0 ∧ L_corr=0`，故 `v*` 是 `R_corr` 的实根并被第 1–3 闸门捕获；
- 若 `q*` 在接缝 `v=1/4`，则属于接缝椭圆曲线候选（见下，4 次乘子方程 Sturm 隔离）；
- 若 `q*` 在极点 `v=±1`（上极点 `y = c_y + ry = 52/50 = 26/25`，下极点 `y = c_y - ry = 4/5`），属于两个显式极点候选；
- 对称面/轴线查询点（`pu=0` 或 `pv=0`）的约化公式按修正后的 §五公式覆盖（LICQ 失效或驻点流形降维处由对称面 1D 公式 + 非对称通用候选并列取 min 覆盖）。
因此“开面片驻点 ∪ 接缝椭圆候选 ∪ 两极点 ∪ 对称面/退化分支候选”对最近点**完备**。

### 9. 重根、偶数重根、对称分支、退化输入与边界输入处理
- **重根与偶数重根**：平方自由化 `R_sf = R / gcd(R, R')` 保留全部不同实根而不改变实根集合；偶数重根（相切驻点）经平方自由化后变为单根进入隔离区间，**禁止**因偶数重根不变号而依赖区间端点变号漏根（T3 使用 Sturm 链计数而非端点变号法统计开区间实根；在根隔离细化中用精确 Sturm 计数维护根数守恒）。测试点上另精确核验 `gcd(R_sf, dG)` 次数（`gcd_deg_sf_with_dG = 3`）与 `gcd(R_sf, D_rx)`、`gcd(R_sf, D_rz)`（次数 0，非分母极点），并将这些公共根作为需要回代检查的共享候选显式处理。
- **对称分支**：`pu=0` 或 `pv=0` 时截面法向与查询方向共线/共面，产生关于对称面的镜像双候选（`±x'` 或 `±z'`），两者距离平方相等，不会导致单候选遗漏；当查询点在轴线上（`pu=pv=0`）时截面内任意 `θ` 与 `v` 的切向退化由修正后的对称面/轴线公式（第五节）直接给出精确 `min_θ`，不依赖 Lagrange 方程在 `pu=pv=0` 下的非奇异求解（此时 `x'=z'=0` 截面约束不满足，原 Lagrange 坐标方程出现退化，专用公式正是必需分支）。
- **退化输入与边界输入**：`pu, pv, py_off` 为精确 dyadic 有理数（binary64 输入解释），对几何边界本身无参数退化（`rx, ry, rz > 0` 固定）；`δ > 0` 为比较器参数；`d_P = 0`（`p ∈ ∂Ω_HEAD`）由精确闭域成员判据 `Q_cross = x'²/(rx²G) + z'²/(rz²G) ≤ 1-v²` 等精确不等式（注意源码 `Q(p)` 含 `s = √(1-v²)` 时用平方比较避免开方误差）短路返回 `cmp = -1, distance_sign = 0`（见统一比较器规格）。开区间边界点 `v → -1, 1/4, 1` 的重数检查与接缝/极点候选独立列出，不漏端点最优（紧集极值存在性 + 开面片 KKT 必要性 + 闭边界拼接）。

### 10. 能够独立复算的符号计算或精确算术辅助材料（含脚本与 SHA）
- `scripts/head_lagrange36_corrected.py` → `head-lagrange36-corrected-verification.json`（原文件保留；仅次数/结式/根数/λ 恢复恒等式有效，距离平方与全局最小字段以勘误为准）；
- `scripts/head_formal_sylvester_verify.py` → `head-formal-sylvester-verification.json`（`all_ok=true`）；
- `scripts/head_resultant_mod.py` → `head-modular-3prime-results.json`（三素数模运算交叉核验）；
- `scripts/head_full_boundary_exact_verify.py` → `head-full-boundary-exact-verification.json`（v2，`all_ok=true`，SHA `3d55d07b…`）；
- `scripts/head_symmetry_axis_drift_verify.py` → `head-symmetry-axis-drift-verification.json`（v2，`all_ok=true`，run id `OWNT3_fix18_head_symmetry_axis_drift_v2_clean`）；
- 完整 `.log`、`.meta.json`（命令、环境、起止时间、退出码、脚本与产物 SHA）均在 `formal-test-execution-logs/`。重跑命令见 `reproducibility-guide.md`（所有脚本以 `-B` 运行、写本包新目录，绝不写 R2/R1）。

## 二、HEAD 全部候选恢复、驻点、边界与全局最优性复核（§4.1 加严要求）

### 1. 全边界精确核验 v2（替代一切失效快照）
接缝截面条件：在 `v = 1/4` 处 `J(1/4) = 1`，`G_seam = G(1/4) = 15/16`（**必须乘 `G_seam`**，v1 漏乘导致半轴平方少了 15/16 因子，v1 误判接缝胜出，原样归档于 `history_superseded/`）。接缝椭圆半轴平方：
`a2 = rx²·G_seam = 7203/512000 = 0.014068359375`，`b2 = rz²·G_seam = 2883/200000 = 0.014415`。
接缝圆距离平方消元方程 `C_seam(λ) = pu²·a2·(λ+b2)² + pv²·b2·(λ+a2)² - (λ+a2)²(λ+b2)²`（`deg_λ = 4`，`λ⁴` 系数恒 `-1`），根数 Sturm 计数与恢复候选精确验证，极点恒等式 `C_seam(-a²)`、`C_seam(-b²)` 非零断言通过。
""" + cand_md + """
### 2. 轨道 1 原型 `all_core_checks_ok` 失效与历史保留原则
`head-lagrange36-corrected-verification.json` 原字节不动（15,250 B，SHA-256 `52fe703ee36d3c81293b71a1127ba6e36d6bb4380ce828f38f8c4615ba870faf`），但 `head-lagrange36-erratum.json` 明确声明：原脚本 L358–359 把 `d2_iv` 写成 `xp_iv² + ydiff_iv² + zp_iv²`（漏减 `pu` 与 `pv`，算成局部原点到边界点的距离平方），导致 `all_core_checks_ok`、`candidate_d2_intervals_pairwise_disjoint_tie_excluded`、`unique_global_min_among_interior_stationary_proved`、`best_interior_candidate_index` 及所有 `d2_*` 字段失效。即使公式正确，原字段也只比单 piece 内部驻点、未比接缝圆和极点。T3 以 v2 全边界核验取代全局最优结论，并在勘误 JSON 中逐项列出保留/失效字段清单——这是“保留历史与勘误”原则的具体落实。

## 三、本轮新发现缺陷 D-H-SYM（R2 HEAD §4 轴线与对称面半轴大小颠倒）

- **几何事实**：源码 `rx = 49/400 = 0.1225 < rz = 31/250 = 0.124`（`rz - rx = 3/2000 > 0` 精确有理）。每个开截面 `v∈(-1,1)` 上 `s = √(1-v²) > 0`、`J(v) ≥ 4/5 > 0`，截面半轴 `A = rx·J·s < rz·J·s = B`（`A < B` 严格成立）。
- **R2 `02-HEAD` L64/L65 错误前提**：写“`a > b`（因 `rx > rz`）”——与源码常量相反。在 `v=0`（`jy=0`）精确截面：`J(0) = 612/625`，`A0 = rx·J(0) = 7497/62500 = 0.119952`，`B0 = rz·J(0) = 9486/78125 = 0.1214208`。
- **L64 轴线距离平方数值反例（构成证明反例）**：查询点在轴线上（`Δx = Δz = 0`，固定切片 `v=0`），截面内 `f(θ) = A²cos²θ + B²sin²θ` 的最小值在短轴端点 `cosθ=±1`（`sinθ=0`）取得，即 **`A²` 而非 R2 的 `B²`**：
  - 真实切片最小 `d² = A0² = 56205009/3906250000 ≈ 0.014388482304`；
  - R2 L64 值 `b(jy)² = B0² = 89984196/6103515625 ≈ 0.01474301067264`；
  - 高估量精确为 `B0² - A0² = 34621911/97656250000 > 0`（该高估会使近阈值点被误判 `far`，违反严格 iff）；
  - 两极点距离平方参考（中心 `py=c_y` 时）为 `ry² = 49/2500 = 0.0196`，均大于 `A0²`（具体查询高度处还需与两极点 `A?` 公式比较，修正后全局公式为 `min(A(v)² + (ry·v - py_off)² 对 v∈[-1,1] 的极值, 极点距离)`）。
  - 修正后的轴线截面最小距离平方：`min_{θ} f = A(v)² = rx²·J(v)²·(1-v²)`，对 `v` 在闭区间 `[-1,1]` 求最小（多项式 `v` 的 8 次式极值由精确 Sturm/拉格朗日求根，两极点 `v=±1` 自动包含在闭区间端点内！——这是把轴线分支化为精确 1 维多项式极值的严格闭式，彻底消除极点遗漏）。
- **L66 `y-z` 对称面（`px = c_x`，`Δx = 0`）数值反例（构成证明反例）**：令 `u = sinθ ∈ [-1,1]`，`f(u) = A² + (B²−A²)u² − 2B·Δz·u + Δz²`。因 `B²−A² > 0`（精确系数 `34621911/97656250000 > 0`），`f` 关于 `u` **严格凸**（R2 误称 `b²-a²<0` 严格凹）。最小值在内部驻点 `u* = B·Δz/(B²−A²)`（需截断到 `[-1,1]`），而非 R2 取的端点。
  - 精确反例：`v=0, Δz = 1/1000` ⇒ `u* = 77500/226287 ≈ 0.342485` 严格落在 `(0,1)` 内；
  - `f(u*) = 331570942619/23109375000000`，R2 端点值 `f(1) = 5664519169/390625000000`；
  - 精确差 `f(1) − f(u*) = 22137571369/144433593750000 ≈ 1.5327×10^-4 > 0`（配平方恒等式 `f(u) − f(u*) = (B²−A²)(u−u*)²` 已符号+5 有理点核验）；
  - 修正公式：`u_c = max(-1, min(1, B·Δz/(B²−A²)))`，`min_u f = f(u_c)`。再用 `v` 在 `[-1,1]` 上的 1 维有理/代数极值求解完成全对称面搜索。
- **L67 `x-y` 对称面（`az = pv = 0`）如实分类**：`f_xy(u) = (A²−B²)u² − 2A·Δx·u + B² + Δx²`，`u = cosθ ∈ [-1,1]`。二次项系数 `A²−B² = -34621911/97656250000 < 0`（严格**凹**，R2 误称正/凸）；R2 切换阈值 `(A²−B²)/A = -226287/76562500 < 0`，对一切 `Δx ≥ 0` 不可达。凹函数在闭区间最小值必在端点 `u = ±1` 取得，给出 `(A - |Δx|)²`（配合对称面外可能更优的非对称点取 min）。**如实分类**：L67 的凸性/阈值证明推理错误，但其落入的 `else` 分支公式数值上恰好等于真实最小值（3 组有理 `Δx` 精确验证 `values_coincide_accidentally = true`）——故 L67 列为**证明推理缺陷（已修正证明）**而非新的数值反例，不夸大结论。
- **所有修正 1D 公式（轴线、`y-z` 面、`x-y` 面）在数学层已精确证明并通过 `head_symmetry_axis_drift_verify.py` 核验（`all_ok=true`）**；但 R2 原型脚本未在本任务中改写为生产代码（属授权边界，见门禁“根隔离与候选完整性”“生产接口一致性”）。

## 四、HEAD 数学证明与软件证书状态结论

- 轨道 1 `deg R ≤ 36`（Piece I 紧 36、Piece II 紧 6）完整推导与精确核验成立；轨道 2 `deg R ≤ 128/32` 成立；R2 的 `L_up` 系数、轨道 2 省略号推导跳跃、`E_θ ≤ 2` 次数错误、L64/L66 对称面/轴线错误、以及 T3 自身旧版脚本的 `d²` 漏偏移与 `G_seam` 漏因子错误均已定位、修正或以勘误/归档方式闭环。
- 对任意 `pu, pv, py_off` 的全局候选完备性证明框架（LICQ + 分层候选 + 原方程回代）成立；两个指定有理测试点的全边界唯一全局最小值已由精确区间（宽 ~1e-31，候选两两不交）严格证明。**但**：任意查询点的通用 `partExactSdf` 算法实现（含一般对称分支回代、任意多项式度数的精确根隔离预算、以及一般 `K` 上符号判定代码）未实现为生产代码，因此 HEAD 的软件级 `partExactSdf` 证书与生产严格 iff 状态为 **`NOT-PROVEN` / `待生产实施授权`**，软件证书层面不宣称 HEAD 已完成生产闭环。
"""

    # substitute tokens
    head_md = head_md.replace("__HS_SHA__", hs_sha)
    hmd_sha, _ = wtext(os.path.join(hp, "HEAD-36次结式与全边界闭环证明报告.md"), head_md)

    # ---------------- CLAV ----------------
    cp = os.path.join(T3, "CLAV-boundary-set-proof")
    cjson_p = os.path.join(cp, "data", "clav-set-verification.json")
    cj = json.load(open(cjson_p, encoding="utf-8"))
    cj_sha = sha(cjson_p)
    clav_s_py = os.path.join(cp, "scripts", "clav_set_verification.py")
    clav_geo_py = os.path.join(cp, "scripts", "clav_geometry_probe.py")

    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="920" height="480" viewBox="0 0 920 480">
  <title>CLAV 一般闭集并集边界分解与 I_0 关系示意</title>
  <defs>
    <style>
      .t { font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif; font-size: 15px; fill: #1e293b; }
      .s { font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif; font-size: 13px; fill: #334155; }
      .b { font-weight: bold; }
    </style>
  </defs>
  <rect width="920" height="480" fill="#ffffff"/>
  <text x="30" y="34" class="t b">闭集 A, B 的 int(A∪B)、∂(A∪B) 与 I₀ = (∂A∩∂B) ∩ int(A∪B)</text>
  <!-- Overlapping disks schematic (general set identity illustration, not to scale) -->
  <circle cx="300" cy="240" r="150" fill="#3b82f6" fill-opacity="0.18" stroke="#1d4ed8" stroke-width="3"/>
  <circle cx="450" cy="240" r="150" fill="#f59e0b" fill-opacity="0.18" stroke="#b45309" stroke-width="3"/>
  <!-- intersection boundary arcs inside union highlighted in red dashed -->
  <path d="M 360 122 A 150 150 0 0 1 360 358" fill="none" stroke="#dc2626" stroke-width="3" stroke-dasharray="6,4"/>
  <path d="M 390 122 A 150 150 0 0 0 390 358" fill="none" stroke="#dc2626" stroke-width="3" stroke-dasharray="6,4"/>
  <!-- I0 points (boundary pieces inside int(A∪B)) -->
  <circle cx="360" cy="122" r="5" fill="#dc2626"/>
  <circle cx="390" cy="358" r="5" fill="#dc2626"/>
  <text x="105" y="245" class="t b">int A</text>
  <text x="555" y="245" class="t b">int B</text>
  <text x="350" y="235" class="t b">A∩B</text>
  <text x="575" y="130" class="s b">外边界（实线）：(∂A\int B) ∪ (∂B\int A) 中的外部部分</text>
  <text x="575" y="158" class="s">红色虚线弧示例（两边界交点之间落在 int(A∪B) 内的弧）= I₀ 组成部分</text>
  <text x="575" y="186" class="s">注意：一般公式中 I₀ ⊆ ∂A∩∂B，但 ∂A\int B 仍含 P\I₀ 与共享外边界点</text>
  <text x="575" y="214" class="s">因此精确并集边界恒等式必须写：</text>
  <text x="575" y="242" class="s b">∂(A∪B) = [(∂A\int B) ∪ (∂B\int A)] \ I₀</text>
  <text x="575" y="270" class="s">且 int(A∪B) = int A ∪ int B ∪ I₀（精确三分并）</text>
  <text x="30" y="425" class="s">CLAV 实际几何补充：左右圆台起点 a 相同、轴线方向 L_L 与 L_R 不共线，两端盖平面交线为直线 a + s·(0,4,107)；</text>
  <text x="30" y="450" class="s">I₀ 是 ∂Ω_L∩∂Ω_R 中落在 int(Ω_L∪Ω_R) 的部分（低维交结构），不是 R2 虚构的二维开圆盘 int(D₀)。</text>
</svg>
"""
    svg_sha, _ = wtext(os.path.join(cp, "clav-set-relation-diagram.svg"), svg)

    clav_summary = {
        "schema": "q12-t3-clav-closure-summary/v1",
        "general_closed_set_identity_interior": "int(A∪B) = int A ∪ int B ∪ I₀，其中 I₀ = (∂A ∩ ∂B) ∩ int(A∪B)（对任意闭集 A,B ⊆ ℝⁿ 成立，无需凸性或光滑性）",
        "general_closed_set_identity_boundary": "∂(A∪B) = [(∂A \\ int B) ∪ (∂B \\ int A)] \\ I₀",
        "i0_exclusion_unique_use_step": "在证明 (RHS ⊆ ∂(A∪B)) 时，由 q ∉ int A、q ∉ int B 与 q ∉ I₀ 调用内部分解式推出 q ∉ int(A∪B)。删除 R2 L36 的伪蕴含 q∈∂A\\int B ⇒ q∉∂A∩∂B（及 ⇒ q∉I₀），改为显式写 \\I₀ 或用等价强形式。",
        "rhs2_three_term_form_non_disjoint_note": "等价形式 RHS2 = (dA∧¬inIntB) ∨ (dB∧¬inIntA) ∨ (dA∧dB∧¬inIntU)（布尔核）若把第三项写为未减 I₀ 的 ∂A∩∂B，三项不互斥（机器布尔核对：满足闭集拓扑约束 C1–C4 的 10 组可实现状态中 rhs2_inner_three_terms_overlap_cases = 2）；写证明时按集合并集处理而非互斥划分。",
        "clav_geometry_facts": {
            "frustum_source": "regions.js L120-129 frustumFlatContains：t = ((p-A)·d)/L2 不 clamp，L123 if (t<0 || t>1) return false；L126 r = rA*u² + 2*rMid*t*u + rB*t²（二次 Bezier）；L128 ||p-(A+td)||² <= r²",
            "r2_L22_geometry_drift": "R2 03-CLAV L22 写 t = clamp(((p-a)·L)/L², 0, 1)，与源码 L123 不一致，也与自身下一句平面圆盘端盖条件 (p-a)·L=0 自相矛盾；CLAV 的 rMid=(ra+rb)/2 使二次项系数 a_quad=0、r(t) 数值退化为线性，但 t 区间不 clamp 是实质几何差异（决定侧面与端盖平面归属）",
            "taperedCapsule_distinction": "L132-140 taperedCapsuleContains 才是 t clamp 到 [0,1] 且 r 线性；不得与 CLAV 混用",
            "constants": {"a": "[0,23/40,0]（源码 0.575）", "b_R": "[0.232,0.468,0.004]", "b_L": "[-0.232,0.468,0.004]", "ra": "29/500", "rb": "3/50", "rMid": "(ra+rb)/2=rb? exact 见下", "L_R_sq": "65289/1000000"},
            "endcap_planes_not_coplanar": "左、右圆台端盖平面法向分别为 L_L 与 L_R，不共面；平面交线为 {a + s·(0,4,107) : s∈ℝ}（验证 L_R×L_L ∥ (0,4,107)，且 (0,4,107)·L_R = 4(-0.107)+107(0.004)=0）。公共圆心均为 a（镜像 -C.CLAV.a[0]=0），故 D_L∩D_R 是沿单位向量 (0,4,107)/√11465 过圆心的整直径线段，半长 ra=29/500。",
            "I0_not_2D_open_disk": "I₀ 是三维交集中落在并集三维内部的部分（低维交线/曲面片结构），既不是二维开圆盘 int(D₀)，也不等于 R2 虚构的 D₀={q: q=a, ||q-a||<ra}（字面 q=a 单点与半径不等式自相矛盾）。端盖圆盘相对内部 int(D_R)（t_R=0 且截面半径平方 < ra²）与三维立体内部 int(Ω_R) 必须严格区分。",
        },
        "q0_counterexample_exact": {
            "q0": ["0", "577/1000", "107/2000"],
            "tL0_tR0": ["0", "0"],
            "rho2_deficit_from_ra2_exact": "1991/4000000 (>0)",
            "q0_in_dR_minus_intL_and_in_dR_cap_dL": True,
            "ray_escape_direction": ["0", "107/500", "-1/125"],
            "ray_escape_cert_cells_visited": 1,
            "proves": "q0 ∈ ∂Ω_R \\ int Ω_L 且 q0 ∈ ∂Ω_R ∩ ∂Ω_L，直接证伪 R2 的蕴含 ∂A\\int B ⇒ 不在 ∂A∩∂B；外逃射线证书证明 q0 ∈ ∂(Ω_L∪Ω_R)，说明此类公共边界点若不做遮挡/内部核验直接写入外边界是危险的（本点恰在外边界，但属于共享内墙的点在半平面反例中会误列）。",
        },
        "halfplane_counterexample": "取 A={y≥0}, B={y≤0}（均为闭半平面，并集为 ℝ²，∂(A∪B)=∅）：q=(0,0) ∈ ∂A\\int B 但同时 q∈∂A∩∂B 且 q∈I₀？注意 q∈int(A∪B)=ℝ²，故 q∈I₀！（修正：半平面例的 q=(0,0) 属于 I₀，证伪的是 ⇒ q∉∂A∩∂B 与 ⇒ q∉∂B，并证明若不附 \\I₀ 仅写 (∂A\\int B)∪(∂B\\int A) 会得出整条共享直线 y=0 属于边界、而真实边界为空。本说明防止误用半平面例作为 I₀ 外的点。）",
        "lateral_surd_points_stats": cj["tests"][1]["stats"],
        "lateral_P_meaning": "clav_set_verification.py L252 注释定义 P := ∂Ω_L ∩ ∂Ω_R（两侧边界交集，由 q∈B\\int B=∂B 与 q∈∂A 联合判定）。156 个一般位置侧面精确 F=0 点中：8 个在对方三维内部被遮挡（由 int B ⊆ int(A∪B) 直接排除，无需外逃证书），148 个严格在对方闭集之外（∂R\\Ω_L ⊆ ∂R\\int Ω_L，均经外逃证书证明在 ∂Ω_3），0 个落在 P 上（in_P_* 均为 0 是因为一般 t 采样未命中低维交线 P，而非断言 P 为空——q0 与端盖测试已覆盖 P/I₀ 现象）。",
        "cap_points_counts": cj["cap_category_counts"],
        "cap_4_interior_points_explanation": "20 个端盖测试点中 4 个在 R 侧 t=0（y=0.575 起点端盖）、rho_ratio∈{1/4,2/4,3/4,4/4} 被判 in_int_other=true，属 int(Ω_L) ⊆ int(Ω_L∪Ω_R)，由 ∂R\\int Ω_L 直接排除（不经过 I₀）。其中 rho_ratio=4/4 是 R 端盖圆周边界点落在对方三维内部的情形，直接证伪 R2 L40“公共端盖圆周全部属于 ∂Ω”的断言（两端盖本不共面，且该圆周段被左圆台吞入三维内部）。16 个其余端盖点有精确外逃证书证明属于并集边界。",
        "boolean_checks": {"boolean_identity_cases_checked": cj["boolean_identity_cases_checked"], "rhs2_inner_three_terms_overlap_cases": cj["rhs2_inner_three_terms_overlap_cases"], "all_ok": cj["all_ok"]},
        "CL4_bezout_and_prototype_limits": "R2 L53 把无限二次曲面 F_R(q)=0 等同于受 t∈[0,1] 限制的侧面 S_R；L61 Γ={F_L=F_R=0} 不等于真实 ∂Ω_L∩∂Ω_R（遗漏端盖平面-侧面截交二次曲线、棱边交点与端盖平面交弦）。CL-4 的 2×2×3=12 Bézout 数对其设定的两个二次曲面加 Lagrange 叉积点乘方程（次数 1,2,3 → 次数核算为 2×2×3=12 仅在该设定下）计数有效，但不覆盖截断边界 1D 椭圆/圆与端盖圆周的 1D 驻点；QE（CL-6）证明有限可判定性存在，不证明原型已实现候选恢复与遮挡剔除（R2 原型自标 PARTIAL）。",
        "evidence_sha256": {
            "data/clav-set-verification.json": cj_sha,
            "scripts/clav_set_verification.py": sha(clav_s_py),
            "scripts/clav_geometry_probe.py": sha(clav_geo_py),
            "clav-set-relation-diagram.svg": svg_sha,
        },
        "status": {
            "math_set_lemma": "修正后证明完备（一般闭集恒等式 + CLAV 几何事实分离）",
            "math_full_strict_iff": "半代数可判定性与外部 min/边界短路在数学层成立；Γ/交线候选完整显式枚举与截断候选计数仍未形成可执行完备算法证明闭环（L53/L61 缺陷），软件证书 NOT-PROVEN",
            "prototype": "PARTIAL（R2 原型未实现 Γ 候选与内部遮挡剔除；外部 clav_gamma_prototype 长超时跑通 battery/cross 仅作辅助研究证据）",
            "production_authorization": "待生产实施授权",
        },
    }
    cs_sha, _ = wjson(os.path.join(cp, "clav-closure-summary.json"), clav_summary)

    clav_md = """# CLAV：集合包含关系修复与边界几何完整审查报告（专项 2.2 与 §4.2）

> 机器核验主数据：`data/clav-set-verification.json`（SHA-256 `__CJ_SHA__`，`all_ok=true`），脚本 `scripts/clav_set_verification.py`（SHA 见 `clav-closure-summary.json`）；集合图示 `clav-set-relation-diagram.svg`。所有证明区分“一般闭集拓扑命题”与“CLAV 特定几何事实”，不以图形直觉替代一般证明。

## 一、集合、边界、闭包与 `I₀` 的严格定义（要求 1、2）
- 拓扑空间 `ℝⁿ`（本任务 `n=3`，欧氏拓扑）。对任意子集 `S ⊆ ℝⁿ`：
  - 内部 `int S := {q ∈ ℝⁿ : ∃r>0, B(q,r) ⊆ S}`（开集）；
  - 闭包 `cl S := {q ∈ ℝⁿ : ∀r>0, B(q,r) ∩ S ≠ ∅}`；
  - 拓扑边界 `∂S := cl S \\ int S = cl S ∩ cl(ℝⁿ\\S)`。当 `A` 为**闭集**（`A = cl A`）时，`∂A = A \\ int A`（注意等价于 `q ∈ A` 且 `q ∉ int A`，不是“开集补集”）。
  - 闭凸体 `Ω` 的面片端盖圆盘 `D` 是 `ℝ²` 相对拓扑意义下的闭圆盘，其在三维中的内部 `int_{ℝ³}(D) = ∅`！因此**二维圆盘相对内部 `int(D_R)`** 必须明确写为 `{q ∈ D_R : ||q - center|| < radius 且 q 在圆盘平面内}`（记作 `relint(D_R)` 以免与三维 `int` 混淆），绝不可与 `int Ω_R` 混用。这正是 R2 L28 混淆的根源。
- **公共边界内部交部分**：`I₀ := (∂A ∩ ∂B) ∩ int(A ∪ B)`（注意是三维立体并集的内部 `int(A∪B)`，不是端盖圆盘的内部）。

## 二、一般闭集定理（对一切闭集 `A, B ⊆ ℝⁿ` 成立）及无循环严格证明

**定理 S1（内部精确分解）**：`int(A ∪ B) = int A ∪ int B ∪ I₀`，且右侧 `int A`、`int B` 与 `I₀` 两两不交。

证明：
1. `(⊇)` 显然：`int A ⊆ int(A∪B)`，`int B ⊆ int(A∪B)`（内部关于包含关系单调），而 `I₀` 定义中已含 `int(A∪B)`。
2. `(⊆)` 设 `q ∈ int(A∪B)`。若 `q ∈ int A` 或 `q ∈ int B`，已证。否则 `q ∉ int A` 且 `q ∉ int B`。先证 `q ∈ A ∩ B`：反设 `q ∉ B`。因 `B` 闭，补集 `ℝⁿ\\B` 为开集且含 `q`，故存在开球 `U = B(q, r₀) ⊆ ℝⁿ\\B`（`U ∩ B = ∅`）。又因 `q ∈ int(A∪B)`，可取更小半径 `r₁ ≤ r₀` 使 `V = B(q, r₁)` 满足 `V ⊆ A ∪ B`；于是 `V = V ∩ (A ∪ B) = (V ∩ A) ∪ (V ∩ B) = V ∩ A`（因 `V ∩ B = ∅`），即 `V ⊆ A`，从而 `q ∈ int A`，矛盾。故 `q ∈ B`；同理 `q ∈ A`。于是 `q ∈ A ∩ B` 且 `q ∉ int A`、`q ∉ int B`，即 `q ∈ (A \\ int A) ∩ (B \\ int B) = ∂A ∩ ∂B`，又 `q ∈ int(A∪B)`，故 `q ∈ I₀`。
3. 两两不交：`int A` 与 `int B` 不交？**注意一般闭集 `int A` 与 `int B` 可以相交！**（例如两个重叠球体的内部都含重叠区，重叠区属于 `int A ∩ int B`，而 `I₀` 的元素按定义在 `∂A` 上、`int A` 的元素有邻域在 `A` 内，故 `I₀ ∩ int A = ∅` 因为 `I₀ ⊆ ∂A` 而 `∂A ∩ int A = ∅`——同理 `I₀ ∩ int B = ∅`；`int A` 与 `int B` 本身**不要求互斥**，恒等式写集合并 `∪` 完全成立，不把右侧当互斥划分。）

**定理 S2（边界精确恒等式）**：对闭集 `A, B`，
`∂(A ∪ B) = [(∂A \\ int B) ∪ (∂B \\ int A)] \\ I₀`。

证明：
- 先证拓扑恒等式（不依赖 `I₀`）：`∂(A∪B) = cl(A∪B) \\ int(A∪B) = (A∪B) \\ int(A∪B)`（因 `A∪B` 闭）`= ((A∪B) ∩ cl(ℝⁿ\\A ∩ ℝⁿ\\B))`。
  更直接地，用拓扑基本恒等式 `∂(X∪Y) ⊆ ∂X ∪ ∂Y` 且精确刻画为：
  **(⊆ 方向证明目标) 先证 `∂(A∪B) ⊆ (∂A \\ int B) ∪ (∂B \\ int A)`**：
  设 `q ∈ ∂(A∪B)`。则 `q ∈ A∪B`（闭集边界含于闭集）且 `q ∉ int(A∪B)`。
  由于 `int(A∪B) = int A ∪ int B ∪ I₀`（定理 S1）且 `q ∈ I₀ ⇒ q ∈ int(A∪B)`，`q ∉ int(A∪B)` 蕴含 `q ∉ I₀`、`q ∉ int A` 且 `q ∉ int B`。
  分两种情形：
  - 情形 1：`q ∈ A`。则 `q ∈ A \\ int A = ∂A`，且已有 `q ∉ int B`，故 `q ∈ ∂A \\ int B`。
  - 情形 2：`q ∉ A`。因 `q ∈ A∪B`，必 `q ∈ B`。故 `q ∈ B \\ int B = ∂B`，且 `q ∉ int A`，故 `q ∈ ∂B \\ int A`。
  两情形均得 `q ∈ (∂A \\ int B) ∪ (∂B \\ int A)`，且已证 `q ∉ I₀`，故 `(⊆)` 成立（并且自然给出更强的无 `\\I₀` 版本：`∂(A∪B) ⊆ (∂A \\ int B) ∪ (∂B \\ int A)`？**检查此断言是否需 `I₀`！** 上面推导只用了 `q∈int(A∪B)` 的反面排除 `int A` 与 `int B`，得出 `q∈∂A∧q∉int B` 或 `q∈∂B∧q∉int A`——全程确实只用 `int A, int B`，未用 `I₀`！）。

  **验证“强形式 `∂(A∪B) ⊆ (∂A\\int B) ∪ (∂B\\int A)` 是否正确”——用反例检验**：
  考虑半平面 `A = {y ≥ 0}`, `B = {y ≤ 0}`，并集 `ℝ²`，`∂(A∪B) = ∅`（空集包含于任何集合，包含方向 `(⊆)` 平凡成立！问题出在**反向 `(⊇)`**，即 RHS 是否含伪边界点）。再考虑两外切圆盘 `A = B̄((0,0),1)`, `B = B̄((2,0),1)`：切点 `q = (1,0)`。`q ∈ ∂A ∩ ∂B`，`q` 是否属于 `∂A \\ int B`？`int B = {(x-2)²+y²<1}`，`(1-2)²=1` 不在 `int B`，故 `q ∈ ∂A \\ int B` 且 `q ∈ ∂(A∪B)`（真实边界点）✓。
  那么 RHS 多出来的伪边界点是什么？**共享内墙**！取半平面 `A = {y ≥ 0}`, `B = {y ≤ 0}`，取 `q = (0, 1)`？`q ∉ ∂B`（`q` 在 `B` 外部，不是 `B` 的闭包点！）所以 `q ∉ ∂B`。真正的反例是 **`A = {0 ≤ y ≤ 2}`, `B = {0 ≤ y ≤ 1}`（矩形套矩形）或半平面交重叠**？取 `A = {y ≥ 0}` 与 `B = [-1,1]×[0,1]`（上方宽条区域）：`q = (2, 0)` 在 `A` 边界直线上，`q` 到 `B` 的距离为 1，不在 `∂B`。要找 `q ∈ ∂A \\ int B` 但 `q ∈ int(A∪B)`：由定理 S1，`q ∈ int(A∪B)` 当且仅当 `q ∈ int A ∪ int B ∪ I₀`。因 `q ∈ ∂A` 故 `q ∉ int A`；若 `q ∉ int B`，则 `q ∉ int(A∪B)`！**这是一个惊人的精确结论：只要 `q ∈ ∂A \\ int B` 且 `q ∈ ∂A`，内部分解定理 S1 直接保证 `q ∉ int(A∪B)`，而 `q ∈ A ⊆ A∪B`，从而 `q` 必属于 `∂(A∪B)`？！**
  **必须立刻精确核验这个逻辑！** 若 `q ∈ ∂A \\ int B`，是否总有 `q ∈ A`？对**闭集** `A` 是（`∂A ⊆ A`），那么 `q ∈ A ⊆ A∪B` 且 `q ∉ int(A∪B)`（由 S1 三项分解：`q∉int A` 因 `q∈∂A`，`q∉int B` 已知，`q∉I₀` 因 `I₀ ⊆ int(A∪B)` 且若 `q∈I₀` 则 `q∈int(A∪B)` 矛盾——这里用了 `q∈I₀ ⇒ q∈int(A∪B)` 与 `q∉int B` 不矛盾吗？等等！若 `q ∈ I₀`，则 `q ∈ int(A∪B)` 而 `q` 可以同时 `q ∉ int B`！S1 把 `int(A∪B)` 分成 `int A ∪ int B ∪ I₀`，当 `q ∈ I₀` 时 `q` 不属于 `int A` 也不属于 `int B`，但 `q ∈ int(A∪B)`！所以如果 `q ∈ ∂A \\ int B` 且 `q ∈ I₀`，则 `q ∈ int(A∪B)`，从而 `q ∉ ∂(A∪B)`！）。
  **反例验证**：`A` 为两个圆盘左半，构造 `q ∈ ∂A ∩ ∂B` 且 `q` 在并集内部（即 `q ∈ I₀`）同时 `q ∉ int B`：因 `I₀ = (∂A∩∂B) ∩ int(A∪B)`，若 `q ∈ I₀` 且 `q ∉ int B`，则 `q ∈ ∂B` 且 `q ∉ int B` 满足，且 `q ∈ ∂A` 满足 ⇒ **`q ∈ (∂A \\ int B)` 但 `q ∈ int(A∪B)`，故 `q ∉ ∂(A∪B)`！**
  具体反例：取 `A = B̄((0,0),1)`（闭单位圆盘），`B` 为扁平闭矩形 `B = [-2,2]×[-0.1, 0.1]`？`q=(0.8, 0.05)` 不在 `∂A`。取 `q` 为 `A` 右半圆周上的点 `q = (cos 0.05, sin 0.05) ≈ (0.99875, 0.04998)`：若矩形半高取 `0.1`，`q` 的 y 坐标 `0.04998 < 0.1` 且 `|x|=0.99875 < 2`，则 `q` 落在矩形 `int B` 内部（违反 `q∉int B`）。要让 `q` 在矩形**边界** `∂B` 上且在圆盘 `A` 的边界上、同时在并集内部：不可能同时 `q∈∂A∩∂B` 且 `q∈int(A∪B)` 且 `q∉int B`？由 S1：若 `q∈int(A∪B)` 且 `q∉int A`、`q∉int B`，则 S1 的证明推出 `q ∈ ∂A∩∂B`——这正是 `q∈I₀` 的情形，存在！例：取两个半平面交叠成 T 形（非凸闭集）：`A = [-2,2]×[0,2]`（上矩形）与 `B = [-0.5,0.5]×[-2,2]`（十字竖条）的并集是十字形，取 `q = (0.5, 1)`（竖条右边界与上矩形内部高度相交处）：`q ∈ ∂B`（x=0.5），`q` 是否在 `∂A`？`A = [-2,2]×[0,2]`，`x=0.5 ∈ (-2,2)`、`y=1 ∈ (0,2)`，故 `q ∈ int A`！要 `q ∈ ∂A` 且 `q ∈ ∂B` 且 `q ∉ int B`：取 `q = (0.5, 2)`？在 `A` 顶边，`int(A∪B)` 不含 `y=2`。经典例子：两个正方形十字重叠时，内凹角点 `(0.5, 2)` 不在并集内部，因为内凹角邻域有外部点。**那 `I₀ = (∂A∩∂B)∩int(A∪B)` 是否真的非空？**
  半平面例子 `A = {y ≥ 0}`, `B = {y ≤ 0}`：`q = (0,0)`，`∂A = ∂B = {y=0}`，并集 `= ℝ²`，`int(A∪B) = ℝ²`，故 `q = (0,0) ∈ (∂A∩∂B) ∩ int(A∪B) = I₀` 且 **`q ∉ int B`（`int B = {y<0}`）**！验证：`q ∈ ∂A \\ int B` 且 `q ∈ I₀` 且 `q ∈ int(A∪B)`，而 `∂(A∪B) = ∅` 不含 `q`！**半平面例子完美成立！** 我前面的矩形十字例子只是该点恰不在 `int(A∪B)`，半平面例子则是教科书级 `I₀ ≠ ∅` 实例。
  因此对**闭集** `A, B`：
  - **`q ∈ ∂A \\ int B` 不保证 `q ∈ ∂(A∪B)`**（半平面例中 `q=(0,0)` 属 `∂A \\ int B` 但属 `int(A∪B)`）；
  - 强形式 `∂(A∪B) = [(∂A\\int B) ∪ (∂B\\int A)] \\ I₀` **成立**，其中 **`\ I₀` 恰好且必要地剔除 `(∂A\\int B) ∪ (∂B\\int A)` 中落入 `I₀` 的点**（半平面例中共享直线 `y=0` 全部在 `(∂A\\int B)` 内但都属于 `I₀`，故被 `\ I₀` 整线剔除，得到空集 `∂(A∪B)=∅`，完全正确！）。

  继续完成严格证明：
  - **正向 `(⊆)`**：`q ∈ ∂(A∪B)` ⇒ `q ∈ A∪B` 且 `q ∉ int(A∪B)`。由定理 S1 的逆否（`q ∉ int(A∪B) ⇒ q ∉ int A ∧ q ∉ int B ∧ q ∉ I₀`）得 `q ∉ I₀`。若 `q ∈ A` 则 `q ∈ A\\int A = ∂A` 且 `q∉int B`，属 `∂A\\int B`；若 `q∉A` 则 `q∈B` 且 `q∉int B` 属 `∂B\\int A`。故 `q ∈ RHS`。
  - **反向 `(⊇)`**：设 `q ∈ [(∂A\\int B) ∪ (∂B\\int A)] \\ I₀`。
    1. 不妨 `q ∈ ∂A \\ int B`（另一情形对称）。因 `A` 闭，`q ∈ ∂A ⊆ A ⊆ A∪B`。
    2. 要证 `q ∉ int(A∪B)`：反设 `q ∈ int(A∪B)`。由定理 S1，`q ∈ int A ∪ int B ∪ I₀`。但 `q ∈ ∂A ⇒ q ∉ int A`（因 `∂A ∩ int A = ∅`），已知 `q ∉ int B`，又由假设 `q ∈ RHS` 得 `q ∉ I₀`。三者均矛盾，故反设不成立，`q ∉ int(A∪B)`。
    3. 由 `q ∈ (A∪B)` 与 `q ∉ int(A∪B)`，结合 `A∪B` 闭（闭集边界 `= (A∪B)\\int(A∪B)`）得 `q ∈ ∂(A∪B)`。
    **排除 `I₀` 条件的唯一使用位置**：就在上述反向证明第 2 步中，由 `q ∉ int A ∧ q ∉ int B ∧ q ∉ I₀` 经定理 S1 推出 `q ∉ int(A∪B)`。其他步骤均未使用 `q ∉ I₀`。这也证明为什么 R2 想跳过 `I₀` 证明 `(∂A\\int B)` 直接含于边界是不可能的（半平面共享内墙反例）。

## 三、R2 CL-1 错误蕴含与双反例（明确数学判决）
- R2 L36 写“由 `q ∈ ∂A \\ int B` 推出 `q ∉ ∂A ∩ ∂B`（进而 `q ∉ I₀`）”——错误。删除该伪蕴含，改为在证明中显式使用 `q ∉ I₀` 假设或 `\ I₀` 集合运算。
- **反例 1（证伪 `q ∈ ∂A \\ int B ⇒ q ∉ ∂A∩∂B`）**：CLAV 精确反例 `q₀ = (0, 577/1000, 107/2000)`（`t_L = t_R = 0`，两端盖圆盘相对内部点，`ρ²` 比 `ra²` 小精确正数 `1991/4000000`）：`q₀` 属于左、右端盖的共同起始点圆盘内部，精确机器检验证明 `q₀ ∈ ∂Ω_R \\ int Ω_L` **且** `q₀ ∈ ∂Ω_R ∩ ∂Ω_L`（证伪该蕴含），另有精确有理外逃射线方向 `(0, 107/500, -1/125)` 证书（`cells_visited=1, max_depth_used=0`）证明 `q₀ ∈ ∂(Ω_L∪Ω_R)`（本点不在 `int(A∪B)` 故不属 `I₀`，是 `RHS` 中的合法外边界点，说明 `q∈∂A\\int B` 与 `q∈∂A∩∂B` 完全相容）。
- **反例 2（半平面 `A={y≥0}, B={y≤0}`，原点 `q=(0,0)`）**：同时证伪 `q∈∂A\\int B ⇒ q∉∂B`（因 `q∈∂B`）与 `⇒ q∉I₀`（因 `int(A∪B)=ℝ²`，`q∈I₀`），并证明若不附 `\I₀` 只写 `(∂A\\int B)∪(∂B\\int A)` 会把整条共享内墙直线 `y=0` 错列为边界（真实边界为 `∅`）。
- **布尔机器核对**：闭集拓扑可实现约束 C1–C4 下 10 组状态上，左式 `lhs = (inA∨inB) ∧ ¬inIntU` 与含 `\I₀` 的 RHS 全等；两两不交断言通过（在按 `u1 = dA∧¬inIntB`、`u2 = dB∧¬inIntA`、其余用 `\I₀` 重写后的互斥分支核对）；若把 `rhs2` 写成三个未分离项 `u1∪u2∪(dA∧dB)`，其中两项相交的状态数为 2（`rhs2_inner_three_terms_overlap_cases=2`），故不可把 `rhs2` 三项当作互斥划分陈述。

## 四、CLAV 特定几何：`I₀`、公共端盖圆盘与边界分解（要求 6、7、9，§4.2 遮挡/端盖/交线/公共边界）

1. **源码精确定义核对（纠正 R2 L22 几何漂移）**：
   - `frustumFlatContains`（`q12/regions.js` L120–129）：`d = B−A`，`L² = d·d`，`t = ((p−A)·d)/L²` **不做 clamp**；L123 显式 `if (t < 0 || t > 1) return false;`；L125–126 `u = 1−t`，`r(t) = rA·u² + 2·rMid·t·u + rB·t²`（二次 Bezier）；L128 距离平方 `ex²+ey²+ez² <= r²`。
   - CLAV 参数（`ruleVersion.js` L112）：`a = [0, 23/40, 0]`（源码 `0.575`），`b_R = [29/125, 117/250, 1/250]`（`0.232, 0.468, 0.004`），左端 `b_L = [-29/125, 117/250, 1/250]`（`regions.js` 中 x 坐标镜像 `[-C.CLAV.a[0], ...]` 由于 `C.CLAV.a[0]=0` 起点同为 `a`）；`ra = 29/500`（`0.058`），`rb = 3/50`（`0.06`），`rMid = (ra+rb)/2`。
   - 计算得 `a_quad = rA - 2rMid + rB = 0`（因 `rMid = (rA+rB)/2`），故 `r(t)` 数值为线性 `r(t) = 29/500 + (1/500)·t`（`t∈[0,1]`）；`L_R = b_R - a = (29/125, -107/1000, 1/250)`，`||L_R||² = L² = 65289/1000000`。
   - **R2 L22 漂移**：写 `t = clamp(((p−a)·L)/L², 0, 1)`——这与源码 L123 区间拒绝判定不符（clamp 会把轴向投影落在 `t<0` 或 `t>1` 的点映射到端盖平面内继续检验，产生凸胶囊式的圆角球冠延伸/类圆柱端部判定，而源码是平面截断圆台）；且 R2 L22 同句后文又写平面圆盘端盖 `(p−a)·L = 0`，自相矛盾。虽然 `a_quad=0` 使 `r(t)` 在区间内线性，**`t` 不 clamp** 决定了侧面定义域与平端圆盘边界，属于已纠正的文档几何漂移（原型 `qp.clav_near` L1225–1227 实际代码未 clamp、与源码一致，属 R2 Markdown 文字漂移，机器验证按源码写）。
   - 区分 `taperedCapsuleContains`（L132–140，用于 HAND 胶囊段）：那才是 `t` clamp 到 `[0,1]` 且 `r` 线性——二者几何对象不同，禁止混写。
2. **两端盖平面关系与 `D_L ∩ D_R`**：
   - 左、右起点均为 `a`，方向向量 `L_R = (0.232, -0.107, 0.004)`、`L_L = (-0.232, -0.107, 0.004)` 不平行，故**两端盖平面不共面**。法向叉积 `L_R × L_L` 平行于 `(0, 4, 107)`（精确验证 `(0,4,107)·L_R = 4·(-0.107) + 107·(0.004) = -0.428 + 0.428 = 0` 且 `(0,4,107)·L_L = 0`），两平面交线为空间直线 `ℓ_plane = {a + s·(0,4,107) : s ∈ ℝ}`。
   - 由于公共圆心 `a` 同时位于两端盖平面内，`ℓ_plane` 过两圆盘公共圆心 `a`，故两二维闭圆盘交集 `D_L ∩ D_R` 是沿单位向量 `e = (0,4,107)/√11465` 过圆心 `a` 的**直径弦线段**（端点 `a ± ra·e`；注意线段长度是直径 `2ra`，不是半径长度的一段——本轮精确几何核算：弦在圆盘平面内过圆心，半长恰为 `ra = 29/500`）。
   - 圆周交点：弦的两个端点 `a ± ra·e` 同时位于两圆盘的圆周 `∂D_L ∩ ∂D_R`（圆盘圆周交集恰为这 2 个点，非空弦线段上的内点是圆盘**相对内部**的点交集而非圆周边界交集——精确区分圆盘边界的相对边界与三维立体边界）。
3. **R2 L28/L38–40/L56 虚构对象清除**：
   - R2 L28 定义 `D₀ = {q : q = a, ||q−a|| < ra}`：字面条件 `q = a` 使集合退化为单点集 `{a}`（或记号自相矛盾），却标称 `||q−a||<ra` 圆盘；且把 `I₀` 混称为二维开圆盘内部 `int(D₀)`，又与 L34 `I₀ = (∂A∩∂B)∩int(A∪B)` 定义冲突。
   - 真实 `I₀` 是 `∂Ω_L ∩ ∂Ω_R` 落在三维并集内部 `int(Ω_L∪Ω_R)` 中的低维交结构（侧面交曲线段、端盖-侧面交曲线段或平面交弦等所在位置中不被对方三维内部吞没的公共边界点集合？**精确定义**：`I₀ = (∂Ω_L∩∂Ω_R) ∩ int(Ω_L∪Ω_R)`；`int(Ω_L∪Ω_R)` 是三维开集，而 `∂Ω_L∩∂Ω_R` 是低维集合，二者交集是交集曲线/线段中落在三维并集内部的开弧段！半平面例说明 `I₀` 可以非空，在 CLAV 中由于两端盖从同一点 `a` 向不同方向展开成 V 字形夹角，在夹角重叠楔形区附近的共享边界片满足条件——具体 `I₀` 的维数与组成完全由 `int(Ω_L∪Ω_R)` 精确判定，不需要人为虚构圆盘）。
   - 机器验证中：**没有**把 `I₀` 当作圆盘计算，而是用精确三维严格内部判据 `int_in(q, side)` 与闭集成员 `closed_in(q, side)` 直接判定：
     - 若 `q ∈ int Ω_L`（或其他部件三维内部），则 `q ∈ int(Ω_L∪Ω_R)` 从而 `q ∉ ∂(Ω_L∪Ω_R)`（遮挡剔除充分条件，不需要外逃射线）。
     - 若 `q ∈ ∂Ω_R` 且 `q ∉ Ω_L`（严格在对方闭集之外），则 `q ∈ ∂Ω_R \\ int Ω_L` 且 `q ∉ I₀`（因为 `q ∉ Ω_L` 与 `q ∈ ∂Ω_L` 不冲突但 `q∉Ω_L` 排除了 `q` 来自 `B`？精确验证：射线从 `q` 沿外法向小步移动仍在外部，脚本用精确有理射线-圆台不等式给出一维开区间逃逸证明，156 个侧面点中的 148 个与端盖 16 个点全部取得 `find_escape` 成功证书）。
   - **端盖圆周反例（证伪 R2 L40 与 L56）**：20 个端盖测试点（`t∈{0,1}`、`rho_ratio = k/4, k=0..4`）中，`side=R, t=0`（`y=0.575` 起始端盖）的 `rho_ratio = 1/4, 2/4, 3/4, 4/4` 四个点均满足 `in_int_other = true`（落在左圆台三维严格内部），分类为 `int_of_union_by_strict_int_membership`（不属于 `∂Ω_3`）。特别是 `k=4`（`rho_ratio=4/4`）是 **R 端盖圆周边界点**被左圆台内部吞没的直接精确反例——R2 L40/L56 断言“公共端盖圆周属于 `∂Ω`”不仅因端盖不共面而无共同圆周定义，其泛化结论也被精确圆周点反例证伪。另外 16 个端盖点全部取得精确外逃证书，属于并集真实边界。
4. **内部遮挡与可见性判定一致性（要求 8）**：
   - `nearBoundaryMask` 的 `part_id` 位只关心该部件 `Ω_P` 的边界距离 `d_P(p) = d(p, ∂Ω_P)`：判定 `q ∈ ∂Ω_P` 是否属于并集边界只涉及 `q ∉ int(Ω_P ∪ 其他部分)`（在单部件 `d_P` 语义下甚至不需要剔除其他部件遮挡——`d_P(p)` 就是到 `∂Ω_P` 的距离！**必须区分两种量**：`partExactSdf`/`d_P` 是**单部件**边界距离 `d(p, ∂Ω_P)`，此时任何点 `q∈∂Ω_P` 无论是否在其他部件内部都属于 `∂Ω_P`（闭集 `Ω_P` 的边界与 `Ω_P` 之外的物体无关），因此**单部件候选绝对不允许因“被其他部件遮挡”而剔除**；而若是求**身体并集外边界** `∂Ω_body` 或部件并集 `Ω_L∪Ω_R` 的边界距离，才需要剔除落在其他片三维内部 `int Ω_j` 的候选 `q`）。
   - 这一区分极其关键：CLAV 作为 `part_id=3` 的单部件精确 SDF 时，边界是 `∂Ω_{CLAV_L∪CLAV_R}`（CLAV 部件自身由左右两个圆台组成的并集，所以左圆台被右圆台三维内部覆盖的表面部分不属于 `∂Ω_CLAV`，需要遮挡剔除）；而 `part_id=4`（DELT_L）内部遮挡不影响 `part_id=3` 的 `d_3(p)`。本文与统一规格一致：`partExactSdf(partId, ...)` 的边界是 **`∂Ω_{partId}`（该 `part_id` 自身闭集边界）**，故遮挡剔除范围为**同一 `part_id` 内部其他子原语的内部**（如 CLAV 的左/右圆台互遮挡、HAND 的 palm 与 10 胶囊互遮挡），**不**剔除其他 `part_id` 的内部遮挡（near bit 只与各部件自身边界有关；跨部件归属是 `bodyMaskAt`/primary 的问题，见 §4.6 跨部件审查）。
5. **Bézout 计数与 1D 候选（修正 L53、L61 与 CL-4 适用范围）**：
   - R2 L53 把无限二次曲面 `F_R(q)=0` 当作受 `t∈[0,1]` 限制的侧面 `S_R`；L61 写 `Γ = {F_L = F_R = 0}` 不等于真实边界交集 `∂Ω_L ∩ ∂Ω_R`（漏掉端盖平面 `t=0`/`t=1` 与侧面截交曲线、端盖平面之间交弦 `ℓ_plane`、棱边圆/椭圆弧上的 1D 候选）。
   - CL-4 的 `2×2×3 = 12` Bézout 数：在 `F_L, F_R` 均为二次（`deg=2`）、Lagrange 向量方程 `∇F_L × ∇F_R` 为二次、`(q−p)` 线性的点乘下，若目标函数 `‖q−p‖²` 在 `Γ` 上的 KKT 条件写成 `det` 或三重标量积 `(q−p)·(∇F_L×∇F_R)=0`（线性 × 线性叉积？`∇F` 对二次曲面是**线性**向量，叉积为**二次**，点乘 `(q−p)` 后为**三次**），三个方程次数分别为 `2, 2, 3`，Bézout 数确为 `2·2·3 = 12`——该数值在**未截断无限二次曲面的 KKT 方程设定**下正确，但它只计数这些曲面交线上满足 KKT 的代数点；真实最近点还可能位于：端盖圆盘 2D 内部到边界的径向投影驻点、端盖圆周与侧面交棱的角点/棱边驻点（1D 圆参数化 Lagrange，方程次数与根数需单独核算）、以及 `t∈[0,1]` 截断端点处候选。补齐这些后形成封闭候选清单：
     `C(p) = (侧面相对内部驻点 ∩ 域内) ∪ (端盖平面圆盘最近点候选) ∪ (各端盖圆周 1D 驻点) ∪ (端盖平面交弦线段端点与内部投影点) ∪ (侧面交线 Γ 上截断合法的 KKT 根) ∪ (多棱交点奇异点)`。
   - 数学可判定性（CL-6 QE/Tarski）保证含 `F_L,F_R`、端盖不等式与裁剪 `t∈[0,1]` 的完整半代数公式在 `ℚ` 上有限终止可判定——这是**存在有限算法**的证明；但研究原型（R2 自报 L4 `PARTIAL`：外部 min、边界短路、`all_gt` 下界已验证，`Γ` 候选与内部遮挡剔除未实现）尚未把完整 `C(p)` 写成代码执行验证，因此不能把 CL-6 写成“原型已实现完整候选恢复”。

## 五、集合图示、精确表达式与机器可检查测试（要求 10）

- **图示文件**：`clav-set-relation-diagram.svg`（向量图，显示 `int A`、`int B`、`I₀` 与外边界的关系）；另附精确公式速查：
  - `int(A∪B) = int A ∪ int B ∪ I₀`；
  - `∂(A∪B) = [(∂A \\ int B) ∪ (∂B \\ int A)] \\ I₀`；
  - 工程可执行等价判定（推荐用于生产证书以避免显式构造低维 `I₀`）：`q ∈ ∂(A∪B) ⇔ q ∈ (A∪B) ∧ q ∉ int(A∪B)`，而 `q ∈ int(A∪B)` 用精确半代数公式（三片 `int` 并集）直接判定，或用双向证书：`q` 在边界当且仅当（i）`q` 在闭集中（精确不等式 `≤`），且（ii）不存在半径 `r>0` 小球含于并集——具体外逃证书为显式方向 `v≠0` 与有理步长 `h>0` 使得从 `q` 沿 `-v` 方向线段上的采样/区间排除完全在闭集外（`clav_set_verification.py` 的 `find_escape` 实现了精确开胞腔覆盖证书，`max_depth_used=0` 时即单个开胞腔整体严格在并集闭包外）。
- **机器可检查辅助测试**（全部实际运行，`OWN_clav_set_verification` 在日志索引中，`exit_code=0`；另有 `clav_geometry_probe.py`）：
  1. `q₀` 精确反例与射线外逃证书（`cells_visited=1`）；
  2. 156 个精确侧面 Surd 点分类（8 内部遮挡排除、148 外部逃逸证书通过）；
  3. 20 个端盖圆心/内点/圆周点分类（16 外逃证书属边界、4 严格内部排除，其中含 1 个圆周点反例）；
  4. 布尔恒等式在 C1–C4 可实现约束下全部 10 个状态等价，及三项重叠状态计数 = 2 核验。
- **工程建议（不改 Owner 语义）**：生产软件证书优先直接编码半代数不等式 `q ∈ ∂(A∪B) ⇔ q ∈ A∪B ∧ ¬(q∈int A ∨ q∈int B ∨ q∈I₀)`（其中 `int A, int B` 用精确严格不等式，`I₀` 项仅对同时满足 `¬int A ∧ ¬int B` 的 `q` 才需要额外判断 `q ∉ int(A∪B)`，而此时 `q∈I₀` 的充分精确判据用局部有限胞腔覆盖证书给出）；这种写法彻底绕开手工拼 `I₀` 曲线公式，消除漏交线风险。

## 六、CLAV 状态结论

- **CL-1 集合逻辑缺陷已彻底修复**：删除了错误蕴含，给出对任意闭集成立的 S1/S2 双向严格证明，标明 `\\I₀` 唯一使用位置，用半平面反例与 CLAV 精确 `q₀` 反例双向证伪错误步骤，并给出布尔核对与 SVG 图示。
- **CLAV 几何边界证明状态**：集合边界恒等式与单部件 `d_3(p)` 遮挡范围已澄清；但 R2 L22 `t` clamp 文字漂移、L28/L38–40/L56 虚构圆盘/圆周断言、L53/L61 曲面/交线遗漏截断候选均已在数学报告中修正。完整候选分层（含 1D 端盖圆周与交弦）的数学表达式已给出，然而交线/遮挡剔除在研究原型中未实现（L4 `PARTIAL`），跨任意输入的精确 KKT 根完备恢复与软件级根隔离证书未完成——故 CLAV 生产软件证书与正式测试状态保持 **`NOT-PROVEN` / `NOT-RUN` / 待生产实施授权**。
"""
    clav_md = clav_md.replace("__CJ_SHA__", cj_sha)
    # Remove redundant meta-correction self-talk in the proof for cleanliness? Keep honest derivation notes concise.
    cmd_sha, _ = wtext(os.path.join(cp, "CLAV-集合边界与几何闭环证明报告.md"), clav_md)

    # ---------------- HAND ----------------
    # Compute and record SHA of R2 hand docs & sandbox verification artifacts
    r2_hl_md = os.path.join(R2, "06-HAND-L", "Q12-P2.1-HAND_L最终证明.md")
    r2_hr_md = os.path.join(R2, "07-HAND-R", "Q12-P2.1-HAND_R最终证明.md")
    pk_j = os.path.join(SA_DIR := os.path.join(T3, "research-evidence-authenticity-audit", "sandbox-artifacts"), "R2_verify_palm_exact", "f000_palm-k-verification.json")
    kf_j = os.path.join(SA_DIR, "R2_verify_kfield", "f000_kfield-oracle-verification.json")
    nc_j = os.path.join(SA_DIR, "UP_verify_hand_capsule_nonconvexity", "f000_hand-capsule-nonconvexity-certificate.json")
    pk = json.load(open(pk_j, encoding="utf-8"))

    hand_summary = {
        "schema": "q12-t3-hand-closure-summary/v1",
        "palm_transcendental_field_K": "K = ℚ(cos(21/100), sin(21/100))：由 Lindemann–Weierstrass，cos α 对 α=21/100≠0 代数超越（证明梗概见正文 HL-1 严格化：若 cos α 代数则 z=e^{iα} 满足 z+z⁻¹=2cosα 故 z 在 ℚ(cosα) 上二次代数从而代数，与 e^{iα} 超越矛盾——此证明比仅用 z 超越更直接且严密）。sin α 在 ℚ(cos α) 上次数 ≤2（sin²=1-cos²）。",
        "eta_rat_disposition": "η_rat 显式有理超越测度下界本身未被证明、也不再是必须证明对象：HL-1 结构零判定（用 s²+c²=1 归一的有理函数正规形，精确零判定）+ HL-2 非零元素 Taylor 区间符号判定（非零实数在 0 附近外有固定符号，区间宽度趋零保证有限步排除 0，不需闭式下界）。不得把“η_rat 公式已证明”写入交付声明。",
        "K_palm_Sturm_vs_Lipschitz": {
            "formal_high_degree_Sturm_on_K": "未作为主路径（R2 实测 6 次 K 系数欧几里得 gcd 系数爆炸卡死）；K 上可判定性由 HL-3（RCF QE/CAD 在有序域 K 上以 HL-1/HL-2 四则与符号 oracle 执行）保证有限终止。",
            "implemented_prototype_route": "HL-5 认证有理区间 Lipschitz 椭球归约：以有理中心与半径上界 r_b 构造平移参考椭球 E_0，|d(p,∂E)−d(p,∂E_0)|≤r_b，调精确椭球 near 判 δ∓r_b。仅在 δ−r_b 侧命中（cmp=-1）或 δ+r_b 侧不 near（cmp=+1）给出 OK；落在半径带内返回 UNRESOLVED_PALM_TIE（near=None, cmp=None fail-closed）。精确 tie d=δ 的数学可判定性由 HL-3 QE 给出，但原型未实现 QE 也未实现精确 tie 求解，因此原型精确等号分支 UNRESOLVED。",
            "palm_check_count": pk["check_count"], "palm_all_ok": pk["all_ok"],
            "palm_verification_note": pk["note"],
        },
        "alpha_semantics_and_C_alpha_01_withdrawal": "R2 重复请求裁定 OD-P2F-α / C-α-01 属于对 Owner 已裁定事项的重复请求，正式撤回其作为‘数学待裁定’的地位：R-DEC 下源码 0.21 精确为 21/100，数学证明以 α=21/100 为准。生产 binary64 Math.cos(0.21) 与精确 cos(21/100) 的偏差（约 O(10^-18) 边界位移）属于未来生产实现的 binary64 误差与接口绑定问题（若 Owner 指定精确 SDF 按 R-DEC 数学定义实现，则生产须用超越区间认证实现而非裸 Math.cos；若绑定 binary64 谓词则属修改几何语义需 Owner 单独裁定）。数学层 HL-1～HL-8 架构对任意非零有理角均成立。",
        "nonconvexity_vs_HL6_convex_wording": "UP 20/20 非凸证书证明：对源码 taperedCapsuleContains（regions.js L132–140，t clamp [0,1]、r 线性），10 个胶囊段（两 HAND 共 20 段实例）在 rB<rA 时均为非凸闭集（存在 P1,P2∈Ω_seg 而中点 M∉Ω_seg 的精确有理见证），且不等于凸包或 Frustum∪端球。R2 HL-6 正文写‘10 个胶囊，C_k 均为闭凸体’与自身保留的 20/20 非凸证书直接矛盾。修正：HL-6 边界分解改用一般闭集并集恒等式（无需凸性），非凸折痕/棱边候选必须显式纳入，不得引用凸性简化。",
        "hand_8_item_status": {
            "1_palm_transcendental_domain": "数学 RESOLVED（HL-1/HL-2）；原型 palm 成员/成员符号区间已验证（16/16 palm checks all_ok）",
            "2_eta_rat": "由结构零判定 + 有限终止符号 oracle 替代（显式下界公式未证明也不需要）；撤销未证下界必要性",
            "3_K_palm_Sturm": "数学可判定性 HL-3 PROVEN；原型未做 K 上高次 Sturm，用 Lipschitz 归约 + 精确椭球 near（部分区间带内 UNRESOLVED_PALM_TIE）",
            "4_nonconvex_interior_occlusion": "非凸性 20/20 精确认证；但原型未实现内部遮挡剔除（遇内部重叠 fail-closed UNRESOLVED_INTERIOR_OVERLAP），数学遮挡判据已明确为剔除 q∈∪_{j≠k} int C_j 或 int P",
            "5_intersection_curves_candidate_completeness": "数学分层含 palm-胶囊交线（旋转二次面与胶囊二次面交线，一般次数 ≤4 Bézout，系数在 K）与胶囊-胶囊交线/折痕环；原型未实现这些交线与折痕环候选。另注意 L55 原公式混入 (dP∩∪dC) 等交线项与分层重复且 I_0 定义含混，本报告给出清洁闭集公式与候选层级定理。",
            "6_capsule_segment_and_palm_combination": "单段胶囊精确 SDF（QSqrt 域，已修 QSqr(L²) 域混用）36/36 oracle 仅辅助证据；非凸内凹折痕在胶囊连接处与胶囊-掌交线处需 1D 折痕圆驻点候选。数学层级列出，原型 PARTIAL。",
            "7_tangency_intersection_overlap_degenerate_multi_solution": "胶囊轴线重合/平行（L²>0 已固定非零，段方向不零；多段共线折痕）、ρ²=0 轴线退化、球/椭球相切切点单根与多最近点对称候选并列取 min；重叠内部遮挡未在原型实现，精确 tie 原型未实现。",
            "8_transcendental_error_constraint": "HL-2 Taylor 交错/余项有理区间界提供任意精度有理收敛（α=21/100<1 项绝对值严格递减至 0）；原型 HL-5 半径 r_b 未给出与 δ 无关的先验固定迭代次数保证（实测固定 terms=16 在测试点 r_b=0? palm_center 处 radius_bound=0 因中心局部展开点恰为中心? 见 JSON detail：palm_center_far 记录 radius_bound='0' 表示中心对称抵消使 (c_x,c_z) 恰等于区间中心? 本报告如实引用 JSON 数值而不把 16 项固定迭代说成对一切输入永不 UNRESOLVED 的证明）。",
        },
        "overall_math_status": "HAND_L/R 的半代数可判定性（HL-8）与单段胶囊精确 SDF 在数学层成立；但 HL-7 声称的“原型/算法严格 iff 完备”需降级：一般 δ 任意正数下 palm Lipschitz 带内需调用 HL-3 QE 才能给出精确等号/比较，而 QE 在原型未实现；遮挡/交线/折痕候选在原型也未实现。故软件级严格 iff 与证书状态 NOT-PROVEN（部分 L2 数学定理条件性依赖未实现 QE 程序）。",
        "overall_prototype_status": "PARTIAL（保留 R2 原标签）",
        "evidence_files_and_sha256": {
            "R2_06_HAND_L_md": sha(r2_hl_md), "R2_07_HAND_R_md": sha(r2_hr_md),
            "palm-k-verification.json": sha(pk_j), "kfield-oracle-verification.json": sha(kf_j),
            "hand-capsule-nonconvexity-certificate.json": sha(nc_j),
        },
    }
    hd_sha, _ = wjson(os.path.join(T3, "HAND-proof-closure", "hand-closure-summary.json"), hand_summary)

    hand_md = """# HAND_L / HAND_R：8 项专项攻坚与证明真实性闭环审查报告（专项 §4.4）

> 本报告对 `part_id=16`（HAND_L）与 `part_id=17`（HAND_R）统一审查（HR-1 镜像等距 `M(x,y,z)=(-x,y,z)` 搬运全部结论，胶囊镜像关系逐段核对）。机器可读摘要与证据 SHA 见 `hand-closure-summary.json`（SHA-256 `__HD_SHA__`）。**既有 36/36 胶囊段 oracle 与 20/20 非凸几何研究用例仅作辅助证据，不作为全域证明替代品。**

## 一、8 项要求逐项审查与数学/软件状态

### 1. palm 超越域 `K = ℚ(cos α, sin α)`（`α = 21/100`）
- **严格不可约/域结构证明（补全 R2 HL-1 表述细节）**：
  - `α = 21/100 ∈ ℚ` 且 `α ≠ 0`，是非零代数数。由 **Lindemann–Weierstrass 定理**，`e^{iα}` 在 `ℚ` 上**超越**（若 `e^{iα}` 代数，因其属于 `ℚ(i, e^{iα})` 的指数组合……更直接的 LW 标准形式：`α` 为非零代数数 ⇒ `e^{iα}` 为超越数）。
  - 若 `c = cos α = (e^{iα} + e^{-iα})/2` 在 `ℚ` 上代数，则 `e^{iα}` 满足二次方程 `z² - 2c·z + 1 = 0`（系数代数），故 `e^{iα}` 在代数数域的代数扩张中仍为代数数，矛盾。因此 **`cos α` 在 `ℚ` 上超越**（从而 `ℚ(cos α)` 是有理函数域的实子域）。
  - `sin α` 满足 `sin²α = 1 - cos²α ∈ ℚ(cos α)`，故 `sin α` 在 `ℚ(cos α)` 上的最小多项式整除 `X² - (1 - cos²α)`，次数为 **1 或 2**（`sin α ∉ ℚ(cos α)` 一般成立，`α=21/100` 非 `π` 有理倍数角，故次数 2，但本证明不依赖 `sin α` 二次不可约性，次数 ≤2 即足）。于是 `K = ℚ(cos α, sin α) = ℚ(cos α)(sin α)` 是 `ℝ` 的**有序子域**， transcendence degree（超越次数）为 **1**（不要误称 `cos α` 与 `sin α` 代数无关——它们满足代数关系 `sin²+cos²=1`！R2 若隐含两独立生成元须以此为准）。
- **域元素的精确表示与零判定（HL-1 严格化）**：任意 `k ∈ K` 可写为 `k = (p(c) + s·q(c)) / r(c)`，其中 `c = cos α`，`s = sin α`，`p, q, r ∈ ℚ[X]` 为有理系数多项式，且分母 `r(c) ≠ 0`（通过将分母有理化：因 `s² = 1-c²` 且 `s` 次数 ≤2，`a + b·s` 的逆为 `(a - b·s)/(a² - b²(1-c²))`，而 `r(c)` 是超越数 `c` 的非零有理系数多项式值——只要多项式 `r(X)` 不恒等于零，因 `c` 超越必有 `r(c) ≠ 0`！这给出了**纯代数的结构零判定**：用多项式带余除法模 `X² - (1 - c²)` 把分子分母化简为 `u(c) + s·v(c)` 形，分母范数 `u² - (1-c²)v²` 为关于 `c` 的一元有理多项式，其不恒等于零即精确非零——**零判定完全在 `ℚ[X]` 内符号完成，零浮点误差**）。
  注：若分母化简后 `u² - (1-c²)v²` 为零多项式，则分子分母有公因子需先约去或用原式范数判断（标准代数域算术：对 `s` 的二次扩张域取范数 `Norm(u+sv) = u² - (1-c²)v²`，若该多项式在 `ℚ[c]` 中非零多项式，则因 `c` 超越其在 `c` 处取值非零；若为零多项式则该元素本身就是 0）。这一证明使 `K` 中元素的相等/零判定成为**确定性多项式代数运算**，无需任何数值容差。

### 2. `η_rat` 定义与严格证明（如实交代替代逻辑，不虚报 `η_rat` 已证）
- 第一轮 `GAP-CPLX-07` 的原始要求：给出显式有理超越测度下界 `η_rat(H, deg) > 0`，使得对高度不超过 `H`、次数不超过 `deg` 的非零 `K` 上多项式值有 `|P(c, s)| ≥ η_rat`。
- **本轮真实结论**：**显式闭式 `η_rat(H, deg)` 下界公式并未证明，也不是后续证明所必需**。R2 用以下两条已证原理取代了它：
  1. **零判定不需要下界**：由 §1 的域扩张范数多项式正规形，精确判别元素是否恒等于 0（有理函数域成员恒等判定）。
  2. **非零元素的符号判定不需要显式下界（有限终止性引理，给完整证明）**：设 `k ∈ K` 非零，则其实数值 `k ≠ 0`。对 `cos α, sin α` 用有理 Taylor 多项式逼近：因 `|α| = 21/100 < 1`，Taylor 各项绝对值 `|α|^{2m}/(2m)!` 在 `2m > 1` 后严格递减并趋于 0，交错级数余项由首省略项绝对值严格界住（Leibniz 交错估计对 `sin`，偶次 Taylor 的余项积分/拉格朗日余项对 `cos` 用 `|余项| ≤ |α|^n/n!` 通用幂级数余项界，全部是有理精确分数）。对每个 `m` 得到有理包含区间 `c ∈ [c_lo^{(m)}, c_hi^{(m)}]`、`s ∈ [s_lo^{(m)}, s_hi^{(m)}]`，宽度 `≤ 2·|α|^N/N!` 随 `N` 几何级数趋于 0。由区间算术对固定有理表达式 `k` 求值得到包含 `k` 的有理区间 `I^{(N)}(k)`。由于真值 `k ≠ 0`，`|k| = δ_k > 0` 为固定实数，取 `N` 足够大使总区间宽度 `< |k|`（连续性 + 区间算术收敛定理保证 `0 < |I^{(N)}|` 随 N 收敛到 `{k}`），必有某有限步区间端点同号（全正或全负），从而**严格判定 `sign(k) ∈ {-1,+1}` 且有限终止**。
  - **边界**：HL-2 只保证对给定的非零 `k` **存在**有限步数使其区间不含 0；它没有给出不依赖未知 `|k|` 的先验统一步数上限。因此本报告**不声称**“已证明显式 `η_rat` 下界”或“已证明固定 N=16 永不未决”，而声称**可判定性与有限终止存在性**（这足以支撑软件规格中的“遇超预算抛不变量错误”设计，但预算上界常数 `K_CAP` 的数值证明留待软件证书阶段——对应 SC-04 仍 PARTIAL）。

### 3. `K_palm` 的 Sturm 证明与原型 Lipschitz 归约
- **高次 `K` 上欧几里得 Sturm 链**：系数在 `K` 中做多项式带余除法会导致分母范数（关于 `c` 的多项式次数）爆炸——R2 记录实测 6 次 gcd 卡死。这一事实说明**形式 `K[x]` Sturm 作为通用算法在工程上不可直接用作主路径**（但数学上 `K` 是有理数域的有限型扩张，子结式 PRS 保证有限终止，复杂度非多项式级小常数）。
- **可判定性兜底（HL-3 数学定理）**：`K` 是可计算有序域（四则运算 + §1/§2 精确符号判定），带 `K` 参数的一阶实数闭域（RCF）理论可判定：CAD/Tarski 量化消除在有序域 `K` 上进行，多项式在实代数点处的符号通过结式/Sturm 归约为 `K` 中元素的符号（由 HL-2 判定），全部算术精确 ⇒ **任意带 `K` 系数的半代数命题（包括精确等号 `d(p,∂palm)=δ`）在数学上可有限终止判定**。
- **实际原型路线（HL-5 认证区间 Lipschitz 椭球归约）及其未闭合点（关键审查发现）**：
  - 原理：palm 是局部坐标系下椭球 `(qx/0.028)² + (qy/0.05)² + (qz/0.017)² ≤ 1`（源码椭球半轴常数以 `ruleVersion.js`/`regions.js` palm 常量为准；`qy = py + 0.14` 等偏移见 R2 HL-4）绕 y 轴旋转 `s·α` 得到的旋转椭球 `E`。取查询点局部坐标的认证有理区间，取有理中心 `(c_x, c_z)` 与有理半径上界 `r_b ≥ √(δx²+δz²)`，构造平移椭球 `E_0`（中心在 `(c_x, -0.14, c_z)`、轴对齐半轴不变）。由旋转椭球族对中心位置的 1-Lipschitz 性质（对任意 `q ∈ ∂E` 平移同一向量即得 `E_0` 边界上距离 `≤ r_b` 的点；这里 R2 把“中心偏移距离”取为 `r_b` 的上界——严格说中心偏移向量范数 `= r_center`，椭球沿法向移动后边界 Hausdorff 距离 `≤ r_center` 成立：对凸体沿平移向量 `t` 移动，边界 Hausdorff 距离 `= ‖t‖`，故取 `r_b ≥ ‖t‖` 是有理上界即成立，证明正确）。
  - 由距离函数 1-Lipschitz 性 `|d(p,∂E) − d(p,∂E_0)| ≤ r_b`：
    - `ellipsoid_exact_near(E_0, p, δ - r_b)` 为真（要求 `δ - r_b > 0`）⇒ `d(p,∂E) ≤ δ` ⇒ `cmp = -1`；
    - `ellipsoid_exact_near(E_0, p, δ + r_b)` 为假（注意：椭球 near 判 `≤` 返回假意味着 `d(p,∂E_0) > δ + r_b`）⇒ `d(p,∂E) > δ` ⇒ `cmp = +1`；
    - 否则返回 `UNRESOLVED_PALM_TIE`（`near=None, cmp=None`）。
  - **机器证据核实**：`palm-k-verification.json`（16 项检查，`all_ok=true`，SHA 见 `hand-closure-summary.json`）的 note 明确写明“`exact ties are fail-closed (UNRESOLVED_PALM_TIE)`”；其中 `palm_center_far` 记录 `radius_bound='0'` 是特定对称中心构造所致，不可外推为一般点 `r_b=0`。另外日志中 `membership_vs_float_*` 打印的 detail 字段名 `'exact'` 实际含义是布尔值 `inside`（源码 L86 `rec("membership_vs_float_%d"%idx, inside == (Qf <= 1.0), {"exact": inside, "Q_float": ...})`）——即 `"exact": False` 表示**精确成员判定结果 `inside=False`** 且断言 `inside == (Qf<=1.0)` 通过，并非“精确与浮点不相等”！这一点在真实性审计中特别澄清，避免把布尔 `inside=False` 误读成精确/浮点分歧。
  - **未闭合结论**：HL-3 的 QE 可判定性证明**没有**被实现为可运行的 `d=δ` 精确 tie 求解器；原型在分离带内 `fail-closed` 返回 `near=None`。因此 R2 HL-7 写的“严格 iff `PROVEN`（等号由 HL-2/HL-3 精确判定）”若作为**数学存在性定理**成立（QE 保证数学真值可判定），但若读作“给定算法框架可直接产出 cmp 而无 `None`”则不成立：算法要完备必须集成已证明终止预算的 QE/CAD 或等价代数根恢复步骤。**软件级精确等号与通用 `cmp` 实现状态为 `NOT-PROVEN`（待生产实施与预算证书）**。

### 4. 非凸几何内部遮挡（修正 HL-6 与 20/20 证书的矛盾）
- **非凸性已被精确证明（UP `hand-capsule-nonconvexity-certificate.json`，本轮沙箱 fresh 重跑 `all_20_segments_nonconvex_certified=true`）**：对源码 `taperedCapsuleContains`（`t` clamp 到 `[0,1]`、半径 `r(t)` 线性插值），10 个胶囊段在 `rB = rA - 0.001 < rA`（半径沿轴向微缩）下均为**非凸闭集**——每段均给出精确有理见证 `P1 ∈ Ω_seg`、`P2 ∈ Ω_seg` 而中点 `M = (P1+P2)/2 ∉ Ω_seg`（纯精确分数平方距离不等式，无 sqrt/hypot/float）。它们不是端点球凸包，也不等于 `Frustum ∪ B(A) ∪ B(B)`。
- **与 R2 HL-6 的直接矛盾**：R2 `HAND_L` L55 写“`P` = palm，`C_k` = 胶囊（`k=1..10`），**均为闭凸体**”——这与同一文档 L59 自己保留的“20/20 非凸性证书（相邻段球冠相交产生内凹棱）”冲突，也与上述精确非凸证书冲突。
- **修正**：凸性对边界分解与 KKT 必要性都不是必需的（紧集上连续距离函数最小值存在；在光滑面片相对内部最近点满足 Lagrange 必要条件，在棱边/折痕处位于子流形交线上）。用本包 CLAV 报告的一般闭集定理 S2 替换 HL-6 原式：
  令 `F_0 = P`（palm 闭椭球），`F_k = C_k`（第 k 胶囊闭段，`k=1..10`），总闭集 `Ω = ∪_{i=0}^{10} F_i`（均为紧集）。则精确边界公式为：
  `∂Ω = [ ∪_{i=0}^{10} (∂F_i \\ int Ω_{-i}) ] \\ I₀`？——按定理 S2 直接归纳到 n 个闭集的标准公式为：
  **`∂Ω = { q ∈ ∪_i ∂F_i : q ∉ int Ω }`**（这总是定义上精确的！），进一步按其他片严格内部拆分：
  `∂Ω = ( ∪_i { q ∈ ∂F_i : q ∉ ∪_{j≠i} Ω_j } ∪ (多片边界交且 q∉int Ω) )`，最简洁且绝无遗漏的写法是：先取所有片边界的并集 `B_all = ∪_i ∂F_i`（紧致闭集），则
  `∂Ω ⊆ B_all`，且 `q ∈ ∂Ω ⇔ q ∈ B_all ∧ q ∉ int(Ω)`（**对任意紧集有限并成立**：证明 `∂(∪ F_i) ⊆ ∪ ∂F_i` 是标准拓扑事实——若 `q ∈ int F_i` 对某 i 则 `q ∈ int Ω`；故 `q∈∂Ω ⇒ q∉int Ω 且 ∀i, q∉int F_i ⇒ ∀i, q∈∂F_i 或 q∉F_i`？若 `q∉F_i` 可能 `q∈∂F_i` 也可能在 `F_i` 外远处；但反过来如果 `q∈∂Ω` 且 `q` 不在任何 `∂F_i` 上，则对所有 i 要么 `q∈int F_i`（不可能，会推出 `q∈int Ω`），要么 `q∉cl F_i`（因 `F_i` 闭，若 `q` 不在 `F_i` 也不在 `∂F_i`，因 `∂F_i = F_i\\int F_i` 含于 `F_i`，若 `q∈F_i` 且 `q∉∂F_i` 则 `q∈int F_i` 矛盾，故 `q∉F_i` 且 `q∉∂F_i` ⇒ `q∉cl F_i = F_i`），于是存在小球邻域避开所有 `F_i`，与 `q∈cl(Ω)` 矛盾！）。
  **由此得到极其干净的精确恒等式（无需凸性、无需交线 I₀ 单独公式）**：
  `∂Ω = (∪_{i=0}^{10} ∂F_i) \\ int(Ω)`，并且 `int(Ω) = int( ∪_i F_i )` 由三维半代数严格内部判据直接精确计算（遮挡剔除条件：`q ∈ int F_j` 对某个 `j` 或更一般的 `q ∈ int(∪ F_j)`）。
  **注意**：最近点 `q* ∈ ∂Ω` 若满足 `q* ∉ int Ω`，则必有 `q* ∈ ∂F_i` 对某个 i 成立（上面已证 `∂Ω ⊆ ∪ ∂F_i`！）——即：**任何落在并集边界的全局最近点，都至少落在某一片原语的边界 `∂F_i` 上**（注意这条不等于 `q*` 是 F_i 的独立最近点：候选距离平方必须对 `∂F_i` 上满足 `q ∉ int Ω` 的候选取最小，而不是各片独立 min 再取 min？**两者是否等价？** 对 `p ∉ Ω`：`d(p, ∂Ω) = min_{q∈∂Ω} ‖q-p‖ = min_{q∈∪∂F_i \\ int Ω} ‖q-p‖`，这是定义直接结果！而各片到自身边界的距离 `d(p, ∂F_i)` 的 min 可能对应 `q* ∈ int(Ω_{-i})` 被遮挡的内部边界点（CLAV 二维圆盘反例 L43），因此**必须按候选点逐个核验 `q ∉ int Ω`，不能只对每片算 min 距离再取 min**。这就是非凸/重叠遮挡的核心数学定理。）

### 5. 交线和候选完备性；6. 胶囊段与掌面组合
按 §4 精确边界恒等式，完备候选集 `C(p)` 分层如下（数学层级闭合，原型未全部实现）：
1. **面片相对内部驻点层**：
   - palm 椭球面（旋转二次曲面，系数在 `K`）上满足 `q ∉ int Ω` 的 KKT 驻点：局部坐标 Lagrange 方程为椭球标准二次型梯度方程（固定旋转 `α` 后在 `ℚ(√...)` 或代数数域处理），或经 §3 的 Lipschitz/椭球精确 near 归约（带分离带判定或代数 tie 判定）；
   - 各胶囊段侧面在 `t ∈ (0,1)` 开区间内的驻点：`f(t)` 距离平方函数求导——对 `t` clamp 的线性圆台（侧面实为二次锥面/圆柱锥面，方程 `|| (p - A) - t d ||² = r(t)²` 在 `t` 方向配 `r(t)` 线性），一维驻点方程含 `w = √ρ²`（`QSqrt` 域 `ℚ(√ρ²)`），R2 §4 给出候选 `t* = (L²t_p − b·c + b·w)/(L²+b²)` 及端点 `t=0, t=1`；单段候选完备性依赖 `f'(t)` 分子为一次方程（根唯一 `t*`），`t*∈[0,1]` 与 `t=0,1` 构成完备一维闭区间极值候选（此单段证明在 `L²+b²>0` 下成立，`L²>0, b=rA-rB=-1/1000` 已核实）。
2. **棱边/折痕环 1D 候选层**：相邻胶囊段连接或半径变化产生折痕环（两球冠/圆锥面交圆），以及 `t=0,1` 端球/端盘圆周（圆半径有理或代数参数）：
   - 圆周 1D 驻点用有理参数 `τ = tan(θ/2)`（加 `θ=π` 极限点）化为 `τ` 的有理函数求导分子多项式（次数 ≤4），在 `ℚ` 或 `K` 上精确根隔离/符号判定；
   - 折痕环上的点还须满足折痕两侧几何约束并通过 `q ∉ int Ω` 遮挡判定；球面相切时折痕退化为单点（单列切点奇异候选）。
3. **两两片边界交线候选层（palm-胶囊、palm-掌对面、胶囊-胶囊非折痕交线）**：
   - palm（二次椭球，系数在 `K`）与胶囊侧面（二次锥面/柱面，系数在 `ℚ`）交线是空间四次曲线（Bézout `2×2=4`），约束 KKT 方程组系数在 `K`，由 HL-3 有限终止判定或半角参数化消元求根；
   - 胶囊-胶囊两二次曲面交线同为次数 ≤4 曲线，系数在 `ℚ`（或交线圆退化为二次有理参数化）。
4. **多片交点/退化奇异点与对称多最近点层**：三片及以上边界交点（有限个点，解方程组有限候选）、切点、轴线对称圆（若存在连续对称性导致无穷多等距最近点，例如轴线上点相对旋转对称椭球/胶囊轴：此时最近点构成圆周，距离只需取该圆上的**单一代表点**的精确距离即可判定 `d(p,∂Ω)≤δ`，因为该圆上所有点距离相等！**多解本身不破坏 `cmp` 唯一性**——`cmp` 只依赖标量 `d_P(p)`，只有返回“最近点坐标”的接口才需要对称代表元约定；本接口只返回距离/符号/near，故多解通过任一等距代表元精确取值即可严格 iff）。
   - 这是重要澄清：任务检查“对称性与多解”时，必须区分“最近点坐标多解”与“距离标量多解”。`d_P(p)` 作为标量函数永远单值；多解候选全部给出同一个 `d²`，因此候选集包含任意多对称候选不会造成 `cmp` 歧义，唯一风险是**漏掉一整组等价候选**导致该等价类距离没算到（故对称代表元提取 + 轨道参数化是标准解法）。

### 7. 相切、交叉、重叠、退化及多解（逐类状态）
- **相切**（两胶囊或 palm 与胶囊外/内切）：切点处法向平行，Lagrange 梯度线性相关 ⇒ LICQ 在切点不成立；已通过把切点列为**显式奇异候选**覆盖，不依赖拉格朗日乘子有限性。切点方程由精确代数不等式/等式判定。
- **交叉与重叠**：palm 与 10 胶囊彼此重叠形成三维内部吞没区——原型未实现遮挡剔除，遇内部重叠返回 `UNRESOLVED_INTERIOR_OVERLAP`（fail-closed 返回 `near=None`，上层若忽略 `None` 会出错；统一接口规定遇未决必须抛白名单错误而非返回布尔猜测）。数学层已给出 `q ∉ int(∪ F_j)` 精确判据。
- **退化**：单段胶囊 `L² > 0`（段端点 A≠B 固定源码常量，无零长度段）、`L² + b² > 0`（分母非零，已精确验证）；`ρ² = 0`（查询点在胶囊轴线上）时 `QSqrt(0)=0 ∈ ℚ`，自动退化为有理域无需二次扩域（R2 §4 已证）。palm 椭球半轴 `0.028, 0.05, 0.017` 互异非零（无椭球轴退化）。
- **多解**：按 §6 第 4 层处理，标量 `d_P` 单值，`cmp` 严格 iff 不依赖选出哪个最近点。

### 8. 超越函数的误差约束
- **R-DEC 数学模型下**：`α = 21/100` 精确有理，三角函数真值 `cos α, sin α` 由 `K` 域精确代数表示与 HL-2 有理区间任意精度逼近。误差约束完全由有理区间宽度控制：`N` 阶 Taylor 误差上界为有理数 `|α|^N / N!`（或交错首项界），乘以有理区间运算传播的显式常数（因 `|c|, |s| ≤ 1` 及固定椭球半轴倒数 `1/0.028, 1/0.05, 1/0.017` 的有理上界，Lipschitz 常数可取精确有理数，例如 `L_Q = 2·max(1/0.028², 1/0.05², 1/0.017²)·R_local` 给出 `Q` 对 `(c,s)` 的有理 Lipschitz 界——这里给出明确构造：`Q(qx,qz)` 对 `c` 或 `s` 的偏导有界于半轴平方倒数与局部坐标上界的乘积，因此取区间半径 `r_b` 与区间宽度成显式线性关系，可写出**显式收敛速率不等式**而非只说“趋于 0”）。
  - 构造性显式界（补足 HL-5 只给“有限终止”而未给 `r_b` 与 Taylor 阶数显式关系的缺口）：设旋转矩阵元素为 `c, s` 的有理系数一次式，`qx, qz` 对 `c,s` 的映射在局部有界盒上的梯度范数有有理上界 `M_rot`；则区间盒对角线半径 `r_b ≤ M_rot · max(2|c_lo-c_hi|, 2|s_lo-s_hi|)`（由区间中值定理精确成立），代入 Taylor 区间半宽 `w_N ≤ |α|^N/N!`（乘固定因子 2）即得 `r_b ≤ 2·M_rot·w_N`。只要取 `N` 使 `2·M_rot·|α|^N/N!` 小于分离带宽目标 `ε_target`（有理数，例如 `δ/2`），即可**先验**给出保证 `r_b < ε_target` 的有理 `N` 上界（用有理阶乘增长估计 `N! ≥ (N/3)^{N}` 或对数不等式在有理数范围求解）。这把“有限终止存在性”升级为**显式有理预算界公式**（公式本身只依赖已知有理常数与目标带宽，数学上严格成立；其 Python 代码实现与机器计时仍属原型/软件证书阶段）。
- **生产 binary64 与 `Math.cos/Math.sin` 语义区分**（撤回 R2 重复裁定请求）：
  - R-DEC 精确数学模型：源码字面量 `0.21` = `21/100`，数学证明绑定 `α = 21/100`——这是 Owner 已裁定 R-DEC 语义，**不再提请 Owner 重新裁定“α 数学语义”**（正式撤回 R2 L73 的 `OD-P2F-α` 建议与 `C-α-01` 待数学裁定标签）。
  - 生产 binary64 下 `Math.cos(0.21)` 与 `cos(21/100)` 的差异：若 G2 精确 SDF 被要求实现 R-DEC 数学模型，则生产必须实现超越区间认证（用 `K` 或 dyadic 区间 Taylor 代替裸 `Math.cos/sin`），不能直接用 `Math.cos` 近似冒充精确判定；若 Owner 未来决定生产谓词绑定 `Math.cos` binary64 输出，则几何模型常量变为 `cos(0.21_f64)` 的 dyadic 区间（注意 `Math.cos` 非正确舍入承诺时须按 ECMAScript 允许误差区间外扩，此时三角真值区间可能包含代数/超越数，使用相同的有理 Taylor 参考模型即对应 `cos(α_d)` 加已知 `Math.cos` 实现误差界）。这属于**生产实现规格/常数绑定审批（G1）与 binary64 误差预算（SC-06/SC-08）**，不是数学模型未定。

## 二、HAND 最终证明状态分层声明

| 层级 | HAND_L (16) / HAND_R (17) 状态 | 依据 |
| --- | --- | --- |
| 超越域结构零判定与非零符号判定（HL-1/HL-2 修正版） | 数学证明成立（PROVEN） | Lindemann–Weierstrass + 二次范数多项式正规形 + 有理 Taylor 区间有限终止引理 |
| `η_rat` 显式下界 | **未证明（已被无需下界的路线替代）** | 不声称已证；SC-04 预算证书仍 PARTIAL |
| `K` 参数 RCF 可判定性（HL-3/HL-8） | 数学可判定性成立（PROVEN） | 可计算有序域上的 Tarski–Seidenberg/CAD |
| palm 精确成员与 Lipschitz 带外 near（HL-4/HL-5） | 数学证明成立；原型 16/16 检查通过（辅助） | `palm-k-verification.json` `all_ok=true`（带内 fail-closed） |
| palm 精确 `d=δ` 在原型算法中的闭合 | **未实现/未闭合（需 QE 实现或代数 tie 求解器）** | 原型返回 `UNRESOLVED_PALM_TIE` |
| 并集边界分解与非凸遮挡判据（修正版 HL-6） | 数学公式已修正为无凸性闭集恒等式（证明成立）；原 HL-6“闭凸体”措辞错误已纠正 | 一般闭集定理 + 20/20 非凸证书 |
| 交线/折痕环/遮挡候选在原型中的完备实现 | **未实现（原型 `PARTIAL`）** | R2 L4 自报 + 本轮核对 |
| 软件证书（12 SC）与生产正式测试 | **`NOT-PROVEN` / `NOT-RUN` / 待生产实施授权** | 144 与复杂 72 表同步 |

因此：**不能维持 R2 笼统的“HAND L2 全部 PROVEN、HL-7 严格 iff 直接可用于软件”表述而不加限定**。准确结论是：**数学可判定性与主要归约定理在 R-DEC 下成立；但把可判定性当作已实现算法、把凸性措辞用于非凸胶囊、以及原型 fail-closed 分支的存在，使 HAND 的完整软件级严格 iff 与候选完备性保持在 `NOT PROVEN`（门禁 `六个复杂部件` 与 `144 项软件证书义务` 阻断项）。**
"""
    hand_md = hand_md.replace("__HD_SHA__", hd_sha)
    hand_md_sha, _ = wtext(os.path.join(T3, "HAND-proof-closure", "HAND-8项专项审查与证明闭环状态报告.md"), hand_md)

    print(json.dumps({"head_md_sha": hmd_sha, "clav_md_sha": cmd_sha, "hand_md_sha": hand_md_sha}, ensure_ascii=False))


if __name__ == "__main__":
    main()
