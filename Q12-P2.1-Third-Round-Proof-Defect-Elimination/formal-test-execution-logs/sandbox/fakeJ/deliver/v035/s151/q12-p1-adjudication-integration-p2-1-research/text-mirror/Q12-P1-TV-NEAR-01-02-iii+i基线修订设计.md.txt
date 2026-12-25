# Q12-P1-TV-NEAR-01-02-iii+i基线修订设计

- **文档编号**：DOC-09（包 `Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH` 固定交付第 9 份）
- **文档状态**：纯本地设计文档；**未获 Owner 新基线重制授权，未落盘任何新基线 JSON、ZIP 或修改冻结基线**
- **对应裁定**：`OD-06 = iii+i`（Owner 已裁定）；`OD-05`（`regionContains` 闭域归属不变）；`OD-02`（域外 near 恒 0）；`OD-11`（P3-B 形态②）
- **当前实施/测试状态**：全部拟议测试与基线重制均为 **`NOT-RUN` / `NOT-CREATED`**；生产代码与 `tests/q12/run_phase1_tests.mjs` 本轮 0 字节修改

---

## 1. `OD-06 = iii+i` 的三项精确含义与边界

Owner 裁定的 `iii+i` 由三项不可拆分的规则组成，任何只执行其中一部分的做法都视为偏离裁定：

1. **(iii-a) 保留 binary64 实际计算规则**：纯函数 `sphereSdf` 与 `nearBoundaryDiagnostic` 的源码算法保持 IEEE-754 binary64 语义，不为让旧向量碰巧通过而给 `sphereSdf` 或 `nearBoundaryDiagnostic` 添加 epsilon、`Math.fround` 内插或预计算带面吸附。
   - 源码事实（`q12/regions.js`，SHA-256 `655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2`）：
     - L439–441：`export function sphereSdf(x, y, z, center, radius) { return Math.hypot(x - center[0], y - center[1], z - center[2]) - radius; }`
     - L444–446：`export function nearBoundaryDiagnostic(sdfValue, bandU = NEAR_BOUNDARY_BAND_U) { return Math.abs(sdfValue) <= bandU; }`（L445 为函数体核心表达式；默认参数 `bandU = NEAR_BOUNDARY_BAND_U`）。
2. **(iii-b) 修订新基线 `TV-NEAR-01` 期望**：基于冻结 JSON 中 `input.p` 的实际 binary64 数值精确计算，`TV-NEAR-01` 的 `expected.near_boundary` 由 `true` 修订为 **`false`**；`TV-NEAR-02` 的 `expected.near_boundary` 保持 **`false`**。`member` 与 `mask_unchanged` 两个向量均**不变**。
3. **(i) 测试轨道分离**：合成球纯函数夹具（`synthetic_sphere_pure_sdf`）与真实身体几何 near 测试（`real_body_regionContains_geometry`）分开组织、分开断言、分开记录期望来源。真实身体部件的 near 绝不再用“半径 1 的合成单位球”或 `diagnosticSdfForPart` 的近似球公式做代理。
4. **不可触碰项**：原 r1.2 冻结包与原向量 JSON 保持**原字节、原大小、原 SHA-256**。

---

## 2. 受保护的冻结基线与独立对象辨析

| 对象 | 路径 / 位置 | 字节数 | SHA-256 | 本轮处理 |
| :--- | :--- | ---: | :--- | :--- |
| r1.2 冻结 ZIP（唯一冻结 r1.2 基线） | `deliver/v035/s151/q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip`（锁定包引用对象）及 Phase 0 锁定包内归档 | 331,145 | `4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67` | 只读，不改不覆盖 |
| r1.2 评估目录（本地解包目录） | `deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/` | — | 目录内 `SHA256SUMS` 原核验 36/36 OK（历史记录） | 只读 |
| 冻结 `q12-test-vectors.json` | `deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/q12-test-vectors.json` | 22,373 | `b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf` | 只读；42 条向量，CRLF 无 BOM |
| Phase 0 Baseline Lock ZIP（独立对象，**非** r1.2 ZIP） | `C:/Users/SHAONVDEMENG/Documents/Trae-CN/temp_20261219_02/Q12-Phase0-Baseline-Lock.zip` | 50,303 | `d86117b10591e93c1768f7f27042806d50bcd76cf89052e586b6f778f5bb6128` | 独立对象，绝不与 331,145 B 的 r1.2 ZIP 混淆 |

**字节级序列化配方（已实测逐字节复现原 22,373 B 文件）**：原文件由 UTF-8（无 BOM）编码的 Python 确定性序列化产生：
`json.dumps(obj, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"`，全文共 922 处 CRLF。

---

## 3. 冻结 `TV-NEAR-01` / `TV-NEAR-02` 的精确数学复核

### 3.1 输入与精确差值推导

冻结 JSON 中两条向量原文：

- `TV-NEAR-01`：
  - `input` = `{"synthetic_sphere_radius": 1.0, "p": [0.9956698729810778, 0, 0]}`
  - 原 `expected` = `{"member": true, "near_boundary": true, "mask_unchanged": true}`
- `TV-NEAR-02`：
  - `input` = `{"synthetic_sphere_radius": 1.0, "p": [1.0043301280189223, 0, 0]}`
  - 原 `expected` = `{"member": false, "near_boundary": false, "mask_unchanged": true}`

**关键参数精确值**：

- `δ_f64`（`NEAR_BOUNDARY_BAND_U = 0.004330127018922193` 的精确 binary64 有理值）：
  - `δ_f64 = 624037069724317 / 2^57 = 624037069724317 / 144115188075855872`
  - hex：`0x1.1bc779ef0d4e8p-8`；所在 binade `[2^-8, 2^-7)` 的 ULP 为 `2^-60 = 1/1152921504606846976`。
- `δ_dec`（十进制字面值 `4330127018922193 / 10^18`）与 `δ_f64` 的差：
  - `δ_f64 - δ_dec = 143209886741 / 549755813888000000000000000000 ≈ +2.6049726646488124e-19`。
  - 注意：纯球夹具比较的是 `|sdf|` 与传入 `bandU`（默认 `δ_f64`），**不是**与 `δ_dec` 比较。

**Sterbenz 引理精确性证明（纯夹具为什么 `sdf` 精确等于 `x - 1`）**：

设纯夹具按 `input.p` 的原 binary64 数值直接调用 `sphereSdf(p[0], p[1], p[2], [0,0,0], 1.0)`（**不额外执行 `Math.fround(p)`**）：

1. 对 NEAR-01，`x = 0.9956698729810778`，满足 `0.5 <= x <= 2` 且 `1/2 <= x/1 <= 2`，由 Sterbenz 引理，`x - 1.0` 在 binary64 减法中**无任何舍入**，结果精确等于有理数 `x - 1`。
2. 对 NEAR-02，`x = 1.0043301280189223`，同样位于 `[0.5, 2]` 内，`x - 1.0` 精确无舍入。
3. 因 `y = z = 0`，`Math.hypot(x - 0, 0, 0) = Math.hypot(x, 0, 0)`：IEEE-754 正确舍入的 `hypot` 对 `(x,0,0)` 的精确实数结果为 `sqrt(x²) = |x| = x`（`x>0` 且 `x` 本身是 binary64），故 `Math.hypot(x,0,0) = x` 精确返回，再减去 `radius = 1.0` 精确得到 `sdf = x - 1`。

用精确 `Fraction` 复核两个 `x` 的精确二进分数与 `sdf`：

| 向量 | `input.p[0]` 精确分数 | `sdf = x - 1` 精确分数 | `|sdf| - δ_f64` 精确分数（分母 `2^57`） | 判定 `|sdf| <= δ_f64` |
| :--- | :--- | :--- | :--- | :--- |
| `TV-NEAR-01` | `x1`（位于 `2^-1` binade，分母 `2^53`） | `-0.004330127018922214`（约 `-2.08e-17` 之外的关键差见右列） | **`+3 / 144115188075855872 = 3 / 2^57 = 3 · 2^-57`**（严格大于 0） | **`false`**（原期望 `true` 错误） |
| `TV-NEAR-02` | `x2`（位于 `2^0` binade，分母 `2^52`） | `+0.004330128018922297` | **`+144115203 / 144115188075855872`**（=`144115203 / 2^57` ≈ `1.000000103557e-9` > 0） | **`false`**（与原期望一致） |

对 NEAR-01 用 ULP 语言表述：`|sdf| = δ_f64 + 3·2^-57`。而 `2^-57 = 8 · 2^-60 = 8 ULP(δ_f64)`，故超额量为 **24 个 `δ_f64` 所在 binade 的 ULP**（或按 `x` 所在 binade ULP `2^-53` 计为 0.375 ULP，按源码注释的 `0.094 ULP(p)` 说法属于不同参照系口径；本设计统一使用无歧义的精确有理数 `3/2^57`，不依赖口头 ULP 参照系描述）。产生根源是历史生成向量时先计算了 binary64 `innerX = fl(1 - δ_f64)` 并把 `innerX` 写入 JSON，而浮点 `1 - innerX` 并不回到 `δ_f64`。

### 3.2 为什么运行器旧 oracle（L870–875）与纯函数结果不一致

当前 `tests/q12/run_phase1_tests.mjs` T-05 的 L870–875：

```js
const band = RULE.near_boundary_band_u;
const innerX = rad - band, outerX = rad + band;
const near = (p[0] >= innerX && p[0] <= outerX);
c.eq(near, exp.near_boundary, ...);
if (id === "TV-NEAR-01") {
  c.eq(p[0], innerX, "TV-NEAR-01 坐标精确等于 double 预计算内带面 fl(1-δ)");
```

这段代码比较的是**预计算带面坐标区间** `[fl(rad-δ), fl(rad+δ)]`，而不是 `nearBoundaryDiagnostic(sphereSdf(...))` 的实际返回值：

- 因为 `p[0] === fl(rad - band)`，预计算区间判据给出 `near = true`，碰巧等于旧 JSON 的 `expected.near_boundary = true`，从而掩盖了真实纯函数 `Math.abs(sphereSdf(...)) <= band` 返回 `false` 的事实（L864 算出的 `nearRaw` 被放进 `notes`，未参与断言判定！）。
- 同时 L876 `c.notes = { ... }` 用整体赋值覆盖 `notes` 对象（详见 DOC-10 的修复要求）。

`iii+i` 的本质正是**取消这个替代表象 oracle**，让测试直接断言真实被测函数 `sphereSdf` 与 `nearBoundaryDiagnostic` 的输出，并把基线期望修正到真实数学结果 `false`。

### 3.3 坐标口径警示（禁止对纯夹具擅自 `fround`）

若错误地对纯夹具 `p` 先执行 `Math.fround(p[0])`（float32 量化），得到的 float32 值会显著偏离 `0.9956698729810778`（偏移约 `-2.5e-8` 量级，使 `|sdf|` 掉到带内），从而算出 `near_boundary = true`。因此：

- **`synthetic_sphere_pure_sdf` 夹具规则（锁定）**：`sphereSdf(p[0], p[1], p[2], [0,0,0], input.synthetic_sphere_radius)` 直接消费 JSON 解析出的 binary64 数值，**绝不调用 `Math.fround`**。测试中心固定为 `[0,0,0]`（由向量 `input` 无 `center` 字段、源码测试 L863 均用 `[0,0,0]` 共同确认；若未来向量增加 `input.center` 字段，须经基线修订显式声明，当前 r1.2 及拟定 r1.3 最小修订均无 `center` 字段，固定 `[0,0,0]`）。
- **`real_body_regionContains_geometry` 与 E1/E3 规则（OD-01 `p_f32`）**：真实身体测试与网格入口对坐标做 `Math.fround`，`nearBoundaryMaskExactAt` 内部也执行 `Math.fround`。两条轨道的坐标规则截然不同，必须在测试函数命名与文档中显式区分。

---

## 4. 新基线修订内容（精确到字段级）

### 4.1 最小字段变更集（相对 r1.2 `q12-test-vectors.json`）

| 路径 | 原值 | 新值（提案，待 Owner 重制授权） | 是否变更 |
| :--- | :--- | :--- | :--- |
| 顶层 `version` | r1.2 原值（见冻结 JSON） | `q12-test-vectors-v1.3-p2-1-near`（`GPT-BEST-CHOICE-PROPOSAL`） | 是（版本标识必须更新，禁止冒充 r1.2 原版本） |
| 顶层 `revision` | r1.2 原值 | `q12-engineering-readiness-r1.3-p2-1-near`（`GPT-BEST-CHOICE-PROPOSAL`） | 是 |
| 顶层 `status` | r1.2 原值 | 由重制脚本按 G1 锁定模板设置为正式候选状态（禁止写已批准验收通过字样） | 待定由重制授权令锁定 |
| 顶层 `note` | r1.2 原值 | 追加或修订说明：依据 `OD-06=iii+i` 修订 `TV-NEAR-01.near_boundary` 为 `false`，记录精确差 `3/2^57` 与裁定来源 | 是（审计可追溯） |
| `vectors` 长度 | 42 | **42**（不增删向量） | 否 |
| `TV-NEAR-01.input` | `{"synthetic_sphere_radius":1.0,"p":[0.9956698729810778,0,0]}` | **完全不变** | 否 |
| `TV-NEAR-01.expected.member` | `true` | `true` | 否 |
| `TV-NEAR-01.expected.near_boundary` | `true` | **`false`** | **是（唯一向量期望变更字段）** |
| `TV-NEAR-01.expected.mask_unchanged` | `true` | `true` | 否 |
| `TV-NEAR-02` 全部字段（`input` 与 `expected`） | 原值 | **完全不变**（`near_boundary` 仍为 `false`） | 否 |
| 其余 40 条向量（含 `TV-GUARD-01`、`TV-THRESH-01..06` 等） | 原值 | **逐字段完全相等**（深比较一致） | 否 |
| 换行 / 编码格式 | UTF-8 无 BOM、CRLF | 沿用相同配方 `json.dumps(..., ensure_ascii=False, indent=2).replace("\n","\r\n") + "\r\n"` | 格式规则不变（内容变更使字节数由 22,373 变为重制时实测值） |

### 4.2 关于 22,374 B 内存干跑值的特别声明（重要防伪陷阱）

DOC-04 `baseline_and_vectors.pure_sphere_fixture.in_memory_dry_run_only_minimal_flip` 中记录的：

- `bytes = 22374`，`sha256 = d5ee34ac70f11e47cb2f405dfc7fe729ae140c2159c685fd0c987fcca3c72f28`

**只是**在内存中把原 Python 对象里的 `TV-NEAR-01.expected.near_boundary` 从 `true` 翻成 `false`（`true` 4 字符变 `false` 5 字符，恰多 1 字节）而**未更新 `version` / `revision` / `note`** 得到的干跑演示值。它具有以下严格性质：

1. `written_to_disk: false`：本轮从未把它写入任何磁盘文件，未来也不会写入。
2. **它不是批准的新基线**，也**绝不能**作为 `planned_new_vectors_json_sha256` 填入正式 `approved-spec-lock.json`。因为正式新基线必须更新 `version`/`revision` 等元数据，其真实字节数与 SHA-256 只有在 Owner 批准重制、执行正式重制脚本后才能实测确定。
3. 包级自检脚本将全盘扫描 `deliver/` 与本包目录，断言**不存在任何大小为 22,374 B 或 SHA-256 等于 `d5ee34ac70f11e47cb2f405dfc7fe729ae140c2159c685fd0c987fcca3c72f28` 的文件**。

### 4.3 拟定新基线目录、ZIP 与包结构（`GPT-BEST-CHOICE-PROPOSAL`）

以下命名均为非重大技术细节层面的择优提案，须经 GPT 独立审查认可并由 Owner 下达基线重制授权后生效（Owner 保留对基线命名的最终否决/更改权）：

- 新目录（建议位置 `deliver/v035/s151/q12-engineering-readiness-r1.3-p2-1-near/`，**不覆盖** r1.2 目录）：
  - `q12-test-vectors.json`（按 §4.1 字段集与配方生成）
  - r1.2 包内其余 36 个成员文件的处置规则：**除明确列入重制变更清单的文件外，从 r1.2 目录逐字节复制**（保证新 ZIP 成员清单完整可比）。若其他成员（如规格说明 md、manifest 模板）内嵌了 `TV-NEAR-01.near_boundary = true` 或旧向量 SHA 文字，重制脚本必须生成“引用一致性差异报告”列出这些位置，交 GPT/Owner 决定是同步文字说明还是保留并加勘误注记，**禁止脚本擅自重写未获授权成员的正文语义**。
  - `MANIFEST.json`（或沿用 r1.2 包内原 manifest 文件名——重制脚本先读取 r1.2 包内 manifest 文件名并沿用其 schema，仅更新文件名清单中的字节数与 SHA-256；若 r1.2 无 manifest 则按 G1 锁定格式新建，重制前由 GPT 确认 schema）。
  - `SHA256SUMS.txt`（若 r1.2 原包格式为 CRLF+BOM 或 LF，沿用原包 `SHA256SUMS` 的实际编码与换行格式，重制脚本先探测原格式再生成，保持格式连续）。
- 新 ZIP：`Q12-Engineering-Readiness-r1.3-P2-1-Near.zip`（建议路径 `deliver/v035/s151/q12-p2-1-baseline/` 或 Owner 授权令指定目录；压缩成员相对路径前缀与 r1.2 ZIP 的成员路径布局保持一致——重制脚本先列出 r1.2 ZIP 的 37 个 `namelist()` 做一一对应映射，断言成员数与目录层级规则一致）。
- **重制时必须产出的实测锁定值**（当前全部显式为 `null`，正式 G1 签署前填入）：
  - `planned_new_vectors_json_sha256`
  - `planned_new_zip_sha256`
  - `planned_new_manifest_sha256`（若包内无 manifest 或 manifest 不自列哈希，按 G1 最终 `explicit_null_paths` 规则处理；当前 DOC-04 的 `explicit_null_paths` 已声明其 DRAFT 含义）

### 4.4 重制前置授权与防覆盖协议

1. **授权前置条件**：必须存在 Owner 明确签署/下达的“基线重制授权记录”（写明允许创建的新目录绝对路径、新 ZIP 文件名、批准的 `version`/`revision` 字符串、允许变更的字段白名单仅限 `version`/`revision`/`status`（若批准）/`note` 与 `TV-NEAR-01.expected.near_boundary`）。在此之前任何脚本（包括本包脚本）不得向 `deliver/` 写出上述 JSON 或 ZIP。
2. **非覆盖保证**：重制脚本开头检查目标目录与目标 ZIP 是否已存在；若存在则立即抛错退出（绝不覆盖、绝不 merge）。若重制后 GPT 审查要求调整元数据文字，必须经 Owner 确认新版本号（如 `r1.3.1`）或显式撤销重来，不得原地覆盖已交付审查的哈希对象。
3. **确定性复现**：重制脚本（未来在 G5 阶段于授权下编写/运行，当前不写入可执行落盘新基线的逻辑到生产目录）应具备 `--verify-only` 模式：在内存中按配方重建字节并与已批准落盘的新文件逐字节比对、核对 SHA-256，而不写盘。本包自检脚本只运行只读核对，不触发重制。

---

## 5. 差异报告（Baseline Diff Report）设计

正式重制新基线时，重制脚本必须同步生成纯 JSON 差异报告 `baseline-diff-r1.2-to-r1.3-p2-1-near.json`（置于新基线目录内或 Owner 指定审查目录，文件名随包内 manifest 规则锁定），固定结构如下：

```json
{
  "schema": "q12-baseline-diff-report/v1",
  "adjudication_ref": "OD-06=iii+i",
  "source_baseline": {
    "dir_name": "q12-engineering-readiness-r1.2-evaluated-integrity",
    "zip_name": "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip",
    "zip_bytes": 331145,
    "zip_sha256": "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67",
    "vectors_bytes": 22373,
    "vectors_sha256": "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf"
  },
  "target_baseline": {
    "dir_name": "<重制时实测填入>",
    "zip_name": "<重制时实测填入>",
    "zip_bytes": 0,
    "zip_sha256": "<重制时实测64hex>",
    "vectors_bytes": 0,
    "vectors_sha256": "<重制时实测64hex>"
  },
  "vector_count_before": 42,
  "vector_count_after": 42,
  "vector_id_order_identical": true,
  "changed_vector_paths": [
    {
      "vector_id": "TV-NEAR-01",
      "field_path": "expected.near_boundary",
      "old_value": true,
      "new_value": false,
      "exact_proof": "|sdf| - delta_f64 = 3/2^57 > 0, hence |sdf| <= delta_f64 is false"
    }
  ],
  "metadata_changed_fields": ["version", "revision", "note"],
  "unchanged_vector_ids_count": 42,
  "members_copied_byte_identical": ["<由脚本列出逐字节相等成员相对路径>"],
  "members_changed": ["<由脚本列出所有变更成员相对路径及原因>"],
  "invariants_verified": {
    "only_allowed_vector_field_changed": true,
    "all_other_41_vectors_deep_equal": true,
    "near_02_unchanged": true,
    "guard_unchanged": true,
    "r12_source_files_still_original_sha256": true
  }
}
```

（注：上面示例 JSON 中的 `<重制时实测填入>` 尖括号字符串仅示意**未来重制时由脚本替换为实测值的字段位置**，正式落盘的差异报告必须全部由重制脚本程序化填为实际字符串/整数，不得残留任何尖括号说明文字。本包内不落盘该差异报告文件。）

---

## 6. 测试运行器从批准新基线读取期望的设计（G5）

### 6.1 唯一期望来源规则

- 未来 G5 修改 `tests/q12/run_phase1_tests.mjs` 时，脚本顶部的基线加载路径必须指向**经 G1 锁定的新基线 `q12-test-vectors.json`**（而非 r1.2 目录），并在运行前计算该文件 SHA-256 与 G1 锁定的 `vectors_json_sha256` 比对，不一致立即抛错拒绝运行。
- 所有关于 `TV-NEAR-01` / `TV-NEAR-02` 的断言（见 DOC-10 seq 66–73）一律形如：
  - `c.eq(member, exp.member, label)`
  - `c.eq(nearRaw, exp.near_boundary, label)`（其中 `nearRaw = nearBoundaryDiagnostic(sdf, band)`，`sdf = sphereSdf(...)`）
  - 精确有理数 oracle 对照亦与 `exp.near_boundary` 比对或互相印证（见 DOC-10 §4 对 seq 68/72 的严格写法）。
- **严禁出现** `c.eq(nearRaw, false, ...)` 或 `const expectedNear = false;` 之类的硬编码期望。理由：G1 的核心原则之一是测试独立可追溯到批准基线文件，硬编码会把“基线内容错误”与“代码错误”混为一谈，并使基线轮换测试失效。
- 同理，`TV-GUARD-01` 的期望错误码必须读 `exp.error`（冻结原值为 `"E_GUARDED_DISABLED"`），`no_output` 检查对应 `exp.no_output`（`true`），见 DOC-10 §3。

### 6.2 `BASELINE_LOCK` 与 `run_metadata.baseline_zip_sha256` 的协调（关键跨模块一致性）

只读源码事实：

- `q12/ruleVersion.js` L12–17 定义 `export const BASELINE_LOCK = Object.freeze({ phase0_package: "q12-phase0-baseline-lock", baseline_zip: "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip", baseline_zip_sha256: "4f06165a...", baseline_dir: "q12-engineering-readiness-r1.2-evaluated-integrity" })`。
- `BASELINE_LOCK` **不在** `RULE_FIELD_NAMES`（L162–167，共 14 字段）之内，因此修改 `BASELINE_LOCK` 不会改变 `canonicalRuleKey(rule)` 与派生的 `rule.id`。
- `q12/denseGrid.js` L417 在 `run_metadata.baseline_zip_sha256` 中原样输出 `BASELINE_LOCK.baseline_zip_sha256`（`run_metadata` 共 9 键，见 DOC-04 `output_structure.run_metadata_keys`）。

**问题**：当 G4 接入精确 SDF、G5 切换到新基线 `q12-test-vectors.json`（其对应新基线 ZIP 不再是 r1.2 ZIP）时，若 `run_metadata.baseline_zip_sha256` 仍输出 r1.2 ZIP 的 SHA，审查者会质疑“产出元数据声称的基线 ZIP 与测试实际消费的基线 JSON 不一致”；反之，若未经批准提前把 `BASELINE_LOCK.baseline_zip_sha256` 改成新 ZIP 的 SHA，又会篡改 Phase 0/r1.2 冻结锁定语义。

**择优协调提案（`GPT-BEST-CHOICE-PROPOSAL`，待 GPT 裁定与 Owner G1 锁定）**：

- **方案 P-BASE-1（推荐，元数据语义零篡改）**：保留 `BASELINE_LOCK` 的字段名与结构不变（它仍然记录几何/规则最初冻结来源的 r1.2 基线包锚点，且 `ruleVersion.js` 顶部注释 L5–6 说明它绑定的是 Phase 0 锁定的 r1.2 规则来源），**不修改 `BASELINE_LOCK` 本身**。在 G1 规格锁与新基线 `MANIFEST` / 运行报告（`phase1-test-results.json` 顶层元信息，而非 `attributeDense` 返回对象的 `run_metadata`）中显式记录两个哈希：① `rule_origin_baseline_zip_sha256`（= `BASELINE_LOCK.baseline_zip_sha256`，r1.2 几何规则起源锚点）与 ② `test_vectors_baseline_zip_sha256`（经批准新基线 ZIP 的实测 SHA-256，由运行器启动时读取锁定常量并与磁盘实测比对后写入测试报告顶层）。
  - 优点：`attributeDense` 的 11 顶层键、`summary` 19 键、`stats` 6 键、`run_metadata` 9 键（含 `arrays_bytes` 公式）**完全不变**（严格遵守 OD-09 与 DOC-04 `output_structure`）；`BASELINE_LOCK` 的“Phase 0 基线锁”历史语义不被改写；r1.2 规则常数锚点保持可追溯。
  - 配套条件：G1 文档必须明确写明 `run_metadata.baseline_zip_sha256` 的口径是“几何规则起源 r1.2 基线 ZIP 锚点”，而不是“本次测试向量文件所属 ZIP 哈希”。若 GPT 或 Owner 认为该字段名本身会引起歧义，则启用备选方案 P-BASE-2。
- **方案 P-BASE-2（备选，仅当 Owner 明确批准修改 `BASELINE_LOCK` 时）**：在 Owner 批准新基线重制与 G4 文件白名单包含 `ruleVersion.js` 的前提下，同步更新 `BASELINE_LOCK.baseline_zip` / `baseline_zip_sha256` / `baseline_dir` 为新基线实测值。缺点：改写了 Phase 0 冻结锚点常量名所指内容，且 `denseGrid.js` 仍只能放 1 个 SHA 字段，丢失了 r1.2 起源锚点的直接输出。因此本包推荐 P-BASE-1。
- **阶段约束**：在 Owner 未批准新基线且 G1 未正式签署前，**一律保持 `BASELINE_LOCK` 当前字节不变**。

---

## 7. 真实身体几何测试轨道（`real_body_regionContains_geometry`）设计

### 7.1 与纯球夹具的严格分离

| 维度 | 纯球夹具 `synthetic_sphere_pure_sdf` | 真实身体几何 `real_body_regionContains_geometry` |
| :--- | :--- | :--- |
| 被测对象 | `sphereSdf` + `nearBoundaryDiagnostic`（以及测试内精确有理数对照 oracle） | 18 部件精确比较内核、`nearBoundaryMaskExactAt`、`attributeDense` 的 `nearBoundaryMask`（E1） |
| 几何域 | 以 `[0,0,0]` 为球心、半径 `input.synthetic_sphere_radius` 的理想球 | `regionContains` 对应的解析实闭域 `Ω_P`（PEM-1 / R-DEC 模型） |
| 坐标处理 | 直接用 JSON `input.p` binary64，不 `fround` | E1 走 `attributeDense` 内部 `flat`（float32，即 `p_f32`）；E3 点级接口 `nearBoundaryMaskExactAt` 内部 `Math.fround`；独立 Oracle 对同一 `p_f32` 精确值求距离 |
| 期望来源 | 批准新基线 JSON `expected` 字段（并附精确 Sterbenz 交叉核验） | 独立精确解析构造 + Sturm/有理判号证明（不写未经证明的 `expected` 常量） |
| 精确 tie | 另有 §6.1 合成 dyadic tie 族覆盖 | 不强求 binary64 精确 tie（见 DOC-08 §6.2 T-TIE-1 非 dyadic 不可能性）；以严格 `<`（`lt_delta`）与严格 `>`（`gt_delta`）成对点测试严格 iff |

### 7.2 真实身体测试点构造与 Oracle 独立性

1. **禁止同源 Oracle**：不得用被测模块内部的 `partExactSdf` 或内部距离函数去生成测试期望值再断言被测模块——那是循环自证。测试的期望真值由以下两类独立来源给出：
   - 运行器外部的**独立离线证明脚本**（使用本包 `exact_math.py` / `p2_exact_algorithms.py` 的 Python `Fraction`/Sturm 独立实现，与 JS 代码无共享运行逻辑）生成测试点清单 JSON（该清单是**测试辅助输入数据**，不是修改 `q12-test-vectors.json` 基线；其文件路径与 SHA 须写入 G1 `test_plan` 辅助数据白名单，或把证明后的有理参数直接作为字面量写进 runner 并由外部脚本核验）。考虑到 DOC-04 `g1_test_helper_file_allowed_proposal` 的默认立场是“不新增外部测试辅助文件”，本设计优先采用：**将证明过的构造参数（精确有理端点/方向）写成 runner 内部常量，并在 DOC-10 与外部核验脚本中保存这些常量的独立 Python 复核记录**。
   - 测试点本身采用**解析法向偏移构造**：在部件边界上取解析光滑点 `q_0`（有精确有理坐标或二次域坐标）与解析外单位法向 `n`（在二次域 `ℚ(w)` 或精确有理表示中），令精确实数点 `p*(s) = q_0 + s·n`（`s > 0` 为外侧、`s < 0` 为内侧偏移）。由管状邻域定理与已证明的局部法向最近性（在法向曲率有界区间 `|s| <= s_safe` 内，最近点唯一就是 `q_0`，距离恰为 `|s|`），精确距离 `d(p*(s)) = |s|`。
   - 对 E1/E3（要求输入坐标经 `fround`），取 `s_near = δ_f64 - η`（严格 `< δ`）与 `s_far = δ_f64 + η`（严格 `> δ`），其中 `η` 取足够大（如 `η = 2^-20 ≈ 9.54e-7`，远大于 `p_f32` 坐标舍入误差与法向偏移扰动 `~1e-7`）使得对 `fround` 后坐标点 `q_f32` 用 FIA/精确区间仍能严格证明 `|d(q_f32) - |s|| < η/2`，从而严格断定 `d(q_f32) < δ_f64` 或 `d(q_f32) > δ_f64`（绝不含糊地猜方向）。
2. **闭合域与归属前提**：对 E1 测试点，必须先确认该点满足测试意图的 `regionContains` 状态：外部测试点若在 `Ω_P` 外但在其他部件内，其 `near` 位仍按该部件边界距离计算（E1 `nearBoundaryMask` 是位掩码，每个部件位独立按该部件边界距离判定；注意域内/域外指**网格域** `domain_valid`，不是部件内外！）。**再次强调区分两个“域”**：
   - **网格域外**（`domain_valid = 0`，L356–363 `continue`）：按 `OD-02` `nearBoundaryMask` 保持 `0` 且不调用精确 SDF。
   - **部件外但网格域内**（`!regionContains(b,p)` 但 `domain_valid = 1`）：按 `OD-08` P2-1 与统一严格 iff，`near` 位取决于到该部件边界距离是否 `<= δ`（部件外侧 `δ` 邻域内同样 `near = true`！）。
   - 因此 `G_REAL_BODY_AUDIT`（DOC-10 seq 90–103）中的 `lt_delta` / `gt_delta` 测试点必须选在**网格域内**（`[-0.5,0.5)×[-0.4,1.1)×[-0.3,0.3)`），并记录其相对目标部件的内外关系，以独立 Oracle 计算无符号边界距离 `d(p, ∂Ω_b)` 来断言 `near_bit == (d <= δ_f64)`。若另需验证“部件外近邻也置位”，应在该点断言中明确包含至少一个位于部件外但距离 `< δ` 的用例（可在 `lt_delta` 中选取外侧点实现，并在测试 label/notes 中注明 `side: outside_part`）。
3. **当前状态**：以上全部真实身体测试为 `DESIGN_ONLY_NOT_RUN`（与 DOC-04 `baseline_and_vectors.real_body_geometry_tests.status` 一致）。由于 `OD-P2F-03` 规定 18 部件能力证明完成前不进入 G2 全量内核实现，这些测试在当前阶段连可执行被测对象都不存在，绝不可写成已运行或通过。

---

## 8. 与 G1 草案（DOC-04）字段对应自检表

| 本设计项 | DOC-04 对应 JSON 路径 | 一致性核验 |
| :--- | :--- | :--- |
| 纯夹具函数列表 | `baseline_and_vectors.pure_sphere_fixture.functions_under_test` = `["sphereSdf","nearBoundaryDiagnostic"]` | 一致 |
| 纯夹具坐标不 `fround` | `baseline_and_vectors.pure_sphere_fixture.coordinate_rule` | 一致 |
| NEAR-01 新期望 `false`（旧 `true`） | `baseline_and_vectors.pure_sphere_fixture.expected_new_values_from_frozen_input["TV-NEAR-01"]` | 一致（`changed: true`） |
| NEAR-02 新期望 `false`（不变） | 同上 `["TV-NEAR-02"]`（`changed: false`） | 一致 |
| 干跑 22,374 B / `d5ee34ac…` 未落盘非批准 | `in_memory_dry_run_only_minimal_flip.written_to_disk=false, authorized_baseline=false` | 一致，包自检强制扫描无此文件 |
| 新基线现在不可创建 | `baseline_and_vectors.target_new_baseline.authorized_to_create_now=false, written_to_disk_in_this_package=false` | 一致，本包未落盘新基线 |
| 新基线目录/ZIP/版本/revision 提案名 | `target_new_baseline.proposed_*` | 一致，全部标注待 Owner 重制授权 |
| 新基线三项 SHA 当前为 `null` | `planned_new_zip_sha256 / planned_new_vectors_json_sha256 / planned_new_manifest_sha256` | 一致，已列入 `explicit_null_paths` 白名单机制管理 |
| 真实身体轨道独立、状态未运行 | `baseline_and_vectors.real_body_geometry_tests.separate_track=true, status="DESIGN_ONLY_NOT_RUN"` | 一致 |
