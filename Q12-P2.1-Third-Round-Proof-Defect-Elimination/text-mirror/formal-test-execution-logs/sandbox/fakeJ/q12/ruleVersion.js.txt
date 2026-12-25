/* ============================================================
 * Q-12 Phase 1 · q12/ruleVersion.js
 * 规则版本 / 常量冻结 / R3-01 位编号 / 缓存失效键（r1.2 §1.0、§1.4）
 *
 * 唯一规格来源：Phase 0 锁定的 r1.2 基线
 * ZIP SHA-256 = 4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67
 * 源码几何常量基准：jarvis/ui/shapes/abstract_humanoid.js L58–128（D-13 A，只读引用）。
 * ============================================================ */

import { sha256Hex, utf8Bytes } from "./hash.js";

export const BASELINE_LOCK = Object.freeze({
  phase0_package: "q12-phase0-baseline-lock",
  baseline_zip: "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip",
  baseline_zip_sha256: "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67",
  baseline_dir: "q12-engineering-readiness-r1.2-evaluated-integrity",
});

export const EVALUATED = 0x80000000;
export const SEMANTIC_MASK = 0x0003FFFF;
export const RESERVED_MASK = 0x7FFC0000;
export const TORSO_SHELL_BIT = 0x00000020;
export const TORSO_INNER_BIT = 0x00000040;
export const MUTEX_MASK = 0x00000060;

export const GRID_H_U = 0.005;
export const GRID_ORIGIN_U = Object.freeze([-0.5, -0.4, -0.3]);
export const GRID_DIMS = Object.freeze([200, 300, 120]); // nx, ny, nz
export const N_CELLS = 7200000; // 200 * 300 * 120
export const NEAR_BOUNDARY_BAND_U = 0.004330127018922193; // (√3/2)·h
export const BODY_PART_COUNT = 18;

export const PART_NAMES = Object.freeze([
  "HEAD", "NECK", "CLAV", "DELT_L", "DELT_R", "TORSO_SHELL", "TORSO_INNER",
  "ARM_UPPER_L", "ARM_UPPER_R", "ELBOW_L", "ELBOW_R", "FOREARM_L", "FOREARM_R",
  "WRIST_L", "WRIST_R", "HAND_L", "HAND_R", "PELVIS",
  "FILAMENT_BEAD", "WATERFALL", "HAND_STREAM", "SEA", "NODE_WARM", "AUX_FALLBACK",
]);

function hex8(u32) {
  return "0x" + (u32 >>> 0).toString(16).padStart(8, "0").toUpperCase().replace(/^0X/, "0x");
}
// 规格表格统一小写十六进制 0x00020000 形式：
function hex8Lower(u32) {
  return "0x" + (u32 >>> 0).toString(16).padStart(8, "0");
}

/** R3-01 24 部件注册表：part_id b → bit_position b−1 → mask_bit 1u<<(b−1) */
export const PART_REGISTRY = Object.freeze(PART_NAMES.map((name, i) => {
  const partId = i + 1;
  const bitPos = partId - 1;
  const mask = (1 << bitPos) >>> 0;
  return Object.freeze({
    part_id: partId,
    name,
    bit_position: bitPos,
    mask_bit: mask,
    mask_bit_hex: hex8Lower(mask),
    is_body: partId <= 18,
    // 仅历史对照字段，禁止用于 Phase 1 计算：
    r2_1_orig_mask_historical_hex: hex8Lower((1 << partId) >>> 0),
  });
}));

export function partIdToBitPosition(partId) {
  if (!Number.isInteger(partId) || partId < 1 || partId > 24) {
    throw new Q12Error("E_INVALID_PART_ID", "part_id 必须为 1..24，收到 " + String(partId));
  }
  return partId - 1;
}

export function partIdToMask(partId) {
  return (1 << partIdToBitPosition(partId)) >>> 0;
}

export function popcount32(m) {
  let x = m >>> 0;
  x = x - ((x >>> 1) & 0x55555555);
  x = (x & 0x33333333) + ((x >>> 2) & 0x33333333);
  x = (x + (x >>> 4)) & 0x0f0f0f0f;
  return (Math.imul(x, 0x01010101) >>> 24) >>> 0;
}

export function ctz32(m) {
  const u = m >>> 0;
  if (u === 0) throw new Q12Error("E_INVALID_MASK", "ctz32(0) 未定义（调用方须先判 m!=0）");
  let c = 0;
  while (((u >>> c) & 1) === 0) c++;
  return c;
}

/** primary_geom 纯函数：m==0 → 255；否则 ctz(m)+1（互斥合法性由缓存读取层校验） */
export function primaryFromMask(m) {
  const s = (m & SEMANTIC_MASK) >>> 0;
  if (s === 0) return 255;
  return ctz32(s) + 1;
}

/** 统一错误类型：message 以错误码开头，code 字段可直接断言 */
export class Q12Error extends Error {
  constructor(code, detail = "") {
    super(code + (detail ? ": " + detail : ""));
    this.name = "Q12Error";
    this.code = code;
  }
}

/** 源码结构常量（abstract_humanoid.js L58–88 只读转录，D-13 A） */
export const SOURCE_FORM_CONSTANTS = Object.freeze({
  HEAD: { c: [0, 0.9, 0.01], rx: 0.1225, ry: 0.14, rz: 0.124 },
  NECK: { a: [0, 0.56, -0.004], b: [0, 0.79, -0.004], ra: 0.09, rb: 0.074 },
  CLAV: { a: [0, 0.575, 0], b: [0.232, 0.468, 0.004], ra: 0.058, rb: 0.06 },
  DELT: { c: [0.225, 0.452, 0.004], rx: 0.039, ry: 0.058, rz: 0.052 },
  TORSO: { y0: -0.3, y1: 0.5, depth: 0.62 },
  PELVIS: { c: [0, -0.12, 0], rx: 0.158, ry: 0.1, rz: 0.105 },
  ARM: {
    shoulder: [0.215, 0.44, 0.006],
    elbow: [0.255, 0.16, 0.02],
    wrist: [0.255, -0.082, 0.06],
    palm: [0.252, -0.14, 0.068],
    rUpper: [0.04, 0.046, 0.038],
    rFore: [0.044, 0.048, 0.034],
    palmR: [0.028, 0.05, 0.017],
    fingerRootY: -0.186,
    fingers: [
      { f: -1.5, len: 0.082, r0: 0.009, r1: 0.007 },
      { f: -0.5, len: 0.095, r0: 0.009, r1: 0.007 },
      { f: 0.5, len: 0.088, r0: 0.009, r1: 0.007 },
      { f: 1.5, len: 0.07, r0: 0.009, r1: 0.007 },
    ],
    fingerSpreadRoot: 0.019,
    fingerSpreadTip: 0.038,
    thumb: {
      a: [0.222, -0.118, 0.072],
      b: [0.196, -0.15, 0.082],
      c: [0.186, -0.18, 0.088],
      ra: 0.01,
      rb: 0.008,
    },
  },
});

export function canonicalJson(value) {
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  if (Array.isArray(value)) return "[" + value.map(canonicalJson).join(",") + "]";
  const keys = Object.keys(value).sort();
  return "{" + keys.map((k) => JSON.stringify(k) + ":" + canonicalJson(value[k])).join(",") + "}";
}

export const FORM_CONSTANTS_SHA256 = sha256Hex(utf8Bytes(canonicalJson(SOURCE_FORM_CONSTANTS)));

export const DEFAULT_REGION_VERSIONS = Object.freeze({
  part_regions: "r1.9-02-candidate-RP-source-constants",
  torso_n1: "r1.5-T-OPEN-04-N1",
  pelvis_ellipsoid: "r1.5-T-OPEN-04-full-solid-q<=1",
  head_jaw: "r1.9-E_HEAD-jaw-0.80-0.20",
  hand_solid_union: "r1.5-T-OPEN-08-solid-only-no-glow",
});

export const METRIC_REGISTRY_VERSION = "q12-metrics-r1.9-M01-M37-registry-ref-only";

const RULE_FIELD_NAMES = Object.freeze([
  "enc", "h_u", "origin_u", "dims", "occupancy_rule", "boundary_rule_mode",
  "boundary_guard_enabled", "eps_boundary", "eps_pos", "near_boundary_mode",
  "near_boundary_band_u", "region_versions", "form_constants_sha256",
  "metric_registry_version",
]);

/** 缓存失效完整负载（含全部字段，不含派生 id） */
export function ruleCachePayload(rule) {
  const out = {};
  for (const k of RULE_FIELD_NAMES) out[k] = rule[k];
  return out;
}

export function canonicalRuleKey(rule) {
  return canonicalJson(ruleCachePayload(rule));
}

/** 完整字段比较（任何字段变化即视为不同规则，禁止复用缓存） */
export function ruleVersionEqual(a, b) {
  if (!a || !b) return false;
  return canonicalRuleKey(a) === canonicalRuleKey(b);
}

export function validateRuleVersion(rule) {
  if (!rule || typeof rule !== "object") {
    throw new Q12Error("E_RULE_VERSION_MISMATCH", "rule_version 必须为对象");
  }
  if (rule.boundary_guard_enabled === true || rule.boundary_guard_enabled === 1) {
    throw new Q12Error("E_GUARDED_DISABLED", "guarded 边界模式关闭；boundary_guard_enabled=true 被拒绝");
  }
  const fail = (m) => { throw new Q12Error("E_RULE_VERSION_MISMATCH", m); };
  if (rule.enc !== "R3-01") fail("enc 必须为 R3-01");
  if (rule.h !== undefined && rule.h !== rule.h_u) fail("h 与 h_u 不一致");
  if (rule.h_u !== GRID_H_U) fail("v1 固定 h_u=0.005（0.0025u 不启用）");
  if (!Array.isArray(rule.origin_u) || rule.origin_u.length !== 3 ||
      rule.origin_u[0] !== GRID_ORIGIN_U[0] || rule.origin_u[1] !== GRID_ORIGIN_U[1] || rule.origin_u[2] !== GRID_ORIGIN_U[2]) {
    fail("origin_u 必须为 [-0.5,-0.4,-0.3]");
  }
  if (!Array.isArray(rule.dims) || rule.dims.length !== 3 ||
      rule.dims[0] !== 200 || rule.dims[1] !== 300 || rule.dims[2] !== 120) {
    fail("dims 必须为 [200,300,120]");
  }
  if (rule.occupancy_rule !== "O-3") fail("occupancy_rule 必须为 O-3");
  if (rule.boundary_rule_mode !== "strict_float32_actual_half_open") fail("boundary_rule_mode 必须为 strict_float32_actual_half_open");
  if (rule.boundary_guard_enabled !== false) fail("boundary_guard_enabled 必须为 false");
  if (rule.eps_boundary !== null || rule.eps_pos !== null) fail("eps_boundary/eps_pos 必须为 null（无 epsilon）");
  if (rule.near_boundary_mode !== 0 && rule.near_boundary_mode !== 1) fail("near_boundary_mode 必须为 0 或 1");
  if (!(typeof rule.near_boundary_band_u === "number" && Number.isFinite(rule.near_boundary_band_u) && rule.near_boundary_band_u > 0)) {
    fail("near_boundary_band_u 必须为正有限数");
  }
  if (!rule.region_versions || typeof rule.region_versions !== "object" || Array.isArray(rule.region_versions)) fail("region_versions 缺失");
  if (typeof rule.form_constants_sha256 !== "string" || !/^[0-9a-f]{64}$/.test(rule.form_constants_sha256)) fail("form_constants_sha256 必须为 64 位小写 hex");
  if (typeof rule.metric_registry_version !== "string" || rule.metric_registry_version.length === 0) fail("metric_registry_version 缺失");
  return rule;
}

/**
 * 构造冻结 rule_version（深冻结）；任一字段变化默认产生新的派生 id。
 * 即使调用方显式指定 id，缓存兼容判断仍比较 canonicalRuleKey 全部字段。
 */
export function buildRuleVersion(overrides = {}) {
  const merged = {
    enc: "R3-01",
    h_u: GRID_H_U,
    origin_u: GRID_ORIGIN_U.slice(),
    dims: GRID_DIMS.slice(),
    occupancy_rule: "O-3",
    boundary_rule_mode: "strict_float32_actual_half_open",
    boundary_guard_enabled: false,
    eps_boundary: null,
    eps_pos: null,
    near_boundary_mode: 0,
    near_boundary_band_u: NEAR_BOUNDARY_BAND_U,
    region_versions: Object.assign({}, DEFAULT_REGION_VERSIONS, overrides.region_versions || {}),
    form_constants_sha256: FORM_CONSTANTS_SHA256,
    metric_registry_version: METRIC_REGISTRY_VERSION,
  };
  for (const k of RULE_FIELD_NAMES) {
    if (Object.prototype.hasOwnProperty.call(overrides, k) && k !== "region_versions") merged[k] = overrides[k];
  }
  validateRuleVersion(merged);
  const derivedKey = canonicalRuleKey(merged);
  const id = Object.prototype.hasOwnProperty.call(overrides, "id") && overrides.id !== undefined
    ? overrides.id
    : "q12-r12-" + sha256Hex(utf8Bytes(derivedKey)).slice(0, 24);
  merged.id = id;
  Object.freeze(merged.origin_u);
  Object.freeze(merged.dims);
  Object.freeze(merged.region_versions);
  return Object.freeze(merged);
}

export const DEFAULT_RULE_VERSION = buildRuleVersion();
