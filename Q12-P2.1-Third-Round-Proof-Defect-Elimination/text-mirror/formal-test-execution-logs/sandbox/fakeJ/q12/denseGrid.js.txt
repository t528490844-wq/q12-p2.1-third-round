/* ============================================================
 * Q-12 Phase 1 · q12/denseGrid.js
 * 完整稠密网格核心（Owner D-02a B）：Uint32Array(7,200,000) voxelMask
 *
 * 严格实现 r1.2《01》§1.1、§1.1.1、§1.3、§1.4 与 Phase 1 边界：
 * - h=0.005u，origin=(-0.50,-0.40,-0.30)，dims=(200,300,120)，N_CELLS=7,200,000。
 * - idx = ix + 200*iy + 60000*iz；域半开 [-0.50,0.50) × [-0.40,1.10) × [-0.30,0.30)。
 * - 输入 pos_f32（float32）：坐标先无损表示为 float32（Math.fround）再提升 double；
 *   strict floor((p−o)/h) 无 epsilon；当商距整数边界 ≤4 ULP 时（如 ±2^-149 次正规数被 0.5 加法
 *   舍入吞掉），用精确 BigInt 有理数按十进制 h=0.005、origin=(-0.5,-0.4,-0.3) 重算 floor。
 * - EVALUATED 读取后固定检查顺序（§1.1.1，不得调换/静默修复）：
 *   ①保留位 18..30 非零 → E_CORRUPT_VOXEL_MASK；
 *   ②EVALUATED=0 且语义非零 → E_CORRUPT_VOXEL_MASK（不得静默覆盖）；
 *   ③EVALUATED=0 且语义为零 → 计算 18 区域谓词得局部 m，单次 32 位写 ((m|EVALUATED)>>>0)；
 *   ④EVALUATED=1 提取语义 m；⑤m=0 合法命中不误报；⑥SHELL+INNER(0x60) 同时置位 → E_CORRUPT_VOXEL_MASK；
 *   ⑦其余合法组合合法命中、不重算区域谓词。
 * - 域外粒子：linear_index=-1，绝不读写 voxelMask；输出 domain_valid=0, geom_mask=0,
 *   primary_geom=255, particle_status=3。
 * - originPart 只读 sidecar：不修改调用方输入；默认缺省补 0。
 * - 单线程纯 CPU：无 RNG/时间/GPU/Shader/Worker/SAB/Atomics；不调用 Math.random。
 * ============================================================ */

import {
  EVALUATED,
  SEMANTIC_MASK,
  RESERVED_MASK,
  MUTEX_MASK,
  TORSO_SHELL_BIT,
  TORSO_INNER_BIT,
  GRID_H_U as H,
  GRID_ORIGIN_U,
  GRID_DIMS,
  N_CELLS,
  NEAR_BOUNDARY_BAND_U,
  BASELINE_LOCK,
  Q12Error,
  validateRuleVersion,
  canonicalRuleKey,
  ruleVersionEqual,
  primaryFromMask,
  popcount32,
  buildRuleVersion,
} from "./ruleVersion.js";
import { bodyMaskAt, exactPointMask, sphereSdf, nearBoundaryDiagnostic, torsoRho } from "./regions.js";
import { semanticHashVoxelMask, particleSummaryHash, voxelMaskStateSha256 } from "./hash.js";

export { EVALUATED, SEMANTIC_MASK, RESERVED_MASK, MUTEX_MASK, N_CELLS };

const NX = GRID_DIMS[0], NY = GRID_DIMS[1], NZ = GRID_DIMS[2];
const OX = GRID_ORIGIN_U[0], OY = GRID_ORIGIN_U[1], OZ = GRID_ORIGIN_U[2];
const ORIGIN_DEC = ["-0.5", "-0.4", "-0.3"];
const H_DEC = "0.005";

/* ---------------- 精确 BigInt 有理数工具（仅用于近整数边界重算，非 epsilon） ---------------- */
function doubleToBigFrac(x) {
  const buf = new ArrayBuffer(8);
  const dv = new DataView(buf);
  dv.setFloat64(0, x, false);
  const hi = dv.getUint32(0, false), lo = dv.getUint32(4, false);
  const neg = (hi >>> 31) !== 0;
  let exp = (hi >>> 20) & 0x7ff;
  let frac = BigInt(hi & 0xfffff) * 4294967296n + BigInt(lo >>> 0);
  if (exp === 0) exp = -1022;
  else { frac += (1n << 52n); exp -= 1023; }
  exp -= 52;
  let num = neg ? -frac : frac, den = 1n;
  if (exp >= 0) num <<= BigInt(exp); else den <<= BigInt(-exp);
  return [num, den];
}
function decStrToBigFrac(s) {
  const [intPart, fracPart = ""] = s.split(".");
  const n = BigInt(intPart + fracPart);
  const d = 10n ** BigInt(fracPart.length);
  return [n, d];
}
function bigFloorDiv(num, den) {
  // den > 0
  let q = num / den;
  const r = num % den;
  if (num < 0n && r !== 0n) q -= 1n;
  return q;
}
/** 精确计算 floor((xf - o_dec)/h_dec)，xf 为 float32 提升 double 后的精确值 */
function exactFloorIndex(xf, axis) {
  const [on, od] = decStrToBigFrac(ORIGIN_DEC[axis]);
  const [hn, hd] = decStrToBigFrac(H_DEC);
  const [xn, xd] = doubleToBigFrac(xf);
  // (xf - o)/h = (xn*od - on*xd) * hd / (xd*od*hn)
  const N = (xn * od - on * xd) * hd;
  const D = xd * od * hn;
  const num = D > 0n ? N : -N;
  const den = D > 0n ? D : -D;
  return Number(bigFloorDiv(num, den));
}

/**
 * 单轴 strict 格索引：float32 输入无损提升 double；近整数（≤4 ULP）精确有理数重算。
 * 不做 epsilon 吸附：只有数学上严格小于边界的值才归上一格。
 */
export function axisCellIndex(x, axis) {
  if (typeof x !== "number" || !Number.isFinite(x)) {
    throw new Q12Error("E_INVALID_COORD", "粒子坐标非有限数值: " + String(x));
  }
  const xf = Math.fround(x); // pos_f32 语义：float32 存储值
  if (!Number.isFinite(xf)) {
    throw new Q12Error("E_INVALID_COORD", "坐标超出 float32 有限范围: " + String(x));
  }
  const o = GRID_ORIGIN_U[axis];
  const q = (xf - o) / H;
  const nearest = Math.round(q);
  const ulpTol = 4 * Number.EPSILON * Math.max(1, Math.abs(q));
  if (Math.abs(q - nearest) <= ulpTol) {
    return exactFloorIndex(xf, axis);
  }
  return Math.floor(q);
}

/** 粒子 → 网格坐标/域内标记/线性索引（域外 linearIndex=-1，绝不访问网格） */
export function mapParticleToGrid(x, y, z) {
  const ix = axisCellIndex(x, 0);
  const iy = axisCellIndex(y, 1);
  const iz = axisCellIndex(z, 2);
  const domainValid = (ix >= 0 && ix < NX && iy >= 0 && iy < NY && iz >= 0 && iz < NZ) ? 1 : 0;
  const linearIndex = domainValid === 1 ? (ix + NX * iy + NX * NY * iz) : -1;
  return {
    ix, iy, iz,
    // 原始 JS double 字面值直接 floor 的诊断参考（不用于网格寻址；TV-BOUND-06 预期 -2）
    ix_ieee_double_floor: Math.floor((x - OX) / H),
    domain_valid: domainValid,
    domainValid,
    linear_index: linearIndex,
    linearIndex,
  };
}

/** 体素整数坐标 → 线性索引 idx = ix + 200*iy + 60000*iz */
export function cellToIndex(ix, iy, iz) {
  if (!Number.isInteger(ix) || !Number.isInteger(iy) || !Number.isInteger(iz) ||
      ix < 0 || ix >= NX || iy < 0 || iy >= NY || iz < 0 || iz >= NZ) {
    throw new Q12Error("E_INVALID_CELL_INDEX", "体素整数坐标越界: " + JSON.stringify([ix, iy, iz]));
  }
  return ix + NX * iy + NX * NY * iz;
}

/** 线性索引 → 体素整数坐标 [ix, iy, iz] */
export function indexToCell(idx) {
  if (!Number.isInteger(idx) || idx < 0 || idx >= N_CELLS) {
    throw new Q12Error("E_INVALID_CELL_INDEX", "线性索引越界: " + String(idx));
  }
  const ix = idx % NX;
  const iy = Math.floor(idx / NX) % NY;
  const iz = Math.floor(idx / (NX * NY));
  return [ix, iy, iz];
}

/** 体素整数坐标 → 体素中心 double 坐标 c */
export function cellCenter(ix, iy, iz) {
  return [OX + (ix + 0.5) * H, OY + (iy + 0.5) * H, OZ + (iz + 0.5) * H];
}

/** 分配零填充稠密网格（28,800,000 B） */
export function allocateVoxelMask() {
  return new Uint32Array(N_CELLS);
}

/** 创建池化缓冲记录（记录创建时 ruleVersion 以判定跨版本复用） */
export function createPooledGrid(rule = buildRuleVersion()) {
  validateRuleVersion(rule);
  return { voxelMask: allocateVoxelMask(), ruleVersion: rule, ruleKey: canonicalRuleKey(rule) };
}

/**
 * 池化复用前处理（r1.2 §1.1.1 失效与清零）：
 * - rule_version 任一字段变化 → 禁止复用，分配新的零填充数组（reused=false）。
 * - 同 rule_version → 先检查缓冲保留位是否损坏（损坏→E_CORRUPT_VOXEL_MASK 拒绝），再 fill(0) 清零。
 */
export function resetPooledGrid(pool, rule) {
  validateRuleVersion(rule);
  const key = canonicalRuleKey(rule);
  if (!pool || pool.ruleKey !== key || !ruleVersionEqual(pool.ruleVersion, rule)) {
    return {
      pool: createPooledGrid(rule),
      reused: false,
      reason: "rule_version_changed_or_missing_pool",
    };
  }
  const vox = pool.voxelMask;
  for (let i = 0; i < vox.length; i++) {
    if ((vox[i] & RESERVED_MASK) !== 0) {
      throw new Q12Error("E_CORRUPT_VOXEL_MASK", "池化缓冲保留位非零 idx=" + i);
    }
  }
  vox.fill(0);
  return { pool, reused: true, reason: "fill0_cleared_body_and_evaluated" };
}

function preValidateAndFlattenPos(pos) {
  let n, getXYZ;
  if (pos instanceof Float32Array || pos instanceof Float64Array) {
    if (pos.length % 3 !== 0) throw new Q12Error("E_INVALID_COORD", "扁平坐标数组长度须为 3 的倍数");
    n = pos.length / 3;
    getXYZ = (p) => [pos[p * 3], pos[p * 3 + 1], pos[p * 3 + 2]];
  } else if (Array.isArray(pos)) {
    n = pos.length;
    getXYZ = (p) => pos[p];
  } else {
    throw new Q12Error("E_INVALID_COORD", "pos_f32 必须为 Float32Array 或 [N][3] 数组");
  }
  const flat = new Float64Array(n * 3); // 存 float32 精确值提升 double（无损）
  for (let p = 0; p < n; p++) {
    const xyz = getXYZ(p);
    if (!xyz || xyz.length !== 3) throw new Q12Error("E_INVALID_COORD", "粒子 " + p + " 坐标维度错误");
    for (let k = 0; k < 3; k++) {
      const v = xyz[k];
      // 严格拒绝 null/字符串/NaN/Infinity；pos_f32 语义取 float32 精确值
      if (typeof v !== "number" || !Number.isFinite(v)) {
        throw new Q12Error("E_INVALID_COORD", "粒子 " + p + " 含非有限/非数值坐标 (" + String(v) + ")");
      }
      const f32 = Math.fround(v);
      if (!Number.isFinite(f32)) {
        throw new Q12Error("E_INVALID_COORD", "粒子 " + p + " 坐标 float32 溢出");
      }
      flat[p * 3 + k] = f32;
    }
  }
  return { n, flat };
}

function normalizeOriginPart(originPart, n) {
  const out = new Uint8Array(n); // 默认补 0
  if (originPart === undefined || originPart === null) return out;
  if (typeof originPart.length !== "number" || originPart.length !== n) {
    throw new Q12Error("E_INVALID_ORIGIN", "originPart 长度须等于粒子数 N");
  }
  for (let p = 0; p < n; p++) {
    const v = originPart[p];
    if (v === undefined || v === null) { out[p] = 0; continue; }
    if (!Number.isInteger(v) || v < 0 || v > 24) {
      throw new Q12Error("E_INVALID_ORIGIN", "originPart[" + p + "] 必须为 0..24 整数");
    }
    out[p] = v;
  }
  return out;
}

/** 单粒子在 voxelMask[idx] 上的固定缓存读取/首次计算状态机（供主循环与测试复用） */
export function readOrComputeVoxel(voxelMask, idx, evaluator) {
  // 调用方保证 idx 域内合法（0..7,199,999）
  const v = voxelMask[idx] >>> 0;
  // Step 1: 保留位（所有状态）
  if ((v & RESERVED_MASK) !== 0) {
    throw new Q12Error("E_CORRUPT_VOXEL_MASK", "保留位 18..30 非零 idx=" + idx + " v=0x" + v.toString(16));
  }
  if ((v & EVALUATED) === 0) {
    // Step 2: EVALUATED=0 且语义非零 → 损坏，禁止静默覆盖
    if ((v & SEMANTIC_MASK) !== 0) {
      throw new Q12Error("E_CORRUPT_VOXEL_MASK", "EVALUATED=0 但身体位非零（拒绝静默覆盖）idx=" + idx + " v=0x" + v.toString(16));
    }
    // Step 3: 允许首次计算（局部算完 m 后单次 32 位写）
    let m = (evaluator() & SEMANTIC_MASK) >>> 0;
    if ((m & MUTEX_MASK) === MUTEX_MASK) {
      throw new Q12Error("E_CORRUPT_VOXEL_MASK", "首次计算结果违反 SHELL/INNER 互斥");
    }
    voxelMask[idx] = ((m & SEMANTIC_MASK) | EVALUATED) >>> 0; // 单次原子写
    return { m: m >>> 0, action: "first_compute", stored: voxelMask[idx] >>> 0 };
  }
  // Step 4: 缓存命中提取
  const m = (v & SEMANTIC_MASK) >>> 0;
  // Step 5: m=0 合法（不在此处误报）
  // Step 6: SHELL+INNER 互斥损坏检查
  if ((m & MUTEX_MASK) === MUTEX_MASK) {
    throw new Q12Error("E_CORRUPT_VOXEL_MASK", "EVALUATED=1 且 SHELL+INNER 同时置位 idx=" + idx);
  }
  // Step 7: 合法命中（不重新执行任何区域谓词）
  return { m: m >>> 0, action: "cache_hit", stored: v };
}

/** near_boundary 诊断 SDF（保守近似，仅诊断 nearBoundaryMask，不改 geomMask/状态/verdict） */
function diagnosticSdfForPart(partId, x, y, z) {
  // 对球对称/近似球体用径向距离，对躯干壳用 ρ 径向近似；仅用于 |sdf|<=δ 的诊断带
  switch (partId) {
    case 1: return sphereSdf(x, y, z, [0, 0.9, 0.01], 0.1225);
    case 6: {
      const rho = torsoRho(x, y, z);
      if (rho === null) return null;
      return (rho - 0.965) * 0.2; // 壳带半宽约 0.035R 的保守诊断尺度
    }
    case 7: {
      const rho = torsoRho(x, y, z);
      if (rho === null) return null;
      return (rho - 0.86) * 0.14;
    }
    default: return null; // 其他部件 SDF 未近似时不计算（不置诊断位）
  }
}

function computeNearBoundaryMask(x, y, z, rule) {
  // 诊断接口：仅返回是否靠近边界（对可用 SDF 的部件做 OR 演示诊断；
  // 主 nearBoundaryMask 位定义见下方逐部件函数，绝不反向影响归属）
  let mask = 0;
  for (let b = 1; b <= 18; b++) {
    const sdf = diagnosticSdfForPart(b, x, y, z);
    if (sdf !== null && nearBoundaryDiagnostic(sdf, rule.near_boundary_band_u)) {
      mask = (mask | (1 << (b - 1))) >>> 0;
    }
  }
  return mask >>> 0;
}

/**
 * 稠密网格归属主入口（O-3 体素中心归属 + EVALUATED 惰性缓存）。
 * options:
 *   - voxelMask: 可选外部 Uint32Array(7.2M)（用于池化/预热缓存/注入损坏测试；默认新分配零填充）
 *   - clearVoxelMask: true 时先对传入 voxelMask 执行 fill(0)（默认 false，尊重外部缓存）
 *   - evaluator: 可选 (centerArray)=>mask 诊断钩子（默认 bodyMaskAt），用于统计谓词调用次数
 *   - exactMask: true 时分配 exactMask（默认不分配）
 */
export function attributeDense(pos, originPart, rule = buildRuleVersion(), options = {}) {
  // 0. 规则与 guarded 拒绝（在任何网格写入/分配前）
  validateRuleVersion(rule);
  if (rule.boundary_guard_enabled === true) throw new Q12Error("E_GUARDED_DISABLED", "guarded 未启用");

  // 1. 输入坐标与 originPart 全量预校验（保证 NaN/Inf 时不写任何网格，no_grid_write=true）
  const { n, flat } = preValidateAndFlattenPos(pos);
  const originOut = normalizeOriginPart(originPart, n); // 内部副本；绝不写调用方 originPart

  // 2. 网格缓冲
  let vox = options.voxelMask || allocateVoxelMask();
  if (!(vox instanceof Uint32Array) || vox.length !== N_CELLS) {
    throw new Q12Error("E_INVALID_VOXEL_BUFFER", "voxelMask 必须为 Uint32Array(7,200,000)");
  }
  if (options.clearVoxelMask === true) {
    const chk = resetPooledGrid({ voxelMask: vox, ruleVersion: rule, ruleKey: canonicalRuleKey(rule) }, rule);
    vox = chk.pool.voxelMask;
  }

  // 3. 逐粒子默认输出数组（8 B/粒子：geomMask 4 + domainValid 1 + status 1 + primary 1 + originPart 1）
  const geomMask = new Uint32Array(n);
  const domainValid = new Uint8Array(n);
  const particleStatus = new Uint8Array(n);
  const primaryGeom = new Uint8Array(n);
  primaryGeom.fill(255); // 初始 primary=255、status=0（逐粒子处理后设为 1/2/3）

  // 可选诊断数组默认不分配
  const wantExact = options.exactMask === true;
  const exactMask = wantExact ? new Uint32Array(n) : null;
  const nearBoundaryMask = rule.near_boundary_mode === 1 ? new Uint32Array(n) : null;

  const customEvaluator = typeof options.evaluator === "function" ? options.evaluator : null;
  let firstComputeCount = 0, cacheHitCount = 0, gridWriteCount = 0, outOfDomainCount = 0;

  for (let p = 0; p < n; p++) {
    const x = flat[p * 3], y = flat[p * 3 + 1], z = flat[p * 3 + 2];
    // pos_f32 已无损 float32，直接用精确 double 计算 + 4 ULP 精确边界重算
    const ix = axisCellIndex(x, 0), iy = axisCellIndex(y, 1), iz = axisCellIndex(z, 2);
    if (ix < 0 || ix >= NX || iy < 0 || iy >= NY || iz < 0 || iz >= NZ) {
      // 域外：linear_index=-1，绝不读写 voxelMask[idx]
      domainValid[p] = 0;
      geomMask[p] = 0;
      primaryGeom[p] = 255;
      particleStatus[p] = 3; // 域外状态 3，绝不记为 2
      outOfDomainCount++;
      continue;
    }
    domainValid[p] = 1;
    const idx = ix + NX * iy + NX * NY * iz;
    const cx = OX + (ix + 0.5) * H, cy = OY + (iy + 0.5) * H, cz = OZ + (iz + 0.5) * H;

    let callsThisParticle = 0;
    const evalFn = () => {
      callsThisParticle++;
      return customEvaluator ? customEvaluator([cx, cy, cz]) : bodyMaskAt([cx, cy, cz]);
    };
    const r = readOrComputeVoxel(vox, idx, evalFn);
    if (r.action === "first_compute") {
      firstComputeCount++;
      gridWriteCount++; // readOrComputeVoxel 内仅一次 32 位赋值
    } else {
      cacheHitCount++;
    }
    const m = r.m >>> 0;
    geomMask[p] = m;
    if (m === 0) {
      primaryGeom[p] = 255;
      particleStatus[p] = 2;
    } else {
      primaryGeom[p] = primaryFromMask(m);
      particleStatus[p] = 1;
    }
    if (exactMask) exactMask[p] = exactPointMask([x, y, z]);
    if (nearBoundaryMask) nearBoundaryMask[p] = computeNearBoundaryMask(x, y, z, rule);
  }

  // 4. 域内聚合摘要（仅限 Phase 1 测试所需口径；完整 37 指标聚合属 Phase 2）
  const summary = summarizeAttribution({ n, geomMask, domainValid, particleStatus, originPart: originOut });
  const result = {
    voxelMask: vox,
    geomMask,
    domainValid,
    particleStatus,
    primaryGeom,
    originPart: originOut, // 只读 sidecar 的独立副本
    exactMask,
    nearBoundaryMask,
    stats: {
      region_evaluator_cells: firstComputeCount, // 每次首次计算调用一次 evaluator（18 谓词）
      first_compute_count: firstComputeCount,
      cache_hit_count: cacheHitCount,
      grid_write_count: gridWriteCount,
      out_of_domain_count: outOfDomainCount,
      region_predicate_calls_approx: firstComputeCount * 18,
    },
    summary,
    run_metadata: {
      rule_id: rule.id,
      rule_cache_key: canonicalRuleKey(rule),
      baseline_zip_sha256: BASELINE_LOCK.baseline_zip_sha256,
      occupancy_rule: rule.occupancy_rule,
      boundary_rule_mode: rule.boundary_rule_mode,
      near_boundary_mode: rule.near_boundary_mode,
      single_threaded: true,
      random_called: false,
      arrays_bytes: N_CELLS * 4 + n * 8 + (exactMask ? n * 4 : 0) + (nearBoundaryMask ? n * 4 : 0),
    },
  };
  return result;
}

/** Phase 1 最小域内聚合（M-05/M-21/M-22/M-24/M-29/30/31/M-36/M-37 与 D-04 BC-1 口径） */
export function summarizeAttribution({ n, geomMask, domainValid, particleStatus, originPart }) {
  const N = n;
  let inDomain = 0, ood = 0, outsideAllParts = 0, sharedContrib = 0;
  const hist = new Array(19).fill(0);
  let bodyDen = 0, bodyNum = 0, oodBody = 0;
  for (let p = 0; p < n; p++) {
    const origin = originPart ? originPart[p] : 0;
    const isBodyOrigin = origin >= 1 && origin <= 18;
    if (domainValid[p] === 1) {
      inDomain++;
      const m = (geomMask[p] & SEMANTIC_MASK) >>> 0;
      const k = popcount32(m);
      hist[k]++;
      if (k >= 2) sharedContrib += k; // Σ_{b_i≥2} b_i（b_i=popcount），绝非 2×shared
      if (m === 0) outsideAllParts++;
      if (isBodyOrigin) { bodyDen++; if (m !== 0) bodyNum++; }
    } else {
      ood++;
      if (isBodyOrigin) oodBody++; // 域外身体来源单列，不进 BC-1 分子分母
    }
  }
  const N_eval = inDomain;
  const outsideEval = outsideAllParts;
  const coverageStatus = N === 0 ? "NOT_EVALUABLE_EMPTY_SCOPE" : (ood === 0 ? "VALID" : "PARTIAL_OUT_OF_DOMAIN");
  const geomCovStatus = N_eval === 0 ? "NOT_EVALUABLE_EMPTY_SCOPE" : (ood === 0 ? "VALID" : "PARTIAL_OUT_OF_DOMAIN");
  const bodyCompStatus = bodyDen === 0 ? "NOT_EVALUABLE_EMPTY_SCOPE" : (oodBody === 0 ? "VALID" : "PARTIAL_OUT_OF_DOMAIN");
  return {
    N,
    N_eval,
    in_domain_particles: inDomain,
    out_of_domain_particles: ood,
    out_of_domain_rate: N > 0 ? ood / N : null,
    domain_coverage: N > 0 ? (N - ood) / N : null,
    coverage_status: coverageStatus,
    outside_all_parts_particles: outsideAllParts,
    outside_eval_particles: outsideEval,
    geom_coverage_all: N_eval > 0 ? (N_eval - outsideEval) / N_eval : null,
    geom_coverage_status: geomCovStatus,
    eval_scope: "all_particles",
    multi_part_histogram: hist,
    shared_part_contrib: sharedContrib,
    body_completeness: bodyDen > 0 ? bodyNum / bodyDen : null,
    body_completeness_status: bodyCompStatus,
    body_denominator_count: bodyDen,
    body_numerator_count: bodyNum,
    ood_body_particles: oodBody,
  };
}

/** 输出一致性校验（T-18：status 矛盾/位污染不得静默通过） */
export function validateOutputConsistency(out) {
  const n = out.geomMask.length;
  for (let p = 0; p < n; p++) {
    const m = out.geomMask[p] >>> 0;
    const dv = out.domainValid[p], st = out.particleStatus[p], pg = out.primaryGeom[p];
    if ((m & SEMANTIC_MASK) !== m) throw new Q12Error("E_INVALID_MASK", "geomMask 含非身体/EVALUATED/保留位 p=" + p);
    if ((m & MUTEX_MASK) === MUTEX_MASK) throw new Q12Error("E_CORRUPT_VOXEL_MASK", "geomMask SHELL+INNER 同置 p=" + p);
    if (dv === 0) {
      if (!(m === 0 && st === 3 && pg === 255)) throw new Q12Error("E_STATUS_CONTRADICTION", "域外粒子字段矛盾 p=" + p);
    } else if (dv === 1) {
      if (m === 0) {
        if (!(st === 2 && pg === 255)) throw new Q12Error("E_STATUS_CONTRADICTION", "域内未归属字段矛盾 p=" + p);
      } else {
        if (st !== 1 || pg !== primaryFromMask(m)) throw new Q12Error("E_STATUS_CONTRADICTION", "域内已归属字段矛盾 p=" + p);
      }
    } else {
      throw new Q12Error("E_STATUS_CONTRADICTION", "domainValid 非 0/1 p=" + p);
    }
  }
  return true;
}

export function computeRunHashes(out) {
  return {
    voxel_semantic_sha256: semanticHashVoxelMask(out.voxelMask),
    particle_summary_sha256: particleSummaryHash(out),
    voxel_state_diagnostic_sha256: voxelMaskStateSha256(out.voxelMask), // 仅诊断，含 EVALUATED
  };
}
