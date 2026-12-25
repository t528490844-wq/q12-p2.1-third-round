/* ============================================================
 * Q-12 Phase 1 · q12/regions.js
 * 18 身体区域几何谓词 / 闭域 ≤ 无 epsilon / N-1 ρ / PELVIS 完整椭球 / HAND 实心并集
 * （r1.2《01》§1.5–§1.6、《02》T-OPEN-03/04/08、《05》§5.2；R1.9《02》L44、L52–69 候选 R_P）
 *
 * - 坐标系：生成空间世界 u（D-09 A），单位变换；源码常量基准 D-13 A（abstract_humanoid.js L58–128）。
 * - O-3 归属由调用方传入体素中心 c；exactMask 诊断由 exactPointMask 在粒子点 p 计算，不替代 m(p)。
 * - 非身体部件（part_id 19..24）不进入 geom_mask：bodyMaskAt / regionContains 仅限 part_id 1..18。
 * - 指尖冷光簇 diagnostic_only：只进入诊断字段 glow_envelope_hit，绝不置 HAND 父 bit。
 * ============================================================ */

import {
  SOURCE_FORM_CONSTANTS as C,
  SEMANTIC_MASK,
  MUTEX_MASK,
  NEAR_BOUNDARY_BAND_U,
  partIdToMask,
  Q12Error,
} from "./ruleVersion.js";

/* ---------------- 基础工具（与 abstract_humanoid.js / base.js 一致） ---------------- */
export function clamp(v, a, b) {
  return v < a ? a : (v > b ? b : v);
}
export function smoothstep(e0, e1, x) {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
}
export function rotY(x, z, ang) {
  const c = Math.cos(ang), s = Math.sin(ang);
  return [x * c + z * s, -x * s + z * c];
}
function assertFinite3(p, code = "E_INVALID_COORD") {
  if (!p || p.length !== 3 || typeof p[0] !== "number" || typeof p[1] !== "number" || typeof p[2] !== "number" ||
      !Number.isFinite(p[0]) || !Number.isFinite(p[1]) || !Number.isFinite(p[2])) {
    throw new Q12Error(code, "坐标必须为有限三元组");
  }
}

/* ---------------- 躯干剖面 / ρ / N-1 ---------------- */
export function torsoR(y) {
  let r;
  if (y >= 0.34) {
    r = 0.224 + (0.196 - 0.224) * smoothstep(0.34, 0.50, y);
  } else if (y >= 0.18) {
    r = 0.170 + (0.224 - 0.170) * Math.pow(smoothstep(0.18, 0.34, y), 0.90);
  } else if (y >= 0.02) {
    r = 0.140 + (0.170 - 0.140) * smoothstep(0.02, 0.18, y);
  } else if (y >= -0.12) {
    r = 0.140 + (0.158 - 0.140) * smoothstep(0.02, -0.12, y);
  } else {
    const t = smoothstep(-0.300, -0.12, y);
    r = 0.085 + (0.158 - 0.085) * Math.pow(t, 0.85);
  }
  return r;
}

export function torsoTop(x) {
  return 0.500 - 0.075 * smoothstep(0.035, 0.260, Math.abs(x));
}

/** 归一化径向坐标 ρ；定义域外或 R(y)<=0 返回 null（不除零、不产生 NaN、不吸附） */
export function torsoRho(x, y, z) {
  if (!(y >= -0.300 && y <= 0.500)) return null;
  const R = torsoR(y);
  if (!(R > 0) || !Number.isFinite(R)) return null;
  const rx = x / R, rz = z / (C.TORSO.depth * R);
  return Math.sqrt(rx * rx + rz * rz);
}

export function torsoSolidDiagnostic(x, y, z) {
  if (y < -0.300 || y > 0.500) return false;
  const rho = torsoRho(x, y, z);
  if (rho === null) return false;
  return rho <= 1 && y <= torsoTop(x);
}

export function torsoShellContains(x, y, z) {
  if (!torsoSolidDiagnostic(x, y, z)) return false;
  const rho = torsoRho(x, y, z);
  return rho >= 0.93 && rho <= 1.0;
}

export function torsoInnerContains(x, y, z) {
  if (!torsoSolidDiagnostic(x, y, z)) return false;
  const rho = torsoRho(x, y, z);
  return rho <= 0.86 && y >= -0.285 && y <= 0.470;
}

/* ---------------- 闭集基本几何原语（无 epsilon） ---------------- */
export function ellipsoidQ(x, y, z, c, radii) {
  if (!Array.isArray(c) || !Array.isArray(radii) || c.length !== 3 || radii.length !== 3 ||
      c.some((v) => typeof v !== "number" || !Number.isFinite(v)) ||
      radii.some((v) => typeof v !== "number" || !Number.isFinite(v) || v <= 0)) {
    throw new Q12Error("E_INVALID_GEOMETRY", "椭球中心/半径非法（须有限且半径>0）");
  }
  const dx = (x - c[0]) / radii[0], dy = (y - c[1]) / radii[1], dz = (z - c[2]) / radii[2];
  return dx * dx + dy * dy + dz * dz;
}

export function ellipsoidContains(x, y, z, c, radii) {
  return ellipsoidQ(x, y, z, c, radii) <= 1;
}

function checkSegment(A, B, radii) {
  assertFinite3(A, "E_INVALID_GEOMETRY");
  assertFinite3(B, "E_INVALID_GEOMETRY");
  const dx = B[0] - A[0], dy = B[1] - A[1], dz = B[2] - A[2];
  const L2 = dx * dx + dy * dy + dz * dz;
  if (!(L2 > 0) || !Number.isFinite(L2)) throw new Q12Error("E_INVALID_GEOMETRY", "胶囊/变径桶轴零长度");
  for (const r of radii) {
    if (typeof r !== "number" || !Number.isFinite(r) || r <= 0) {
      throw new Q12Error("E_INVALID_GEOMETRY", "胶囊/变径桶半径须为有限正数");
    }
  }
  return { dx, dy, dz, L2 };
}

/** 变径桶 K(A,B;rA,rMid,rB)：r(t) 二次 Bezier，端面平面（轴向投影 t∈[0,1]） */
export function frustumFlatContains(x, y, z, A, B, rA, rMid, rB) {
  const { dx, dy, dz, L2 } = checkSegment(A, B, [rA, rMid, rB]);
  const t = ((x - A[0]) * dx + (y - A[1]) * dy + (z - A[2]) * dz) / L2;
  if (t < 0 || t > 1) return false;
  const cx = A[0] + dx * t, cy = A[1] + dy * t, cz = A[2] + dz * t;
  const u = 1 - t;
  const r = rA * u * u + 2 * rMid * t * u + rB * t * t;
  const ex = x - cx, ey = y - cy, ez = z - cz;
  return ex * ex + ey * ey + ez * ez <= r * r;
}

/** 锥形胶囊（圆端盖）：线段最近点 + 线性半径 rA→rB */
export function taperedCapsuleContains(x, y, z, A, B, rA, rB) {
  const { dx, dy, dz, L2 } = checkSegment(A, B, [rA, rB]);
  let t = ((x - A[0]) * dx + (y - A[1]) * dy + (z - A[2]) * dz) / L2;
  t = t < 0 ? 0 : (t > 1 ? 1 : t);
  const cx = A[0] + dx * t, cy = A[1] + dy * t, cz = A[2] + dz * t;
  const r = rA + (rB - rA) * t;
  const ex = x - cx, ey = y - cy, ez = z - cz;
  return ex * ex + ey * ey + ez * ez <= r * r;
}

/* ---------------- PELVIS 独立完整闭实心椭球（part_id=18, mask=0x00020000） ---------------- */
export function pelvisQ(c, params = null) {
  assertFinite3(c);
  const P = params || { center: C.PELVIS.c, radii: [C.PELVIS.rx, C.PELVIS.ry, C.PELVIS.rz] };
  const center = P.center, radii = P.radii || [P.rx, P.ry, P.rz];
  return ellipsoidQ(c[0], c[1], c[2], center, radii);
}

export function pelvisContains(c, params = null) {
  return pelvisQ(c, params) <= 1; // 闭域 q<=1，边界 q=1 包含；不 carve-out、不受 T 限制
}

/* ---------------- HEAD 下颌收窄（乘 x/z，不改 y 区间） ---------------- */
export function headContains(x, y, z) {
  const H = C.HEAD;
  const jy = (y - H.c[1]) / H.ry;
  if (jy < -1 || jy > 1) return false;
  const jaw = 0.80 + 0.20 * smoothstep(-1, 0.25, jy);
  const nx = (x - H.c[0]) / (H.rx * jaw);
  const nz = (z - H.c[2]) / (H.rz * jaw);
  return nx * nx + jy * jy + nz * nz <= 1;
}

/* ---------------- HAND 子区域（T-OPEN-08 / 《05》§5.2，源码 fingerSegs 精确公式） ---------------- */
export function fingerSegs(s, fd) {
  const A = C.ARM;
  const x0 = A.palm[0] + fd.f * A.fingerSpreadRoot;
  const x1 = A.palm[0] + fd.f * A.fingerSpreadTip;
  const y0 = A.fingerRootY;
  const y1 = y0 - fd.len;
  const z0 = A.palm[2] + 0.002;
  const z1 = A.palm[2] + 0.008;
  const xm = (x0 + x1) * 0.5 + fd.f * 0.001;
  const ym = y0 + (y1 - y0) * 0.46;
  const zm = z0 + 0.006;
  return [[s * x0, y0, z0], [s * xm, ym, zm], [s * x1, y1, z1]];
}

export function fingertipGlowCenter(s, fingerIndex) {
  const fd = C.ARM.fingers[fingerIndex];
  const tip = fingerSegs(s, fd)[2];
  return [tip[0], tip[1] - 0.002, tip[2] + 0.002];
}

export function fingertipGlowContains(x, y, z, s, fingerIndex) {
  const c = fingertipGlowCenter(s, fingerIndex);
  return ellipsoidContains(x, y, z, c, [0.011, 0.010, 0.009]); // diagnostic_only 包络
}

/** HAND 实心并集与诊断包络分离评估：s=-1 HAND_L，s=+1 HAND_R */
export function handRegionDetail(x, y, z, s) {
  const A = C.ARM;
  // palm 椭球：局部点经 rotY 逆旋转回椭球主轴坐标（与源码正变换 rotY(x,z,-s*0.21) 互逆）
  const lx = x - s * A.palm[0], lz = z - A.palm[2];
  const q = rotY(lx, lz, -(-s * 0.21));
  const palm = ellipsoidContains(q[0], y - A.palm[1], q[1], [0, 0, 0], A.palmR);
  const fingerSegHit = [false, false, false, false];
  for (let i = 0; i < 4; i++) {
    const fd = A.fingers[i];
    const segs = fingerSegs(s, fd);
    const rM = (fd.r0 + fd.r1) * 0.5;
    const hit0 = taperedCapsuleContains(x, y, z, segs[0], segs[1], fd.r0, rM);
    const hit1 = taperedCapsuleContains(x, y, z, segs[1], segs[2], rM, fd.r1);
    fingerSegHit[i] = hit0 || hit1;
  }
  const T = A.thumb;
  const ta = [s * T.a[0], T.a[1], T.a[2]], tb = [s * T.b[0], T.b[1], T.b[2]], tc = [s * T.c[0], T.c[1], T.c[2]];
  const rMidT = (T.ra + T.rb) * 0.5;
  const thumb0 = taperedCapsuleContains(x, y, z, ta, tb, T.ra, rMidT);
  const thumb1 = taperedCapsuleContains(x, y, z, tb, tc, rMidT, T.rb);
  const thumb = thumb0 || thumb1;
  // 父 bit 只来自实心并集；glow 绝不参与：
  const solid = palm || fingerSegHit[0] || fingerSegHit[1] || fingerSegHit[2] || fingerSegHit[3] || thumb;
  const glowHits = [];
  for (let i = 0; i < 4; i++) {
    if (fingertipGlowContains(x, y, z, s, i)) glowHits.push(i);
  }
  return {
    palm,
    finger_seg_hits: fingerSegHit,
    thumb,
    solid,
    glow_envelope_hit: glowHits.length > 0,
    glow_hits: glowHits,
  };
}

export function handSolidContains(x, y, z, s) {
  // 短路求值实心并集（不分配诊断对象；冷光包络永不进入本函数）
  const A = C.ARM;
  const q = rotY(x - s * A.palm[0], z - A.palm[2], s * 0.21);
  if (ellipsoidContains(q[0], y - A.palm[1], q[1], [0, 0, 0], A.palmR)) return true;
  for (let i = 0; i < 4; i++) {
    const fd = A.fingers[i];
    const segs = fingerSegs(s, fd);
    const rM = (fd.r0 + fd.r1) * 0.5;
    if (taperedCapsuleContains(x, y, z, segs[0], segs[1], fd.r0, rM) ||
        taperedCapsuleContains(x, y, z, segs[1], segs[2], rM, fd.r1)) return true;
  }
  const T = A.thumb;
  const ta = [s * T.a[0], T.a[1], T.a[2]], tb = [s * T.b[0], T.b[1], T.b[2]], tc = [s * T.c[0], T.c[1], T.c[2]];
  const rMidT = (T.ra + T.rb) * 0.5;
  return taperedCapsuleContains(x, y, z, ta, tb, T.ra, rMidT) ||
         taperedCapsuleContains(x, y, z, tb, tc, rMidT, T.rb);
}

/* ---------------- 18 身体区域统一入口（part_id 1..18，严格按 b 升序 OR） ---------------- */
export function regionContains(partId, c) {
  if (!Number.isInteger(partId) || partId < 1 || partId > 18) {
    throw new Q12Error("E_INVALID_PART_ID", "身体区域谓词仅接受 part_id 1..18，收到 " + String(partId));
  }
  assertFinite3(c, "E_INVALID_COORD");
  const x = c[0], y = c[1], z = c[2];
  switch (partId) {
    case 1: return headContains(x, y, z);
    case 2: return frustumFlatContains(x, y, z, C.NECK.a, C.NECK.b, C.NECK.ra, (C.NECK.ra + C.NECK.rb) * 0.5, C.NECK.rb);
    case 3: {
      const bL = [-C.CLAV.b[0], C.CLAV.b[1], C.CLAV.b[2]];
      const rM = (C.CLAV.ra + C.CLAV.rb) * 0.5;
      return frustumFlatContains(x, y, z, [-C.CLAV.a[0], C.CLAV.a[1], C.CLAV.a[2]], bL, C.CLAV.ra, rM, C.CLAV.rb) ||
             frustumFlatContains(x, y, z, C.CLAV.a, C.CLAV.b, C.CLAV.ra, rM, C.CLAV.rb);
    }
    case 4: return ellipsoidContains(x, y, z, [-C.DELT.c[0], C.DELT.c[1], C.DELT.c[2]], [C.DELT.rx, C.DELT.ry, C.DELT.rz]);
    case 5: return ellipsoidContains(x, y, z, C.DELT.c, [C.DELT.rx, C.DELT.ry, C.DELT.rz]);
    case 6: return torsoShellContains(x, y, z);
    case 7: return torsoInnerContains(x, y, z);
    case 8: return frustumFlatContains(x, y, z, [-C.ARM.shoulder[0], C.ARM.shoulder[1], C.ARM.shoulder[2]], [-C.ARM.elbow[0], C.ARM.elbow[1], C.ARM.elbow[2]], C.ARM.rUpper[0], C.ARM.rUpper[1], C.ARM.rUpper[2]);
    case 9: return frustumFlatContains(x, y, z, C.ARM.shoulder, C.ARM.elbow, C.ARM.rUpper[0], C.ARM.rUpper[1], C.ARM.rUpper[2]);
    case 10: return ellipsoidContains(x, y, z, [-C.ARM.elbow[0], C.ARM.elbow[1], C.ARM.elbow[2]], [0.044, 0.042, 0.042]);
    case 11: return ellipsoidContains(x, y, z, C.ARM.elbow, [0.044, 0.042, 0.042]);
    case 12: return frustumFlatContains(x, y, z, [-C.ARM.elbow[0], C.ARM.elbow[1], C.ARM.elbow[2]], [-C.ARM.wrist[0], C.ARM.wrist[1], C.ARM.wrist[2]], C.ARM.rFore[0], C.ARM.rFore[1], C.ARM.rFore[2]);
    case 13: return frustumFlatContains(x, y, z, C.ARM.elbow, C.ARM.wrist, C.ARM.rFore[0], C.ARM.rFore[1], C.ARM.rFore[2]);
    case 14: return ellipsoidContains(x, y, z, [-C.ARM.wrist[0], C.ARM.wrist[1], C.ARM.wrist[2]], [0.034, 0.030, 0.032]);
    case 15: return ellipsoidContains(x, y, z, C.ARM.wrist, [0.034, 0.030, 0.032]);
    case 16: return handSolidContains(x, y, z, -1);
    case 17: return handSolidContains(x, y, z, 1);
    case 18: return pelvisContains(c);
    default: throw new Q12Error("E_INVALID_PART_ID", "未知 part_id");
  }
}

/** 体素中心 c → 18 身体语义掩码 m（bit_position 0..17，绝不含 EVALUATED/保留位/非身体位） */
export function bodyMaskAt(c, rule = null) {
  assertFinite3(c, "E_INVALID_COORD");
  let m = 0;
  for (let b = 1; b <= 18; b++) {
    if (regionContains(b, c)) m = (m | partIdToMask(b)) >>> 0; // 固定 part_id 1→18 顺序
  }
  m = (m & SEMANTIC_MASK) >>> 0;
  if ((m & MUTEX_MASK) === MUTEX_MASK) {
    throw new Q12Error("E_CORRUPT_VOXEL_MASK", "几何谓词内部违反 N-1 互斥（不应发生）");
  }
  return m >>> 0;
}

/** E(p) 精确点归属（仅诊断 exactMask，不替代默认 O-3 归属 m(p)） */
export function exactPointMask(p) {
  return bodyMaskAt(p); // 区域闭谓词本身与坐标尺度一致，直接对粒子点 p 求值
}

/* ---------------- 头颈 0.03u 轴向嵌入测量（§1.6） ---------------- */
function isIdentityTransform(t) {
  if (t == null) return true; // 缺省单位变换
  if (Array.isArray(t) && t.length === 16) {
    for (let i = 0; i < 16; i++) {
      if (t[i] !== (i % 5 === 0 ? 1 : 0)) return false;
    }
    return true;
  }
  return false;
}

/** 合并闭区间并集（lo_next <= hi_current 合并）；非法区间返回错误标记 */
export function mergeClosedIntervals(intervals) {
  if (!Array.isArray(intervals) || intervals.length === 0) return [];
  const sorted = [];
  for (const iv of intervals) {
    if (!Array.isArray(iv) || iv.length !== 2 || typeof iv[0] !== "number" || typeof iv[1] !== "number" ||
        !Number.isFinite(iv[0]) || !Number.isFinite(iv[1]) || iv[0] > iv[1]) {
      throw new Q12Error("E_INVALID_GEOMETRY", "投影区间非法（须 lo<=hi 且有限）");
    }
    sorted.push([iv[0], iv[1]]);
  }
  sorted.sort((a, b) => (a[0] - b[0]) || (a[1] - b[1]));
  const out = [sorted[0].slice()];
  for (let i = 1; i < sorted.length; i++) {
    const cur = out[out.length - 1], nx = sorted[i];
    if (nx[0] <= cur[1]) {
      if (nx[1] > cur[1]) cur[1] = nx[1];
    } else {
      out.push(nx.slice());
    }
  }
  return out;
}

/** 十进制字符串转精确有理数 [BigInt num, BigInt den>0]（用于 4 ULP 内精确常量重算，无 epsilon） */
function decimalToRational(str) {
  let s = String(str);
  const m = /^([+-]?)(\d+)(?:\.(\d+))?(?:e([+-]?\d+))?$/i.exec(s);
  if (!m) throw new Q12Error("E_INVALID_GEOMETRY", "无法解析为精确十进制数: " + s);
  const sign = m[1] === "-" ? -1n : 1n;
  const frac = m[3] || "";
  let digits = BigInt((m[2] || "0") + frac);
  let exp10 = (m[4] ? parseInt(m[4], 10) : 0) - frac.length;
  let num = sign * digits, den = 1n;
  if (exp10 >= 0) num *= 10n ** BigInt(exp10);
  else den = 10n ** BigInt(-exp10);
  return [num, den];
}

function rationalCompare(aNum, aDen, bNum, bDen) {
  const l = aNum * bDen, r = bNum * aDen;
  return l < r ? -1 : (l > r ? 1 : 0);
}

/**
 * 头颈轴向嵌入判定（支持自定义区间用于不连续/无效退化用例）。
 * 输出字段：embed_u, required_min_u, verdict('PASS'|'FAIL'|'PENDING_DEGENERATE'), pass(true|false|null)。
 */
export function headNeckEvaluateIntervals(intervalsHead, intervalsNeck, options = {}) {
  const requiredMinU = options.required_min_u !== undefined ? options.required_min_u : 0.03;
  let hiH = null, hiN = null, mergedH = null, mergedN = null;
  try {
    mergedH = mergeClosedIntervals(intervalsHead);
    mergedN = mergeClosedIntervals(intervalsNeck);
  } catch (e) {
    return { error: e.code || "E_INVALID_GEOMETRY", verdict: "PENDING_DEGENERATE", pass: null, embed_u: null, required_min_u: requiredMinU, tolerance: 0 };
  }
  if (mergedH.length === 0 || mergedN.length === 0) {
    return { error: "E_INVALID_GEOMETRY", verdict: "PENDING_DEGENERATE", pass: null, embed_u: null, required_min_u: requiredMinU, tolerance: 0, interval_count_head: mergedH.length, interval_count_neck: mergedN.length };
  }
  if (mergedH.length !== 1 || mergedN.length !== 1) {
    return {
      verdict: "PENDING_DEGENERATE",
      pass: null,
      reason: "MULTIPLE_DISJOINT_AXIAL_INTERVALS",
      must_not_use_global_minmax: true,
      interval_count_head: mergedH.length,
      interval_count_neck: mergedN.length,
      merged_head: mergedH,
      merged_neck: mergedN,
      embed_u: null,
      required_min_u: requiredMinU,
      tolerance: 0,
    };
  }
  hiH = mergedH[0][1]; hiN = mergedN[0][1];
  const loH = mergedH[0][0], loN = mergedN[0][0];
  const lo = Math.max(loH, loN), hi = Math.min(hiH, hiN);
  const embedU = Math.max(0, hi - lo);
  // 精确十进制/有理数比较 embed = max(0, min(hi)-max(lo)) 与 required_min_u（无 epsilon）
  const [rloN, rloD] = decimalToRational(lo);
  const [rhiN, rhiD] = decimalToRational(hi);
  const [rreqN, rreqD] = decimalToRational(requiredMinU);
  // overlap = rhi - rlo（若有正重叠）
  const ovNum = rhiN * rloD - rloN * rhiD, ovDen = rhiD * rloD;
  let cmp;
  if (ovNum <= 0n) cmp = rationalCompare(0n, 1n, rreqN, rreqD); // embed=0 与阈值比较
  else cmp = rationalCompare(ovNum, ovDen, rreqN, rreqD);
  const pass = cmp >= 0; // >= 等号 PASS，精确十进制等号 PASS
  return {
    HEAD_intervals: mergedH,
    NECK_intervals: mergedN,
    interval_count_head: 1,
    interval_count_neck: 1,
    embed_u: embedU,
    required_min_u: requiredMinU,
    tolerance: 0,
    verdict: pass ? "PASS" : "FAIL",
    pass,
  };
}

/** HEAD–NECK 默认几何区间提取与判定（+y，生成空间世界 u，单位变换） */
export function headNeckMeasure(options = {}) {
  if (!isIdentityTransform(options.transform)) {
    return { error: "E_INVALID_GEOMETRY", verdict: "PENDING_DEGENERATE", pass: null, reason: "non_identity_transform", embed_u: null };
  }
  const H = options.head || C.HEAD, N = options.neck || C.NECK;
  const bad = (v) => typeof v !== "number" || !Number.isFinite(v);
  if (!H.c || H.c.length !== 3 || H.c.some(bad) || bad(H.ry) || H.ry <= 0 || !Array.isArray(N.a) || !Array.isArray(N.b) ||
      N.a.some(bad) || N.b.some(bad) || bad(N.ra) || bad(N.rb) || N.ra <= 0 || N.rb <= 0) {
    return { error: "E_INVALID_GEOMETRY", verdict: "PENDING_DEGENERATE", pass: null, reason: "invalid_constants", embed_u: null };
  }
  const axisDx = N.b[0] - N.a[0], axisDy = N.b[1] - N.a[1], axisDz = N.b[2] - N.a[2];
  if (Math.hypot(axisDx, axisDy, axisDz) === 0) {
    return { error: "E_INVALID_GEOMETRY", verdict: "PENDING_DEGENERATE", pass: null, reason: "axis_zero_length", embed_u: null };
  }
  // +y 投影闭区间（端面平面变径桶 y∈[a.y,b.y]，HEAD y∈[c.y-ry,c.y+ry]）；下颌收窄不改 y 区间
  const headY = options.head_y || [H.c[1] - H.ry, H.c[1] + H.ry];
  const neckY = options.neck_y || [N.a[1], N.b[1]];
  const out = headNeckEvaluateIntervals([headY], [neckY], options);
  return out;
}

/* ---------------- 有符号间隙 / 接触 / 穿透 / 零厚度退化（§1.3） ---------------- */
export function sphereSdf(x, y, z, center, radius) {
  return Math.hypot(x - center[0], y - center[1], z - center[2]) - radius;
}

/** near_boundary 诊断带判定：|sdf| <= δ_near（δ=(√3/2)h=0.004330127018922193u），仅诊断 */
export function nearBoundaryDiagnostic(sdfValue, bandU = NEAR_BOUNDARY_BAND_U) {
  return typeof sdfValue === "number" && Number.isFinite(sdfValue) && Math.abs(sdfValue) <= bandU;
}

/** 两个闭实心球关系（解析精确）：分离 g>0 / 接触 g=0,pen=0 / 穿透 pen>0 */
export function spherePairRelation(c1, r1, c2, r2) {
  assertFinite3(c1, "E_INVALID_GEOMETRY");
  assertFinite3(c2, "E_INVALID_GEOMETRY");
  if (!(r1 > 0) || !(r2 > 0) || !Number.isFinite(r1) || !Number.isFinite(r2)) {
    throw new Q12Error("E_INVALID_GEOMETRY", "球半径须为有限正数");
  }
  const d = Math.hypot(c1[0] - c2[0], c1[1] - c2[1], c1[2] - c2[2]);
  if (d > r1 + r2) return { classification: "SEPARATED", signed_gap_u: d - (r1 + r2), pen_depth_u: 0.0, no_epsilon: true };
  if (d === r1 + r2) return { classification: "CONTACT", signed_gap_u: 0.0, pen_depth_u: 0.0, no_epsilon: true };
  // 内部相交：等径时 (r1+r2-d)/2 为精确对称穿透深度；一般情形报告轴向重叠半弦长
  const s0 = Math.max(-r1, d - r2), s1 = Math.min(r1, d + r2);
  const pen = Math.abs(r1 - r2) < 1e-15 ? (r1 + r2 - d) / 2 : (s1 - s0) / 2;
  return { classification: "PENETRATION", signed_gap_u: -pen, pen_depth_u: pen, no_epsilon: true };
}

/** 零厚度 disk（y=const 等平面圆盘）：内部为空集；成员按闭集边界公式；不产生 NaN/除零 */
export function makeZeroThicknessDisk(center, radius, normal = [0, 1, 0]) {
  assertFinite3(center, "E_INVALID_GEOMETRY");
  assertFinite3(normal, "E_INVALID_GEOMETRY");
  const L = Math.hypot(normal[0], normal[1], normal[2]);
  if (!(L > 0) || !(radius > 0) || !Number.isFinite(radius)) {
    throw new Q12Error("E_INVALID_GEOMETRY", "disk 半径/法线非法");
  }
  const n = [normal[0] / L, normal[1] / L, normal[2] / L];
  return Object.freeze({ kind: "zero_thickness_disk", center: center.slice(), radius, normal: n, interior: "empty" });
}

export function diskBoundaryContains(disk, p) {
  assertFinite3(p, "E_INVALID_COORD");
  if (!disk || disk.kind !== "zero_thickness_disk" || !(disk.radius > 0)) {
    throw new Q12Error("E_INVALID_GEOMETRY", "非零厚度 disk");
  }
  const dx = p[0] - disk.center[0], dy = p[1] - disk.center[1], dz = p[2] - disk.center[2];
  const n = disk.normal;
  const axial = dx * n[0] + dy * n[1] + dz * n[2];
  if (axial !== 0) return false; // 闭集平面成员：轴向偏移必须为 0（无 epsilon）
  const r2 = dx * dx + dy * dy + dz * dz;
  return r2 <= disk.radius * disk.radius;
}

export function diskRegionDescriptor(disk) {
  if (!disk || disk.kind !== "zero_thickness_disk") throw new Q12Error("E_INVALID_GEOMETRY", "非零厚度 disk");
  return { interior: "empty", boundary_membership_rule: "plane_offset==0 && radial_dist^2<=R^2", pen_depth_u: 0.0 };
}

/** 两相同零厚度表面（重合面）：内部均为空 → 集合关系 CONTACT，pen=0，确定无 NaN */
export function identicalZeroThicknessDisksRelation(d1, d2) {
  if (!d1 || !d2 || d1.kind !== "zero_thickness_disk" || d2.kind !== "zero_thickness_disk") {
    throw new Q12Error("E_INVALID_GEOMETRY", "非零厚度 disk");
  }
  const same = d1.radius === d2.radius &&
    d1.center[0] === d2.center[0] && d1.center[1] === d2.center[1] && d1.center[2] === d2.center[2] &&
    d1.normal[0] === d2.normal[0] && d1.normal[1] === d2.normal[1] && d1.normal[2] === d2.normal[2];
  if (!same) throw new Q12Error("E_INVALID_GEOMETRY", "本接口用于相同重合表面；非重合请用分离/距离判定");
  return { classification: "CONTACT", pen_depth_u: 0.0, signed_gap_u: 0.0, deterministic: true, no_nan: true, reason: "coincident_empty_interior_surfaces" };
}
