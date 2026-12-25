/* ============================================================
 * 形态插件：abstract_humanoid（抽象人形） — 顶层 ID 03
 *
 * R2.1 / 实现任务单第一版：方案 A「修长、空灵、抽象、连续」的能量体人形。
 *   - 比例（可见轮廓口径）：W_head 0.250u（0.240–0.260）、W_shoulder 0.525–0.550u、
 *     R = W_shoulder / W_head = 2.10–2.20；头身比仅参考（约 4.5 头高）。
 *   - 头-颈-肩连续：头底 y 0.76 / 颈顶 y 0.79（重叠 0.03）；颈底 y 0.56 /
 *     颈根体量上缘 y 0.59（重叠 0.03）；颈根体量下缘 y 0.48 / 胸廓上缘 y 0.50
 *     （重叠 0.02）；肩帽/上臂/颈根体量重叠 ≥ 0.02。
 *   - 肩臂手能量体量链：三角肌帽 → 上臂（0.215,0.440 → 0.255,0.160，半径
 *     0.040→0.046→0.038 中段隆起）→ 肘 → 前臂（0.255,0.158 → 0.255,-0.080，
 *     0.044→0.048→0.034）→ 腕（0.255,-0.082,0.060）→ 掌（扁椭球 0.028/0.050/0.017，
 *     内旋 12°）→ 四指（各 2 段锥形胶囊 0.009→0.007，长 0.082/0.095/0.088/0.070，
 *     间隙 ≥ 0.006）→ 拇指对掌（2 段 0.010→0.008，长 0.060）；指尖冷光簇不计暖金。
 *   - 胸腹：轮廓壳 / 内部体积（参数起点 30%，可 24–38%，非硬性填充目标）/ 流丝 /
 *     暖金节点四层；负空间（胸骨中线暗缝、左右胸腔能量体量、锁骨下窝、腹部白线、
 *     腰窝）；不画肋骨骨架线。
 *   - 节点：8 主（头心/胸心/双肩/双肘/双腕）+ 2 辅助（左右胸腔能量体量）= 10；
 *     小核心 r 0.016–0.024 + 柔光晕 halo 0.35–0.62。
 *   - 腰胯：胯椭球 (0,-0.12,0) r(0.158,0.100,0.105) → 收束漏斗 y -0.08→-0.30
 *     半径 0.158→0.085（smoothstep 幂 0.85）→ 垂直瀑布起点 y -0.285（重叠 0.02），
 *     向下到 y -1.10 半径扩到 0.16–0.18，密度 (1-t)^1.6 衰减，速度 ~0.96 u/s。
 *   - 流丝：5 条 3D 曲线（左右臂线 + 左右脊柱线 + 颈头线），均穿过躯干内部深度；
 *     冷青为主，暖金仅极短光珠。
 *   - 档位：1 轮廓壳 / 2 结构 / 3 内部体积 / 4 暖金节点 / 5 流动 / 6 星海。
 *   - 动画：anim 模式 7（瀑布/手端下落）；内部体积/节点/轮廓不吃流场。
 *
 * 只返回纯数据；不接触 renderer / DOM / THREE（R1 / R7）。
 * ============================================================ */
import * as base from "./base.js";
const { clamp, smoothstep, fillSea } = base;

/* 档位（与引擎约定，插件只返回数值） */
const T_CONTOUR = 1;    // 轮廓壳：略大、清晰、稳定
const T_STRUCT = 2;     // 结构：身体主体
const T_INNER = 3;      // 内部体积：暗、小、稀疏，保留负空间
const T_NODE = 4;       // 能量节点（暖金）
const T_FLOW = 5;       // 流动：瀑布 / 手端短拖尾
const T_SEA = 6;        // 环境星海

/* 预算（占总数 n 的比例）：主体 55% / 瀑布 13% / 手端短拖尾 2.5% / 星海 29.5% */
const BODY_FRAC = 0.55;
const WATER_FRAC = 0.13;
const FLOW_FRAC = 0.025;

/* ============================================================ 确定性随机 */
function mulberry32(a) {
  return function () {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* ============================================================ 结构常量（R2.1 方案 A） */
const HEAD = { c: [0, 0.900, 0.010], rx: 0.1225, ry: 0.140, rz: 0.124 };
const NECK = { a: [0, 0.560, -0.004], b: [0, 0.790, -0.004], ra: 0.090, rb: 0.074 };
const CLAV = { a: [0.000, 0.575, 0.000], b: [0.232, 0.468, 0.004], ra: 0.058, rb: 0.060 };
const DELT = { c: [0.225, 0.452, 0.004], rx: 0.039, ry: 0.058, rz: 0.052 };
const TORSO = { y0: -0.300, y1: 0.500, depth: 0.62 };
const PELVIS = { c: [0, -0.120, 0.000], rx: 0.158, ry: 0.100, rz: 0.105 };
const CHEST = [0.000, 0.320, 0.105];

/* 左右对称肢体（x 取 s = ±1） */
const ARM = {
  shoulder: [0.215, 0.440, 0.006],
  elbow: [0.255, 0.160, 0.020],
  wrist: [0.255, -0.082, 0.060],
  palm: [0.252, -0.140, 0.068],
  rUpper: [0.040, 0.046, 0.038],     // 近端 → 肌腹 → 远端
  rFore: [0.044, 0.048, 0.034],
  palmR: [0.028, 0.050, 0.017],
  fingerRootY: -0.186,
  fingers: [
    { f: -1.5, len: 0.082, r0: 0.009, r1: 0.007 },  // 食指
    { f: -0.5, len: 0.095, r0: 0.009, r1: 0.007 },  // 中指
    { f: 0.5, len: 0.088, r0: 0.009, r1: 0.007 },   // 无名指
    { f: 1.5, len: 0.070, r0: 0.009, r1: 0.007 },   // 小指
  ],
  fingerSpreadRoot: 0.019,
  fingerSpreadTip: 0.038,
  thumb: {
    a: [0.222, -0.118, 0.072], b: [0.196, -0.150, 0.082], c: [0.186, -0.180, 0.088],
    ra: 0.010, rb: 0.008,
  },
};

/* 暖金节点：8 主（头心/胸心/双肩/双肘/双腕）+ 2 辅助（左右胸腔能量体量）= 10
   r = 小核心半径；halo = 外层柔光晕比例（叠在冷青壳层外，不挖空冷色） */
const JOINTS = [
  { id: "chest",    c: [0.000, 0.320, 0.105], r: 0.020, w: 0.14, halo: 0.62 }, // 胸心
  { id: "head",     c: [0.000, 0.900, 0.020], r: 0.018, w: 0.03, halo: 0.40 }, // 头心
  { id: "shoulderL", c: [-0.225, 0.452, 0.004], r: 0.020, w: 0.11, halo: 0.55 }, // 左肩
  { id: "shoulderR", c: [0.225, 0.452, 0.004], r: 0.020, w: 0.11, halo: 0.55 },  // 右肩
  { id: "elbowL",   c: [-0.255, 0.160, 0.020], r: 0.019, w: 0.09, halo: 0.58 }, // 左肘
  { id: "elbowR",   c: [0.255, 0.160, 0.020], r: 0.019, w: 0.09, halo: 0.58 },  // 右肘
  { id: "wristL",   c: [-0.255, -0.082, 0.060], r: 0.016, w: 0.075, halo: 0.48 }, // 左腕
  { id: "wristR",   c: [0.255, -0.082, 0.060], r: 0.016, w: 0.075, halo: 0.48 },  // 右腕
  { id: "chestLobeL", c: [-0.110, 0.340, 0.070], r: 0.016, w: 0.035, halo: 0.36 }, // 辅助：左胸腔能量体量
  { id: "chestLobeR", c: [0.110, 0.340, 0.070], r: 0.016, w: 0.035, halo: 0.36 },  // 辅助：右胸腔能量体量
];

/* 躯干半径剖面（单一连续回转面）：
   胸 0.224(y .34) → 上腹 0.170(y .18) → 腰 0.140(y .02) → 胯 0.158(y -.12)
   → 收束漏斗 0.085(y -.30)；胸廓顶 y .50 收到 0.196 承接颈根体量 */
function torsoR(y) {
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
    const t = smoothstep(-0.300, -0.12, y);       // 0 = 漏斗出口，1 = 胯
    r = 0.085 + (0.158 - 0.085) * Math.pow(t, 0.85);
  }
  return r;
}

/* 躯干顶缘（斜方肌斜坡）：颈根 0.500 → 肩端 0.425 */
function torsoTop(x) {
  return 0.500 - 0.075 * smoothstep(0.035, 0.260, Math.abs(x));
}

/* 负空间权重：胸骨中线暗缝 / 腹部白线 / 锁骨下窝 / 腰窝（不画肋骨骨架线） */
function negSpaceProb(x, y) {
  const ax = Math.abs(x);
  let p = 1.0;
  /* 胸骨中线暗缝：|x| < 0.018，y 0.24–0.46 */
  if (y > 0.23 && y < 0.47) {
    const g = 1 - smoothstep(0.008, 0.024, ax);
    const fy = smoothstep(0.23, 0.26, y) * (1 - smoothstep(0.44, 0.47, y));
    p *= 1 - 0.90 * g * fy;
  }
  /* 腹部白线：|x| < 0.015，y 0.06–0.22 */
  if (y > 0.05 && y < 0.23) {
    const g = 1 - smoothstep(0.006, 0.020, ax);
    const fy = smoothstep(0.05, 0.08, y) * (1 - smoothstep(0.20, 0.23, y));
    p *= 1 - 0.88 * g * fy;
  }
  /* 锁骨下窝：±0.10, 0.47 附近略凹 */
  const df = Math.hypot(ax - 0.100, y - 0.470);
  if (df < 0.050) p *= 0.30 + 0.70 * smoothstep(0.012, 0.050, df);
  /* 腰窝：±0.145, 0.045 附近留弧形负空间 */
  const dw = Math.hypot(ax - 0.145, y - 0.045);
  if (dw < 0.060) p *= 0.30 + 0.70 * smoothstep(0.018, 0.060, dw);
  return p;
}

/* 胸腔能量体量增密（左右叶中心 x ±0.11, y 0.34） */
function lobeBoost(x, y) {
  const d = (Math.abs(x) - 0.110) * (Math.abs(x) - 0.110) + (y - 0.340) * (y - 0.340);
  return 1.0 + 0.85 * Math.exp(-d / 0.012);
}

/* 粒子档位概率：轮廓 / 结构 / 内部 */
function pickTier(r, pContour, pInner) {
  const x = r();
  if (x < pContour) return T_CONTOUR;
  if (x < 1 - pInner) return T_STRUCT;
  return T_INNER;
}

/* 椭球壳采样：rim 概率把粒子压到左右轮廓（相机在 +z，轮廓在 z≈0 两侧） */
function ellipsoidShell(r, c, rx, ry, rz, rim, out) {
  let u = r() * 2 - 1;
  if (r() < 0.14) u = (r() < 0.5 ? 1 : -1) * (0.86 + 0.13 * r());
  const s = Math.sqrt(Math.max(0, 1 - u * u));
  let a;
  if (r() < rim) a = (r() < 0.5 ? 0 : Math.PI) + (r() - 0.5) * 0.72;
  else a = r() * Math.PI * 2;
  const k = 0.93 + r() * 0.07;
  out[0] = c[0] + s * Math.cos(a) * rx * k;
  out[1] = c[1] + u * ry * k;
  out[2] = c[2] + s * Math.sin(a) * rz * k;
  return out;
}

/* 椭球内部体积采样 */
function ellipsoidVolume(r, c, rx, ry, rz, out) {
  const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(Math.max(0, 1 - u * u));
  const rad = Math.pow(r(), 0.55) * 0.86;
  out[0] = c[0] + s * Math.cos(a) * rx * rad;
  out[1] = c[1] + u * ry * rad;
  out[2] = c[2] + s * Math.sin(a) * rz * rad;
  return out;
}

/* 胶囊轴坐标系 */
function capsuleBasis(A, B) {
  const dx = B[0] - A[0], dy = B[1] - A[1], dz = B[2] - A[2];
  const L = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6;
  const ax = dx / L, ay = dy / L, az = dz / L;
  let e1x = -ay, e1y = ax, e1z = 0;
  let el = Math.sqrt(e1x * e1x + e1y * e1y);
  if (el < 1e-4) { e1x = 1; e1y = 0; e1z = 0; el = 1; }
  e1x /= el; e1y /= el; e1z /= el;
  const e2x = ay * e1z - az * e1y;
  const e2y = az * e1x - ax * e1z;
  const e2z = ax * e1y - ay * e1x;
  return { dx, dy, dz, e1x, e1y, e1z, e2x, e2y, e2z };
}

/* 变径胶囊壳采样：半径沿轴按二次曲线 rA → rMid → rB（中段肌腹隆起、两端收细） */
function limbShell(r, A, B, rA, rMid, rB, rim, out) {
  const bs = capsuleBasis(A, B);
  const t = r();
  const rr = rA * (1 - t) * (1 - t) + 2 * rMid * t * (1 - t) + rB * t * t;
  const k = 0.93 + r() * 0.07;
  const rimEff = rim * (0.25 + 0.75 * smoothstep(0.04, 0.22, t));
  let phi;
  if (r() < rimEff) phi = (r() < 0.5 ? 0 : Math.PI) + (r() - 0.5) * 0.62;
  else phi = r() * Math.PI * 2;
  const cp = Math.cos(phi) * rr * k, sp = Math.sin(phi) * rr * k;
  out[0] = A[0] + bs.dx * t + bs.e1x * cp + bs.e2x * sp;
  out[1] = A[1] + bs.dy * t + bs.e1y * cp + bs.e2y * sp;
  out[2] = A[2] + bs.dz * t + bs.e1z * cp + bs.e2z * sp;
  return out;
}

/* 变径胶囊内部体积采样 */
function limbVolume(r, A, B, rA, rMid, rB, out) {
  const bs = capsuleBasis(A, B);
  const t = r();
  const rr = (rA * (1 - t) * (1 - t) + 2 * rMid * t * (1 - t) + rB * t * t) * 0.82 * Math.sqrt(r());
  const phi = r() * Math.PI * 2;
  const cp = Math.cos(phi) * rr, sp = Math.sin(phi) * rr;
  out[0] = A[0] + bs.dx * t + bs.e1x * cp + bs.e2x * sp;
  out[1] = A[1] + bs.dy * t + bs.e1y * cp + bs.e2y * sp;
  out[2] = A[2] + bs.dz * t + bs.e1z * cp + bs.e2z * sp;
  return out;
}

/* 锥形胶囊壳采样（手指/拇指段）：rA → rB */
function taperShell(r, A, B, rA, rB, rim, out) {
  const bs = capsuleBasis(A, B);
  if (r() < 0.06) {
    const end = r() < 0.5 ? 0 : 1;
    const cx = end ? B[0] : A[0], cy = end ? B[1] : A[1], cz = end ? B[2] : A[2];
    const rad = end ? rB : rA;
    const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    const kk = 0.92 + r() * 0.08;
    out[0] = cx + s * Math.cos(a) * rad * kk;
    out[1] = cy + u * rad * kk;
    out[2] = cz + s * Math.sin(a) * rad * kk;
    return out;
  }
  const t = r();
  const rr = rA + (rB - rA) * t;
  const k = 0.93 + r() * 0.07;
  let phi;
  if (r() < rim) phi = (r() < 0.5 ? 0 : Math.PI) + (r() - 0.5) * 0.62;
  else phi = r() * Math.PI * 2;
  const cp = Math.cos(phi) * rr * k, sp = Math.sin(phi) * rr * k;
  out[0] = A[0] + bs.dx * t + bs.e1x * cp + bs.e2x * sp;
  out[1] = A[1] + bs.dy * t + bs.e1y * cp + bs.e2y * sp;
  out[2] = A[2] + bs.dz * t + bs.e1z * cp + bs.e2z * sp;
  return out;
}

/* 绕 y 轴旋转（掌心内旋 12°） */
function rotY(x, z, ang) {
  const c = Math.cos(ang), s = Math.sin(ang);
  return [x * c + z * s, -x * s + z * c];
}

/* Catmull-Rom 样条 */
function spline(ctrl, per) {
  const pts = [];
  const n = ctrl.length;
  const P = (i) => ctrl[Math.max(0, Math.min(n - 1, i))];
  for (let i = 0; i < n - 1; i++) {
    const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    for (let k = 0; k < per; k++) {
      const t = k / per, t2 = t * t, t3 = t2 * t;
      const q = [0, 0, 0];
      for (let c = 0; c < 3; c++) {
        q[c] = 0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t +
          (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 +
          (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3);
      }
      pts.push(q);
    }
  }
  pts.push(ctrl[n - 1].slice());
  return pts;
}

/* ============================================================ 内部流丝（5 条 3D 曲线）
   每条都穿过躯干内部深度范围（|z| ≤ 0.5 × 局部半厚）≥ 30% 长度：
   左右臂线先在胸腔内部走一段再出肩入臂；左右脊柱线沿躯干内部下行到漏斗；
   颈头线从胸心经颈到头部。 */
function filamentCurves() {
  const P = (x, y, z) => [x, y, z];
  /* 左臂线：胸心 → 左胸腔内部 → 左肩 → 上臂 → 肘 → 前臂 → 腕 → 掌 */
  const armL = spline([
    P(0.000, 0.300, 0.000), P(-0.055, 0.340, 0.012), P(-0.105, 0.285, -0.012),
    P(-0.150, 0.375, 0.010), P(-0.205, 0.440, 0.020), P(-0.240, 0.420, 0.020),
    P(-0.236, 0.330, 0.020), P(-0.250, 0.235, 0.020), P(-0.258, 0.155, 0.022),
    P(-0.256, 0.060, 0.040), P(-0.255, -0.030, 0.054), P(-0.255, -0.085, 0.060),
    P(-0.252, -0.145, 0.068), P(-0.250, -0.230, 0.072),
  ], 3);
  const armR = armL.map((p) => [-p[0], p[1], p[2]]);
  /* 左脊柱线：胸腔内部 → 上腹 → 腰 → 胯 → 漏斗 */
  const spineL = spline([
    P(-0.010, 0.310, 0.000), P(-0.050, 0.235, 0.008), P(-0.060, 0.150, 0.004),
    P(-0.048, 0.060, 0.000), P(-0.058, -0.030, 0.000), P(-0.064, -0.112, 0.000),
    P(-0.046, -0.196, 0.000), P(-0.022, -0.262, 0.000), P(-0.004, -0.330, 0.000),
  ], 3);
  /* 右脊柱线：错相位 S 股 */
  const spineR = spline([
    P(0.012, 0.306, -0.006), P(0.052, 0.250, 0.002), P(0.050, 0.168, 0.006),
    P(0.060, 0.074, 0.000), P(0.050, -0.012, -0.004), P(0.060, -0.090, 0.000),
    P(0.048, -0.158, 0.000), P(0.028, -0.214, 0.000),
  ], 3);
  /* 颈头线：胸心 → 胸骨后 → 颈 → 头心 */
  const neck = spline([
    P(0.000, 0.310, 0.000), P(0.008, 0.395, 0.004), P(0.006, 0.490, 0.000),
    P(-0.004, 0.580, -0.004), P(0.004, 0.680, -0.002), P(-0.002, 0.780, 0.006),
    P(0.000, 0.900, 0.020),
  ], 3);
  return [
    { pts: armL, warm: 0.08, flow: 2.2, op: 0.74 },
    { pts: armR, warm: 0.08, flow: 2.2, op: 0.74 },
    { pts: spineL, warm: 0.68, flow: 1.9, op: 0.80 },
    { pts: spineR, warm: 0.68, flow: 1.9, op: 0.80 },
    { pts: neck, warm: 0.42, flow: 2.0, op: 0.62 },
  ];
}

/* ============================================================ 人形生成 */
function buildHumanoid(n, gold, seed) {
  const r = mulberry32(((seed == null ? 1 : seed) * 2654435761) ^ 0x5bd1e995);
  const pos = new Float32Array(n * 3);
  const role = new Float32Array(n);
  const warm = new Float32Array(n);
  const tier = new Float32Array(n);
  const anim = new Float32Array(n * 4);
  const aux = new Float32Array(n * 3);
  const tmp = [0, 0, 0];

  const nBody = Math.round(n * BODY_FRAC);
  const nWater = Math.round(n * WATER_FRAC);
  const nFlow = Math.round(n * FLOW_FRAC);
  const SEA_START = nBody + nWater + nFlow;
  const curves = filamentCurves();

  let i = 0;
  const put = (x, y, z, rl, tr, wm, ax, ay, az, aw) => {
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
    role[i] = rl; tier[i] = tr; warm[i] = wm || 0;
    if (ax != null) { anim[i * 4] = ax; anim[i * 4 + 1] = ay || 0; anim[i * 4 + 2] = az || 0; anim[i * 4 + 3] = aw || 0; }
    i++;
  };

  /* 手指/拇指几何（供手部采样复用） */
  function fingerSegs(s, fd, out) {
    const x0 = ARM.palm[0] + fd.f * ARM.fingerSpreadRoot;
    const x1 = ARM.palm[0] + fd.f * ARM.fingerSpreadTip;
    const y0 = ARM.fingerRootY;
    const y1 = y0 - fd.len;
    const z0 = ARM.palm[2] + 0.002;
    const z1 = ARM.palm[2] + 0.008;
    const xm = (x0 + x1) * 0.5 + fd.f * 0.001;
    const ym = y0 + (y1 - y0) * 0.46;
    const zm = z0 + 0.006;
    out[0] = [s * x0, y0, z0];
    out[1] = [s * xm, ym, zm];
    out[2] = [s * x1, y1, z1];
    return out;
  }

  /* ---------- 1. 人形主体：分段、按权重分配（权重自动归一） ---------- */
  const PARTS = [
    /* 头：椭球 + 下颌收窄 18–22%；不画五官；头心节点另由暖金分配 */
    { w: 0.090, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        ellipsoidShell(r, HEAD.c, HEAD.rx, HEAD.ry, HEAD.rz, 0.46, tmp);
        const jy = (tmp[1] - HEAD.c[1]) / HEAD.ry;
        const jaw = 0.80 + 0.20 * smoothstep(-1, 0.25, jy);
        put(tmp[0] * jaw, tmp[1], tmp[2] * jaw, 0.10, pickTier(r, 0.52, 0.08));
      }
    } },
    /* 颈：梯形柱 顶 r 0.074 → 底 r 0.090；顶 y 0.79 嵌头底 0.76，底 y 0.56 嵌颈根体量 */
    { w: 0.040, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        limbShell(r, NECK.a, NECK.b, NECK.ra, (NECK.ra + NECK.rb) * 0.5, NECK.rb, 0.42, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.11, pickTier(r, 0.42, 0.08));
      }
    } },
    /* 颈根体量（斜方肌/锁骨斜坡）：颈根 (0,0.575) → 肩峰 (±0.232,0.468)，半径 0.058→0.060 */
    { w: 0.055, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        const A = [s * CLAV.a[0], CLAV.a[1], CLAV.a[2]];
        const B = [s * CLAV.b[0], CLAV.b[1], CLAV.b[2]];
        limbShell(r, A, B, CLAV.ra, (CLAV.ra + CLAV.rb) * 0.5, CLAV.rb, 0.38, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.12, pickTier(r, 0.38, 0.08));
      }
    } },
    /* 三角肌帽：中心 (±0.228,0.452,0.004) r(0.040,0.058,0.052) → 外缘 ~±0.270 */
    { w: 0.060, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        ellipsoidShell(r, [s * DELT.c[0], DELT.c[1], DELT.c[2]], DELT.rx, DELT.ry, DELT.rz, 0.42, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.13, pickTier(r, 0.44, 0.07));
      }
    } },
    /* 躯干轮廓壳：胸廓 → 上腹 → 腰 → 胯 → 收束漏斗；含负空间调制 */
    { w: 0.180, fn: (cnt) => {
      let done = 0, guard = 0;
      while (done < cnt && guard++ < cnt * 60) {
        const y = TORSO.y0 + r() * (TORSO.y1 - TORSO.y0);
        const ry = torsoR(y);
        if (r() > ry / 0.24) continue;               // 按周长做面积加权
        let a;
        const rimP = 0.42 * (1.0 - 0.45 * smoothstep(0.36, 0.50, y))
                         * (0.55 + 0.45 * smoothstep(TORSO.y0, TORSO.y0 + 0.075, y));
        if (r() < rimP) a = (r() < 0.5 ? 0 : Math.PI) + (r() - 0.5) * 0.70;
        else a = r() * Math.PI * 2;
        const k = 0.93 + r() * 0.07;
        const x = Math.cos(a) * ry * k;
        const z = Math.sin(a) * ry * TORSO.depth * k;
        if (y > torsoTop(x)) continue;
        if (r() > negSpaceProb(x, y)) continue;      // 负空间：中线暗缝 / 锁骨下窝 / 腰窝
        const rl = 0.10 + 0.12 * clamp((0.50 - y) / 0.80, 0, 1);
        put(x, y, z, rl, pickTier(r, 0.36, 0.06));
        done++;
      }
    } },
    /* 躯干内部体积：胸廓/上腹/腰胯/漏斗；密度按胸腔能量体量 + 负空间调制（CV ≥ 0.30） */
    { w: 0.170, fn: (cnt) => {
      let done = 0, guard = 0;
      while (done < cnt && guard++ < cnt * 80) {
        const y = -0.285 + r() * (0.470 + 0.285);
        const ry = torsoR(y);
        if (r() > (ry * ry) / (0.224 * 0.224)) continue;
        const a = r() * Math.PI * 2;
        const rad = Math.pow(r(), 0.55) * 0.86;
        const x = Math.cos(a) * ry * rad;
        const z = Math.sin(a) * ry * TORSO.depth * rad;
        if (y > torsoTop(x)) continue;
        const wgt = negSpaceProb(x, y) * lobeBoost(x, y);
        if (r() > wgt * 0.72) continue;
        const rl = 0.11 + 0.10 * clamp((0.50 - y) / 0.80, 0, 1);
        put(x, y, z, rl, r() < 0.88 ? T_INNER : T_STRUCT);
        done++;
      }
    } },
    /* 上臂壳（肩 0.215,0.440 → 肘 0.255,0.160；半径 0.040→0.046→0.038 中段肌腹） */
    { w: 0.065, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        const A = [s * ARM.shoulder[0], ARM.shoulder[1], ARM.shoulder[2]];
        const B = [s * ARM.elbow[0], ARM.elbow[1], ARM.elbow[2]];
        limbShell(r, A, B, ARM.rUpper[0], ARM.rUpper[1], ARM.rUpper[2], 0.46, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.13, pickTier(r, 0.42, 0.06));
      }
    } },
    { w: 0.030, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        const A = [s * ARM.shoulder[0], ARM.shoulder[1], ARM.shoulder[2]];
        const B = [s * ARM.elbow[0], ARM.elbow[1], ARM.elbow[2]];
        limbVolume(r, A, B, ARM.rUpper[0], ARM.rUpper[1], ARM.rUpper[2], tmp);
        put(tmp[0], tmp[1], tmp[2], 0.15, r() < 0.88 ? T_INNER : T_STRUCT);
      }
    } },
    /* 肘短椭球 */
    { w: 0.020, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        ellipsoidShell(r, [s * ARM.elbow[0], ARM.elbow[1], ARM.elbow[2]], 0.044, 0.042, 0.042, 0.40, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.15, pickTier(r, 0.44, 0.08));
      }
    } },
    /* 前臂壳（肘 0.255,0.158 → 腕 0.255,-0.080；半径 0.044→0.048→0.034） */
    { w: 0.055, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        const A = [s * ARM.elbow[0], ARM.elbow[1], ARM.elbow[2]];
        const B = [s * ARM.wrist[0], ARM.wrist[1], ARM.wrist[2]];
        limbShell(r, A, B, ARM.rFore[0], ARM.rFore[1], ARM.rFore[2], 0.46, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.18, pickTier(r, 0.42, 0.06));
      }
    } },
    { w: 0.025, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        const A = [s * ARM.elbow[0], ARM.elbow[1], ARM.elbow[2]];
        const B = [s * ARM.wrist[0], ARM.wrist[1], ARM.wrist[2]];
        limbVolume(r, A, B, ARM.rFore[0], ARM.rFore[1], ARM.rFore[2], tmp);
        put(tmp[0], tmp[1], tmp[2], 0.20, r() < 0.88 ? T_INNER : T_STRUCT);
      }
    } },
    /* 腕短椭球 */
    { w: 0.016, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        ellipsoidShell(r, [s * ARM.wrist[0], ARM.wrist[1], ARM.wrist[2]], 0.034, 0.030, 0.032, 0.38, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.20, pickTier(r, 0.44, 0.08));
      }
    } },
    /* 手：掌扁椭球（内旋 12°）+ 掌内体积 + 四指 2 段 + 拇指 2 段 + 指尖冷光簇 */
    { w: 0.130, fn: (cnt) => {
      const segs = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
      const th = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
      for (let k = 0; k < cnt; k++) {
        const s = r() < 0.5 ? -1 : 1;
        const roll = r();
        if (roll < 0.20) {
          /* 掌壳：扁椭球 rx 0.028（掌宽） ry 0.050（掌长） rz 0.017（掌厚），内旋 12° */
          ellipsoidShell(r, [0, 0, 0], ARM.palmR[0], ARM.palmR[1], ARM.palmR[2], 0.34, tmp);
          const q = rotY(tmp[0], tmp[2], -s * 0.21);
          put(s * ARM.palm[0] + q[0], ARM.palm[1] + tmp[1], ARM.palm[2] + q[1], 0.22, pickTier(r, 0.34, 0.10));
        } else if (roll < 0.30) {
          ellipsoidVolume(r, [0, 0, 0], ARM.palmR[0], ARM.palmR[1], ARM.palmR[2], tmp);
          const q = rotY(tmp[0], tmp[2], -s * 0.21);
          put(s * ARM.palm[0] + q[0], ARM.palm[1] + tmp[1], ARM.palm[2] + q[1], 0.22, r() < 0.90 ? T_INNER : T_STRUCT);
        } else if (roll < 0.87) {
          /* 四指：各 2 段锥形胶囊（根 0.009 → 尖 0.007），扇形外张，间隙 ≥ 0.006 */
          const fd = ARM.fingers[k % 4];
          fingerSegs(s, fd, segs);
          const seg = r() < 0.52 ? 0 : 1;
          const A = segs[seg], B = segs[seg + 1];
          const rA = seg === 0 ? fd.r0 : (fd.r0 + fd.r1) * 0.5;
          const rB = seg === 0 ? (fd.r0 + fd.r1) * 0.5 : fd.r1;
          taperShell(r, A, B, rA, rB, 0.58, tmp);
          put(tmp[0], tmp[1], tmp[2], 0.23, pickTier(r, 0.64, 0.03));
        } else if (roll < 0.93) {
          /* 指尖冷光簇（冷青，不计暖金节点）：r 0.010–0.012 */
          const fd = ARM.fingers[k % 4];
          fingerSegs(s, fd, segs);
          const tip = segs[2];
          const g1 = (r() + r() + r() - 1.5) / 1.5;
          const g2 = (r() + r() + r() - 1.5) / 1.5;
          const g3 = (r() + r() + r() - 1.5) / 1.5;
          put(tip[0] + g1 * 0.011, tip[1] - 0.002 + g2 * 0.010, tip[2] + 0.002 + g3 * 0.009,
              0.23, r() < 0.55 ? T_CONTOUR : T_STRUCT);
        } else {
          /* 拇指：2 段锥形胶囊，对掌位 */
          const T = ARM.thumb;
          const seg = r() < 0.52 ? 0 : 1;
          const A = seg === 0 ? [s * T.a[0], T.a[1], T.a[2]] : [s * T.b[0], T.b[1], T.b[2]];
          const B = seg === 0 ? [s * T.b[0], T.b[1], T.b[2]] : [s * T.c[0], T.c[1], T.c[2]];
          taperShell(r, A, B, seg === 0 ? T.ra : (T.ra + T.rb) * 0.5, seg === 0 ? (T.ra + T.rb) * 0.5 : T.rb, 0.50, tmp);
          put(tmp[0], tmp[1], tmp[2], 0.22, pickTier(r, 0.52, 0.05));
        }
      }
    } },
    /* 胯/漏斗内部体积 */
    { w: 0.024, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        ellipsoidVolume(r, PELVIS.c, PELVIS.rx, PELVIS.ry, PELVIS.rz, tmp);
        put(tmp[0], tmp[1], tmp[2], 0.22, r() < 0.86 ? T_INNER : T_STRUCT);
      }
    } },
    /* 脉络光珠：沿 5 条流丝撒少量暖金微光（权重 0.08–0.13，不成黄斑） */
    { w: 0.015, fn: (cnt) => {
      for (let k = 0; k < cnt; k++) {
        const L = curves[Math.floor(r() * curves.length)];
        const pts = L.pts;
        const u = r() * (pts.length - 1);
        const j = Math.floor(u), f = u - j;
        const a = pts[j], b = pts[Math.min(pts.length - 1, j + 1)];
        const gx = (r() + r() - 1) * 0.008, gy = (r() + r() - 1) * 0.008, gz = (r() + r() - 1) * 0.008;
        put(a[0] + (b[0] - a[0]) * f + gx, a[1] + (b[1] - a[1]) * f + gy, a[2] + (b[2] - a[2]) * f + gz,
            0.14, r() < 0.40 ? T_CONTOUR : T_STRUCT, 0.10 + 0.06 * r());
      }
    } },
  ];

  /* 归一化权重并分配 nBody */
  let wsum = 0;
  for (const p of PARTS) wsum += p.w;
  let used = 0, acc = 0;
  for (let p = 0; p < PARTS.length; p++) {
    acc += PARTS[p].w / wsum;
    const end = p === PARTS.length - 1 ? nBody : Math.round(acc * nBody);
    const cnt = Math.max(0, end - used);
    PARTS[p].fn(cnt);
    used = end;
  }
  while (i < nBody) put(0, 0.30, 0, 0.12, T_STRUCT);

  /* ---------- 2. 下半身垂直粒子瀑布（漏斗出口 y -0.285 → y -1.10，上密下疏，速度 ~0.96 u/s） ---------- */
  for (let k = 0; k < nWater; k++, i++) {
    const f = Math.pow(r(), 1.6);                     // 密度 (1-t)^1.6 → 上密下疏
    const y = -0.285 - f * 0.815;                     // -0.285 → -1.10
    const rad = 0.085 + (0.170 - 0.085) * f;          // 顶端 0.085 → 底 0.16–0.18
    const g1 = (r() + r() + r() - 1.5) / 1.5;
    const g2 = (r() + r() + r() - 1.5) / 1.5;
    let x = g1 * rad;
    const maxX = 0.20;
    if (x > maxX) x = maxX + (x - maxX) * 0.15;
    else if (x < -maxX) x = -maxX + (x + maxX) * 0.15;
    const z = g2 * (0.040 + 0.075 * f) + 0.004;
    x += Math.sin(y * 5.2 + g2 * 2.4) * 0.006 * f;
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
    role[i] = 0.55 + 0.40 * f;
    tier[i] = r() < 0.58 ? T_FLOW : T_STRUCT;
    warm[i] = 0;
    anim[i * 4] = r();                                // 下落相位（VS 模式 7）
    anim[i * 4 + 1] = 0.815;                          // 下落跨度
    anim[i * 4 + 2] = -0.285;                         // 顶端 y
  }

  /* ---------- 3. 手端短能量流（从指尖向下短促散开，不遮指形） ---------- */
  for (let k = 0; k < nFlow; k++, i++) {
    const s = (k & 1) ? 1 : -1;
    const f = Math.pow(r(), 1.45);
    const y = -0.276 - f * 0.095;
    const x = s * (ARM.palm[0] + 0.006 * f) + (r() - 0.5) * (0.020 + 0.030 * f);
    const z = ARM.palm[2] + 0.008 + 0.006 * f + (r() - 0.5) * (0.010 + 0.030 * f);
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
    role[i] = 0.60 + 0.36 * f;
    tier[i] = r() < 0.58 ? T_FLOW : T_STRUCT;
    warm[i] = 0;
    anim[i * 4] = r();
    anim[i * 4 + 1] = 0.095;                          // 手端短流跨度
    anim[i * 4 + 2] = -0.276;
  }

  /* ---------- 4. 环境星海 ---------- */
  fillSea(pos, SEA_START, n);
  for (let k = SEA_START; k < n; k++) { role[k] = 0.05; tier[k] = T_SEA; warm[k] = 0; }

  /* ---------- 5. 暖金能量节点（8 主 + 2 辅助；小核心 + 外层柔晕；不挖空冷色壳层） ---------- */
  let jw = 0;
  for (const J of JOINTS) jw += J.w;
  for (let g = 0; g < gold.length; g++) {
    const idx = gold[g];
    let pick = r() * jw, J = JOINTS[0];
    for (const Jc of JOINTS) { pick -= Jc.w; if (pick <= 0) { J = Jc; break; } }
    let px, py, pz;
    if (r() < J.halo) {
      const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      const rad = J.r * (1.20 + 1.00 * r());
      px = J.c[0] + s * Math.cos(a) * rad;
      py = J.c[1] + u * rad * 0.95;
      pz = J.c[2] + s * Math.sin(a) * rad;
    } else {
      const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      const rad = Math.pow(r(), 0.62) * J.r * 0.90;
      px = J.c[0] + s * Math.cos(a) * rad;
      py = J.c[1] + u * rad;
      pz = J.c[2] + s * Math.sin(a) * rad;
    }
    pos[idx * 3] = px; pos[idx * 3 + 1] = py; pos[idx * 3 + 2] = pz;
    role[idx] = 0.12;
    tier[idx] = T_NODE;
    warm[idx] = 0;
  }

  return { pos, role, tier, warm, anim, aux };
}

/* ============================================================ L2 内部能量脉络（纯数据） */
function filamentLines() {
  return filamentCurves();
}

/* ============================================================ 测量辅助数据（纯数据） */
function measureProfile() {
  return {
    headBand: [0.76, 1.04],
    shoulderBand: [0.38, 0.55],
    shoulderMaxAbsX: 0.275,
    chestBand: [0.24, 0.42],
    chestXLimit: 0.20,
    torsoY: [-0.30, 0.50],
    torsoR,
    depthK: TORSO.depth,
    nodes: JOINTS.map((J) => ({ id: J.id, c: J.c.slice(), r: J.r, halo: J.halo })),
    mainNodeCount: 8,
    auxNodeCount: 2,
    filaments: filamentCurves(),
  };
}

/* ============================================================ 插件对象 */
const DEFAULT_RECIPE = { arc: 0.42, swirl: 0.26, noise: 0.07, ySpread: 0.10, trail: 0.62, duration: 0.42, stagger: 0.45 };

export const abstract_humanoid = {
  id: "abstract_humanoid",
  name: "抽象人形",
  variants: null,
  generate(count, seed, gold) { return buildHumanoid(count, gold || [], seed); },
  generateTargets(count, seed) { return buildHumanoid(count, [], seed).pos; },
  resolveVariant() { return null; },
  getMotionProfile() {
    /* calm=1 / flowGate=1 / goldK=0.40：稳态人形专用（引擎读；别的形态不设） */
    return {
      body: 1, core: 0, drift: 0.03, flow: 0.95, gain: 0.95,
      ripple: 0, spin: 0.0, breath: 0.35,
      calm: 1, flowGate: 1, goldK: 0.40,
      anim: 7,
    };
  },
  getFieldProfile() {
    return { gravity: 0.30, swirl: 0.40, turbulence: 0.95, beatLift: 0.18, focal: [0, 0.90, 0] };
  },
  getVisualLayers() {
    return [
      { layer: "L2", kind: "neural_filaments", params: { lines: filamentCurves(), width: 1.0, flow: 2.2 } },
    ];
  },
  getMeasureProfile() { return measureProfile(); },
  getTransitionRecipe() { return Object.assign({}, DEFAULT_RECIPE); },
};
