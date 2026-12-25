# Q-12 P1 · 统一严格 iff 比较器规范（DOC-08）

- **包标识**：`Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH`
- **文件编号**：`DOC-08`（固定文件名 `Q12-P1-严格iff比较器规范.md`）
- **规范约束来源**：
  - Owner `OD-08 = P2-1`：统一严格 iff `near_bit = 1 ⇔ d_P(p) <= δ`；禁保守 L/U 回退、三态或近似冒充精确；
  - Owner `OD-P2F-02`：精确等号判定目标——**禁止 epsilon、禁止容差吞并、禁止未经证明的 tie 规则**；
  - Owner `OD-02`：域外 `near` 恒为 `0` 表示未评估（由 E1 域外分支 `continue` 短路保证，比较器本身只处理几何距离关系，不把域外 0 混同于几何判定结果）；
  - Owner `OD-03 = Uint32Array` 逐部件位掩码（`part_id = b` 对应第 `b-1` 位）；
  - Owner `OD-01 = p_f32`（E1 中参与计算的坐标为 `p_f32`，见 §2.3 坐标口径）。
- **提案标记**：本规范中具体接口签名、内部结构名与模型字符串为 **GPT 择优提案（`GPT-BEST-CHOICE-PROPOSAL`）**，非 Owner 已签字项；正式生效须 GPT 独立审查并进入 G1 白名单、由 Owner 签署 `approved-spec-lock.json`。

---

## 1. 规范目标与严格 iff 语义

### 1.1 数学定义（本规范的最高判据）

在 `PEM-1` 解析实闭域模型下（§2.1），对每个部件 `P`（`part_id = b ∈ {1,…,18}`），定义精确欧氏距离函数：
`d_P(p) = min_{q ∈ ∂Ω_P} ||q - p||_2`（点 `p` 到部件解析闭域边界 `∂Ω_P` 的真实最小欧氏距离；非空紧致闭集保证最小值存在）。

对有限正阈值 `δ`（生产中 `δ = rule.near_boundary_band_u` 的精确 binary64 值），统一严格 iff 定义 `near` 几何真值：
**`near_geom(p, P, δ) = true ⇔ d_P(p) <= δ`；`near_geom(p, P, δ) = false ⇔ d_P(p) > δ`**。

而输出网格位 `nearBoundaryMask` 的第 `b-1` 位在且仅在以下条件全部满足时为 `1`：
1. `boundary_rule_mode`（即规则字段 `near_boundary_mode`）为启用值（`mode = 1`；`mode = 0` 时 `nearBoundaryMask` 为 `null`，完全短路）；
2. 粒子该坐标点**在网格定义域内**（`domainValid[i] == 1`；域外点 `near` 恒为 `0`，且**从不执行**精确 SDF / 距离比较计算）；
3. 精确比较器返回结果满足 `compareBoundaryDistanceToDelta(b, x, y, z, δ) <= 0`（返回整数 `-1` 表示 `<`，`0` 表示 `=`，`+1` 表示 `>`）。

因此严格 iff 链条完整写为：
**对域内点：`bit_{b-1}(nearBoundaryMask) = 1 ⇔ d_P(p) <= δ`；对域外点：所有位恒 `0` 且不计算距离（`OD-02`）。**

### 1.2 明确禁止的实现行为（负面清单）

| 禁止项 | 具体表现（示例） | 为什么违反裁定 |
| --- | --- | --- |
| Epsilon 容差 | `Math.abs(d - δ) < 1e-12`、`d² < δ² + 1e-15`、`dist <= δ + eps` | 直接违反 `OD-P2F-02`，把严格边界区间人为扩宽/吞并 |
| 浮点距离先舍入再比较 | `fl(d) = Math.sqrt(...)` 或 `Math.hypot(...)` 后判断 `fl(d) <= δ` | 见 §5.1 精确反例：`d = δ + 2^-70` 严格 `> δ` 但 `fl(d) = δ` 会误判为 true |
| 坐标区间旁路（预计算带面） | 像旧 T-05 L871–873 那样用 `innerX/outerX` 区间比较代替精确距离判定；或在比较器里用近似包围盒代替精确距离 | 非等价 oracle，且违反统一精确 iff（`OD-08`） |
| 三态 / 回退 | 返回 `indeterminate`、`null`、`fallback_used`，或在超时/超预算时退回保守 L/U 距离或近似掩码 | 违反 `OD-08`（禁保守回退与三态）与 `OD-P2F-05 = A0`（不加回退/未定掩码数组） |
| 无法区分输入静默归类 | 区间跨 0 时直接返回 `near = true`（保守置 1）或 `near = false`（保守置 0），或把跨 0 当作 `d = δ` | 把未证明关系静默归入布尔值，违反严格 iff 与 `OD-P2F-02` |
| 无上限循环 | `while (intervalWidth > 0)`、`while (!separated) { refine(); }` 无显式 `depth_cap` / `K_CAP` 上限 | 存在不终止风险；必须证明终止并使用显式预算 + fail-closed |
| 改变 `δ` 字面量或做 fround 吸附 | 把 `rule.near_boundary_band_u` 替换成硬编码 `0.00433`、或把 `δ` 先 `fround` 再比（注意 `δ` 输入本身是 JS number，本来就是 binary64 值，再 `fround` 是幂等的，但若传入非 binary64 精度的运算结果须按其 binary64 值精确解释）；或将阈值强行吸附到十进制 `δ_dec` | 阈值必须取规则字段 `near_boundary_band_u` 的精确 binary64 有理值（§2.2） |
| 借用归属谓词做 near | 把 `near` 直接等同于 `regionContains` 或 `geomMask` 位 | `near` 是到边界的距离带（可跨内外两侧），与部件成员归属正交 |

---

## 2. PEM-1 几何模型与精确数值解释

### 2.1 `PEM-1` + `R-DEC` 模型（GPT 择优提案，标识 `R-DEC-ANALYTIC-CLOSURE-V1`）

- 部件几何闭域 `Ω_P ⊆ ℝ³` 定义为源码 `regionContains` 对应几何不等式所确定的**解析实数闭集**（`regionContains` 布尔谓词本身不改，归属四元组与体素语义哈希不受影响，符合 `OD-05 = C-5-A`）。
- `R-DEC`：几何模型中所有源码十进制字面量按其**精确十进制有理数值**解释（例如 `0.9 = 9/10`、`0.93 = 93/100`、`0.14 = 7/50`、`0.86 = 43/50`、`0.21 = 21/100`）；源码中的常数算术表达式在 R-DEC 下按精确十进制有理数四则运算求值（如 `0.068 + 0.002 = 7/100`、`(0.09 + 0.074)/2 = 41/500`）。
  - 注意区分源码中纯运行时变量运算与几何模型常数：`smoothstep(e0,e1,y)` 的多项式展开、`clamp` 的分段定义、`rotY` 中的 `c_0=cos(21/100), s_0=sin(21/100)` 均在实数域上精确定义（`cos/sin` 为精确实解析函数，不是 `Math.cos` 浮点近似）。
  - **与 binary64 `regionContains` 谓词差异的诚实声明**：由于源码浮点运算存在 IEEE 754 舍入，`Ω_P`（解析实闭域）的精确边界与 `regionContains(x,y,z)` 在任意 binary64 网格点上给出的布尔边界可能相差 `O(1e-17)`。`PEM-1` 规定 near 距离 `d_P(p)` 相对于解析闭域 `Ω_P` 精确定义（这正是可以写出严格代数/超越方程并做精确证明的前提——离散浮点点集 `{q: regionContains(q)===true}` 没有流形边界，无法定义连续欧氏距离 `d(p,∂Ω)`）。归属判定仍由原 `regionContains` 浮点代码执行，两者职责分离。

### 2.2 阈值 `δ` 的精确值与字面量

- 规则字段 `near_boundary_band_u` 当前默认字面量为 `0.004330127018922193`（`q12/ruleVersion.js` L30 `NEAR_BOUNDARY_BAND_U`），其 IEEE 754 binary64 精确有理值为：
  `δ_f64 = 624037069724317 / 144115188075855872 = 624037069724317 / 2^57`（分子为奇数，分母 `2^57`），十六进制为 **`0x1.1bc779ef0d4e8p-8`**。
- 十进制字面量本身的有理数解释 `δ_dec = 4330127018922193 / 10^18` 与 `δ_f64` 相差 `δ_f64 - δ_dec = 143209886741 / 549755813888000000000000000000 ≈ +2.6049726646488124×10^-19`。
- **规范规定**：比较器的阈值参数 `delta` 是一个 JS `number`（有限正数），比较器内部按 **`delta` 的精确 binary64 有理值**构造 `δ`（默认调用时即 `δ_f64`），绝不用十进制字符串 `δ_dec` 替代。`δ²` 精确为有理数 `624037069724317² / 2^114`（若传入其它 `delta` 则计算其精确 binary64 值的平方）。
- **δ 与 RV-1 规则版本的协调（已在 DOC-01/02/03 统一）**：`NEAR_SDF_RULE_BINDINGS` 内部绑定表只绑定 `near_sdf_rule ↔ form_constants_sha256`（以及内部参考 `geometry_model`），**不把 `near_boundary_band_u` 数值锁死在绑定表**；因为 `near_boundary_band_u` 本来就是 `RULE_FIELD_NAMES` 14 字段之一，自动进入 `canonicalRuleKey` 与派生 `rule.id`，同时允许 `buildRuleVersion({ near_boundary_band_u: 0.004330127018922193 + 1e-15 })`（`run_phase1_tests.mjs` L981 池化缓存测试）正常工作。比较器接受调用方传入的 `delta` 并按其精确值判定。

### 2.3 输入点坐标口径（E1 与纯函数的区别）

- `compareBoundaryDistanceToDelta(partId, x, y, z, delta)` 与 `partExactSdf(partId, x, y, z)`：接收有限 JS `number` 坐标，**按每个 number 自身的精确 binary64 有理值解释**（内部不做额外 `Math.fround`，但若传入值本身是 `fround` 结果则自然等于该值）。`partId` 必须为整数 `1..18`（否则抛 `E_INVALID_PART_ID`）；`x,y,z` 非有限抛 `E_INVALID_COORD`；`delta` 非有限或 `delta <= 0` 抛 `E_INVALID_GEOMETRY`。
- E1 调用点 `nearBoundaryMaskExactAt(x, y, z, rule)`：在 `attributeDense` 的 mode=1 域内分支调用。坐标口径遵循 `OD-01 = C-1-A`（`p_f32`）：
  - 在 `denseGrid.js` 中，`preValidateAndFlattenPos`（L197–227）已将输入写入 `Float64Array flat`，且对数组/`Float64Array` 输入写入的是 `Math.fround` 后的精确值（L219–224）。`attributeDense` L391 处的坐标变量来自 `flat`（即已是 `p_f32` 的 binary64 值）。
  - `nearBoundaryMaskExactAt` 入口对传入的 `x,y,z` 再做一次 `Math.fround(x)`（幂等：若已经是 `p_f32` 则值不变；若外部 E3 直接调用传的是普通 double，则按 `OD-01` 统一吸附到 `p_f32` 精度再判 near），然后传给 `compareBoundaryDistanceToDelta` 按精确 dyadic 值判定。
  - 纯原语夹具（`sphereSdf` / `nearBoundaryDiagnostic` 的 `synthetic_sphere_pure_sdf` 测试）不走 `fround`，直接用 JSON `input.p` 原 double 值（见 DOC-09）。三条坐标口径在 DOC-11 接口表中并列写清，避免混用。

---

## 3. 比较器输入输出契约与内部架构

### 3.1 对外返回契约（精确整数符号，非布尔近似）

`compareBoundaryDistanceToDelta(partId, x, y, z, delta)` 返回**且仅返回**整数：
- `-1`：精确满足 `d_P(p) < δ`（对应 `near` 几何真值 `true`）；
- `0`：精确满足 `d_P(p) = δ`（对应 `near` 几何真值 `true`，因为 iff 为 `<=`！）；
- `+1`：精确满足 `d_P(p) > δ`（对应 `near` 几何真值 `false`）。

**严格映射**：`near_geom = (ret <= 0)`。返回 `0` 表示精确等号成立、near 为 `1`（不是“未知”，不是“无法判定”）。返回类型为 JS 整数 number（值域 `{-1,0,1}`），不产生 `-0` 语义歧义（内部比较统一归一化为 `0`）。

**边界点短路**：若 `p ∈ ∂Ω_P`（精确位于边界上），则 `d_P(p) = 0 < δ`（因 `δ > 0`），故直接返回 `-1`（near = true）！注意不要把边界点返回 `0` 当作“距离等于 δ”——`0` 是距离与 `δ` 比较相等的意思，不是点距离等于 0！**为避免符号含义混淆，本规范定义返回值的含义是 `sign(d_P(p) - δ)`**：
- 点恰在边界上：`d_P(p) = 0`，因 `δ > 0` 故 `sign(0 - δ) = -1`（`< δ`，near = true）；
- 点严格在内部但距边界小于 `δ`：`d_P(p) < δ`，同样返回 `-1`（near = true）；
- 点距边界恰好等于 `δ`：返回 `0`（near = true）；
- 点距边界严格大于 `δ`：返回 `+1`（near = false）。
同时，`partExactSdf` 返回的精确带符号距离证书中 `distance_sign` 才是部件内外的符号（`-1` 内部、`0` 边界、`+1` 外部）。两者语义不同：前者比较的是**距离**与 `δ` 的大小，后者是**内外归属**符号。这一区分在 DOC-11 接口字段中显式标注（`boundary_distance_cmp` vs `distance_sign`）。

### 3.2 内部判定主流程（伪代码，【拟议设计】，非生产代码）

以下伪代码展示统一比较器如何在不计算浮点开方、不做代数数比大小的前提下完成判定：

```text
function compareBoundaryDistanceToDelta(partId, x, y, z, delta):
    1. 参数校验（partId 整数 1..18；x,y,z 有限；delta 有限且 > 0），否则抛对应 Q12Error
    2. 将 x,y,z 转为精确 dyadic 有理分数对 (BigInt n, BigInt d>0)，delta 转为精确 δ_f 分数对（或精确 δ²_f）
    3. 解析闭域成员精确判定（在精确有理/扩域不等式中计算，不用 binary64 regionContains 代替）：
       - 若 p 精确满足闭域边界等式 P_boundary(p) = 0 且 p 在有效面片域内：
            return -1            // d_P(p) = 0 < δ，精确边界短路，near=true
    4. 分情况调用该部件经过证明的候选生成器，得到有限非空候选集合 C 与每个候选的“距离平方与 δ² 比较原语”：
       - 对每个候选 k，直接计算精确符号 s_k = sign_k(d_k² - δ²) ∈ {-1, 0, +1}（§4 各精确域判号法）
       - 维护布尔 any_leq = 是否存在 s_k <= 0；all_gt = 是否所有候选都满足 s_k > 0
       - 运行期断言：候选数 >= 1，且 (any_leq === !all_gt)（非空有限集划分恒等式）
    5. if any_leq: return -1   或精确区分的返回值约定（见下方“返回值精细化选项”）
       else:       return +1
```

**返回值精细化说明**：伪代码第 5 步展示了 `<`/`>` 主分支，但若需要区分 `-1`（严格 `<`）与 `0`（精确 `=`），必须精确判断**全局最小距离平方是否等于 `δ²`**：
- 对**外部或内部点到边界距离** `d_P(p)`，令候选距离平方集合为 `D²_set = { d_k² }`。`d_P(p)² = min D²_set`。
- `min D²_set <= δ²` 当且仅当 `∃k: d_k² <= δ²`（无需先求最小值！）。
- 而 `min D²_set == δ²`（即返回 `0` 精确 tie）当且仅当：**`(∃k: d_k² == δ²)`**（因为最小值等于 `δ²` 蕴含至少一个候选达到 `δ²`；反之若有候选等于 `δ²` 且其它候选均 `>= δ²` 则最小值等于 `δ²`——注意若存在另一候选 `< δ²`，则 `min < δ²` 而非 `== δ²`！）。
  因此精确三值返回规则（在候选完备的前提下）为：
  - 若存在任一候选 `s_k < 0` ⇒ `min d_k² < δ²` ⇒ 返回 **`-1`**（near=true，证明类别 `regular_lt` / `singular_lt`）；
  - 否则（所有候选均 `s_k >= 0`），若存在任一候选 `s_k == 0` ⇒ `min d_k² == δ²` ⇒ 返回 **`0`**（near=true，证明类别 `regular_tie` / `singular_tie`）；
  - 否则（所有候选均 `s_k > 0`，`all_gt` 为真）⇒ `min d_k² > δ²` ⇒ 返回 **`+1`**（near=false，证明类别 `all_candidates_strictly_gt`）。
  这个三值判定**同样完全不需要在代数数之间求全局最小值**！只用每个候选相对固定有理数 `δ²` 的精确符号即可判定 `< δ`、`== δ`、`> δ` 三态关系——而返回的“三值”是**比较关系 `-1/0/+1`**（near 布尔值始终是 `(ret <= 0)`，绝不存在 near 的三态）。这一恒等式证明如下：
  1. 若有候选 `d_j² < δ²`，则 `min d_k² <= d_j² < δ²` ⇒ 严格 `<`（分支 1 正确）；
  2. 若无候选 `< δ²` 但有候选 `d_j² = δ²`，则所有 `d_k² >= δ²` 且某 `d_j² = δ²` ⇒ `min = δ²`（分支 2 正确）；
  3. 若所有 `d_k² > δ²` 且候选有限非空，则 `min d_k² > δ²`（分支 3 正确）。∎

  这是本规范最核心的算法定理之一（**固定有理阈值下的逐候选符号聚合定理**），把“计算并比较两个代数数的最小值”化简为“对每个候选做 `H_δ = A - δ²B` 相对固定多项式 `0` 的符号判定”。

---

## 4. 各精确代数域上的无开方符号判号规范

### 4.1 有理数域 `ℚ`（默认分支）

- 距离平方为有理数或 `d² - δ²` 为有理分式（椭圆奇异分支 `d_j²` 直接是有理数；圆台当 `ρ_p²` 为有理平方数时 `w ∈ ℚ` 直接在有理域算 `d²`）。
- 精确比较 `N/D` 与 `δ_num²/δ_den²`：计算 `BigInt` 差 `N * δ_den² - δ_num² * D`（`D > 0`），符号即为该 `BigInt` 的符号（`<0 → -1, ===0n → 0, >0 → +1`），不调用 `Number(...)` 转浮点。
- 有理平方检测 `sqrt_fraction_exact_if_square(q)`：当 `q >= 0` 且既约 `q = num/den` 时，`q` 为有理平方当且仅当 `num` 与 `den` 都是完全平方整数（`isqrt(num)² == num` 且 `isqrt(den)² == den`）。`BigInt` 整数平方根用牛顿有界迭代（初始界取 `2^ceil(bitlen/2)`，循环次数显式上界 `bitlen`）实现，不用 `Math.sqrt`。

### 4.2 二次扩域 `K = ℚ(w)`（`w² = q`，`q = ρ_p² >= 0` 有理数）

- 元素表示为 `Surd(a, b, q)` 对应 `a + b w`，其中 `a,b,q ∈ ℚ, q > 0`（若 `w_exact = sqrt(q)` 为有理数则直接用 `ℚ` 分支，故 `Surd` 分支只在 `q` 非有理平方时启用）。
- 四则运算：
  - 加/减：分量相加减；
  - 乘：`(a1 + b1 w)(a2 + b2 w) = (a1 a2 + b1 b2 q) + (a1 b2 + a2 b1) w`；
  - 除：乘以共轭并除以范数 `(a1 + b1 w) / (a2 + b2 w) = [(a1 a2 - b1 b2 q) + (a2 b1 - a1 b2) w] / (a2² - b2 q)`。分母范数 `N = a2² - b2 q` **不可能为 0**（因 `q` 非有理平方，若 `N=0` 则 `a2=b2=0`，即除数为零——代码先判除数是否 `is_zero()`，若是则抛内部算术不变量错误，绝不执行 BigInt 除零）。
- **无开方精确零判据与符号判据（`Surd.sign()`，已核对代码 L79–93）**：对实数 `α = a + b w`（其中 `w = +sqrt(q) > 0` 是正实平方根）：
  1. `b == 0`：返回 `sign(a)`（纯有理符号）；
  2. `a == 0`：返回 `sign(b)`（因 `w > 0`）；
  3. `a` 与 `b` 同号（`ab > 0`）：返回 `sign(a)`（两同号非零数之和同号）；
  4. `a` 与 `b` 异号（`ab < 0`）：比较精确有理数 `lhs = b² q` 与 `rhs = a²`：
     - `lhs > rhs` ⇒ `(b w)² > a²` ⇒ 绝对值大的是 `b w` 项 ⇒ 符号同 `b`；
     - `lhs < rhs` ⇒ `a² > (b w)²` ⇒ 符号同 `a`；
     - `lhs == rhs` ⇒ `|a| = |b| w` 且 `a,b` 异号 ⇒ **`α` 精确等于实数 0**，返回 `0`（即使 `q` 非平方有理数，等式 `lhs==rhs` 也只可能发生在 `a=b=0`；这里分支 3/4 已假设 `a,b≠0`，数学上非平方 `q` 时 `lhs==rhs` 不可能出现，若代码因 Bug 在此分支且 `q` 非平方仍可按精确平方根值判等——实际上若 `a,b≠0` 且 `a²=b²q` 则 `q=(a/b)²` 为有理平方，与前提矛盾，故该分支在 `q` 非平方时不会走到；即使走到返回 0 也与 `a+bw=0` 一致，逻辑自洽）。
- **二次扩域上的多项式 Sturm / 根隔离**（用于二次母线 `r(t)` 的圆台侧面驻点 `F(t)`）：
  - 采用 DOC-07 SC-05 的**有理超集隔离法**：在 `ℚ` 上对 `F_sq = U² - ρ_p² V²` 用 `isolate_real_roots` 隔离，再切成 `K` 上无多根交叉的清洁区间（`k_roots_in_open ∈ {0,1}` 并满足全局根数对账恒等式）；
  - 对每个 `cnt == 1` 的区间 `(l,u)`，直接调用 `K` 域上的 Sturm–Tarski 符号原语 `k_sign_at_isolated_root(F_sf, S_lat_minus_delta2, l, u)` 求 `S_lat(t) = D²_side(t) - δ²` 在唯一根 `t_r` 处的精确符号 `{-1,0,+1}`（`quadratic_field.py` 已实现 `k_sign_at_isolated_root`），区间端点满足 `F_sf(l)≠0, F_sf(u)≠0` 精确断言；
  - 对 `type="point"` 的精确有理点根 `m` 且 `F(m)==0`（`k_eval(F, m)` 为零），直接对 `S_lat(m)` 调用 `Surd.sign()`。
- **圆台距离平方是否需要另开域**：`D²_side(t_r)` 含 `w` 只到一次幂（因为 `D²_side = L²(t-t_p)² + r(t)² - 2 r(t) w + w²`，`w² = ρ_p²` 为有理数！所以 `D²_side - δ² = [有理部分] + [-2 r(t)] w`，在 `K=ℚ(w)` 中天然是 `Surd` 元素，其系数多项式 `S_rat(t)` 与 `S_surd(t)` 均为 `ℚ(t)` 有理式，对 `S_lat(t)` 在 `t_r` 求 `Surd` 值再调 `Surd.sign()` 或用 `k_sign_at_isolated_root` 结果均精确——`k_sign_at_isolated_root` 通过扩域 Sturm 链求余自动处理了 `Surd` 符号，无需手工拆 `a,b`）。

### 4.3 palm 超越扩域 `K_palm = ℚ(c_0, s_0)`（6 复杂部件中的 HAND 使用，当前未闭环）

- 元素表示为 `(U(c_0), V(c_0), D(c_0))`（`U,V,D ∈ ℚ[X]`，`D(c_0) ≠ 0`），域运算用 `s_0² = 1 - c_0²` 归约：
  `U_new = U_1 U_2 + (X² - 1) V_1 V_2` 对分子？准确写法：分子乘积展开为 `(U1 U2 + (1-X²)?)`——因 `s_0² = 1 - c_0²`，所以 `(U1+V1 s_0)(U2+V2 s_0) = (U1 U2 + (1-X²) V1 V2)`？**检查常数项**：代入 `s_0² = 1 - c_0²` 后，常数部分为 `U1 U2 + (1 - c_0²) V1 V2`，`s_0` 系数部分为 `U1 V2 + U2 V1`！（前面在 DOC-06 §6.3 写成了 `(X²-1)V1V2`，符号反了！正确为 `(1 - X²) V1 V2`：验证取 `c_0²+s_0²=1` ⇒ `s_0² = 1-c_0²`，故 `V1V2 s_0² = (1-c_0²)V1V2` 是 `+ (1-X²)`，绝非 `(X²-1)`。现在立即修正 DOC-06 中的这处符号笔误！）
- **零判据（`PROVEN`）**：先约去公共分母，精确判零等价于 `U(X) ≡ 0 ∧ V(X) ≡ 0`（检查两个多项式全部有理系数全为零）。
- **非零符号**：依赖 FIA Taylor 部分和 + Lagrange 余项区间 + **显式超越测度有理下界 `η_rat(H,deg)`** 给出预设有限上限 `K_CAP`。在 `CERT-HAND-TRIG-ETA` 闭环前，该分支整体状态为 `NOT-PROVEN`，且若在未完成证明的代码中遇到区间跨 0 达到预算，**必须 fail-closed 抛 `E_NEAR_SDF_INVARIANT_VIOLATION`，绝不静默归入 `0`、`+1` 或 `-1`**。

### 4.4 `K_palm` 乘法规约与判零一致性核对

在 `K_palm = ℚ(c_0, s_0)` 中以基底 `{1, s_0}` 表示元素 `α = U_1(X) + V_1(X) s_0`、`β = U_2(X) + V_2(X) s_0`（其中 `X = c_0`，`s_0² = 1 - c_0² = 1 - X²`），乘积的规范型系数为：

- `U_new(X) = U_1 U_2 + (1 - X²) V_1 V_2`
- `V_new(X) = U_1 V_2 + U_2 V_1`

DOC-06 §6.3 已同步修正为 `+ (1 - X²) V_1 V_2`（本包自检脚本会断言两份文档均不含错误的 `(X²-1)V_1V_2` 写法）。由于 `{1, s_0}` 在 `ℚ(c_0)` 上线性无关（Lindemann–Weierstrass 与赋值阶数奇偶论证见 DOC-06 §6.2），`U_new + V_new s_0 = 0` 当且仅当 `U_new(X) ≡ 0` 且 `V_new(X) ≡ 0`。这是纯有理多项式恒等式判定，无任何浮点舍入。

---

## 5. 舍入反例与禁用浮点捷径的实证

### 5.1 朴素 `fl(d) <= δ` 的反例（`R-CMP-ROUND-01`）

取精确距离 `d_exact = δ_f64 + 2^(-70)`（数学上严格 `d_exact > δ_f64`，near 应为 `false`）。由于 `δ_f64 ≈ 2^-8` 所在 binade `[2^-8, 2^-7)` 的 ULP 为 `2^-60`，半个 ULP 为 `2^-61`，而 `2^-70 < 2^-61`，故 IEEE-754 binary64 最近舍入给出：

```
fl(d_exact) = δ_f64  ⇒  fl(d_exact) <= δ_f64 为 true（误判！）
```

同理，取 `d_exact = δ_f64 - 2^(-70)`（严格 `< δ`，near 应为 `true`）虽碰巧 `fl(d) = δ` 判对，但任何“先算浮点距离再比较”的算法在结构上都无法区分这两个相差仅 `2^-69` 的点。因此**先计算 binary64 距离再比较**在本规范中被绝对禁止。

### 5.2 浮点超越函数与平方根不可用于精确恒等式

本包离线脚本（`scripts/check_math_hypot_rounding.mjs`、Node 实测记录于 `research-data/math-hypot-rounding-probe.json` 与 `research-data/node-facts-verification.json`）复核了以下事实：

1. `Math.hypot` 在部分精确可表示距离上会返回与精确平方根相差 1 ULP 的结果（具体反例与实测值见 `math-hypot-rounding-probe.json`）；本规范任何路径不得调用 `Math.hypot`、`Math.sqrt` 或 `Math.pow` 参与精确判号。
2. V8 的 `Math.cos(0.21)`、`Math.sin(0.21)` 对应的精确 binary64 有理数满足 `c² + s² - 1 ≈ +4.3477556e-17 ≠ 0`（精确分数非零）。因此若用浮点 `Math.cos`/`Math.sin` 构造 palm 旋转，会破坏 `s_0² = 1 - c_0²` 的精确代数关系；本规范统一采用 R-DEC 精确字面量 `α = 21/100`（或 `-21/100`），在超越域 `K_palm` 中严格满足 `c_0² + s_0² = 1`。

---

## 6. 精确 tie 族、非 dyadic tie 不可能性与真实部件测试原则

### 6.1 合成球 dyadic tie 族（可精确复现的 `d = δ`）

取合成球半径 `R = 1/64 = 2^-6`（hex `0x1p-6`），球心 `C = (0,0,0)`。精确计算（纯 Python `Fraction` 核验，结果存于 `research-data/synthetic-sphere-tie-family.json`）：

- 内侧 tie 距离 `r_in = R - δ_f64`：
  - 精确十进制：`0.011294872981077807`（精确分数为整数除以 `2^57`，分母分子已约分核实）
  - 精确 binary64 hex：`0x1.721c43087958cp-7`（位于 binade `[2^-7, 2^-6)`，ULP = `2^-59`）
  - `r_in` 本身就是精确 binary64！其上方相邻 binary64 `nextUp(r_in)` 与 `r_in` 的精确差为 `2^-59`，下方相邻 `nextDown(r_in)` 差 `-2^-59`。
- 外侧 tie 距离 `r_out = R + δ_f64`：
  - 精确十进制：`0.019955127018922193`
  - 精确 binary64 hex：`0x1.46f1de7bc353ap-6`（位于 binade `[2^-6, 2^-5)`，ULP = `2^-58`）
  - `nextUp(r_out) - r_out = 2^-58`，`r_out - nextDown(r_out) = 2^-58`。

因此，对合成球 `(C=(0,0,0), R=1/64)` 及沿 ±x、±y、±z 六个坐标轴方向、距离取 `r_in` 或 `r_out` 的 **12 个轴向精确 tie 点**（JSON 中 `axial_exact_ties` 共 12 条），均有：

- `d_exact = r_in` 或 `r_out`，严格 `d_exact - δ_f64 = 0` ⇒ 比较器必须返回 `0`，`near = (cmp <= 0) = true`；
- 沿径向向外移动 1 ULP（`nextUp`）：距离严格增加 `2^-59` 或 `2^-58` ⇒ 比较器必须返回 `+1`，`near = false`；
- 沿径向向内移动 1 ULP（`nextDown`）：距离严格减少 `2^-59` 或 `2^-58` ⇒ 比较器必须返回 `-1`，`near = true`。

这 36 个点（12 tie + 12 nextUp + 12 nextDown）构成严格 iff 的**最小确定性边界单元测试集**，全部坐标为 binary64 原值、不经过 `Math.fround`（或本身已是 float32 可精确表示的值——测试时需区分纯原语接口与 E3 接口的坐标口径，见 §3）。

### 6.2 非 dyadic 坐标精确 tie 不可能性定理（`PROVEN`）

**定理 T-TIE-1**：设实平面 `Π: n·x = c`（单位法向或一般非零法向均可，距离为 `|n·p - c|/||n||`），若约分后的常数项 `c = A/B`（`gcd(A,B)=1`, `B>0`）满足 `5 | B`，则对任意精确 binary64 点 `p` 与精确 binary64 法向分量，距离 `d` 若为 dyadic 有理数，则 `d ≠ δ_f64` 且平面偏移 `c ± δ_f64` 也不是精确 binary64 值。

**证明**：`δ_f64 = m_δ / 2^57`，其中 `m_δ = 624037069724317` 为奇数（故分子分母已互素，分母精确为 `2^57`）。考虑 `c + δ_f64 = (A·2^57 + m_δ·B)/(B·2^57)`。考察分子模 5：因 `5 | B`，有 `m_δ·B ≡ 0 (mod 5)`，而 `2^57 ≡ 2 (mod 5)`（因 `2^4 ≡ 1`，`57 = 4·14+1`），故分子 `≡ 2A (mod 5)`。由于 `gcd(A,B)=1` 且 `5|B`，必有 `5 ∤ A`，从而分子 `≡ 2A ≢ 0 (mod 5)`。因此约分后分母仍含素因子 `5`，绝不可能是 `2^k`（dyadic 有理数的约分母只能是 2 的幂）。对 `c - δ_f64` 分子为 `A·2^57 - m_δ·B ≡ 2A ≢ 0 (mod 5)`，同理成立。∎

**补充实测**：对本模型 18 个真实帽/球/躯干的常数平面（如法向为坐标轴、偏移为源码十进制有理数 `c`），用精确 `Fraction` 计算 `c ± δ_f64` 后用最近偶舍入转为 binary64，再回算精确差值：全部 18 个偏移量的舍入误差非零（量级 `~10^-19`，例如 `3/2^57`）。这说明**在真实部件几何上硬凑 binary64 精确 tie 点几乎必然失败**，绝不能把四舍五入后的“近似 tie 点”当作精确 tie 测试。

### 6.3 真实部件 tie 与边界测试的正确分层

| 层级 | 对象 | tie 构造方式 | 状态口径 |
| :--- | :--- | :--- | :--- |
| L-A 纯原语代数层 | 椭球、圆台、HEAD/TORSO 局部解析原语（接口接收实数/精确参数或二次域元素） | 在实数模型中用代数构造使候选点满足 `H_δ(λ)=0` 或 `F_sq(t)=0` 的根，或用精确有理参数化使距离平方恰等于 `δ²`（如椭球取特殊对称点解析求解） | 设计层方法，软件实现后测试，当前 `NOT-RUN` |
| L-B binary64 点级层 | `compareBoundaryDistanceToDelta`（接收 binary64 `x,y,z`） | 真实部件上以**已证明的解析法向/支承超平面**在精确实数域构造点 `p_0`（其到边界距离精确为 `δ`），再证明最近 binary64 邻域中哪些点满足 `<δ`、`>δ`（用 FIA 精确区间与符号判据逐点证明） | 仅证明为 `<` 或 `>` 的点可写入断言；未证明精确相等的点**严禁断言 `==0`** |
| L-C 合成夹具层 | `sphereSdf` / 合成椭球等 dyadic 参数原语 | 直接采用 §6.1 的 12 tie + 24 邻点（全部 binary64 精确） | 精确断言 `-1/0/+1` 与 `true/false` |

---

## 7. 有限终止性与 fail-closed 规范

### 7.1 根隔离树的严格有限性（无递归、无无界循环）

本包 `scripts/exact_math.py` 中 `isolate_real_roots` 的终止性由以下不变量保证：

1. **分离度下界**：对整系数化后的非零多项式 `p`（次数 `d ≥ 1`），Cauchy 根界 `R = 1 + max_{i<n} |a_i|/|a_n|`，`M = 2R`，`sep ≥ 1/(lead^{d-1} M^{pairs-1})`（`pairs = d(d-1)/2`）是严格正有理数，且 `sep` 小于任意两个不同实根之距（亦小于根到非根本身有理测试点的最小间距在隔离语义下所需的精度阈值——实现中以 `depth_cap` 直接约束区间长度）。
2. **深度硬上限**：`depth_cap = ceil_log2(W_0 / sep) + 2` 为有限正整数。所有隔离子区间宽度每次二分减半，故深度达到 `depth_cap` 的节点区间宽度 `≤ W_0 · 2^{-depth_cap} < sep`。宽度小于 `sep` 的区间至多含一个实根，不会继续分裂出含根新区间（除中点恰为根的精确整除终止情形）。
3. **节点总数硬上界**：深度不超过 `depth_cap` 的二叉树节点总数不超过 `2^{depth_cap+1} - 1`，而实现另设 `node_budget = 2^{depth_cap+2} - 1`（严格大于树最大可能节点数）。因此**不存在无限二分的可能**；若触发 `node_budget` 或栈异常，属于实现不变量被破坏，必须 fail-closed。
4. **无递归实现**：采用显式 `list` 栈迭代，不消耗 Python/JS 调用栈，杜绝栈溢出导致的非确定性中断。

### 7.2 Sturm 链与代数数判号的终止性

- `general_sturm_chain`：每次余式取负后次数严格下降（`deg r_{i+1} < deg r_i`），非负整数次数严格递减必在 `≤ deg P + 1` 步内终止于常数或零多项式。
- `taq_sturm_tarski` / `sign_at_isolated_root`：在 `cnt == 1`（区间内 `P_sf` 恰有 1 个实根，由 Sturm 计数精确断言）前提下，计算 `n_pos, n_neg`（`S(r) > 0`、`S(r) < 0` 的根数，由 Sturm–Tarski 定理对一般 Sturm 链精确给出）。因区间内只有 1 个根，`n_pos + n_neg ≤ 1` 恒成立，故 `taq = n_pos - n_neg = 0` **当且仅当** `S(r) = 0`。这是无近似、无误差容限的精确等号判据。
- `Surd.sign()`（二次域 `ℚ(w)`，`w² = q ∈ ℚ_{≥0}`）：对 `a + b w`，依次检查 `b == 0`（退化为有理数符号）、`a == 0`（取 `b` 的符号）、`a,b` 同号（取公共符号）、异号（比较非负有理数 `b² q` 与 `a²` 的大小）。全部为精确有理比较，**不开平方、不取浮点近似**，天然有限终止且零误差。

### 7.3 异常与预算耗尽时的强制行为

| 情形 | 允许的行为 | 严禁的行为 |
| :--- | :--- | :--- |
| `partId` 不在 1–18 整数范围 | 抛 `E_INVALID_PART_ID` | 返回 `0` 或 `false` 掩盖错误 |
| 坐标非有限数（`NaN`/`±Infinity`/非 number） | 抛 `E_INVALID_COORD` | 当作域外返回 `near=0` |
| `delta` 非有限非负数或规则版本/绑定不匹配 | 抛 `E_RULE_VERSION_MISMATCH` 或 `E_INVALID_GEOMETRY` | 自动替换为默认 `δ` 继续算 |
| 根隔离预算耗尽、区间端点重合歧义、代数系数非零但 FIA 区间跨零且达 `K_CAP` | 抛新增的 `E_NEAR_SDF_INVARIANT_VIOLATION`（fail-closed） | 把未判明点当作 `near=0` 或 `near=1`；调用方 `try/catch` 后吞掉异常改写掩码 |
| 代码路径出现未实现的几何分支（G2 前阶段） | 显式抛 `E_INVALID_GEOMETRY` 或保持模块未接入 | 回退到旧近似 SDF（`diagnosticSdfForPart`） |

**关键约束（写入未来代码审查清单）**：在 `denseGrid.js` 或测试运行器中调用精确比较器时，**严禁使用 `try { ... } catch (e) { maskBits = 0; }` 之类的吞错写法**。任何 `E_NEAR_SDF_INVARIANT_VIOLATION` 必须向上传播使本次 `attributeDense` 运行整体失败，以确保产出中不存在“部分点精确、部分点被静默清零”的混合掩码。

### 7.4 未来性能优化的严格前置条件（当前仅为提案）

若未来在 G6 性能阶段需要减少 `BigInt` 区间运算量，唯一允许的无损加速是**可证明的等价粗筛**：用精确区间算术（FIA）计算距离平方的严格下界 `L_d2` 与严格上界 `U_d2`（区间外端点向外取整），当 `U_d2 < δ²`（有理数严格比较）时可不经根隔离直接断定该候选 `< δ`，当 `L_d2 > δ²` 时可断定该候选 `> δ`；只有当 `δ² ∈ [L_d2, U_d2]` 时才进入精确代数判号。此粗筛数学上是恒等变换（不改变任何一点的输出真值），但在粗筛逻辑本身完成软件级区间正确性证明前，仍属 `GPT-BEST-CHOICE-PROPOSAL`，不得在 P-R&D 阶段混入核心语义验证。

---

## 8. 与 G1 草案（DOC-04）及接口文档（DOC-11）的一致性索引

1. **δ 的来源**：比较器与 `nearBoundaryMaskExactAt` 使用的 `delta` 一律取自传入 `rule.near_boundary_band_u`（binary64 转精确有理数），与 DOC-04 中 `OD-06`/`M-VER-2` 的“不锁死 δ 数值、只绑定几何形式常量哈希”原则一致，兼容运行器中以 `near_boundary_band_u + 1e-15` 构造规则变体测试池化缓存隔离的既有用例。
2. **near 真值口径**：18 部件统一严格 `near_bit = 1 ⇔ cmp <= 0`（其中 `cmp = sign(d_P(p) - δ)`），不区分内外符号（`d_P` 为无符号欧氏边界距离，域内 `d_P>0`、边界 `d_P=0`、域外 `d_P>0`），与 DOC-04 的 `near_bit_semantics` 一致。域外点（`!regionContains`）按 OD-02 在网格层恒写 `0` 且不调用本比较器。
3. **证书对象不进入 near 热路径**：`partExactSdf` 返回的冻结证书对象供审计、调试和离线证明使用，其 `boundary_distance_sq` 字段可能为代数数描述结构；E1 网格循环只调用 `nearBoundaryMaskExactAt` / 内部比较内核，避免对象分配导致 NP-12（内存/时间目标）进一步恶化。
4. **测试断言分离**：DOC-09 的纯球夹具（`sphereSdf` + `nearBoundaryDiagnostic`）检验的是 `iii+i` 下浮点纯函数基线期望修订，与本文件针对 18 部件真实几何的精确比较器属于两条独立验证轨道，不得混用期望来源。
