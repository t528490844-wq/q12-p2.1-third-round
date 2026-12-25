# TORSO（TORSO_SHELL part_id=6 / TORSO_INNER part_id=7）§4.3 十一项闭环与原型缺口审计报告

任务：`Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04`（§4.3）。模型：`PEM-1` + `R-DEC-ANALYTIC-CLOSURE-V1`。本报告所有 R2 原型源码仅只读引用，未修改任何生产代码或 R2 文件。

## 0. 总体判决与状态分层

- **纯代数可判定性（数学存在性）**：对 R-DEC 实代数躯干模型，多项式化后所有成员/边界不等式与距离平方比较均为实代数半代数条件，Tarski–Seidenberg / 实闭域量词消元（QE）保证精确可判定、有限步终止。此为存在性定理，**不等于**给出了一个已验证完备且高效运行的候选枚举算法。
- **构造性候选完备算法与原型 `status="OK"` 严格 iff**：**未闭环（NOT-PROVEN / 存在已证伪运行路径）**。本轮用零 R2 导入的独立精确区间 B&B 参考（`scripts/independent_torso_ref.py`）与 AST/运行时行级取证，取得 **3 个不同空间查询点在端到端 `status="OK"` 下返回 `near=True, cmp=-1` 而独立参考精确证明真实 `near=False, cmp=+1` 的认证反例**（fix26 中 `tau=1/4, yoff=+1/200`、`tau=1/4, yoff=-1/200`、`tau=1/3, yoff=+1/200`）。其中第一个查询点又在独立进程 fix28 中以不同阈值 `δ = 0.02` 复跑再次证伪（原型 `delta` 下 `near=True`、真实距离下界 `> 0.02211`），并通过 spy 精确定位两笔假 near 票全部来自 phantom 接缝 `R=28/125`。此外还捕获 **2 次未捕获 `AssertionError: denominator zero inside candidate interval` 直接崩溃**与对称平面 `UNRESOLVED_SYMMETRY_BRANCH` fail-closed。
- **生产层**：生产软件证书 `NOT-PROVEN`，生产实现 `NOT-IMPLEMENTED`（待生产实施授权），P2-1 精确 iff 正式测试 `NOT-RUN`。Phase 1 runner 旧近似 near 诊断（`656/656` 断言通过）不构成 P2-1 精确 iff 证书。

机器可读摘要：`data/torso-closure-summary.json`。核心勘误与 AST 复核证据：`data/torso-erratum-and-static-ast-verification.json`（SHA-256 `6aa9f04d355cf0eee37e5f1ab05a20343632968bd2a499247fa7d0d1efee7ba5`，执行记录 `formal-test-execution-logs/T3_verify_torso_erratum_and_static_ast.meta.json`，子进程退出码 0，`all_ok=true`）。

## 一、§4.3 逐项（1～11）审查结果

### 1. 高次消元（次数推导、精确次数与剥离因子）

- 对 `torsoR` 两个分式段：段 2（`y ∈ [0.18,0.34]`，`r = 17/100 + 27/500 · S^{9/10}`，`S = smoothstep(0.18,0.34,y)`）与段 5（`y ∈ [-0.3,-0.12]`，`r = 17/200 + 73/1000 · t^{17/20}`，`t = smoothstep(-0.3,-0.12,y)`），经统一化变量 `u` 与 Möbius 变换后消元驻点方程得二元多项式 `E1(t,u)` 与约束 `C(t,u)`。
- 精确次数表（直接取自 `torso-res-audit-summary.json`，精确 `ℚ` Bareiss 结式 `res_t(E1,C)(u)`，非引用估计）：

| 查询 | 段 | deg_t E1 | deg_u E1 | deg_t C | deg_u C | Sylvester 上界 | 实测 deg_u Res | 剥 u 幂次 k_u | 剥 R_int 幂次 k_R | 剥后 cur 次数 | 整数 gcd(res,res') 次数 | 开 (0,1) 平方自由核 Sturm 实根数 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sample_round2 | 2 | 8 | 54 | 3 | 10 | 242 | 242 | 8 | 6 | 180 | 52 | 3 |
| sample_round2 | 5 | 8 | 102 | 3 | 20 | 466 | 466 | 24 | 6 | 340 | 108 | 1 |
| degenerate_axis | 2 | 8 | 54 | 3 | 10 | 242 | 242 | 8 | 6 | 180 | 142 | 0 |
| degenerate_axis | 5 | 8 | 102 | 3 | 20 | 466 | 466 | 24 | 6 | 340 | 278 | 0 |

- Sylvester 矩阵按 `u` 消元时，`C` 的 `deg_t=3` 行移 `deg_u E1` 次（54 或 102）、`E1` 的 `deg_t=8` 行移 `deg_u C` 次（10 或 20），单行列式项 `u` 次数上界 `54·3 + 8·10 = 242`（段 2）与 `102·3 + 8·20 = 466`（段 5），且实测 `deg Res` 恰为 `242 / 466`（上界紧）。
- 因子恒等式 `res = scalar · u^{k_u} · R_int(u)^{k_R} · cur` 在 4 组上精确成立（`factor_identity_res_eq_scalar_u_k_R_k_cur=true`），其中 `R_int(u)` 为端盖半径相关分母因子（其有理根 `u = -r0/rc < 0` 不在 `(0,1)` 内，故开区间 `(0,1)` 根数不受 `u` 与 `R_int` 因子影响）。
- 重要澄清：`sf_divides_stripped_cur_exact = false` 不是恒等式矛盾：`sf` 是**未剥 `u,R_int` 的原始结式**的平方自由核，天然含有 `cur` 已被剥去的因子；若要对 `cur` 本身做平方自由根计数，须对 `cur` 计算精确 `ℚ` gcd（对原始 `res_int` 的整数 gcd 次数 `52/108/142/278` 已由精确算法验证，`sf_squarefree_verified_by_exact_gcd=true`）。

### 2. 变量统一化

- 数学上，段 2 的有理指数 `9/10` 以 `w^{10} = S(y)^9` 统一化（`p=10, q=9`），段 5 的 `17/20` 以 `w^{20} = t(y)^{17}` 统一化（`p=20, q=17`），将超越/非整幂曲线驻点化为代数簇交点，再在 Möbius 目标区间映射 `M_target` 下转为 `u ∈ (0,1)` 的有理参数化。
- 统一化只在**目标分支域与分母非零域**内是双射/满射：消元 `Res_t` 的根只保证存在公共根 `t~`，不保证 `t~` 落在目标 `t ∈ [0,1]`（或段内 `t`）分支。必须对恢复的每个候选显式验证原方程 `E1(t*,u*)=0`、目标分支方程与定义域截断（`ymin, ymax, top_cut`）。原型未完成这一验证（见第 10、11 项）。
- `torso-frac-Nd-version-check.json`、`torso-frac-selfcheck-two-versions.json` 与 `torso-cur-factor-identity-verify.json` 提供了统一化多项式版本一致性及因子恒等式核验（见 `data/` 对应 JSON 的实测字段）。

### 3. 分式 tie（精确 `d = δ` 与 `ℚ(u)` 判号）

- **数学层**：在消去重根后的单根区间上，以 Sturm–Tarski 计算 `TaQ(H_δ, P_sf)` 可精确判定 `d_k² − δ²` 的符号（无需把 `u` 近似为浮点数，无需 epsilon）；对非平方自由多项式先做精确 `ℚ` 因子分解（整数本原 `gcd(P,P')`）。
- **原型层（未闭环）**：`vendor/torso_exact.py` L1310–1313 使用 `ip_squarefree_check(res_int)`（字段名 `squarefree_mod_prime`，模单素数平方自由测试）。由 Gauss 引理本原整系数分解可证：若模 p 平方自由则 `P` 在 `ℚ` 上必平方自由（True 可靠）；但若素数 p 整除判别式，模 p 测试会报 False 而 `P` 在 `ℚ` 上其实平方自由（False 可过保守），原型此时直接返回 `UNRESOLVED_NON_SQUAREFREE_RESULTANT` 而不做精确 `ℚ` gcd 分解（尽管 T3 已实证精确整数 gcd 可在数十至数百秒完成）。
- 区间符号路径 L1338–1371：80 次二分后仍跨 `delta2` 时计 `unresolved` 并令 `status="UNRESOLVED_NEAR_TIE"`（L1404–1409 将 `near`/`cmp` 置为基于已判候选的暂定值并附状态非 OK；上层 `torso_near` 检查 `status != "OK"` 归入 unresolved 返回 `near=None`，这一点上层行为已核实正确）。

### 4. 对称面分支

- `vendor/torso_exact.py` L1187–1191 对 `px==0` 或 `pz==0`（非轴线情形）无条件返回 `UNRESOLVED_SYMMETRY_BRANCH`；轴线 `px==0 and pz==0` 也仅在保守侧曲面下界 `D·rmin > δ` 时短路返回，否则 L1185 同样 `UNRESOLVED_SYMMETRY_BRANCH`。
- R2 `verify_torso_symmetry.py` 的独立 1D 脚本验证结果为 `check_count=45, all_ok=true`（见 `10-RESEARCH-VALIDATION/results/torso-symmetry-verification.json`），但其自身 `note` 明确写明只覆盖多项式段 1/3/4（45 个检查），**分式段 2/5 在原型中仍为 `UNRESOLVED_SYMMETRY_BRANCH_FRAC`**。
- 本轮运行时实测（`torso-prototype-defect-witnesses-v2.json`）：`tau=0`（`pz=0`）的三个查询点（`yoff=0, ±1/200`）全部返回 `status='UNRESOLVED:side_c1_seg1_UNRESOLVED_SYMMETRY_BRANCH;...'`，`near=None, cmp=None`。故对称面严格 iff **未闭环**（fail-closed 未输出错误方向，但无法给出 near 判定）。
- 附带新发现：当 `px, pz` 非零但为通用非对称点时，分母区间零根断言可未捕获崩溃（见第 8、11 项）。

### 5. 面片拼接覆盖完整性（接缝半径候选重大错误）

- 源码 `regions.js` `torsoR(y)`（L41–56）有 5 段、4 个内部 knot：`y ∈ {-3/25=-0.12, 1/50=0.02, 9/50=0.18, 17/50=0.34}`，精确 `R` 值依次为 `79/500 (0.158), 7/50 (0.14), 17/100 (0.17), 28/125 (0.224)`；外加端点 `y=-3/10`（`R=17/200`）与 `y=1/2`（`R=49/250`）。4 个内部 knot 处函数值与一阶导数均连续（`C¹` 已证，`torso-inner-switch-and-smoothness.json` `all_ok=true`），全局 `min R = 17/200`、`max R = 28/125`。
- **接缝水平圆环（深度方向 `depth=31/50` 的椭圆截面）是边界 `∂Ω` 的合法组成面片拼接线，必须作为候选覆盖**。原型 `q12_exact_prototype.py` `torso_near` L1155–1167 用硬编码 `if/elif` 计算 `Rs`：

| yseam | 原型 Rs 精确值 | 源码真实 R(yseam) | 偏差 |
| --- | --- | --- | --- |
| -3/25 (-0.12) | 79/500 | 79/500 | 0 |
| 1/50 (0.02) | 7/50 | 7/50 | 0 |
| 9/50 (0.18) | 28/125 | 17/100 | 27/500 |
| 17/50 (0.34) | 28/125 | 28/125 | 0 |

- **只有 `yseam = 0.18` 错**：L1160–1161 `elif yseam >= F(9,50): Rs = F(17,100) + F(27,500)` 漏乘平滑权重（在左端点本应加 `0`），直接把段 2 常数项与增量相加得到 `28/125 = 0.224`（这是 `y=0.34` 处的半径）。其余三个接缝精确相等。
- **`torso-prototype-defect-witnesses-v2.json` 内部文字勘误（不静默改原 JSON）**：该 JSON 的 `code_logic_defects[0].code_fact` 仍残留进程启动前旧字符串，误称 `yseam=0.02` 也不等（写 `Rs≈0.14152`）；同一 JSON 的 `seam_radius_source_check[1]` 与本节独立 `Fraction` 复算均证明 `yseam=0.02` 处 `Rs = R = 7/50` 精确相等。该字段以 `data/torso-erratum-and-static-ast-verification.json` 的勘误为准，原 JSON 字节与 SHA 保持不动。

### 6. INNER 切换环（I-1 修正）

- 源码 `torsoInnerContains`（`regions.js` L84–88）为 `torsoSolidDiagnostic ∧ rho <= 0.86 ∧ y ∈ [-0.285, 0.470]`；在 `y ∈ [-0.285,0.47] ⊂ [-0.3,0.5]` 且 `rho <= 0.86 < 1` 内，`torsoSolidDiagnostic` 的非平凡条件仅剩 `y <= torsoTop(x)`。其中 `torsoTop(x) = 0.5 - 0.075·smoothstep(0.035,0.26,|x|)`。
- **R2 I-1 代数符号错误**：R2 L39–41 两次移项符号不一致，写成 `p(s) <= 0`；正确为 `T(x) >= 47/100 ⇔ p(s) = 10s³ - 15s² + 2 >= 0`（由 `3s²-2s³ <= 2/5` 等价于 `-10s³+15s²-2 <= 0`）。R2 L41 还写 `|x| >= x0` 与自身 L27/L48 的 `|x| <= x0` 矛盾（反例 `x=0`：`T(0)=1/2 >= 0.47` 而 `0 < x0`）。
- **修正后严格等价链（已证）**：在定义域内令 `s = (|x|-0.035)/(0.26-0.035)`（`s∈[0,1]` 当 `|x|∈[0.035,0.26]`；`|x|<=0.035` 时 `T=0.5>=0.47` 自动属于内部平台区），`T(x) >= 47/100 ⇔ s <= s₀ ⇔ |x| <= x₀`。`p'(s) = 30s(s-1) < 0` 在 `(0,1)` 严格减，`p(0)=2>0, p(1)=-3<0`，Sturm 在 `(0,1)` 恰 **1 个实根** `s₀`；精确有理隔离区间宽度 `1/1208925819614629174706176`，`s₀ ≈ 0.43293107714773177`，对应 `x₀ ≈ 0.13240949235823965` 且精确证 `x₀ < 3/20`。切换环（顶盖曲面 `y=T(x)` 与平底 `y=0.47` 的交线，即 `|x|=x₀` 处的空间闭曲线）已给出精确代数定义；但原型未实现该切换环专用驻点/交线候选求解（见 `torso-inner-switch-and-smoothness.json`）。
- SHELL（`rho ∈ [0.93,1.0]`）与 INNER（`rho <= 0.86`）几何互斥已证（mask 位 `0x20 | 0x40 = 0x60`）。注意 INNER 轴线侧曲面下界 `4629509/10⁸ ≈ 0.04629509 > δ_default ≈ 0.004330127` 仅对默认阈值 `δ` 成立，且不能替代底盖距离判断（靠近 `y=-0.285` 的轴点可距底盖很近）。

### 7. 最坏情况位宽与预算

- 次数维数有精确上界（`Res` 次数 242/466，剥因子后 `cur` 180/340），R2 T-6 给出了基于 `bits(p)` 的系数位宽形式增长界。但对 `res` 做精确整数 PRS gcd 在本轮实测中单段耗时 `35.07s / 423.96s / 2.62s / 34.73s`，平方自由化与 Sturm 又耗 `34.94s / 401.68s`（见 `torso-res-audit-summary.json` 实测字段）——仅是离线离线证明脚本开销，已直接否定 R2 关于“原型可在 5s 内完成分式段精确判定”的可行性直觉。
- D-15 的 **256MB / 2s 预算按 Owner 铁律保持 PENDING**：本轮未做任何生产 BigInt/算法实测，不得自行冻结或宣称达标。`node_budget`、`depth_cap` 与有界循环仅保证不无限死循环，不保证在预算内得出非未决的严格 iff 结果。

### 8. 重根、偶数重根与退化多项式

- 实测非平方自由结式非常严重：原始结式（剥离 `u,R_int` 后 `cur` 次数 180/340）的整数 `gcd(res,res')` 次数分别达 **52 / 108 / 142 / 278**（对应重根重数远大于 1，含偶重根与切触重根）。这说明“直接对非平方自由 `res` 做单根区间假设”在多数样本上即失效，必须显式做 `ℚ` 平方自由核分解，并在平方自由核区间内恢复重根处的切触驻点（切触驻点本身也是合法驻点候选，**不能因是重根而丢弃**——剥掉 `u^{k_u}` 等纯虚假因子不等于剥掉重驻点，须保留平方自由核全部实根）。
- **分母为零未捕获崩溃（本轮新增实测缺陷 `D-T-PROTO-UNCUGHT-DENOM-ASSERT`）**：`vendor/torso_exact.py` L1236–1238 检查 `AN, D2AN` 在候选开区间内是否有根，若有则直接 `raise AssertionError("denominator zero inside candidate interval")`（精确行号经 AST 验证为 **L1238**）。而 `q12_exact_prototype.py` 的 `torso_near`（L1129–1209）经 AST 检查 **`ast.Try` 节点数为 0**，完全不捕获该异常。
  - 运行时实证：fix26 的 `tau=1/4, yoff=0`（运行 50.34s）与 `tau=1/3, yoff=0`（运行 58.35s）两个查询点均以 `torso_near_exception = 'AssertionError: denominator zero inside candidate interval'` 异常终止，`torso_near_status/near/cmp` 全为 `None`——即未按接口契约返回结构化 fail-closed 状态而是使调用进程崩溃。根因是 Möbius/参数分母零点落入候选开区间端点退化情形，本应细分区间排除端点零点或显式归入结构化未决状态，而非 `raise`。

### 9. 消元伪根

- 数学机制：`Res_t(E1, C)(u*) = 0` 只断言存在公共根 `(t~, u*)`，其中 `t~` 可能属于 `S(t) = u*^p` 的**非目标分支**（例如 `t~ ∉ [0,1]` 或不满足目标逆函数分支），或因乘分母清分母而引入极点伪根。
- T3 精确残差证明（`torso-pseudo-root-residual-check.json`，方法：Decimal 20000 网格提候选区间 → 精确有理端点异号与不交 + 精确 Sturm 锚点鸽巢 → 精确二分 `u` 到 `2^-100` → 精确 `S(t)` 区间不变量恢复 `t*` → 精确 `Fraction` 区间 Horner 判 `E1(t*,u*)` 排除 0）：`all_pigeonhole_ok = true`、`any_nonzero_residual_certified = true`。在 `sample_round2` seg 2 的 3 个结式开区间根中有 **1 个**、seg 5 的 1 个根中有 **1 个**，被精确区间算术证明在目标分支 `[0,1]` 上 `E1(t*,u*)` 残差严格非零——它们是**铁证如山的消元伪根**。
- `torso-pseudo-root-branch-origin.json` 进一步表明 `sample_round2` seg 2 中 `M_target` 目标分支仅 1/3 相容而另一分支 3/3 相容，坐实伪根来自越界分支。候选恢复必须设置**原方程残差精确判零闸门 + 目标分支闸门 + 分母非零闸门 + 段域/顶切域闸门**四道关；原型的区间符号路径没有执行 `E1(t*,u*)=0` 的精确零点核验（仅靠距离区间判号）。

### 10. 分支切换与全局候选完整性（含 `point_roots` 丢弃与 `skip` 漏计）

- **`D-T-PROTO-POINT-ROOTS-OMITTED`（静态 AST 无条件证明）**：`vendor/torso_exact.py` L1314 `intervals, point_roots = isolate_unit_int(res_int)`。`isolate_unit_int`（L795–887）只在 `l < u` 时把区间放进 `intervals`，有理点根单独返回在 `point_roots`。模块级唯一定义 `torso_lateral_candidates`（`co_firstlineno = 1162`）的 AST 统计中，**`point_roots` 的 `Load` 次数 = 0**（`Store` 2 次）；L1318 `if l == u:` 分支（body 首行 L1321）在 11 个 `sys.settrace` 追踪运行中执行次数均为 **0**（死分支，最大执行次数 `max_eq_if_body_executions = 0`）。因此，只要分式段结式在 `(0,1)` 内存在有理根，其对应驻点就被**无条件丢弃**。
  - **诚实区分静态证明与动态触发**：在 `torso-lateral-skip-instrument-v2.json` 的 11 个实测追踪样本中，`n_isolated_point_roots` 均为 0，`skip_continue_executions` 也均为 0，`status_OK_despite_omission_proved` 在这 11 个样本上为 `false`。我们**不声称**在这 11 个样本里动态撞上了非零有理根丢弃；丢根结论来自 **AST 静态完备性证明**（代码从不读取 `point_roots`）。
- **`D-T-PROTO-SKIP-NO-COUNTER`（静态代码路径缺陷，动态样本未触发如实记录）**：分式段细化循环 L1338–1342 若 `eval_candidate_distance_sq_frac` 返回 `None`（区间含极点等），置 `decided = 'skip'` 后 L1363 `continue`，**不增加 `unresolved` 计数器**（`unresolved` 只在 L1329、L1371 自增）。若其他候选均已判且 `cut_unresolved == 0`，函数保持 L1173 初始化的 `status = 'OK'` 并在 L1411–1414 仅用剩余 `cmps` 输出 `near/cmp`（此时 `proof` 字段还写着 `'resultant_uniformizer_exact_roots_interval_sign'`），把静默丢弃候选伪装成完备精确判定。
- **`cut_unresolved` 处理核对**：L1398–1400 当域截断有效性 60 轮细化仍不能判定时，会把该候选按 `valid = True` 计入 `cmps` 但同时自增 `cut_unresolved` 并在 L1415–1416 设 `status = 'UNRESOLVED_CUT'`。上层 `torso_near` 对非 `OK` 状态归入 `unresolved` 返回 `near=None`，故顶层不会误信其 `cmp`；但直接调用 `torso_lateral_candidates` 的下游若只看 `near/cmp` 字段而不查 `status` 仍有风险（规格要求强制先查 `status`）。
- 候选域检查的一个正向性质（用于理解上下界方向）：原型只对 `decided <= 0` 的候选做域截断检查（L1374）是**不会引入假 near 的安全方向**——漏查域归属的多余候选若给 `cmp=+1` 不会降低 `min(cmps)`；真正危险的是**多放进来的假 `<=0` 候选**（如 phantom 接缝圆）与**漏掉的真实 `<=0` 候选**（如丢 `point_roots`、`skip` 漏计）。
- 唯一确定性终局正确兜底在数学上是半代数 QE，但原型没有实现完备的候选算法（把上述丢根/假接缝/伪根缺陷修完后仍需对通用严格 iff 与等号做独立证书）。

### 11. 端到端已认证严格 iff 反例（最强软件级证伪证据）

#### A. 单见证独立精确认证（`fix28`，`delta = float(0.02)`）

- 查询部件 `part_id = 6`，坐标 `p_float = [0.1976470588235294, 0.185, 0.06535529411764705]`（hex `0x1.94c7fb2e6194cp-3, 0x1.7ae147ae147aep-3, 0x1.0bb1fe2db12c7p-4`，全部精确 binary64 dyadic），`delta = 0.02`（hex `0x1.47ae147ae147bp-6`）。
- 独立参考 `independent_torso_ref.py`（不导入任何 R2 模块，纯 `Fraction` 区间 B&B 严格下界 + 有理边界见证上界）认证真实边界距离下界：`d_P(p) > 0.022109787383482137 > 0.02 = δ`（`reference_proves_true_cmp_plus1_and_near_false = true`），并通过稠密接缝采样 sanity 断言 `lb_d2 <= sampled_min_d2`（`sanity_lb_le_sampled_min = true`），故真实精确答案为 **`near = false, cmp = +1`**。
- R2 原型 `qp.torso_near(6, p, δ)` 返回 **`status = 'OK', near = True, cmp = -1`**（耗时 `274.85` s）。对 `qp._ellipse_circle_cmp` 的 spy 记录显示：两笔 `cmp <= 0` 投票全部来自 phantom 接缝圆调用 **`R = '28/125'`**（`c = '1'` 与 `c = '93/100'`）；而真实 `y = 0.18, R = 17/100` 接缝圆算出的 `min_cmp` 为 **`1`**（大于 δ）！证据文件：`data/torso-phantom-seam-certified-counterexample.json`。

#### B. 批量取证中的另外 3 个已认证 `status='OK'` 假阳性（`fix26`）与失败保留

- 反例 B-1：`p_float = [0.1976470588235294, 0.185, 0.06535529411764705]`，`delta = 0.012`；独立参考 `lb_d2` 对应距离下界 `0.019720032188484487` > δ，`certified_ref_near = False, certified_ref_cmp = 1`；原型 `status = OK, near = True, cmp = -1`（耗时 234.01 s）。
- 反例 B-2：`p_float = [0.1976470588235294, 0.175, 0.06535529411764705]`，`delta = 0.012`；独立参考 `lb_d2` 对应距离下界 `0.019075630252100826` > δ，`certified_ref_near = False, certified_ref_cmp = 1`；原型 `status = OK, near = True, cmp = -1`（耗时 278.85 s）。
- 反例 B-3：`p_float = [0.1792, 0.185, 0.083328]`，`delta = 0.012`；独立参考 `lb_d2` 对应距离下界 `0.01404846567263137` > δ，`certified_ref_near = False, certified_ref_cmp = 1`；原型 `status = OK, near = True, cmp = -1`（耗时 254.23 s）。
- 同批失败/未决保留（绝不删除、不计入通过）：2 次未捕获 `AssertionError` 崩溃（见 §8）、3 次 `UNRESOLVED_SYMMETRY_BRANCH`（`tau=0` 对称面）。fix24 的旧 v1 脚本因把 `lateral_point` 第三参数误传绝对半径导致预筛池为 0（已归档为失败测试，不作证据）；fix23 旧 v1 instrument 因包装器签名/递归计数 bug 作废（已被 v2 取代，原 JSON 保留）。

## 二、对 TORSO 结论的精确定性

1. **可保留的数学结论**：`torsoR` 分段半径精确值与 `C¹` 拼接性质、I-1 切换环修正后的精确等价式 `T(x) >= 47/100 ⇔ |x| <= x₀`、结式次数精确上界/实测值 242/466 与剥后 180/340、伪根存在性的区间残差证明、半代数 QE 可判定性存在性。
2. **被本轮证伪或降级的结论**：R2 `T-2/T-4` 所宣称的“原型/构造性恢复候选完备”在软件原型层不成立；R2 I-1 原文推导符号与区间方向错误（已由 T3 给出正确证明）；任何“TORSO 研究原型已验证严格 iff”的表述均被本节 §11 的 `status='OK'` 假阳性反例直接推翻。
3. **修复方向（仅建议，不在本任务实施生产代码）**：研究原型须先修 `Rs` 接缝半径公式（统一调精确 `R(yseam)`）、读取 `point_roots` 并走精确代数恢复、去掉 `l==u` 死分支、对分母零点细分区间而非 `raise`、把 `skip` 计入 `unresolved`、以精确 `ℚ` gcd 替代单素数 bailout、把上界相等与精确等号分离；并通过独立参考重新做全域候选完备交叉认证。生产实现须待 `G-P2F-PROOF` 全部门通过、G1 签署、D-20 书面授权后另行进行。

## 三、证据文件与 SHA-256 清单

| 文件 | SHA-256 |
| --- | --- |
| `R2_READ_ONLY/q12_exact_prototype.py`（只读引用，不在本包内） | `a293935b6b914068b46531445f04203809a1d26e7e63573d58bee47111e308ba` |
| `R2_READ_ONLY/results/torso-symmetry-verification.json`（只读引用，不在本包内） | `0444236a1598c10113678393f4d34681e7fde7b748f062cb26ec15302969ceb4` |
| `R2_READ_ONLY/vendor/torso_exact.py`（只读引用，不在本包内） | `be47a0378910af49cb1675a0d3674bb296883cc062a05c0ded15b3b9441a9974` |
| `TORSO-proof-closure/data/torso-cur-factor-identity-verify.json` | `66b5fe2b1b832e66dd340342ea339ea4bb332a1142159725a0b9f0570030a472` |
| `TORSO-proof-closure/data/torso-erratum-and-static-ast-verification.json` | `6aa9f04d355cf0eee37e5f1ab05a20343632968bd2a499247fa7d0d1efee7ba5` |
| `TORSO-proof-closure/data/torso-frac-Nd-version-check.json` | `c7b764a79f4e129dc89cef7ef6a7e1599202a10caec0bed1bc7280b57147eab5` |
| `TORSO-proof-closure/data/torso-frac-selfcheck-two-versions.json` | `d82423f2b23cba7f4f6b3ebf734d164541e3b1759d6a0c9516544014caf19e4a` |
| `TORSO-proof-closure/data/torso-inner-switch-and-smoothness.json` | `496fe96e8c4c6917bd7f8e359d7759417568b15fbe5d8f5fcab75d9794c7154c` |
| `TORSO-proof-closure/data/torso-lateral-skip-instrument-v2.json` | `3c2e1a82a2d8ea8d5ac8903eca143c2110ab1e5c5035abce044ed354b321d8e6` |
| `TORSO-proof-closure/data/torso-lateral-skip-instrument.json` | `17e1e74aa319f20f02c6f537c9eab97f06bbf1502202f5c1389584d5e0b27f4f` |
| `TORSO-proof-closure/data/torso-phantom-seam-certified-counterexample.json` | `e776b4fd8e1ea08f4d2da002d5a70096c0ea043d320654d8ad72091bf84ef864` |
| `TORSO-proof-closure/data/torso-prototype-defect-witnesses-v2.json` | `ef866ea72a921e79a1ed8d28a3c3d8f03e381f20f0298b6650636ea42bf227ad` |
| `TORSO-proof-closure/data/torso-prototype-defect-witnesses.json` | `02fa7155a2ba6f374ab849c1b8418c4116b7327c1df441be308f9e1471f65245` |
| `TORSO-proof-closure/data/torso-pseudo-root-branch-origin.json` | `71d23e6a3e9bf4a99e335c7e35f46121267245a8da17f6887fe6d1371cc09a5e` |
| `TORSO-proof-closure/data/torso-pseudo-root-residual-check.json` | `012ccc607563e549a7977a3126811152449652e7cde767e5c3b814730fce9ef1` |
| `TORSO-proof-closure/data/torso-raw-resultant-degenerate_axis-seg2.json` | `c9e9fb004e6269fdc362d0d58bcd2b1e441eb31b9d4dbf65936bd181ba69a441` |
| `TORSO-proof-closure/data/torso-raw-resultant-degenerate_axis-seg5.json` | `1d39a958cef818193e7be09ee36f06367440d0447b013631d1cff56c1954e7fb` |
| `TORSO-proof-closure/data/torso-raw-resultant-sample_round2-seg2.json` | `773bd8d403af7b42c544f9e751ed30a26531e881de9814745a19bae4cca556ab` |
| `TORSO-proof-closure/data/torso-raw-resultant-sample_round2-seg5.json` | `4a6d8ee59293eb125e1408d43215daa8733b68f40d589729c504dffef4ff416a` |
| `TORSO-proof-closure/data/torso-res-audit-degenerate_axis-seg2.json` | `33b322391f0a40e664223fb8b15b6e135bd86b9fb1aea7d39e228f5a3fe21c46` |
| `TORSO-proof-closure/data/torso-res-audit-degenerate_axis-seg5.json` | `b9329d5915d12cb02475ae212097eabd7998885e2ae2d446f026b15136b3ed54` |
| `TORSO-proof-closure/data/torso-res-audit-sample_round2-seg2.json` | `596ad5890f3d2ab95c049fe131daa093153768fe20c63e38e47221324218923e` |
| `TORSO-proof-closure/data/torso-res-audit-sample_round2-seg5.json` | `e87556cfe944e48c7513a3c4aa551d9e720ad217f25ba050c6d956e6d103e9a6` |
| `TORSO-proof-closure/data/torso-res-audit-summary.json` | `25c6706bb94675a8cce2e2ca94e56c9e73ab5c789b80ee5eae7a26a610e735b3` |