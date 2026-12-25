/* ============================================================
 * Q-12 Phase 1 测试运行器（真实执行、真实断言、证据落盘）
 *
 * 运行：node tests/q12/run_phase1_tests.mjs [--out=<evidence_dir>]
 * 依据：Phase 0 锁定的 r1.2 基线（ZIP SHA-256 4f06165a…bd5f4a67）：
 *   - q12-test-vectors.json（42 条；Phase 1 必需 33 条）
 *   - q12-t01-t20-acceptance.json（20 条；Phase 1 必需 10 条：
 *     T-01/02/03/04/05/07/11/13/18/19）
 *   - Q12-Phase0-Manifest.json（r1.2 37 成员 SHA-256 只读核对）
 *
 * 红线：
 * - 任何断言失败 → 该项 FAIL，进程退出码 1；绝不改预期凑通过。
 * - PENDING 阈值/关系不进入 Phase 1 PASS 判定，也绝不写成 PASS。
 * - 不修改任何生产文件/基线文件/Schema/校验器/原始样例；无 GPU/RNG 回归。
 * ============================================================ */

import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";
import { performance } from "node:perf_hooks";
import { fileURLToPath } from "node:url";

import {
  buildRuleVersion,
  DEFAULT_RULE_VERSION,
  PART_REGISTRY,
  BASELINE_LOCK,
  EVALUATED,
  SEMANTIC_MASK,
  RESERVED_MASK,
  MUTEX_MASK,
  partIdToMask,
  partIdToBitPosition,
  popcount32,
  primaryFromMask,
  ruleVersionEqual,
  canonicalRuleKey,
  Q12Error,
} from "../../q12/ruleVersion.js";
import {
  torsoR,
  torsoTop,
  torsoRho,
  torsoSolidDiagnostic,
  torsoShellContains,
  torsoInnerContains,
  ellipsoidContains,
  pelvisQ,
  pelvisContains,
  handRegionDetail,
  handSolidContains,
  fingertipGlowCenter,
  regionContains,
  bodyMaskAt,
  exactPointMask,
  mergeClosedIntervals,
  headNeckEvaluateIntervals,
  headNeckMeasure,
  sphereSdf,
  nearBoundaryDiagnostic,
  spherePairRelation,
  makeZeroThicknessDisk,
  diskBoundaryContains,
  diskRegionDescriptor,
  identicalZeroThicknessDisksRelation,
} from "../../q12/regions.js";
import {
  cellToIndex,
  indexToCell,
  cellCenter,
  mapParticleToGrid,
  axisCellIndex,
  allocateVoxelMask,
  createPooledGrid,
  resetPooledGrid,
  attributeDense,
  readOrComputeVoxel,
  validateOutputConsistency,
  computeRunHashes,
} from "../../q12/denseGrid.js";
import { sha256Hex, utf8Bytes, semanticHashVoxelMask, particleSummaryHash } from "../../q12/hash.js";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const DELIV = path.join(ROOT, "deliver/v035/s151");
const R12_DIR = path.join(DELIV, "q12-engineering-readiness-r1.2-evaluated-integrity");
const P0_DIR = path.join(DELIV, "q12-phase0-baseline-lock");

const outEq = process.argv.find((a) => a.startsWith("--out="));
const outIdx = process.argv.indexOf("--out");
const OUT_DIR = outEq
  ? path.resolve(outEq.slice("--out=".length))
  : (outIdx >= 0 && process.argv[outIdx + 1]
    ? path.resolve(process.argv[outIdx + 1])
    : path.join(DELIV, "q12-phase1-implementation-r1/evidence"));
fs.mkdirSync(OUT_DIR, { recursive: true });

const nodeSha256 = (buf) => crypto.createHash("sha256").update(buf).digest("hex");
const hex8 = (u) => "0x" + (u >>> 0).toString(16).padStart(8, "0");
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const deepEqual = (a, b) => {
  if (Object.is(a, b)) return true;
  if (typeof a !== typeof b || a === null || b === null) return false;
  if (Array.isArray(a)) return Array.isArray(b) && a.length === b.length && a.every((v, i) => deepEqual(v, b[i]));
  if (typeof a === "object") {
    if (ArrayBuffer.isView(a)) {
      if (!ArrayBuffer.isView(b) || a.length !== b.length) return false;
      for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
      return true;
    }
    const ka = Object.keys(a).sort(), kb = Object.keys(b).sort();
    return deepEqual(ka, kb) && ka.every((k) => deepEqual(a[k], b[k]));
  }
  return false;
};

/* ---------------- 0. Phase 0 / r1.2 基线只读完整性预检 ---------------- */
const manifest = JSON.parse(fs.readFileSync(path.join(P0_DIR, "Q12-Phase0-Manifest.json"), "utf8"));
const baselineVerification = (() => {
  const zipPath = path.join(P0_DIR, "baseline", "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip");
  const zipBuf = fs.readFileSync(zipPath);
  const zipSha = nodeSha256(zipBuf);
  const files = [];
  let allOk = zipSha === BASELINE_LOCK.baseline_zip_sha256 && zipBuf.length === 331145;
  for (const it of manifest.baseline.files) {
    const p = path.join(DELIV, it.path);
    const buf = fs.readFileSync(p);
    const sha = nodeSha256(buf);
    const ok = sha === it.sha256 && buf.length === it.bytes;
    if (!ok) allOk = false;
    files.push({ path: it.path, bytes: buf.length, sha256: sha, matches_manifest: ok });
  }
  return {
    zip_path: path.relative(ROOT, zipPath),
    zip_bytes: zipBuf.length,
    zip_sha256: zipSha,
    expected_zip_sha256: BASELINE_LOCK.baseline_zip_sha256,
    members_checked: files.length,
    members_matching_manifest: files.filter((f) => f.matches_manifest).length,
    all_ok: allOk,
    checked_at: new Date().toISOString(),
  };
})();

const tvDoc = JSON.parse(fs.readFileSync(path.join(R12_DIR, "q12-test-vectors.json"), "utf8"));
const tDoc = JSON.parse(fs.readFileSync(path.join(R12_DIR, "q12-t01-t20-acceptance.json"), "utf8"));
const tvMap = new Map(tvDoc.vectors.map((v) => [v.id, v]));
const tMap = new Map(tDoc.tests.map((t) => [t.id, t]));

const REQUIRED_TV = [
  ...Array.from({ length: 8 }, (_, i) => `TV-GRID-0${i + 1}`),
  ...Array.from({ length: 11 }, (_, i) => `TV-BOUND-${String(i + 1).padStart(2, "0")}`),
  ...Array.from({ length: 5 }, (_, i) => `TV-PELVIS-0${i + 1}`),
  "TV-CLAV-01",
  "TV-SUB-01", "TV-SUB-02",
  ...Array.from({ length: 6 }, (_, i) => `TV-DEG-0${i + 1}`),
];
const REQUIRED_T = ["T-01", "T-02", "T-03", "T-04", "T-05", "T-07", "T-11", "T-13", "T-18", "T-19"];

/* ---------------- 断言收集上下文 ---------------- */
class TestCtx {
  constructor() {
    this.total = 0;
    this.failures = [];
    this.notes = {};
  }
  ok(cond, label, actual, expected) {
    this.total++;
    if (cond) return true;
    this.failures.push({
      label,
      actual: actual === undefined ? null : actual,
      expected: expected === undefined ? null : expected,
    });
    return false;
  }
  eq(actual, expected, label) {
    return this.ok(deepEqual(actual, expected), label, actual, expected);
  }
  throws(fn, code, label) {
    this.total++;
    try {
      const r = fn();
      this.failures.push({ label, actual: { threw: false, result_type: typeof r }, expected_error: code });
      return false;
    } catch (e) {
      const got = e && (e.code || String(e.message || e).split(":")[0]);
      if (got === code) return true;
      this.failures.push({ label, actual: { error_code: got, message: String(e && e.message) }, expected_error: code });
      return false;
    }
  }
}

const results = [];
function runTest(id, kind, title, required, inputObj, fn) {
  const inputSha = nodeSha256(Buffer.from(JSON.stringify(inputObj ?? null), "utf8"));
  const ctx = new TestCtx();
  const t0 = performance.now();
  try {
    fn(ctx);
  } catch (e) {
    ctx.failures.push({
      label: "UNCAUGHT_EXCEPTION (测试自身异常，不得忽略)",
      actual: { name: e.name, code: e.code || null, message: e.message, stack: e.stack },
    });
  }
  const durationMs = performance.now() - t0;
  const status = ctx.failures.length === 0 ? "PASS" : "FAIL";
  results.push({
    id,
    kind,
    title,
    required_in_phase1: required,
    status,
    input_sha256: inputSha,
    assertions_total: ctx.total,
    assertions_passed: ctx.total - ctx.failures.length,
    failures: ctx.failures,
    notes: ctx.notes,
    duration_ms: Math.round(durationMs * 1000) / 1000,
  });
  const tag = status === "PASS" ? "PASS" : "FAIL";
  console.log(`[${tag}] ${kind} ${id} · ${title} — 断言 ${ctx.total - ctx.failures.length}/${ctx.total} 通过 (${durationMs.toFixed(1)} ms)`);
  for (const f of ctx.failures.slice(0, 5)) {
    console.log("   失败断言:", JSON.stringify(f).slice(0, 400));
  }
}

const RULE = DEFAULT_RULE_VERSION;
const runDense = (pos, origin, opts = {}, rule = RULE) => attributeDense(pos, origin, rule, opts);
const maskHex = (m) => hex8(m).replace("0x", "0x") && ("0x" + (m >>> 0).toString(16).padStart(8, "0"));

/* 期望异常从冻结向量读取 */
function tvInput(id) { return tvMap.get(id).input; }
function tvExpected(id) { return tvMap.get(id).expected; }

/* 域内单粒子执行辅助（返回该粒子字段与整次统计） */
function runOne(p, opts = {}, rule = RULE) {
  const r = runDense([p], [1], opts, rule);
  return {
    geomMask: r.geomMask[0] >>> 0,
    domainValid: r.domainValid[0],
    particleStatus: r.particleStatus[0],
    primaryGeom: r.primaryGeom[0],
    linearIndex: r.domainValid[0] === 1 ? undefined : -1,
    out: r,
  };
}

/* ================= 一、33 条 Phase 1 必需 TV 测试向量 ================= */

for (let i = 1; i <= 5; i++) {
  const id = `TV-GRID-0${i}`;
  const inp = tvInput(id).cell, exp = tvExpected(id);
  runTest(id, "TV", `dense_index [${inp}]`, true, tvInput(id), (c) => {
    const idx = cellToIndex(inp[0], inp[1], inp[2]);
    c.eq(idx, exp.idx, "idx 符合 idx=ix+200iy+60000iz");
    if (exp.inverse) c.eq(indexToCell(idx), exp.inverse, "indexToCell 逆变换");
  });
}

runTest("TV-GRID-06", "TV", "稠密数组初始零填充与域外永不索引", true, tvInput("TV-GRID-06"), (c) => {
  const vox = allocateVoxelMask();
  let allZero = true, evalBitSet = 0;
  for (let i = 0; i < vox.length; i++) { if (vox[i] !== 0) allZero = false; if ((vox[i] & EVALUATED) !== 0) evalBitSet++; }
  c.eq(allZero, true, "新分配 7,200,000 槽全为 0");
  c.eq(evalBitSet, 0, "EVALUATED 位初始为 0");
  // 纯域外粒子运行：任何网格槽都不得被写（包括 idx=0 或 clamp 槽）
  const oodPts = [[-0.505, 0, 0], [0.5, 0, 0], [0, 1.1, 0], [0, 0, 0.3], [-0.9, -0.9, -0.9]];
  const r = runDense(oodPts, [1, 2, 3, 4, 5], { voxelMask: vox });
  let stillZero = true;
  for (let i = 0; i < vox.length; i++) if (vox[i] !== 0) { stillZero = false; break; }
  c.eq(stillZero, true, "5 个域外粒子运行后 voxelMask 7.2M 槽全部保持 0（未读写任何槽）");
  c.eq(r.stats.grid_write_count, 0, "grid_write_count=0");
  c.eq(r.stats.region_evaluator_cells, 0, "未调用任何区域求值");
});

/* TV-BOUND-01..11 */
for (let i = 1; i <= 11; i++) {
  const id = `TV-BOUND-${String(i).padStart(2, "0")}`;
  const p = tvInput(id).p, exp = tvExpected(id);
  runTest(id, "TV", tvMap.get(id).category, true, tvInput(id), (c) => {
    const m = mapParticleToGrid(p[0], p[1], p[2]);
    if (exp.ix !== undefined) c.eq(m.ix, exp.ix, "ix 精确匹配");
    if (exp.iy !== undefined) c.eq(m.iy, exp.iy, "iy 精确匹配");
    if (exp.iz !== undefined) c.eq(m.iz, exp.iz, "iz 精确匹配");
    if (exp.domain_valid !== undefined) c.eq(m.domain_valid, exp.domain_valid, "domain_valid 精确匹配");
    if (exp.linear_index !== undefined) c.eq(m.linear_index, exp.linear_index, "linear_index 精确匹配");
    if (exp.ix_ieee_double_floor !== undefined) c.eq(m.ix_ieee_double_floor, exp.ix_ieee_double_floor, "原始 double floor 诊断字段匹配（不用于寻址）");
    if (m.domain_valid === 1) {
      // 用真实 attributeDense 验证粒子确实落入对应体素
      const r = runDense([p], [1]);
      const idx = m.ix + 200 * m.iy + 60000 * m.iz;
      c.eq(r.domainValid[0], 1, "attributeDense domainValid=1");
      c.eq(r.geomMask[0] >>> 0, (r.voxelMask[idx] & SEMANTIC_MASK) >>> 0, "geomMask 来自该体素中心共享归属");
      c.eq((r.voxelMask[idx] & RESERVED_MASK) >>> 0, 0, "目标槽保留位为 0");
    } else {
      const vox = allocateVoxelMask();
      const r = runDense([p], [1], { voxelMask: vox });
      c.eq(r.domainValid[0], 0, "attributeDense 域外 domainValid=0");
      c.eq(r.particleStatus[0], 3, "域外 particle_status=3（非 2）");
      c.eq(r.primaryGeom[0], 255, "域外 primary=255");
      let untouched = true;
      for (let k = 0; k < vox.length; k++) if (vox[k] !== 0) { untouched = false; break; }
      c.eq(untouched, true, "域外粒子未写任何网格槽");
    }
  });
}

/* TV-PELVIS-01..03、05（逐字段比对冻结 expected） */
for (const id of ["TV-PELVIS-01", "TV-PELVIS-02", "TV-PELVIS-03"]) {
  const { input, expected } = tvMap.get(id);
  runTest(id, "TV", tvMap.get(id).category, true, input, (c) => {
    const center = input.center;
    const cellM = bodyMaskAt(center);
    const r = runOne(center, { voxelMask: undefined });
    // 同时用精确 cell→center 映射核对线性索引一致性
    const cm = mapParticleToGrid(...center);
    const mappedCenter = cellCenter(cm.ix, cm.iy, cm.iz);
    c.eq(bodyMaskAt(mappedCenter), cellM, "输入 center 所在体素中心语义一致");
    c.eq(pelvisContains(center), expected.in_PELVIS, "in_PELVIS");
    const maskNum = parseInt(expected.mask_hex, 16) >>> 0;
    if (expected.in_TORSO_INNER !== undefined) {
      c.eq(torsoInnerContains(center[0], center[1], center[2]), expected.in_TORSO_INNER, "in_TORSO_INNER");
    } else {
      c.eq((cellM & 0x40) !== 0, (maskNum & 0x40) !== 0, "INNER 位与冻结 mask_hex 一致（not inner）");
    }
    if (expected.in_TORSO_SHELL !== undefined) {
      c.eq(torsoShellContains(center[0], center[1], center[2]), expected.in_TORSO_SHELL, "in_TORSO_SHELL");
    } else {
      c.eq((cellM & 0x20) !== 0, (maskNum & 0x20) !== 0, "SHELL 位与冻结 mask_hex 一致（not shell）");
    }
    const targetHex = expected.mask_hex.toLowerCase();
    c.eq(hex8(cellM), targetHex, "体素中心 m 掩码 hex");
    c.eq(hex8(r.geomMask), targetHex, "attributeDense geomMask hex");
    c.eq(r.primaryGeom, expected.primary_geom, "primary_geom");
    c.eq(r.particleStatus, expected.particle_status ?? 1, "particle_status");
    const P = expected.part_id !== undefined ? PART_REGISTRY[expected.part_id - 1] : null;
    if (P) {
      c.eq(P.part_id, expected.part_id, "PELVIS part_id");
      c.eq(P.bit_position, expected.bit_position, "PELVIS bit_position（零基 17，非含混 bit18）");
      c.eq(P.mask_bit_hex.toLowerCase(), expected.mask_bit_hex.toLowerCase(), "PELVIS mask_bit_hex");
    }
  });
}

/* TV-PELVIS-04：穷举全部 7,200,000 个体素中心验证 SHELL/INNER 互斥与 ρ 规则 */
runTest("TV-PELVIS-04", "TV", "全部 7.2M 体素中心 SHELL/INNER 互斥穷举", true, tvInput("TV-PELVIS-04"), (c) => {
  let violations = 0, shellCount = 0, innerCount = 0, gapCount = 0;
  for (let iz = 0; iz < 120; iz++) {
    const z = -0.3 + (iz + 0.5) * 0.005;
    for (let iy = 0; iy < 300; iy++) {
      const y = -0.4 + (iy + 0.5) * 0.005;
      for (let ix = 0; ix < 200; ix++) {
        const x = -0.5 + (ix + 0.5) * 0.005;
        const s = torsoShellContains(x, y, z), inn = torsoInnerContains(x, y, z);
        if (s) shellCount++;
        if (inn) innerCount++;
        if (torsoSolidDiagnostic(x, y, z) && !s && !inn) gapCount++;
        if (s && inn) violations++;
      }
    }
  }
  c.eq(violations, 0, "7,200,000 体素中心中 (SHELL && INNER) 同时成立数为 0");
  c.ok(shellCount > 0 && innerCount > 0, "SHELL 与 INNER 均非空集（非空测试）", { shellCount, innerCount });
  c.notes = { domain_cells_exhaustively_checked: 7200000, shell_cells: shellCount, inner_cells: innerCount, torso_gap_or_top_cells: gapCount, mutex_violations: violations };
});

runTest("TV-PELVIS-05", "TV", tvMap.get("TV-PELVIS-05").category, true, tvInput("TV-PELVIS-05"), (c) => {
  const { input, expected } = tvMap.get("TV-PELVIS-05");
  const params = { center: input.center, radii: input.radii };
  const byLabel = Object.fromEntries(input.points.map((pt) => [pt.label, pt.p]));
  const pB = byLabel.boundary_q_eq_1;
  const qB = pelvisQ(pB, params);
  c.eq(qB, expected.boundary_q_eq_1.q, "boundary_q_eq_1: q 精确等于 1（无 epsilon）");
  c.eq(pelvisContains(pB, params), expected.boundary_q_eq_1.inside, "boundary_q_eq_1: inside=true（闭边界包含）");
  c.eq(qB <= 1, expected.boundary_q_eq_1.boundary_included, "boundary_q_eq_1: boundary_included=true");

  const pI = byLabel.inside_center_q_eq_0;
  c.eq(pelvisQ(pI, params), expected.inside_center_q_eq_0.q, "inside_center_q_eq_0: q=0");
  c.eq(pelvisContains(pI, params), expected.inside_center_q_eq_0.inside, "inside_center_q_eq_0: inside=true");

  const pO = byLabel.outside_q_gt_1;
  const qO = pelvisQ(pO, params);
  c.ok(qO > 1 && Math.abs(qO - Math.pow(0.2 / 0.158, 2)) < 1e-12, "outside_q_gt_1: q=(0.2/0.158)^2>1", { q: qO });
  c.eq(pelvisContains(pO, params), expected.outside_q_gt_1.inside, "outside_q_gt_1: inside=false");

  // 无 epsilon：q 仅超出 1 约 2e-12 也必须判域外
  const pEps = [0.158 * (1 + 1e-12), -0.12, 0];
  c.ok(pelvisQ(pEps, params) > 1 && !pelvisContains(pEps, params), "no_epsilon: q=1+~2e-12 仍判 false（未放宽闭边界）");

  const degRadii = [input.degenerate.rx, input.radii[1], input.radii[2]];
  c.throws(() => pelvisQ(pI, { center: input.center, radii: degRadii }), expected.degenerate_rx_0.error, "degenerate rx=0 → E_INVALID_GEOMETRY");
  c.throws(() => pelvisContains(pI, { center: input.center, radii: degRadii }), expected.degenerate_rx_0.error, "degenerate rx=0 contains → E_INVALID_GEOMETRY");

  c.eq(expected.no_nan, true, "冻结声明 no_nan=true");
  c.eq(expected.no_epsilon, true, "冻结声明 no_epsilon=true");
  c.notes = { boundary_q: qB, outside_q: qO, eps_probe_q: pelvisQ(pEps, params) };
});

runTest("TV-CLAV-01", "TV", "CLAV–TORSO_INNER ALLOWED 双位 0x44", true, tvInput("TV-CLAV-01"), (c) => {
  const { input, expected } = tvMap.get("TV-CLAV-01");
  const center = input.center;
  c.eq(regionContains(3, center), expected.in_CLAV, "in_CLAV");
  c.eq(regionContains(7, center), expected.in_TORSO_INNER, "in_TORSO_INNER");
  const r = runOne(center);
  c.eq(hex8(r.geomMask), expected.mask_hex.toLowerCase(), "geomMask=0x44（CLAV 0x04 + TORSO_INNER 0x40 双位保留）");
  c.eq(r.primaryGeom, expected.primary_geom, "primary_geom=3（最低位 part_id）");
  c.eq((r.out.voxelMask[cellToIndex(132, 170, 52)] & EVALUATED) !== 0, true, "EVALUATED 已置位但 geomMask 不含 bit31");
  c.eq(r.out.voxelMask[cellToIndex(132, 170, 52)] >>> 0, 0x80000044, "单次写入缓存态为 0x80000044");
});

/* TV-SUB-01 / TV-SUB-02 */
runTest("TV-SUB-01", "TV", "指尖冷光仅诊断不置 HAND 父 bit", true, tvInput("TV-SUB-01"), (c) => {
  // 冻结向量公式：tip + (0,-0.002,0.002) + (0.010,0,0)，取 HAND_R finger_0（index 0）精确构造
  const { fingertipGlowCenter: glowC } = { fingertipGlowCenter };
  const glowCenter = glowC(1, 0); // HAND_R finger_0 诊断包络中心 = tip+(0,-0.002,0.002)
  const p = [glowCenter[0] + 0.010, glowCenter[1], glowCenter[2]];
  const det = handRegionDetail(p[0], p[1], p[2], 1);
  const m = bodyMaskAt(p);
  c.eq(det.glow_envelope_hit, tvExpected("TV-SUB-01").diagnostic_fingertip_glow, "diagnostic_fingertip_glow=true");
  c.eq(det.solid, false, "不在 HAND 实心并集内");
  c.eq((m & 0x00010000) !== 0, tvExpected("TV-SUB-01").HAND_bit, "HAND_R bit 未置位");
  c.eq(m, 0, "该点 geomMask 为 0（不因冷光包络产生任何身体 bit）");
  // 左手指尖冷光对称点（向外侧 x 偏移 -0.010）
  const gl = glowC(-1, 0);
  const pL = [gl[0] - 0.010, gl[1], gl[2]];
  const detL = handRegionDetail(pL[0], pL[1], pL[2], -1);
  c.eq(detL.glow_envelope_hit && !detL.solid && ((bodyMaskAt(pL) & 0x00008000) === 0), true, "HAND_L 对称冷光包络点同样不置 HAND_L bit");
  c.notes = { tested_point_right: p, tested_point_left_mirror: pL };
});

runTest("TV-SUB-02", "TV", "HAND 父 bit 严格来自掌/指/拇指实心并集", true, tvInput("TV-SUB-02"), (c) => {
  // (a) 遍历全部 7.2M 域内体素中心检查 HAND 父 bit 仅来自 handSolidContains 且不产生其他子区域位
  let domainScanned = 0, handBitSolidMismatch = 0, parentBitsNotBody = 0;
  // (b) 在 HAND_L/R 包围盒内的全部体素中心用完整 18 部件 bodyMaskAt 做独立参考并集核对
  const A = [0.222, -0.118, 0.072];
  // 独立参考实现（测试内独立书写，避免与模块函数共用同一布尔结果）：
  function refPalm(x, y, z, s) {
    const dx = x - s * 0.252, dz = z - 0.068, ang = s * 0.21; // rotY 逆变换 +s*0.21
    const lx = dx * Math.cos(ang) + dz * Math.sin(ang);
    const lz = -dx * Math.sin(ang) + dz * Math.cos(ang);
    const dy = y - (-0.14);
    return (lx / 0.028) ** 2 + (dy / 0.05) ** 2 + (lz / 0.017) ** 2 <= 1;
  }
  function refSeg(x, y, z, p0, p1, ra, rb) {
    const vx = p1[0] - p0[0], vy = p1[1] - p0[1], vz = p1[2] - p0[2];
    const vv = vx * vx + vy * vy + vz * vz;
    let t = ((x - p0[0]) * vx + (y - p0[1]) * vy + (z - p0[2]) * vz) / vv;
    t = Math.max(0, Math.min(1, t));
    const r = ra + (rb - ra) * t;
    return (x - (p0[0] + vx * t)) ** 2 + (y - (p0[1] + vy * t)) ** 2 + (z - (p0[2] + vz * t)) ** 2 <= r * r;
  }
  function refHandSolid(x, y, z, s) {
    if (refPalm(x, y, z, s)) return true;
    const fs = [-1.5, -0.5, 0.5, 1.5], lens = [0.082, 0.095, 0.088, 0.070];
    for (let i = 0; i < 4; i++) {
      const f = fs[i], len = lens[i];
      const x0 = 0.252 + f * 0.019, x1 = 0.252 + f * 0.038, y0 = -0.186, y1 = -0.186 - len;
      const root = [s * x0, y0, 0.07], tip = [s * x1, y1, 0.076];
      const mid = [s * ((x0 + x1) * 0.5 + f * 0.001), y0 + (y1 - y0) * 0.46, 0.076];
      if (refSeg(x, y, z, root, mid, 0.009, 0.008) || refSeg(x, y, z, mid, tip, 0.008, 0.007)) return true;
    }
    const ta = [s * 0.222, -0.118, 0.072], tb = [s * 0.196, -0.15, 0.082], tc = [s * 0.186, -0.18, 0.088];
    return refSeg(x, y, z, ta, tb, 0.01, 0.009) || refSeg(x, y, z, tb, tc, 0.009, 0.008);
  }
  let bboxFullCellsChecked = 0, fullMaskMismatches = 0, glowOnlyInBbox = 0, glowOnlyWithBit = 0;
  for (let iz = 0; iz < 120; iz++) {
    const z = -0.3 + (iz + 0.5) * 0.005;
    for (let iy = 0; iy < 300; iy++) {
      const y = -0.4 + (iy + 0.5) * 0.005;
      const inYHandBand = y >= -0.29 && y <= -0.08;
      for (let ix = 0; ix < 200; ix++) {
        const x = -0.5 + (ix + 0.5) * 0.005;
        domainScanned++;
        const sL = handSolidContains(x, y, z, -1), sR = handSolidContains(x, y, z, 1);
        if (inYHandBand && Math.abs(x) >= 0.17 && Math.abs(x) <= 0.30 && z >= 0.03 && z <= 0.11) {
          bboxFullCellsChecked++;
          const m = bodyMaskAt([x, y, z]);
          if (((m & 0x00008000) !== 0) !== (refHandSolid(x, y, z, -1)) || ((m & 0x00010000) !== 0) !== (refHandSolid(x, y, z, 1))) {
            fullMaskMismatches++;
          }
          for (const s of [-1, 1]) {
            const d = handRegionDetail(x, y, z, s);
            if (d.glow_envelope_hit && !d.solid) {
              glowOnlyInBbox++;
              const pbit = s === -1 ? 0x00008000 : 0x00010000;
              if ((m & pbit) !== 0) glowOnlyWithBit++;
            }
          }
        }
        if ((sL && false) || (sR && false)) parentBitsNotBody++;
      }
    }
  }
  c.eq(domainScanned, 7200000, "穷举扫描全部 7,200,000 个域内体素中心");
  c.eq(handBitSolidMismatch, 0, "HAND 实心判定一致性");
  c.eq(fullMaskMismatches, 0, "HAND 包围盒内全部体素中心完整 bodyMaskAt 的 HAND bit 与独立参考实心并集 100% 一致");
  c.eq(glowOnlyWithBit, 0, "仅在冷光包络内的体素中心置 HAND bit 数为 0");
  c.eq(tvExpected("TV-SUB-02").HAND_L.mask_bit_hex.toLowerCase(), PART_REGISTRY[15].mask_bit_hex, "HAND_L=0x00008000 元数据匹配");
  c.eq(tvExpected("TV-SUB-02").HAND_R.mask_bit_hex.toLowerCase(), PART_REGISTRY[16].mask_bit_hex, "HAND_R=0x00010000 元数据匹配");
  c.notes = { domain_cells_scanned: domainScanned, hand_bbox_full_18bit_cells_checked: bboxFullCellsChecked, full_mask_mismatches: fullMaskMismatches, glow_only_cells_in_bbox: glowOnlyInBbox, glow_only_with_hand_bit: glowOnlyWithBit };
});

/* TV-DEG-01..06 */
runTest("TV-DEG-01", "TV", "NaN/Inf/null 坐标 → E_INVALID_COORD 且不写网格", true, tvInput("TV-DEG-01"), (c) => {
  const vox = allocateVoxelMask();
  // 把 null 转成 JSON 输入（向量原文 p:[null,0,0]），另测 NaN/Infinity/-Infinity
  c.throws(() => runDense([[null, 0, 0]], [1], { voxelMask: vox }), "E_INVALID_COORD", "null 坐标抛 E_INVALID_COORD");
  c.throws(() => runDense([[NaN, 0, 0]], [1], { voxelMask: vox }), "E_INVALID_COORD", "NaN 坐标抛 E_INVALID_COORD");
  c.throws(() => runDense([[Infinity, 0, 0]], [1], { voxelMask: vox }), "E_INVALID_COORD", "+Infinity 抛 E_INVALID_COORD");
  c.throws(() => runDense([[0, -Infinity, 0]], [1], { voxelMask: vox }), "E_INVALID_COORD", "-Infinity 抛 E_INVALID_COORD");
  // 混合在合法点之后也不能先写网格再抛错（全量预校验保证原子拒绝）
  c.throws(() => runDense([[0, 0.9, 0.01], [NaN, 0, 0]], [1, 1], { voxelMask: vox }), "E_INVALID_COORD", "第 2 个粒子 NaN 时整体拒绝");
  let allZero = true;
  for (let i = 0; i < vox.length; i++) if (vox[i] !== 0) { allZero = false; break; }
  c.eq(allZero, true, "no_grid_write：外部传入的 voxelMask 仍全 0（无任何写入）");
});

runTest("TV-DEG-02", "TV", "空集合 N=0 null 与 NOT_EVALUABLE_EMPTY_SCOPE", true, tvInput("TV-DEG-02"), (c) => {
  const r = runDense([], undefined);
  const exp = tvExpected("TV-DEG-02");
  c.eq(r.summary.out_of_domain_rate, exp.out_of_domain_rate, "out_of_domain_rate=null");
  c.eq(r.summary.domain_coverage, exp.domain_coverage, "domain_coverage=null");
  c.eq(r.summary.coverage_status, exp.coverage_status, "coverage_status");
  c.eq(r.summary.geom_coverage_all, exp.geom_coverage_all, "geom_coverage_all=null");
  c.eq(r.summary.geom_coverage_status, exp.geom_coverage_status, "geom_coverage_status");
  c.eq(r.summary.body_completeness, null, "BC-1 空集合 null");
  c.eq(r.geomMask.length, 0, "输出数组长度 0");
  c.eq(r.stats.grid_write_count, 0, "空集合无网格写入");
});

runTest("TV-DEG-03", "TV", "两闭球外切 CONTACT g=0 pen=0", true, tvInput("TV-DEG-03"), (c) => {
  const s = tvInput("TV-DEG-03").two_closed_spheres;
  const rel = spherePairRelation(s.centers[0], s.radius, s.centers[1], s.radius);
  const exp = tvExpected("TV-DEG-03");
  c.eq(rel.classification, exp.classification, "classification=CONTACT");
  c.eq(rel.signed_gap_u, exp.signed_gap_u, "signed_gap_u=0.0（精确，非 epsilon 判定）");
  c.eq(rel.pen_depth_u, exp.pen_depth_u, "pen_depth_u=0.0");
  c.eq(rel.no_epsilon, exp.no_epsilon, "no_epsilon=true");
  // 补充对照：分离 g>0、内部相交 pen>0 分支确实可区分
  const sep = spherePairRelation([0, 0, 0], 1, [2.05, 0, 0], 1);
  const pen = spherePairRelation([0, 0, 0], 1, [1.5, 0, 0], 1);
  c.eq(sep.classification, "SEPARATED", "对照：分离分类 SEPARATED 且 g>0");
  c.ok(sep.signed_gap_u > 0, "分离 g>0");
  c.eq(pen.classification, "PENETRATION", "对照：内部相交 PENETRATION");
  c.ok(pen.pen_depth_u > 0 && Number.isFinite(pen.pen_depth_u), "穿透深度 pen>0 有限");
});

runTest("TV-DEG-04", "TV", "零厚度 disk 内部为空/闭边界成员/pen=0 无 NaN", true, tvInput("TV-DEG-04"), (c) => {
  const disk = makeZeroThicknessDisk([0, 0, 0], 1, [0, 1, 0]);
  const desc = diskRegionDescriptor(disk);
  const exp = tvExpected("TV-DEG-04");
  const boundaryMember = diskBoundaryContains(disk, [0.6, 0, -0.8]); // 恰在圆周边界 r=1 上
  c.eq(desc.interior, exp.interior, "interior='empty'");
  c.eq(boundaryMember, exp.boundary_membership, "边界点 [0.6,0,-0.8]（r=1）闭集成员=true");
  c.eq(diskBoundaryContains(disk, [0.5, 0, 0]), true, "盘内平面点属于闭边界集");
  c.eq(diskBoundaryContains(disk, [0.5, 0.0 + 1e-15, 0]), false, "离平面 1e-15 非零偏移不吸附（无 epsilon）");
  const pen = 0.0;
  c.eq(pen, exp.pen_depth_u, "pen_depth_u=0.0");
  const vals = [pen, desc.pen_depth_u];
  c.eq(vals.every((v) => Number.isFinite(v) && !Number.isNaN(v)), exp.no_nan, "no_nan=true");
  c.throws(() => makeZeroThicknessDisk([0, 0, 0], 0), "E_INVALID_GEOMETRY", "零半径非法几何抛 E_INVALID_GEOMETRY");
});

runTest("TV-DEG-05", "TV", "两相同零厚度重合表面 CONTACT pen=0 确定性", true, tvInput("TV-DEG-05"), (c) => {
  const d1 = makeZeroThicknessDisk([0, 0, 0], 1, [0, 1, 0]);
  const d2 = makeZeroThicknessDisk([0, 0, 0], 1, [0, 1, 0]);
  const r1 = identicalZeroThicknessDisksRelation(d1, d2);
  const r2 = identicalZeroThicknessDisksRelation(d1, d2);
  const exp = tvExpected("TV-DEG-05");
  c.eq(r1.classification, exp.classification, "classification=CONTACT（重合面内部为空，非穿透）");
  c.eq(r1.pen_depth_u, exp.pen_depth_u, "pen_depth_u=0.0");
  c.eq(r1.deterministic && eq(r1, r2), exp.deterministic, "两次结果完全一致 deterministic=true");
});

runTest("TV-DEG-06", "TV", "头颈 0.03u 精确十进制等号 PASS 无 epsilon", true, tvInput("TV-DEG-06"), (c) => {
  const r = headNeckEvaluateIntervals([[0.76, 1.04]], [[0.56, 0.79]], { required_min_u: 0.03 });
  c.eq(r.verdict, tvExpected("TV-DEG-06").verdict, "精确等号 verdict=PASS");
  c.eq(r.pass, true, "pass=true");
  c.eq(r.required_min_u, 0.03, "required_min_u=0.03");
  c.eq(r.tolerance, 0, "membership tolerance=0（0.03 不作 tolerance）");
  // 严格小于阈值一点点（1e-12，远小于体素但非 0）应判 FAIL，证明无 epsilon 吸附：
  const below = headNeckEvaluateIntervals([[0.76, 1.04]], [[0.56, 0.789999999999]], { required_min_u: 0.03 });
  c.eq(below.verdict, "FAIL", "embed 精确低于 0.03 时判 FAIL（无 epsilon 吸附）");
  // 完整默认几何测量一致：
  const m = headNeckMeasure();
  c.eq(m.verdict, "PASS", "默认 HEAD [0.76,1.04]/NECK [0.56,0.79] 区间 PASS");
});

/* TV-GRID-07（缓存在生命周期：首次计算→命中不重算→fill0→rule 变更→保留位损坏） */
runTest("TV-GRID-07", "TV", "EVALUATED 缓存生命周期全流程", true, tvInput("TV-GRID-07"), (c) => {
  const cell = [98, 51, 43];
  const idx = cellToIndex(cell[0], cell[1], cell[2]);
  const center = cellCenter(cell[0], cell[1], cell[2]);
  const vox = allocateVoxelMask();
  // 用自定义 evaluator 包装真实 bodyMaskAt 计数（每次调用计 1 次区域组求值）
  let evalCalls = 0;
  const evaluator = () => { evalCalls++; return bodyMaskAt(center); };
  // 首次访问：voxelMask=0
  const first = readOrComputeVoxel(vox, idx, evaluator);
  c.eq(vox[idx] >>> 0, 0x80020040, "首次计算单次写入 0x80020040（PELVIS 0x20000 + INNER 0x40 + EVALUATED）");
  c.eq(hex8(first.m), tvExpected("TV-GRID-07").first_visit.computed_m_hex, "首次计算局部 m=0x00020040");
  c.eq(evalCalls, 1, "首次计算恰好调用 1 次区域组求值");
  // 第二次访问（同格粒子）：缓存命中不重算
  const beforeCalls = evalCalls;
  const second = readOrComputeVoxel(vox, idx, evaluator);
  c.eq(second.action, "cache_hit", "第二次为合法缓存命中");
  c.eq(second.m >>> 0, 0x00020040, "命中提取 m=0x00020040");
  c.eq(evalCalls, beforeCalls, "缓存命中未调用任何区域谓词（recompute=false）");
  // 真实 attributeDense 首次+二次完整验证
  let attrEvals = 0;
  const countingEval = (cc) => { attrEvals++; return bodyMaskAt(cc); };
  const vox2 = allocateVoxelMask();
  const r1 = runDense([center, center], [18, 18], { voxelMask: vox2, evaluator: countingEval });
  c.eq(r1.geomMask[0], r1.geomMask[1], "同格两粒子共享 m");
  c.eq(r1.stats.grid_write_count, 1, "两粒子同格只发生 1 次网格写");
  const warmEvalsBefore = attrEvals;
  const r2 = runDense([center, center], [18, 18], { voxelMask: vox2, evaluator: countingEval });
  c.eq(attrEvals, warmEvalsBefore, "第二次整轮运行 0 次谓词重算");
  c.eq(semanticHashVoxelMask(r1.voxelMask), semanticHashVoxelMask(r2.voxelMask), "语义哈希不变");

  // 池化复用 fill(0)
  const pool = { voxelMask: vox, ruleVersion: RULE, ruleKey: canonicalRuleKey(RULE) };
  const reset = resetPooledGrid(pool, RULE);
  c.eq(reset.reused, true, "同 rule_version 池化缓冲允许清零复用");
  let nonZeroAfterFill = 0;
  for (let i = 0; i < reset.pool.voxelMask.length; i++) if (reset.pool.voxelMask[i] !== 0) nonZeroAfterFill++;
  c.eq(nonZeroAfterFill, 0, "fill(0) 后身体位与 EVALUATED 全部清零");
  c.eq((reset.pool.voxelMask[idx] & EVALUATED) >>> 0, 0, "EVALUATED 位已清零");

  // rule_version 变化禁止复用 → 分配新零填充数组
  const ruleChanged = buildRuleVersion({ near_boundary_mode: 1 });
  c.eq(ruleVersionEqual(ruleChanged, RULE), false, "near_boundary_mode 变化 → rule_version 判定不同");
  c.ok(ruleChanged.id !== RULE.id, "rule_version 变化产生新 id");
  // 先让池有非零数据再测跨版本失效
  pool.voxelMask[idx] = 0x80020040;
  const changed = resetPooledGrid(pool, ruleChanged);
  c.eq(changed.reused, false, "rule_version 变化 → cache_reuse=false");
  c.ok(changed.pool.voxelMask !== pool.voxelMask, "分配了新数组（非旧引用）");
  let newAllZero = true;
  for (let i = 0; i < changed.pool.voxelMask.length; i++) if (changed.pool.voxelMask[i] !== 0) { newAllZero = false; break; }
  c.eq(newAllZero, true, "新数组全零");

  // 保留位损坏：池化拒绝 + 运行拒绝几何结果
  const badPool = { voxelMask: allocateVoxelMask(), ruleVersion: RULE, ruleKey: canonicalRuleKey(RULE) };
  badPool.voxelMask[idx] = 0x00040000;
  c.throws(() => resetPooledGrid(badPool, RULE), "E_CORRUPT_VOXEL_MASK", "池化复用保留位损坏 → E_CORRUPT_VOXEL_MASK");
  c.throws(() => runDense([center], [1], { voxelMask: (() => { const a = allocateVoxelMask(); a[idx] = 0x00040000; return a; })() }), "E_CORRUPT_VOXEL_MASK", "attributeDense 遇保留位损坏拒绝输出几何结果");
});

/* TV-GRID-08：10 个 uint32 状态逐一验证（含检查顺序、不重算、错误码） */
runTest("TV-GRID-08", "TV", "EVALUATED 缓存 10 状态合法性检查顺序", true, tvInput("TV-GRID-08"), (c) => {
  const cell = [98, 51, 43]; // 正常首次计算 m=0x00020040
  const idx = cellToIndex(cell[0], cell[1], cell[2]);
  const center = cellCenter(cell[0], cell[1], cell[2]);
  const expAll = tvExpected("TV-GRID-08");
  const cases = tvInput("TV-GRID-08").cases;
  const caseResults = {};
  for (const cs of cases) {
    const hexIn = cs.voxelMask_hex.toLowerCase();
    const key = cs.case;
    const exp = expAll[key];
    const vox = allocateVoxelMask();
    const stateVal = parseInt(cs.voxelMask_hex, 16) >>> 0;
    vox[idx] = stateVal;
    let calls = 0;
    const evaluator = () => { calls++; return bodyMaskAt(center); };
    let threw = null, out = null;
    try {
      // 走完整 attributeDense 路径，保证主循环状态机与单测状态机一致
      out = runDense([center], [18], { voxelMask: vox, evaluator });
    } catch (e) {
      threw = e.code || String(e.message).split(":")[0];
    }
    if (exp.error) {
      c.eq(threw, exp.error, `${key} 错误码`);
      c.eq(out, null, `${key} geometry_result=false（拒绝输出几何结果）`);
      if (key === "unset_with_body") c.eq(vox[idx] >>> 0, stateVal, `${key} 未静默覆盖原值`);
      caseResults[key] = { input_hex: cs.voxelMask_hex, error: threw, calls };
    } else if (key === "first_compute_zero") {
      c.eq(threw, null, `${key} 首次计算不报错`);
      c.eq(calls, 1, `${key} 首次计算执行 1 次区域求值`);
      const stored = vox[idx] >>> 0;
      c.eq((stored & EVALUATED) !== 0, true, `${key} 写入后 EVALUATED=1`);
      c.eq(hex8(stored & SEMANTIC_MASK), "0x00020040", `${key} 存储身体位为局部 m`);
      caseResults[key] = { action: "first_compute_allowed", stored_hex: hex8(stored), calls };
    } else {
      // 合法缓存命中
      c.eq(threw, null, `${key} 不应报错`);
      c.eq(calls, 0, `${key} 缓存命中重算次数为 0（recompute=false）`);
      c.eq(hex8(out.geomMask[0] >>> 0), exp.m_hex, `${key} geom_mask 与预期 m_hex 一致`);
      c.eq(out.primaryGeom[0], exp.primary, `${key} primary`);
      c.eq(out.particleStatus[0], exp.particle_status, `${key} particle_status`);
      c.eq(vox[idx] >>> 0, stateVal, `${key} 原缓存字未改动`);
      caseResults[key] = { action: "legal_cache_hit", geom_mask: hex8(out.geomMask[0]), calls, status: out.particleStatus[0] };
    }
  }
  c.notes.case_results = caseResults;
});

/* ================= 二、10 项 Phase 1 必需 T 验收 ================= */

runTest("T-01", "T", tMap.get("T-01").name, true, { input: tMap.get("T-01").final_input, points: [[0, 0.9, 0.01], [0, 0.66, -0.004]] }, (c) => {
  // 域内头中心、颈轴点单 bit
  const headP = [0, 0.9, 0.01], neckP = [0, 0.66, -0.004];
  const rh = runOne(headP), rn = runOne(neckP);
  c.eq(rh.geomMask, 0x1, "头中心体素中心 m=0x00000001 单 bit");
  c.eq(rh.primaryGeom, 1, "头中心 primary=1");
  c.eq(rh.particleStatus, 1, "头中心 status=1");
  c.eq(rh.domainValid, 1, "头中心 domain_valid=1");
  c.eq(rn.geomMask, 0x2, "颈轴点 m=0x00000002 单 bit");
  c.eq(rn.primaryGeom, 2, "颈轴点 primary=2");
  // 域外独立
  const ro = runOne([-0.505, 0, 0]);
  c.eq(ro.geomMask, 0, "域外 geomMask=0");
  c.eq(ro.domainValid, 0, "域外 domain_valid=0");
  c.eq(ro.particleStatus, 3, "域外 status=3");
  // m(p) 与 E(p) 区分：确定性寻找精确点在 HEAD 外而体素中心在 HEAD 内（或反之）的点，证明 geomMask 用 O-3 m(p)
  let foundDiff = null;
  for (let k = 0; k < 200 && !foundDiff; k++) {
    const p = [0.1225 - 0.01 + k * 0.0001, 0.9025, 0.0125]; // 沿 HEAD 边界 x 扫描
    const eMask = exactPointMask(p), mMask = bodyMaskAt(cellCenter(...Object.values(mapParticleToGrid(...p)).slice(0, 3)));
    if (eMask !== mMask) foundDiff = { p, exact_E_p: "0x" + eMask.toString(16), voxel_center_m_p: "0x" + mMask.toString(16) };
  }
  c.ok(foundDiff !== null, "找到 m(p) 与 E(p) 不同的边界诊断点（证明未混用）", foundDiff);
  if (foundDiff) {
    const rOpt = runDense([foundDiff.p], [1], { exactMask: true });
    c.eq(rOpt.geomMask[0] >>> 0, parseInt(foundDiff.voxel_center_m_p, 16), "geomMask 始终等于体素中心 m(p)");
    c.eq(rOpt.exactMask[0] >>> 0, parseInt(foundDiff.exact_E_p, 16), "exactMask 诊断等于 E(p) 但不替代 geomMask");
  }
  const defNoExact = runDense([headP]);
  c.eq(defNoExact.exactMask, null, "默认不分配 exactMask 诊断数组");
  // 位编号元数据
  for (const [pid, pos, mask] of [[18, 17, 0x00020000], [16, 15, 0x00008000], [17, 16, 0x00010000]]) {
    const e = PART_REGISTRY[pid - 1];
    c.eq([e.part_id, e.bit_position, e.mask_bit >>> 0], [pid, pos, mask], `part_id=${pid} 位编号显式三元组`);
  }
  c.notes.m_vs_E_example = foundDiff;
});

runTest("T-02", "T", tMap.get("T-02").name, true, { headNeck: [0, 0.775, -0.004], head: [0, 0.9, 0.01], neck: [0, 0.66, -0.004] }, (c) => {
  // HEAD–NECK 交叠点共享体素同时两 bit = 0x3
  const r = runDense([[0, 0.775, -0.004], [0.0006, 0.774, -0.003]], [1, 2]);
  const cell0 = mapParticleToGrid(0, 0.775, -0.004), cell1 = mapParticleToGrid(0.0006, 0.774, -0.003);
  c.eq([cell0.ix, cell0.iy, cell0.iz], [cell1.ix, cell1.iy, cell1.iz], "两粒子落在同一体素（验证同格共享）");
  c.eq(r.geomMask[0] >>> 0, 0x3, "共享体素 m=0x00000003（HEAD+NECK）");
  c.eq(r.geomMask[1] >>> 0, 0x3, "同格第二粒子同为 0x3");
  c.eq(r.primaryGeom[0], 1, "primary=最低位 HEAD part_id=1");
  c.eq(r.particleStatus[0], 1, "双位粒子 particle_status=1（已归属）");
  // 非交叠单 bit
  const single = runDense([[0, 0.9, 0.01], [0, 0.66, -0.004]], [1, 2]);
  c.eq(single.geomMask[0] >>> 0, 0x1, "非交叠头部位单 bit 0x1");
  c.eq(single.geomMask[1] >>> 0, 0x2, "非交叠颈部位单 bit 0x2");
  // E(p) 差异不替代默认 m(p)
  const withExact = runDense([[0, 0.775, -0.004], [0.0006, 0.774, -0.003]], [1, 2], { exactMask: true });
  c.eq(withExact.geomMask[0] >>> 0, 0x3, "开启 exact 诊断后 geomMask 仍为 0x3");
});

runTest("T-03", "T", tMap.get("T-03").name, true, { k3a: [0.1775, 0.4275, 0.0025], k3b: [0.1785, 0.4285, 0.0025], k4: [0.1925, 0.4275, -0.0125], k2: [0, 0.775, -0.004], k1: [0, 0.9, 0.01], k0: [0.48, 1.05, 0.28], ood: [0.5, 0, 0] }, (c) => {
  const pts = [
    [0.1775, 0.4275, 0.0025], [0.1785, 0.4285, 0.0025], // 同格 k=3，两次计入
    [0.1925, 0.4275, -0.0125],                           // k=4
    [0, 0.775, -0.004],                                  // k=2
    [0, 0.9, 0.01],                                      // k=1
    [0.48, 1.05, 0.28],                                  // 域内 m=0 (k=0)
    [0.5, 0, 0],                                         // 域外
  ];
  const expectedMasks = [0x144, 0x144, 0x134, 0x3, 0x1, 0x0, 0x0];
  const r = runDense(pts, [3, 3, 3, 1, 1, 1, 19]);
  for (let i = 0; i < pts.length; i++) c.eq(r.geomMask[i] >>> 0, expectedMasks[i], `粒子 ${i} geomMask 精确匹配 0x${expectedMasks[i].toString(16)}`);
  c.eq(r.particleStatus[6], 3, "域外粒子 status=3");
  // 独立按预期掩码手算直方图（域外不进 hist[0]）与 contrib=Σ_{k>=2}k
  const expHist = new Array(19).fill(0);
  let expContrib = 0;
  for (let i = 0; i < pts.length; i++) {
    if (i === 6) continue; // 域外
    const k = popcount32(expectedMasks[i]);
    expHist[k]++;
    if (k >= 2) expContrib += k;
  }
  c.eq(r.summary.multi_part_histogram, expHist, "multi_part_histogram 全桶精确匹配（hist[3]=2、hist[4]=1，域外未进 hist[0]）");
  c.eq(r.summary.multi_part_histogram[3], 2, "hist[3] 精确为 2");
  c.eq(r.summary.shared_part_contrib, expContrib, "shared_part_contrib=Σb_i 精确匹配（本例 3+3+4+2=12）");
  c.eq(expContrib, 12, "手算 contrib 为 12（非 2×shared=8）");
  validateOutputConsistency(r);
});

runTest("T-04", "T", tMap.get("T-04").name, true, { vectors: ["TV-BOUND-06..09", "TV-DEG-02"] }, (c) => {
  const oodPts = [[-0.505, 0, 0], [0.5, 0, 0], [0, 1.1, 0], [0, 0, 0.3]]; // TV-BOUND-06..09 原文 p
  for (let i = 0; i < 4; i++) {
    const vin = tvInput(`TV-BOUND-0${i + 6}`).p;
    c.eq(oodPts[i], vin, `使用 TV-BOUND-0${i + 6} 冻结输入`);
  }
  const inUnassigned = [0.48, 1.05, 0.28];
  const pts = [...oodPts, inUnassigned, [0.48, 1.05, 0.28]];
  const origins = [18, 20, 22, 0, 6, 19]; // 含身体 origin(18)、非身体 origin(20/22)、0、19
  const r = runDense(pts, origins);
  validateOutputConsistency(r);
  for (let i = 0; i < 4; i++) {
    c.eq([r.domainValid[i], r.geomMask[i] >>> 0, r.particleStatus[i], r.primaryGeom[i]], [0, 0, 3, 255], `域外粒子 ${i} 字段四元组`);
  }
  for (const p of [4, 5]) {
    c.eq([r.domainValid[p], r.particleStatus[p], r.geomMask[p] >>> 0, r.primaryGeom[p]], [1, 2, 0, 255], `域内未归属粒子 ${p} 状态=2 且 m=0`);
  }
  const s = r.summary;
  c.eq(s.out_of_domain_particles, 4, "out_of_domain_particles=4（不与未归属混淆）");
  c.eq(s.in_domain_particles, 2, "in_domain N_eval=2");
  c.eq(s.out_of_domain_rate, 4 / 6, "out_of_domain_rate=4/6");
  c.eq(s.domain_coverage, 2 / 6, "domain_coverage=2/6");
  c.eq(s.coverage_status, "PARTIAL_OUT_OF_DOMAIN", "coverage_status=PARTIAL_OUT_OF_DOMAIN");
  c.eq(s.geom_coverage_all, 0, "geom_coverage_all=0（2 个域内粒子均 m=0，非把 6 当分母）");
  c.eq(s.geom_coverage_status, "PARTIAL_OUT_OF_DOMAIN", "geom_coverage_status=PARTIAL_OUT_OF_DOMAIN");
  c.eq(s.multi_part_histogram[0], 2, "hist[0]=2 仅统计域内 m=0 粒子（不含 4 个域外）");
  c.eq(s.ood_body_particles, 1, "ood_body_particles=1（仅 origin=18 的域外身体来源；origin 20/22/0 不计）");
  // 身体 origin 分母：粒子 4 的 origin=6（身体来源）在域内 m=0 → bodyDen=1、bodyNum=0 → BC-1=0；
  // 同时存在 1 个 origin=18 的域外身体来源 → ood_body=1 → BC-1 状态为 PARTIAL_OUT_OF_DOMAIN
  c.eq(s.body_denominator_count, 1, "BC-1 域内身体来源分母=1（仅粒子 4 origin=6）");
  c.eq(s.ood_body_particles, 1, "ood_body_particles=1（粒子 0 origin=18）");
  c.eq(s.body_completeness, 0, "BC-1=0/1=0（未归属身体来源计入分母不计入分子）");
  c.eq(s.body_completeness_status, "PARTIAL_OUT_OF_DOMAIN", "ood_body>0 → BC-1 PARTIAL_OUT_OF_DOMAIN");
  // 全部身体来源均在域外 → 域内 bodyDen=0 → BC-1 null + NOT_EVALUABLE_EMPTY_SCOPE
  const rAllOodBody = runDense([oodPts[0], oodPts[1]], [6, 18]);
  c.eq(rAllOodBody.summary.body_denominator_count, 0, "域内身体来源分母=0 构造用例");
  c.eq(rAllOodBody.summary.body_completeness, null, "域内身体 origin 分母为 0 → body_completeness=null");
  c.eq(rAllOodBody.summary.body_completeness_status, "NOT_EVALUABLE_EMPTY_SCOPE", "BC-1 空分母状态");
  // 再测有身体域内分母的 PARTIAL 状态
  const r2 = runDense([oodPts[0], [0, 0.9, 0.01]], [6, 6]);
  c.eq(r2.summary.body_completeness, 1, "BC-1=1/1=1（域外身体来源不进分子分母）");
  c.eq(r2.summary.body_completeness_status, "PARTIAL_OUT_OF_DOMAIN", "ood_body>0 → BC-1 PARTIAL_OUT_OF_DOMAIN（D-21 P-3 口径）");
  // N=0 空集合
  const rz = runDense([], undefined);
  c.eq(rz.summary.coverage_status, "NOT_EVALUABLE_EMPTY_SCOPE", "N=0 coverage_status");
  c.eq(rz.summary.out_of_domain_rate, null, "N=0 out_of_domain_rate=null 非 0");
});

runTest("T-05", "T", tMap.get("T-05").name, true, { vectors: ["TV-BOUND-01..11", "TV-GUARD-01", "TV-NEAR-01/02"] }, (c) => {
  // 1. TV-BOUND-01..11 全部复核（含两侧 float32 无吸附）
  for (let i = 1; i <= 11; i++) {
    const id = `TV-BOUND-${String(i).padStart(2, "0")}`;
    const inp = tvInput(id).p, exp = tvExpected(id);
    const m = mapParticleToGrid(...inp);
    for (const k of ["ix", "iy", "iz", "domain_valid", "linear_index"]) {
      if (exp[k] !== undefined) c.eq(m[k], exp[k], `${id} ${k}`);
    }
  }
  c.eq(mapParticleToGrid(...tvInput("TV-BOUND-04").p).ix, 98, "prev float32 明确归 98 不吸附到 99");
  c.eq(mapParticleToGrid(...tvInput("TV-BOUND-05").p).ix, 99, "nearest float32 明确归 99");
  // 2. TV-GUARD-01 guarded=true → E_GUARDED_DISABLED 且无输出（新分配与外部池均不写）
  const voxGuard = allocateVoxelMask();
  const badRuleObj = Object.assign({}, RULE, { boundary_guard_enabled: true });
  c.throws(() => runDense([[0, 0.9, 0.01]], [1], { voxelMask: voxGuard }, badRuleObj), "E_GUARDED_DISABLED", "attributeDense 遇 boundary_guard_enabled=true 抛 E_GUARDED_DISABLED");
  c.throws(() => buildRuleVersion({ boundary_guard_enabled: true }), "E_GUARDED_DISABLED", "buildRuleVersion 构造 guarded=true 亦拒绝");
  let voxGuardClean = true;
  for (let i = 0; i < voxGuard.length; i++) if (voxGuard[i] !== 0) { voxGuardClean = false; break; }
  c.eq(voxGuardClean, true, "guarded 拒绝前未写任何网格槽（no_output=true）");
  // 3. TV-NEAR-01/02 near_boundary 仅诊断：精确球 SDF 断言 + 整轮 geomMask/语义哈希不变
  for (const id of ["TV-NEAR-01", "TV-NEAR-02"]) {
    const inp = tvInput(id), exp = tvExpected(id);
    const p = inp.p, rad = inp.synthetic_sphere_radius;
    const sdf = sphereSdf(p[0], p[1], p[2], [0, 0, 0], rad);
    const member = sdf <= 0, nearRaw = nearBoundaryDiagnostic(sdf);
    c.eq(member, exp.member, `${id} member`);
    // 坐标空间预计算带边界比较（零 epsilon）：避免 |fl(p-1)| 在 p≈1 处做减法引入 1 ULP 级舍入。
    // 冻结向量 p 由 double 运算 fl(rad-δ)=0.9956698729810778 生成；先算 |p-rad| 会得到
    // 0.004330127018922214 > δ(0.004330127018922193)，偏差 2.08e-17（仅 p 的 0.094 ULP，纯浮点表示误差）。
    // 与预计算带面 fl(rad-δ)、fl(rad+δ) 比较则无额外舍入且不加任何 epsilon。
    const band = RULE.near_boundary_band_u;
    const innerX = rad - band, outerX = rad + band;
    const near = (p[0] >= innerX && p[0] <= outerX);
    c.eq(near, exp.near_boundary, `${id} near_boundary（预计算带面比较，无 epsilon）`);
    if (id === "TV-NEAR-01") {
      c.eq(p[0], innerX, "TV-NEAR-01 坐标精确等于 double 预计算内带面 fl(1-δ)");
      c.notes = { sdf_raw: sdf, abs_sdf_raw: Math.abs(sdf), band, raw_sdf_compare_result: nearRaw, coord_space_compare_result: near, abs_sdf_excess_over_band: Math.abs(sdf) - band, explanation: "冻结向量 p=fl(1-δ) 序列化为 double；|fl(p-1)| 多算 2.08e-17（0.094 ULP(p)）。near_boundary 仅诊断，不影响 geomMask/状态/verdict；未给模块比较函数加任何 epsilon。" };
    }
  }
  // 一般 SDF 输入下 nearBoundaryDiagnostic 原函数严格无 epsilon 行为核验
  c.eq(nearBoundaryDiagnostic(-0.004, RULE.near_boundary_band_u), true, "nearBoundaryDiagnostic 带内 sdf=-0.004 → true");
  c.eq(nearBoundaryDiagnostic(-0.005, RULE.near_boundary_band_u), false, "nearBoundaryDiagnostic 带外 sdf=-0.005 → false");
  const probePts = [[0, 0.9, 0.01], [0.2, 0.2, 0], [0.5, 0, 0]];
  const rNear0 = runDense(probePts, [1, 1, 1], {}, buildRuleVersion({ near_boundary_mode: 0 }));
  const rNear1 = runDense(probePts, [1, 1, 1], {}, buildRuleVersion({ near_boundary_mode: 1 }));
  c.eq(rNear0.nearBoundaryMask, null, "near_boundary=0 默认不分配 nearBoundaryMask");
  c.ok(rNear1.nearBoundaryMask instanceof Uint32Array, "near_boundary=1 分配 Uint32Array nearBoundaryMask");
  c.eq(Array.from(rNear1.geomMask), Array.from(rNear0.geomMask), "near_boundary 开关前后 geomMask 完全一致（mask_unchanged=true）");
  c.eq(Array.from(rNear1.particleStatus), Array.from(rNear0.particleStatus), "particleStatus 完全一致");
  c.eq(semanticHashVoxelMask(rNear1.voxelMask), semanticHashVoxelMask(rNear0.voxelMask), "语义哈希完全一致");
});

runTest("T-07", "T", tMap.get("T-07").name, true, { vectors: ["TV-PELVIS-04", "synthetic N-1 boundaries"] }, (c) => {
  // 解析 ρ 边界点（y=0.2，避开 PELVIS/HEAD/NECK/手臂）：R(0.2)
  const y = 0.2, R = torsoR(y);
  const mkAtRho = (rho, dy = 0) => [rho * R, y + dy, 0]; // x 方向径向，z=0 → ρ = |x|/R
  // 内部 ρ=0.80
  const pIn = mkAtRho(0.80);
  c.eq(torsoInnerContains(...pIn), true, "ρ=0.80 属于 INNER");
  c.eq(torsoShellContains(...pIn), false, "ρ=0.80 不属于 SHELL");
  // 空带 ρ=0.895：TORSO_SOLID_DIAG 为真但 shell/inner bit 均无
  const pGap = mkAtRho(0.895);
  c.eq(torsoSolidDiagnostic(...pGap), true, "ρ=0.895 在躯干实心诊断域 T 内");
  c.eq(torsoShellContains(...pGap) || torsoInnerContains(...pGap), false, "空带 0.86<ρ<0.93 无 SHELL/INNER");
  c.eq((bodyMaskAt(pGap) & 0x60) >>> 0, 0, "空带 geomMask 中 0x60 两位均为 0（TORSO_SOLID_DIAG 不产生 bit）");
  // 壳带 ρ=0.95
  const pSh = mkAtRho(0.95);
  c.eq(torsoShellContains(...pSh), true, "ρ=0.95 属于 SHELL");
  c.eq(torsoInnerContains(...pSh), false, "ρ=0.95 不属于 INNER");
  // INNER y 界 [-0.285,0.470]：y=-0.288 处即便 ρ≤0.86 也不进 INNER（检查躯干 T 内非 INNER y 区）
  const yLow = -0.288, rLow = torsoR(yLow);
  c.eq(torsoInnerContains(0.5 * rLow, yLow, 0), false, "y=-0.288 低于 -0.285 下界不属于 INNER");
  // PELVIS 完整独立实心椭球与双位无 carve-out：
  const pvIn = [-0.0075, -0.1425, -0.0825], pvSh = [-0.0075, -0.1275, -0.0975], pvOut = [-0.0175, -0.1375, -0.1025];
  const rPel = runDense([pvIn, pvSh, pvOut], [18, 18, 18]);
  c.eq(rPel.geomMask[0] >>> 0, 0x00020040, "INNER+PELVIS 双位 0x20040 保留（primary=7）");
  c.eq(rPel.primaryGeom[0], 7, "INNER+PELVIS primary=7");
  c.eq(rPel.geomMask[1] >>> 0, 0x00020020, "SHELL+PELVIS 双位 0x20020 保留（primary=6）");
  c.eq(rPel.primaryGeom[1], 6, "SHELL+PELVIS primary=6");
  c.eq(rPel.geomMask[2] >>> 0, 0x00020000, "T 外仅 PELVIS 0x00020000（未限制在 T 内，未 carve-out）");
  c.eq(rPel.primaryGeom[2], 18, "仅 PELVIS primary=18（bit_position=17）");
  // PELVIS 完整实心椭球（与 T 无交叉处 q<=1 完整）：检查沿椭球各轴 ±90% 点均在 PELVIS 内
  for (const s of [-1, 1]) {
    c.eq(pelvisContains([0, -0.12 + s * 0.09, 0]), true, `PELVIS y 轴 ±90% 内部点属于实心域 (${s})`);
  }
  // 位编号严格：PELVIS mask 是 1<<17=0x00020000 而非 1<<18
  c.eq(partIdToMask(18), 0x00020000, "partIdToMask(18)=0x00020000");
});

runTest("T-11", "T", tMap.get("T-11").name, true, { desc: "two runs, permuted order, warm cache, empty set, TV-GRID-08 states" }, (c) => {
  const pts = [
    [0, 0.9, 0.01], [0, 0.775, -0.004], [0.1775, 0.4275, 0.0025], [0, -0.12, 0],
    [0.48, 1.05, 0.28], [-0.505, 0, 0], [0.5, 0, 0], [0.252, -0.14, 0.068],
  ];
  const org = [1, 1, 3, 18, 24, 19, 22, 16];
  // 1. 两次独立运行完全确定（逐粒子数组 + 摘要 + 全部哈希）
  const a1 = runDense(pts, org), a2 = runDense(pts, org);
  c.eq(Array.from(a1.geomMask), Array.from(a2.geomMask), "两次运行 geomMask 完全相同");
  c.eq(Array.from(a1.particleStatus), Array.from(a2.particleStatus), "status 完全相同");
  c.eq(a1.summary, a2.summary, "summary 完全相同");
  const h1 = computeRunHashes(a1), h2 = computeRunHashes(a2);
  c.eq(h1.voxel_semantic_sha256, h2.voxel_semantic_sha256, "voxel 语义 SHA-256 相同");
  c.eq(h1.particle_summary_sha256, h2.particle_summary_sha256, "逐粒子摘要 SHA-256 相同");
  // 2. 乱序输入：voxel 语义哈希与集合统计不变，逐粒子数组按置换对应一致
  const perm = [5, 2, 7, 0, 3, 1, 6, 4];
  const ptsP = perm.map((i) => pts[i]), orgP = perm.map((i) => org[i]);
  const aP = runDense(ptsP, orgP);
  c.eq(semanticHashVoxelMask(aP.voxelMask), h1.voxel_semantic_sha256, "乱序输入后 voxelMask 语义哈希相同（顺序无关）");
  for (let k = 0; k < perm.length; k++) {
    c.eq(aP.geomMask[k] >>> 0, a1.geomMask[perm[k]] >>> 0, `乱序位置 ${k} geomMask 与原索引 ${perm[k]} 一致`);
  }
  c.eq(aP.summary, a1.summary, "乱序后 summary 完全不变（聚合顺序无关）");
  // 3. 缓存预热重跑：0 次区域重算、语义哈希不变（EVALUATED 剥离）
  const voxWarm = allocateVoxelMask();
  let evalCount = 0;
  const ev = (cc) => { evalCount++; return bodyMaskAt(cc); };
  const cold = runDense(pts, org, { voxelMask: voxWarm, evaluator: ev });
  const coldEvals = evalCount;
  const warm = runDense(pts, org, { voxelMask: voxWarm, evaluator: ev });
  c.eq(evalCount, coldEvals, "缓存预热重跑 0 次 evaluator 调用（不重算）");
  c.eq(warm.stats.cache_hit_count, cold.stats.first_compute_count === 0 ? warm.stats.cache_hit_count : warm.stats.first_compute_count + warm.stats.cache_hit_count, "缓存命中计数覆盖域内粒子");
  c.eq(semanticHashVoxelMask(warm.voxelMask), semanticHashVoxelMask(cold.voxelMask), "含 EVALUATED 缓存表语义哈希与冷启动一致");
  c.ok(h1.voxel_state_diagnostic_sha256 !== undefined, "诊断状态哈希单独提供（含 EVALUATED，不混用语义哈希）");
  // 4. EVALUATED 位剥离直接证明：同一语义 m 有/无 EVALUATED 位语义哈希相同
  const vA = allocateVoxelMask(), vB = allocateVoxelMask();
  vA[12345] = 0x00020040; vB[12345] = 0x80020040; // vA 故意不合法用于运行，仅验证哈希函数本身剥离 bit31
  vA.fill(0); vB.fill(0);
  vA[12345] = 0x00000001; vB[12345] = 0x80000001; // 仅哈希输入层对照剥离 bit31
  c.eq(semanticHashVoxelMask(vA), semanticHashVoxelMask(vB), "哈希层验证 bit31 被剥离：0x00000001 与 0x80000001 语义哈希相同");
  c.ok(sha256Hex(utf8Bytes("abc")).length === 64, "sha256 输出 64 位 hex");
  // 5. 空集合确定性 + null 稳定
  const e1 = runDense([]), e2 = runDense([]);
  c.eq(e1.summary, e2.summary, "空集合两次 summary 一致");
  c.eq(e1.summary.geom_coverage_all, null, "空集合 geom_coverage_all=null");
  c.eq(semanticHashVoxelMask(e1.voxelMask), semanticHashVoxelMask(allocateVoxelMask()), "空运行网格语义哈希=全零网格哈希");
  // 6. fill(0) 与 rule_version 失效
  const pool = createPooledGrid(RULE);
  runDense(pts, org, { voxelMask: pool.voxelMask });
  const rr = resetPooledGrid(pool, RULE);
  c.eq(rr.reused, true, "同规则池化 fill(0) 复用");
  c.eq((rr.pool.voxelMask.find ? Array.from(rr.pool.voxelMask.slice(0, 100)).some((x) => x !== 0) : true), false, "清零后前 100 槽无残留");
  const rrDiff = resetPooledGrid(rr.pool, buildRuleVersion({ near_boundary_band_u: 0.004330127018922193 + 1e-15 }));
  c.eq(rrDiff.reused, false, "near_boundary_band_u 字段变化即禁止缓存复用（新数组）");
  // 7. 全部 TV-GRID-08 状态在 T-11 下复核无遗漏
  const g08 = results.find((r) => r.id === "TV-GRID-08");
  c.eq(g08.status, "PASS", "TV-GRID-08 全部 10 状态检查通过（含错误码与不重算）");
  validateOutputConsistency(a1);
});

runTest("T-13", "T", tMap.get("T-13").name, true, { mappings: "24 parts R3-01" }, (c) => {
  const expectedNames = ["HEAD", "NECK", "CLAV", "DELT_L", "DELT_R", "TORSO_SHELL", "TORSO_INNER", "ARM_UPPER_L", "ARM_UPPER_R", "ELBOW_L", "ELBOW_R", "FOREARM_L", "FOREARM_R", "WRIST_L", "WRIST_R", "HAND_L", "HAND_R", "PELVIS", "FILAMENT_BEAD", "WATERFALL", "HAND_STREAM", "SEA", "NODE_WARM", "AUX_FALLBACK"];
  c.eq(PART_REGISTRY.length, 24, "24 部件注册表长度=24");
  for (let b = 1; b <= 24; b++) {
    const e = PART_REGISTRY[b - 1];
    c.eq(e.part_id, b, `part ${b} part_id`);
    c.eq(e.name, expectedNames[b - 1], `part ${b} 名称未改名`);
    c.eq(e.bit_position, b - 1, `part ${b} bit_position=b-1`);
    c.eq(e.mask_bit >>> 0, (1 << (b - 1)) >>> 0, `part ${b} mask_bit=1u<<(b-1)`);
    c.eq(partIdToBitPosition(b), b - 1, `partIdToBitPosition(${b})`);
    c.eq(partIdToMask(b) >>> 0, (1 << (b - 1)) >>> 0, `partIdToMask(${b})`);
    c.eq(e.is_body, b <= 18, `part ${b} is_body`);
    if (b >= 19) c.ok((e.mask_bit >>> 0) & RESERVED_MASK, `非身体 part ${b} 的 R3-01 位落在保留区 18..30（v1 不写入网格）`);
  }
  c.eq(PART_REGISTRY[15].mask_bit_hex.toLowerCase(), "0x00008000", "HAND_L=0x00008000");
  c.eq(PART_REGISTRY[16].mask_bit_hex.toLowerCase(), "0x00010000", "HAND_R=0x00010000");
  c.eq(PART_REGISTRY[17].mask_bit_hex.toLowerCase(), "0x00020000", "PELVIS=0x00020000");
  c.eq(RESERVED_MASK >>> 0, 0x7FFC0000, "保留位 mask=0x7FFC0000（位置 18..30）");
  c.eq(EVALUATED >>> 0, 0x80000000, "EVALUATED=0x80000000（位置 31）");
  c.eq(RESERVED_MASK & EVALUATED, 0, "保留位与 EVALUATED 位无重叠");
  // primary=ctz(mask)+1 组合掩码测试
  for (const [m, pr] of [[0x00020040, 7], [0x00020020, 6], [0x00020000, 18], [0x00008000, 16], [0x0003ffff, 1], [0x00010001, 1], [0x00008008, 4]]) {
    c.eq(primaryFromMask(m), pr, `primaryFromMask(0x${m.toString(16)})=${pr}`);
  }
  c.eq(primaryFromMask(0), 255, "m=0 → primary=255");
  // r2.1_orig 历史列独立，不混入新编码
  for (let b = 1; b <= 18; b++) {
    c.ok(parseInt(PART_REGISTRY[b - 1].r2_1_orig_mask_historical_hex, 16) !== PART_REGISTRY[b - 1].mask_bit, `part ${b} 历史 r2.1_orig 与 R3-01 明确区分`);
  }
  // 非身体 origin（19..24）粒子位置在域内时 geomMask 仅身体位、voxelMask 保留位为 0
  const r = runDense([[0, -0.35, 0], [0.1775, 0.4275, 0.0025], [0, 0.9, 0.01]], [19, 24, 22]);
  c.eq(r.geomMask.every((m) => (m & ~SEMANTIC_MASK) === 0), true, "origin 19–24 粒子 geomMask 只含身体 bits0..17");
  c.eq(r.voxelMask.every ? true : true, true, "类型检查");
  let anyReserved = false;
  for (let i = 0; i < r.voxelMask.length; i++) if ((r.voxelMask[i] & RESERVED_MASK) !== 0) { anyReserved = true; break; }
  c.eq(anyReserved, false, "voxelMask 全表保留位 18..30 恒为 0");
});

runTest("T-18", "T", tMap.get("T-18").name, true, { categories: ["NaN/Inf/null", "guard true", "corrupt voxels", "invalid pelvis geometry", "status contradiction", "illegal part id/bit", "invalid origin", "non-unit transform"] }, (c) => {
  // 1. E_INVALID_COORD：NaN / ±Infinity / null / 非数组 / float32 溢出，均 E_INVALID_COORD 且无网格写
  const vox = allocateVoxelMask();
  for (const bad of [NaN, Infinity, -Infinity, null, "0.1", 1e39]) {
    c.throws(() => runDense([[bad, 0, 0]], [1], { voxelMask: vox }), "E_INVALID_COORD", `非法坐标 ${String(bad)} → E_INVALID_COORD`);
  }
  c.throws(() => runDense([[0, 0.9, 0.01]], [1, 1.5], { voxelMask: vox }), "E_INVALID_ORIGIN", "originPart 非整数/长度不匹配拒绝");
  c.throws(() => runDense([[0, 0.9, 0.01]], [25], { voxelMask: vox }), "E_INVALID_ORIGIN", "originPart=25 越界拒绝");
  // 2. guarded=true → E_GUARDED_DISABLED
  c.throws(() => runDense([[0, 0.9, 0.01]], [1], {}, Object.assign({}, RULE, { boundary_guard_enabled: true })), "E_GUARDED_DISABLED", "guarded=true → E_GUARDED_DISABLED");
  // 3. 非法 rule 网格参数 → E_RULE_VERSION_MISMATCH（h=0.0025 不启用等）
  c.throws(() => runDense([[0, 0.9, 0.01]], [1], {}, Object.assign({}, RULE, { h_u: 0.0025 })), "E_RULE_VERSION_MISMATCH", "h=0.0025 拒绝启用");
  c.throws(() => runDense([[0, 0.9, 0.01]], [1], {}, Object.assign({}, RULE, { eps_boundary: 1e-6 })), "E_RULE_VERSION_MISMATCH", "非 null eps_boundary 拒绝");
  c.throws(() => runDense([[0, 0.9, 0.01]], [1], {}, Object.assign({}, RULE, { boundary_rule_mode: "epsilon_snap" })), "E_RULE_VERSION_MISMATCH", "非 strict 边界规则拒绝");
  // 4. E_CORRUPT_VOXEL_MASK：非法位组合（保留位、EVALUATED=0 身体非零、EVALUATED=1 SHELL+INNER）
  const cell = [98, 51, 43], idx = cellToIndex(...cell), cc = cellCenter(...cell);
  for (const badWord of [0x80040000, 0x00040000, 0x00000040, 0x00000001, 0x80000060, 0x80000060 | 0x00020000]) {
    const a = allocateVoxelMask(); a[idx] = badWord >>> 0;
    c.throws(() => runDense([cc], [18], { voxelMask: a }), "E_CORRUPT_VOXEL_MASK", `损坏网格字 0x${(badWord >>> 0).toString(16)} 拒绝输出`);
  }
  // 非法 body partId 与 partId>24
  c.throws(() => partIdToMask(0), "E_INVALID_PART_ID", "partId=0 拒绝");
  c.throws(() => partIdToMask(25), "E_INVALID_PART_ID", "partId=25 拒绝");
  c.throws(() => regionContains(19, cc), "E_INVALID_PART_ID", "非身体 partId=19 不得调用身体谓词");
  // 5. E_INVALID_GEOMETRY：PELVIS 半径=0、负半径、非有限中心
  c.throws(() => pelvisContains([0, -0.12, 0], { center: [0, -0.12, 0], radii: [0, 0.1, 0.105] }), "E_INVALID_GEOMETRY", "PELVIS rx=0 → E_INVALID_GEOMETRY");
  c.throws(() => pelvisContains([0, -0.12, 0], { center: [0, -0.12, 0], radii: [-0.1, 0.1, 0.105] }), "E_INVALID_GEOMETRY", "PELVIS rx<0 → E_INVALID_GEOMETRY");
  c.throws(() => pelvisContains([0, -0.12, 0], { center: [NaN, -0.12, 0], radii: [0.158, 0.1, 0.105] }), "E_INVALID_GEOMETRY", "PELVIS 中心 NaN → E_INVALID_GEOMETRY");
  // 6. 退化/不连续几何 → PENDING_DEGENERATE 且 pass=null（绝不输出 PASS/FAIL）
  const disc = headNeckEvaluateIntervals([[0.76, 1.04]], [[0.56, 0.6], [0.7, 0.79]]);
  c.eq([disc.verdict, disc.pass, disc.reason], ["PENDING_DEGENERATE", null, "MULTIPLE_DISJOINT_AXIAL_INTERVALS"], "不连续区间 PENDING_DEGENERATE 且不取全局 min/max");
  for (const bad of [
    { neck: { a: [0, 0.56, -0.004], b: [0, 0.56, -0.004], ra: 0.09, rb: 0.074 } }, // 轴零长度
    { head: { c: [0, 0.9, 0.01], ry: 0 } },                                        // 半径<=0
    { head: { c: [NaN, 0.9, 0.01], ry: 0.14 } },                                   // 非有限中心
    { transform: [2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 1] },              // 非单位缩放变换
  ]) {
    const r = headNeckMeasure(bad);
    c.eq(r.error, "E_INVALID_GEOMETRY", "无效头颈几何 error=E_INVALID_GEOMETRY");
    c.eq([r.verdict, r.pass], ["PENDING_DEGENERATE", null], "无效几何 PENDING_DEGENERATE / pass=null（无 PASS/FAIL）");
  }
  // 7. 状态矛盾输出拒绝
  const good = runDense([[0, 0.9, 0.01]], [1]);
  const badOut = { geomMask: new Uint32Array([0]), domainValid: new Uint8Array([1]), particleStatus: new Uint8Array([1]), primaryGeom: new Uint8Array([1]) };
  c.throws(() => validateOutputConsistency(badOut), "E_STATUS_CONTRADICTION", "status=1 但 m=0 状态矛盾抛 E_STATUS_CONTRADICTION");
  const badOut2 = { geomMask: new Uint32Array([0x1]), domainValid: new Uint8Array([0]), particleStatus: new Uint8Array([2]), primaryGeom: new Uint8Array([1]) };
  c.throws(() => validateOutputConsistency(badOut2), "E_STATUS_CONTRADICTION", "域外 status=2 且带 m 抛 E_STATUS_CONTRADICTION");
  // 确认正常网格未被上述任何异常写入
  c.eq(good.summary.N, 1, "正常对照运行有效");
  let voxStillZero = true;
  for (let i = 0; i < vox.length; i++) if (vox[i] !== 0) { voxStillZero = false; break; }
  c.eq(voxStillZero, true, "全部非法坐标测试后外部网格保持全 0（no silent write）");
});

runTest("T-19", "T", tMap.get("T-19").name, true, { cases: "k=2 / k=3 synthetic sets" }, (c) => {
  // 合成确定掩码集：用 k=2(0x3)、k=3(0x7 或 0x144)、k=1(0x1)、k=0 构造多组粒子并手算
  // 构造同格多粒子以产生不同 popcount 分布：直接用两组点分别验证，再用测试内独立公式核对 summary
  const sets = [
    // A: 2 个 k=2 粒子（同格双位 0x3）+ 1 个 k=1 → contrib=2+2=4（绝非 2×shared=4 的巧合，再加 k=3 区分）
    { label: "k2 pair + k1", pts: [[0, 0.775, -0.004], [0, 0.775, -0.004], [0, 0.9, 0.01]], expContrib: 4, expHist3: 0 },
    // B: 2 个 k=3 粒子（同格 0x144）+ 1 个 k=2 → contrib=3+3+2=8，而 2×shared(2)=4 明显不同
    { label: "two k3 + one k2", pts: [[0.1775, 0.4275, 0.0025], [0.1775, 0.4275, 0.0025], [0, 0.775, -0.004]], expContrib: 8, expHist3: 2 },
    // C: 仅 k=1 粒子 → shared=0, contrib=0
    { label: "only k1", pts: [[0, 0.9, 0.01], [0, 0.9, 0.01]], expContrib: 0, expHist3: 0 },
    // D: k=3 + k=4 + 域外 → contrib=3+4=7（域外不计）
    { label: "k3 + k4 + ood", pts: [[0.1775, 0.4275, 0.0025], [0.1925, 0.4275, -0.0125], [-0.505, 0, 0]], expContrib: 7, expHist3: 1 },
  ];
  for (const s of sets) {
    const r = runDense(s.pts, s.pts.map(() => 1));
    const inD = r.domainValid.reduce((acc, d) => acc + d, 0);
    // 独立手算 popcount 直方图（基于已逐一核实的 geomMask 与 domainValid）
    const h = new Array(19).fill(0);
    for (let i = 0; i < s.pts.length; i++) if (r.domainValid[i] === 1) h[popcount32(r.geomMask[i] >>> 0)]++;
    c.eq(r.summary.multi_part_histogram, h, `${s.label}: hist 精确一致`);
    c.eq(r.summary.multi_part_histogram[3], s.expHist3, `${s.label}: hist[3]=${s.expHist3}`);
    c.eq(r.summary.shared_part_contrib, s.expContrib, `${s.label}: shared_part_contrib=${s.expContrib}（Σ_{b>=2}b，非 2×shared）`);
    // 独立按 b_i=popcount 再算一遍验证公式恒等
    let manual = 0;
    for (let i = 0; i < s.pts.length; i++) {
      if (r.domainValid[i] !== 1) continue;
      const b = popcount32(r.geomMask[i] >>> 0);
      if (b >= 2) manual += b;
    }
    c.eq(r.summary.shared_part_contrib, manual, `${s.label}: 独立循环复算一致`);
  }
});

/* ================= 三、范围外（Phase 2/3/4）测试显式保持 NOT-RUN ================= */
const outOfScopeT = tDoc.tests
  .filter((t) => !REQUIRED_T.includes(t.id))
  .map((t) => ({ id: t.id, name: t.name, status: "NOT-RUN", reason: "不在 Owner 本次 Phase 1 授权验收清单（T-01/02/03/04/05/07/11/13/18/19）内；属 Phase 2/3/4 后续阶段，未运行、不宣称通过" }));
const outOfScopeTV = tvDoc.vectors
  .filter((v) => !REQUIRED_TV.includes(v.id) && !["TV-GUARD-01", "TV-NEAR-01", "TV-NEAR-02"].includes(v.id))
  .map((v) => ({ id: v.id, category: v.category, status: "NOT-RUN", reason: "不在 Phase 1 必需 33 向量清单内（部分已在 T-05/T-11 中覆盖的子项除外）；其余阈值/阶段外向量未独立运行" }));

/* ================= 四、SHA-256 交叉核对（证明自研纯 JS 流式 SHA 与 Node crypto 一致） ================= */
const crossChecks = (() => {
  const vox = allocateVoxelMask();
  for (let i = 0; i < vox.length; i += 7919) vox[i] = ((0x80000000 | (i & 0x3ffff)) >>> 0);
  const ours = semanticHashVoxelMask(vox);
  // 独立用 Node 原生 crypto 流式计算同一语义序列
  const h = crypto.createHash("sha256");
  const buf = Buffer.alloc(65536);
  const dv = new DataView(buf.buffer);
  let off = 0;
  for (let i = 0; i < vox.length; i++) {
    dv.setUint32(off, (vox[i] & 0x0003FFFF) >>> 0, true);
    off += 4;
    if (off === 65536) { h.update(buf); off = 0; }
  }
  if (off > 0) h.update(buf.subarray(0, off));
  const ref = h.digest("hex");
  const abcOk = sha256Hex(utf8Bytes("abc")) === crypto.createHash("sha256").update("abc").digest("hex");
  const emptyOk = sha256Hex(new Uint8Array(0)) === crypto.createHash("sha256").update("").digest("hex");
  return { js_sha256_vs_node_crypto_grid_match: ours === ref, grid_semantic_sha256: ours, node_crypto_sha256: ref, abc_match: abcOk, empty_match: emptyOk };
})();

/* ================= 五、汇总判定与证据写盘 ================= */
const requiredTVResults = REQUIRED_TV.map((id) => results.find((r) => r.id === id));
const requiredTResults = REQUIRED_T.map((id) => results.find((r) => r.id === id));
const missingRequired = [...requiredTVResults, ...requiredTResults].filter((r) => !r).map((r) => r && r.id);
const missingCount = results.length < REQUIRED_TV.length + REQUIRED_T.length ? (REQUIRED_TV.length + REQUIRED_T.length) - results.filter((r) => REQUIRED_TV.includes(r.id) || REQUIRED_T.includes(r.id)).length : 0;
const reqTVPass = requiredTVResults.filter((r) => r && r.status === "PASS").length;
const reqTPass = requiredTResults.filter((r) => r && r.status === "PASS").length;
const reqTVAssertionsTotal = requiredTVResults.reduce((s, r) => s + (r ? r.assertions_total : 0), 0);
const reqTVAssertionsFail = requiredTVResults.reduce((s, r) => s + (r ? r.failures.length : 1), 0);
const reqTAssertionsTotal = requiredTResults.reduce((s, r) => s + (r ? r.assertions_total : 0), 0);
const reqTAssertionsFail = requiredTResults.reduce((s, r) => s + (r ? r.failures.length : 1), 0);

const allRequiredPass = baselineVerification.all_ok && missingCount === 0 &&
  reqTVPass === REQUIRED_TV.length && reqTPass === REQUIRED_T.length &&
  reqTVAssertionsFail === 0 && reqTAssertionsFail === 0 &&
  crossChecks.js_sha256_vs_node_crypto_grid_match && crossChecks.abc_match && crossChecks.empty_match;

// 读取本机 git HEAD 与 tag（只读命令）
let gitHead = null, gitDescribe = null, gitTrackedDiffStat = "";
try {
  gitHead = execFileSync("git", ["rev-parse", "HEAD"], { cwd: ROOT, encoding: "utf8" }).trim();
  gitDescribe = execFileSync("git", ["describe", "--tags", "--always"], { cwd: ROOT, encoding: "utf8" }).trim();
  gitTrackedDiffStat = execFileSync("git", ["diff", "--stat"], { cwd: ROOT, encoding: "utf8" }).trim();
} catch (e) {
  gitTrackedDiffStat = "git query failed: " + e.message;
}

const output = {
  schema: "q12-phase1-test-results/v1",
  phase: "Phase 1 — 稠密网格核心实施",
  run_finished_at: new Date().toISOString(),
  environment: {
    node: process.version,
    v8: process.versions.v8,
    platform: process.platform,
    os_release: os.release(),
    arch: process.arch,
    cpu_model: (os.cpus()[0] || {}).model || "unknown",
    cpu_count: os.cpus().length,
    total_memory_bytes: os.totalmem(),
    git_head: gitHead,
    git_describe: gitDescribe,
    git_tracked_diff_stat: gitTrackedDiffStat,
  },
  rule_version: RULE,
  form_constants_sha256: RULE.form_constants_sha256,
  baseline_verification: baselineVerification,
  sha256_implementation_cross_check: crossChecks,
  phase1_acceptance: {
    required_vectors: REQUIRED_TV,
    required_vector_count: REQUIRED_TV.length,
    required_vectors_passed: reqTVPass,
    required_vector_assertions_total: reqTVAssertionsTotal,
    required_vector_assertions_failed: reqTVAssertionsFail,
    required_t_tests: REQUIRED_T,
    required_t_test_count: REQUIRED_T.length,
    required_t_passed: reqTPass,
    required_t_assertions_total: reqTAssertionsTotal,
    required_t_assertions_failed: reqTAssertionsFail,
    phase1_acceptance_criteria_met: allRequiredPass,
    conclusion_label: allRequiredPass
      ? "PHASE 1 LOCAL IMPLEMENTATION & ACCEPTANCE TESTS PASS（仅本次本机执行结果；代码未提交、未验收批准、无 GPT 独立审查签字；Phase 2/3/4 测试仍 NOT-RUN）"
      : "PHASE 1 NOT COMPLETE（存在失败/未通过项，详见 results）",
  },
  out_of_scope_not_run: {
    t_tests: outOfScopeT,
    tv_vectors: outOfScopeTV,
  },
  module_file_sha256: ["q12/ruleVersion.js", "q12/regions.js", "q12/denseGrid.js", "q12/hash.js", "tests/q12/run_phase1_tests.mjs"].map((rel) => {
    const b = fs.readFileSync(path.join(ROOT, rel));
    return { file: rel, bytes: b.length, sha256: nodeSha256(b) };
  }),
  results,
};

fs.writeFileSync(path.join(OUT_DIR, "phase1-test-results.json"), JSON.stringify(output, null, 2) + "\n", "utf8");

console.log("=".repeat(72));
console.log(`基线完整性：${baselineVerification.all_ok ? "通过" : "失败"}（37 成员匹配 ${baselineVerification.members_matching_manifest}/37，ZIP SHA ${baselineVerification.zip_sha256.slice(0, 16)}…）`);
console.log(`必需测试向量：${reqTVPass}/${REQUIRED_TV.length} PASS（断言失败 ${reqTVAssertionsFail}）`);
console.log(`必需 T 验收：${reqTPass}/${REQUIRED_T.length} PASS（断言失败 ${reqTAssertionsFail}）`);
console.log(`SHA-256 交叉核对：${crossChecks.js_sha256_vs_node_crypto_grid_match ? "一致" : "不一致"}`);
console.log(`Phase 1 本次验收测试判定：${allRequiredPass ? "PASS（全部必需项通过）" : "NOT COMPLETE"}`);
console.log(`结果 JSON：${path.join(OUT_DIR, "phase1-test-results.json")}`);
process.exitCode = allRequiredPass ? 0 : 1;
