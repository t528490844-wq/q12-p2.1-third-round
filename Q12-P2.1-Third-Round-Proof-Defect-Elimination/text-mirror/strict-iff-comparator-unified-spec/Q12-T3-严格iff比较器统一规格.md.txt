# Q12-T3 统一严格 iff 比较器规格（专项 2.3 输出语义统一）

> 状态：研究规格与准备材料的技术澄清稿（消除自相矛盾表述，不改变 Owner 已裁定的数学语义 `near ⇔ d_P(p)≤δ` 与 `OD-01` E3 `p_f32` 语义）。本文件不修改任何冻结 Schema、生产代码或 DRAFT 配置；涉及冻结项的内容仅作影响分析。
> 机器验证：`unified-comparator-verification.json`（`all_ok=True`，SHA-256 `2d0c2a472bfdf481e1cc6bfc92e98f675d5337286d19cfea5507ec4e94532ac0`；对应 run id `OWNT3_spec7_unified_comparator_verify`，`exit_code=0`；早期 spec1–spec6 为测试夹具脚本自身构造错误失败，日志与 meta 全部保留）。Schema 文件 `part-exact-sdf-certificate.schema.json`（SHA-256 `2accc38306b81163902e7e84b7c44e86e389cbd04bdfffa0f18fce984b451899`）。

## 1. 无符号边界距离与内外边界分类（要求 1、2）

设 `Ω_P ⊂ ℝ³` 为部件 `P`（`partId ∈ {1,…,18}`）在 R-DEC 精确几何模型下的闭集（18 部件并集 `Ω = ∪_P Ω_P`），对点 `p=(x,y,z)`：

- **无符号边界距离**：`d_P(p) := dist(p, ∂Ω_P) = min_{q ∈ ∂Ω_P} ‖p−q‖₂`（欧氏范数，非负实数，`d_P(p) ≥ 0`；因 `∂Ω_P` 为非空紧集，最小值可达）。注意不是 `d(p, Ω_P)`（后者对内部点恒 0，会毁掉内部到边界的距离），也不是 `partExactSdf` 之外的任何有符号浮点量。
- **内外边界拓扑分类**（闭集拓扑标准定义）：
  - 严格内部 `p ∈ int Ω_P`（存在开球 `B(p,r) ⊆ Ω_P`）；
  - 拓扑边界 `p ∈ ∂Ω_P = Ω_P ∩ closure(ℝ³\Ω_P)`（闭集 `Ω_P` 满足 `∂Ω_P = Ω_P \ int Ω_P`，故边界点必属于闭集 `Ω_P`）；
  - 严格外部 `p ∉ Ω_P`（等价 `p ∈ int(ℝ³\Ω_P)`，因 `Ω_P` 闭）。
- `inside_or_on` 为布尔字段：`true` 当且仅当 `p ∈ Ω_P`（闭集成员，含边界），`false` 当且仅当 `p ∉ Ω_P`。它与 `distance_sign` 的不变量：`distance_sign ∈ {-1,0} ⇔ inside_or_on = true`；`distance_sign = +1 ⇔ inside_or_on = false`。

## 2. `distance_sign` 的真实含义与带符号距离是否入正式接口（要求 3、4）

- **`distance_sign` 精确定义（SDF 侧向符号，沿用 UP DOC-11 L81–95 与 Owner 铁律）**：
  `distance_sign = -1` 若 `p ∈ int Ω_P`；`= 0` 若 `p ∈ ∂Ω_P`；`= +1` 若 `p ∉ Ω_P`。
  代码内部变量建议名 `sdf_side_sign` 以消除歧义，对外 JSON 键名保持 DOC-11 冻结 Schema 的 `distance_sign`（**不改冻结 Schema 字段名**）。
- **为什么 R2 两种定义都错**（反例/值域证明）：
  1. R2 `08-STRICT-IFF-COMPARATOR` L21 写 `distance_sign = sign(d(p,∂Ω_i))`：因 `d(p,∂Ω_i) ≥ 0`，数学上 `sign(d)` 只能取 `0`（`d=0`）或 `+1`（`d>0`），**永不取 `-1`**；无法区分内部与外部，内部中心点会被误判为 `+1`（外部）。
  2. R2 G2 L69 伪代码 `signExact(min_k dist2(c,P))`：`dist2` 是平方距离非负，`signExact` 同样只能输出 `0` 或 `+1`；且对所有非边界点（内点、外点）一律给 `+1`，丢失了 `-1` 内点信息。
- **带符号距离 `sdf_signed` 是否属于正式接口**：**不属于**。正式数值接口不返回带符号浮点距离数值（生产 near 判定与 `cmp` 只需要无符号距离平方 `d_P(p)²` 与 `δ²` 的符号比较，以及 `distance_sign` 这一离散拓扑符号）。带符号距离仅在数学证明中作为概念出现（`sdf_signed(p)` 内负、边界 0、外正，且 `|sdf_signed(p)| = d_P(p)`），**不得**在 G2 未经审批擅自新增为返回字段或新导出函数。

## 3. 平方距离、`cmp`、`near` 与边界短路的关系（要求 5）

- `boundary_distance_sq` 是无符号边界距离的**平方** `d_P(p)²`，单位 `u²`。当为有理数时是约分最简分数 `{kind:"rational", n, d}`（`n≥0` 整数串、`d>0` 正整数串、`gcd(|n|,d)=1`，`n=0` 规范为 `"0"/"1"`）；当为代数数时给出最小/零化多项式分子（升幂非零整数串，首项非零）与**开区间**内恰含唯一根（Sturm 计数=1，区间端点非根）的 `isolating_interval`（有理端点 `lo_num/lo_den, hi_num/hi_den`，`lo<hi`）。该判别联合结构与 DOC-11 L81–95 一致。
- 精确距离与平方距离关系（`δ>0` 时严格等价）：
  `d_P(p) < δ ⇔ d_P(p)² < δ²`；`d_P(p) = δ ⇔ d_P(p)² = δ²`；`d_P(p) > δ ⇔ d_P(p)² > δ²`（因平方函数在 `[0,∞)` 严格单调递增）。
- **比较结果 `cmp` 精确定义**：`cmp := sign_exact(d_P(p) − δ) ∈ {-1, 0, +1}`（也等于 `sign_exact(d_P(p)² − δ²)`）。
- **`near` 与 `near_bit`**：`near(p,δ) = (cmp ≤ 0) = (d_P(p) ≤ δ)`，`near_bit = 1` 当且仅当 `cmp ≤ 0`。多候选固定阈值符号聚合（无需比较代数数求全局 min，DOC-08 L112–123）：
  - 任一候选 `s_k = sign(d_k² − δ²) < 0` ⇒ `cmp = -1`；
  - 否则若任一候选 `s_k = 0` ⇒ `cmp = 0`；
  - 否则全部候选 `s_k > 0`（`all_gt`）⇒ `cmp = +1`。
  - 划分不变量：`any_leq === !all_gt`（其中 `any_leq := ∃k, s_k ≤ 0`）。本包脚本在 363 组符号向量上穷举核对聚合等价性，全部通过。
- **精确边界短路（`p ∈ ∂Ω_P`）**：`d_P(p) = 0`，对一切合法 `δ > 0` 有 `0 < δ`，故 **`cmp = -1`、`distance_sign = 0`、`near = true`、`inside_or_on = true`**。
  - 由此纠正 UP DOC-08 L193 的文字混淆（“边界点 `d=0` 由短路返回 `-0/+0` 语义的 `sign=0`”）：`sign=0` 指的是 `distance_sign`（SDF 侧向符号），**不是 `cmp`**；若把 `cmp` 在边界短路写成 `0` 就违反了 `near ⇔ d≤δ`（在边界且 `δ>0` 时必须 `near=true` 但 `cmp=0` 会同时让内部近点无法区分等号——实测可达 `(distance_sign,cmp)` 恰为 7 对：`(-1,-1),(-1,0),(-1,+1),(0,-1),(+1,-1),(+1,0),(+1,+1)`，不可达对恰为 `(0,0)` 与 `(0,+1)`，本包已构造全部 7 对精确见证点并写入 `unified-comparator-verification.json`）。

## 4. `δ` 的量纲、定义域与允许取值（要求 6）

- **量纲与单位**：`δ` 是模型长度单位 `u` 的线性长度阈值（与坐标 `x,y,z`、`near_boundary_band_u` 同量纲 `u`）；比较时必须 `d²`（`u²`）对 `δ²`（`u²`），严禁拿 `d²` 与 `δ` 比较。
- **接口输入域**：正式比较器 `compareBoundaryDistanceToDelta(partId, x, y, z, delta)` 的 `delta` 接受**任意有限 JS `number` 且满足数值 `delta > 0`**（不限于 `{δ_dec, δ_f64}` 两个值——规则常量 `near_boundary_band_u` 是 14 规则字段之一，runner L981 存在 `+1e-15` 变体测试）。函数内部取其精确 binary64 dyadic 有理值（例如 `0.004330127018922193` 的精确值为 `δ_f64 = 624037069724317/2^57 = 624037069724317/144115188075855872`，hex `0x1.1bc779ef0d4e8p-8`）。非 `number`、布尔、NaN、`±Infinity`、`-0`、`0`、负数均抛 `E_INVALID_GEOMETRY`。
- **`δ_dec` 的地位**：`δ_dec = 4330127018922193/10^18 = 0.004330127018922193` 的十进制有理精确值（非 binary64 dyadic 数），仅用于 R-DEC 十进制参考语义说明，**不得**用字符串 `δ_dec` 替换调用者传入 binary64 `delta` 的精确 dyadic 值（UP DOC-08 L62/L275 明令禁止）。
- **数值勘误**：`δ_f64 − δ_dec = 143209886741 / 549755813888000000000000000000 = +2.6049726646488124…×10^-19`（正数，分子奇、2 的幂分母已约分）。R2 比较器 L9 写“差约 `1.7e-18`”错误（差约 6.53 倍），已在历史勘误中记录。

## 5. 精确等号 `d=δ` 行为（要求 7）

- 当且仅当精确证明 `d_P(p) = δ`（即 `d_P(p)² = δ²` 在 `ℚ` 或精确代数域判零成立）时返回 `cmp = 0`、`near = true`、`near_bit = 1`。
- 当 `p ∈ ∂Ω_P` 时 `d_P(p)=0≠δ`，**永远**返回 `cmp=-1`（见上）。
- 精确 tie 邻域行为（本包在半径 `R=1/64` 精确球夹具上实测验证 36 点 tie 族）：
  - 内点 tie `r_in = R−δ_f64` 与外点 tie `r_out = R+δ_f64` 均为精确 binary64 dyadic（hex `0x1.721c43087958cp-7` 与 `0x1.46f1de7bc353ap-6`）；tie 点本身 `cmp=0`；
  - 内点 tie 沿径向**向外 1 ULP**（朝向边界，`d` 减小）⇒ `cmp=-1`；向内 1 ULP ⇒ `cmp=+1`；外点 tie 向外 1 ULP ⇒ `cmp=+1`，向内 1 ULP ⇒ `cmp=-1`（脚本修正了早期把内/外 `nextUp` 期望混写同一符号的夹具笔误，修正记录保留于 spec5/spec6 日志）。
- **禁止先转 binary64 再比**：反例 `R-CMP-ROUND-01`（DOC-08 L171 族）——取 `d_exact = δ_f64 + 2^-70`，精确关系 `d_exact > δ`（应 `cmp=+1, near=false`），但 `fl(d_exact) = δ_f64`（舍入到最近 binary64 等于 `δ`），若先算 `fl(d)` 再判 `fl(d) ≤ δ` 会误判 `near=true`。同样禁止 `Math.hypot`/`Math.sqrt`/`Math.pow` 参与精确 `near` 判号路径，禁止 `epsilon` 容差判等、区间宽度阈值判等或 `nextUp` 吸附。
- 注：`fl(d_exact)` 反例证明的是数值比较路径性质；若查询坐标本身为 binary64（dyadic 有理点），椭球/圆台边界距离可以是非有理代数数，只要 `d²` 与 `δ²` 在精确域判号即可覆盖一切 binary64 查询点。

## 6. 返回状态、比较结果与错误状态全集（要求 8）

- 成功返回（无异常抛出）：
  - `compareBoundaryDistanceToDelta`：返回普通 JS 整数 `-1` / `0` / `+1`（严格 `===` 区分；返回值域封闭 `{-1,0,+1}`）。
  - `partExactSdf`：返回单个 JSON 对象，字段与 `part-exact-sdf-certificate.schema.json` 完全一致（禁止 G2 伪代码的 3 键精简对象——本包实测 G2 对象 `{"distance_sign":0,"cmp":-1,"proof_kind":"boundary_short_circuit"}` 被统一 Schema 以缺少必填字段拒绝）。`cmp` 是否放入 `partExactSdf` 证书？统一裁决见 §8：DOC-11 v1 Schema 未含 `cmp` 时由 `compareBoundaryDistanceToDelta` 返回；若 Schema 含 `cmp` 则二者必须一致，**不得**在违反 Schema 的额外字段里私塞 `cmp`/`proof_kind`（本包 Schema 严格按 DOC-11 字段集，校验 `additionalProperties:false`）。
- 失败状态（抛异常，不返回伪 `near`/`cmp`）：
  - `E_INVALID_PART_ID`：`partId` 非整数或不在 `1..18`（复用现有码，G1 DRAFT `reuse_existing`）。
  - `E_INVALID_COORD`：`x/y/z` 非 `number`、布尔或非有限（`NaN`、`±Infinity`）。注意原语 `partExactSdf`/`compareBoundaryDistanceToDelta` 对 `1e300` 等有限大数**不抛错**（按其 dyadic 精确值计算，本包实测 `1e300` 返回 `cmp=+1`）；而 E3 点级接口先 `Math.fround(x)`，`fround(1e300)` 溢出为 `Infinity` ⇒ E3 层抛 `E_INVALID_COORD`（本包模型实测复现两种接口对 `1e300` 的不同行为）。
  - `E_INVALID_GEOMETRY`：`delta` 非有限正数（`≤0`、`-0`、NaN、Infinity）或几何退化参数非法（复用现有码）。
  - `E_RULE_VERSION_MISMATCH`：E3 层规则版本校验失败、未知 `near_sdf_rule`、`form_constants_sha256` 绑定不匹配或传入禁止的 `overrides.id`（复用现有码；顺序：`validateRuleVersion(rule)` 先于坐标检查——本包已核对 E3 顺序不变量）。
  - `E_GUARDED_DISABLED`：`boundary_guard_enabled === true`（GATE-GUARD 保持关闭，复用现有码）。
  - `E_NEAR_SDF_INVARIANT_VIOLATION`（**拟议新增，DRAFT `proposed_new` 中标注“【拟议设计】”，未获冻结授权**）：内部精确代数证书不变量失败（Sturm 计数不符、根隔离超预算、已证 `K_CAP` 后区间仍含 0、多项式次数超上界等）。触发该错误时 fail-closed 抛异常，**严禁 catch 后默认返回 `near=0` 或 `near=1`**；在 G2 签署前软件证书须证明合法输入下其可达次数为 0。若未获授权，不得把该码写入生产白名单；影响分析见 §8。
  - 从 FPL-04 退役的码 `E_SDF_UNAVAILABLE` / `E_SDF_PART_NOT_CERTIFIED` 不得使用。

## 7. 统一伪代码、Schema、测试预期与未来接口（要求 9）

统一伪代码（R-DEC 精确模型；所有算术在 `ℚ` / 精确二次或超越有序域 `K` 上进行，常量按 R-DEC 精确十进制有理值）：

```text
function compareBoundaryDistanceToDelta(partId, x, y, z, delta):
    assert_part_id_1_to_18(partId)            # else throw E_INVALID_PART_ID
    px, py, pz = exact_dyadic_of_binary64(x, y, z)   # each must be finite number else E_INVALID_COORD
    if type(delta) != Number or not isFinite(delta) or delta <= 0:
        throw E_INVALID_GEOMETRY               # 包含 -0 与 0
    dlt = exact_dyadic_of_binary64(delta)      # δ 的精确值，单位 u
    # 注意：此处调用 regions.js 私有零分配精确候选核 _compareBoundaryExactCore，绝不调用公开 partExactSdf（避免逐粒子对象分配）
    # 等价数学步骤：取得完备真实边界候选平方距离集合 S（已由候选完备性定理保证）
    S = exact_candidate_squared_distances(partId, px, py, pz)  # 非空、完备、已剔除 ∂Ω 内部遮挡候选
    cmps = [sign_exact(d2 - dlt*dlt) for d2 in S]
    cmp = -1 if any(c < 0 for c in cmps) else (0 if any(c == 0 for c in cmps) else 1)
    assert cmp == sign_exact(cert.boundary_distance_sq_value - dlt*dlt)
    return cmp                                  # ∈ {-1, 0, +1}

function partExactSdf(partId, x, y, z):
    # 参数校验同上（delta 不涉及）；若 p ∈ ∂Ω_P 精确有理/代数判据成立 => 短路 d²=0
    if is_exact_boundary_of_part(partId, px, py, pz):
        return cert_v1(partId, px, py, pz, distance_sign=0, inside_or_on=true, d2_sq=0)
    P_in = is_exact_strict_interior_of_part(partId, px, py, pz)
    d2_min = exact_boundary_distance_sq_via_complete_candidates(partId, px, py, pz)
    # 等价性引理（紧集 + 边界分解）：p∉∂Ω_P 时 d(p,∂Ω_P) 由有限完备候选集取得最小值
    ds = -1 if P_in else +1
    return cert_v1(partId, px, py, pz, distance_sign=ds, inside_or_on=(ds != +1), d2_sq=d2_min)

function nearBoundaryMaskExactAt(x, y, z, rule):
    # E3 公开点级接口：先 validateRuleVersion(rule)（失败抛 E_RULE_VERSION_MISMATCH），再 qx=Math.fround(x)…（非有限或 fround 非有限抛 E_INVALID_COORD），然后按 qx,qy,qz 的 dyadic 精确值调核心比较器，bit=(cmp<=0)。
```

接口参数顺序说明（消除 R2/UP 多版本签名歧义）：UP DOC-11 草案采用 `compareBoundaryDistanceToDelta(partId, x, y, z, delta)` 与 `partExactSdf(partId, x, y, z)`（本文统一采用这一 5 参/4 参标量签名，便于 JS number 类型校验且避免临时数组分配）；R2 G2 曾写 `partExactSdf(partId, p)` / `compareBoundaryDistanceToDelta(partId, p, delta)`。这是签名形态差异，属于冻结接口定稿前必须统一的影响点（见 §8）。未来目标落点：`q12/regions.js` 内部私有辅助函数（白名单内文件，不新建模块、不改 `hash.js`）；是否导出及导出数量（`regions.js` 34→37 等）须经 G1 显式批准与 Owner D-20 授权，当前生产代码（34 导出）中不存在上述三个函数。

## 8. 冻结 Schema / 接口影响分析（不擅自修改）

1. **结论：按 DOC-11 既有 `q12-part-exact-sdf-certificate/v1` 字段集对齐，无需修改已冻结 Schema 字段语义**；R2 G2 的 3 键对象与 R2 L21 的 `sign(d)` 属伪代码错误，修正伪代码即回归 DOC-11。本包 `part-exact-sdf-certificate.schema.json` 是对 DOC-11 结构的机器可校验表达（未改动 Owner 数学语义）。
2. **仍待 Owner/G1 正式签署的影响点**（本任务只报告，不擅改）：
   - G1 规格锁当前文件名为 `Q12-P1-G1-approved-spec-lock-DRAFT.json`（`draft_only` 性质，`error_codes_whitelist` 位于 `gpt_best_choice_proposals` 下），`E_NEAR_SDF_INVARIANT_VIOLATION` 标记为 `proposed_new` / `【拟议设计】`——生产错误码白名单变更必须经 Owner 签署 G1 后生效，并同步冻结校验器与 Schema（否则抛该码会被生产校验器当作非白名单异常拦截）。替代方案（不新增错误码）：复用 `E_INVALID_GEOMETRY` 或经 Owner 裁定的现有内部错误码——本报告不推荐混用几何参数错误与内部不变量错误，建议保留 `E_NEAR_SDF_INVARIANT_VIOLATION` 作为 G1 待批项并明确标注其未冻结状态。
   - 签名形态统一（`(partId,x,y,z,delta)` vs `(partId,p,delta)`）、导出与否（34→37 或其他）、`DEFAULT_REGION_VERSIONS` 增加 `near_sdf_rule` 与 `RULE_FIELD_NAMES` 恒 14 的兼容性，均需写入 G1 签署稿并由 Owner 批准。
   - DOC-08 L193 “`-0/+0` 语义的 `sign=0`”与 R2 L9 `1.7e-18`、R2 144 `output_semantics` 三键对象、δ 二元集合等历史文档表述：仅作技术澄清与勘误登记，原文件只读不改。
3. **等价性证明（要求 10：每个输出状态与数学命题等价）**：
   - `cmp=-1 ⇔ d_P(p)<δ ⇔ near=true`：由 `cmps` 聚合定理（`∃k, d_k²<δ²`）与候选完备性定理（真实最近点候选 `q* ∈ S` 且 `q* ∈ ∂Ω_P`，故 `min_S d_k² = d_P(p)²`；其中充分性方向只需 S 中每个保留候选都是真实边界点 `q∈∂Ω_P` 从而 `d_k² = ‖q−p‖² ≥ d_P(p)²`，必要性方向需 `q*` 未被丢弃）。因此**候选完备性 + 无内部遮挡候选误入 `cmps` 当 `decided<=0`** 是 `cmp` 正确性的两个必要支柱：任何把未通过遮挡判定的候选按 `valid=True` 并入 `cmps`（如 TORSO 原型 L1398–1400 对 `cut_unresolved` 的处理）或静默跳过候选（`decided='skip'` 返回 `OK`）都会破坏上述等价性——T3 已在 TORSO 原型实证并列为硬门阻断。
   - `cmp=0 ⇔ d_P(p)=δ ⇔ near=true`：无 `<0` 排除更小距离，存在 `=0` 给出等距点，再由 `min_S = d_P` 保证不存在更小边界距离 ⇒ `d_P(p)=δ`。故任何仅凭上界 `best_ub == δ²` 就返回 `cmp=0` 的实现（如 TORSO 原型 `torso_top_curved` L1048）都不等价，已在 TORSO 缺陷清单中纠正规格。
   - `cmp=+1 ⇔ d_P(p)>δ ⇔ near=false`：`all_gt` 成立 ⇔ 所有真实候选 `d_k² > δ²`；在候选集完备且为真实边界候选子集时 ⇔ `d_P(p)² > δ²`。
   - `distance_sign=-1/0/+1` 与 `int/∂/ext` 一一对应由 `Ω_P` 为闭集及三分划 `int Ω_P ⊔ ∂Ω_P ⊔ int(ℝ³\Ω_P) = ℝ³` 保证。上述输出状态真值表与不可达对已在 `unified-comparator-verification.json` 中穷举/构造验证通过。
