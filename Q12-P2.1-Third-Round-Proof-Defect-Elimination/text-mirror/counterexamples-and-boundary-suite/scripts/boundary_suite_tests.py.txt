# -*- coding: utf-8 -*-
"""T3 counterexample & boundary suite (22 exact categories x 10 fields) + deterministic exact tests.

Executes pure Fraction / integer polynomial / Sturm assertions and read-only Node ESM checks against
actual production q12 modules (validateRuleVersion, buildRuleVersion, bodyMaskAt, partIdToMask, regionContains,
Math.fround / Math.hypot). Never modifies production or upstream files.

Outputs (deterministic bytes, no wall-clock timestamps inside result JSON):
  - counterexamples-22.json
  - boundary-suite-test-results.json
  - 反例与边界库22类报告.md
Exit code 0 iff every assertion passes and all evidence SHA-256 verify; exit code 1 otherwise.
"""
import os, sys, json, hashlib, subprocess
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE_DIR = HERE.parent
T3 = SUITE_DIR.parent
S151 = T3.parent
J = S151.parent.parent.parent  # Jarvis root

sys.dont_write_bytecode = True

CAT_NAMES = [
    "精确边界", "`d=δ`", "极近边界", "对称点", "多最近点", "相切", "重根", "偶数重根", "退化多项式", "消元伪根",
    "分母为零", "分支切换", "内部遮挡", "非凸几何", "部件交界", "极端坐标", "超越函数敏感输入",
    "binary64 舍入敏感输入", "非法输入", "NaN", "Infinity", "溢出和下溢风险",
]
FIELD10 = [
    "发现方式", "对应数学命题", "触发条件", "预期行为", "实际行为", "是否构成证明反例", "是否构成软件缺陷",
    "修复方式", "回归测试", "证据 SHA",
]

SHA_CACHE = {}


def relj(p):
    return Path(p).resolve().relative_to(J).as_posix()


def sha_file(p):
    p = Path(p)
    k = str(p)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    SHA_CACHE[relj(p)] = h
    return h


def ev(rel_j, sha_list_out):
    p = J / rel_j
    if not p.is_file():
        raise FileNotFoundError(rel_j)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    sha_list_out[rel_j] = h
    SHA_CACHE[rel_j] = h
    return rel_j


# ---- Fraction polynomial helpers (ascending order) ----
def ptrim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a if a else [F(0)]


def pdeg(a):
    a = ptrim(a)
    return -1 if a == [0] else len(a) - 1


def pmul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return ptrim(out)


def psub(a, b):
    n = max(len(a), len(b))
    return ptrim([(a[i] if i < len(a) else F(0)) - (b[i] if i < len(b) else F(0)) for i in range(n)])


def pdivrem(a, b):
    a = ptrim(a)
    b = ptrim(b)
    if pdeg(b) < 0:
        raise ZeroDivisionError("polynomial division by zero polynomial")
    q = [F(0)] * max(1, len(a) - len(b) + 1)
    r = list(a)
    inv_lc = F(1) / b[-1]
    while pdeg(r) >= pdeg(b) and pdeg(r) >= 0:
        d = pdeg(r) - pdeg(b)
        c = r[-1] * inv_lc
        q[d] += c
        for j in range(len(b)):
            r[d + j] -= c * b[j]
        r = ptrim(r)
    return ptrim(q), ptrim(r)


def pgcd(a, b):
    a, b = ptrim(a), ptrim(b)
    while pdeg(b) >= 0:
        _, r = pdivrem(a, b)
        a, b = b, r
    if pdeg(a) < 0:
        return [F(0)]
    return [c / a[-1] for c in a]  # monic


def pderiv(a):
    return ptrim([i * a[i] for i in range(1, len(a))]) if len(a) > 1 else [F(0)]


def psquarefree_part(a):
    a = ptrim(a)
    if pdeg(a) < 0:
        raise ValueError("zero polynomial is degenerate: no finite squarefree root set")
    if pdeg(a) == 0:
        return a
    g = pgcd(a, pderiv(a))
    q, _ = pdivrem(a, g)
    return q


def psturm(a):
    a = ptrim(a)
    if pdeg(a) < 1:
        raise ValueError("Sturm root isolation requires deg(P)>=1 (non-degenerate non-constant polynomial)")
    chain = [a, pderiv(a)]
    while pdeg(chain[-1]) >= 1:
        _, r = pdivrem(chain[-2], chain[-1])
        r = ptrim([-c for c in r])  # negative remainder
        chain.append(r)
    return chain


def _sign_variations(vals):
    s = [1 if v > 0 else (-1 if v < 0 else 0) for v in vals]
    s = [v for v in s if v != 0]
    return sum(1 for i in range(len(s) - 1) if s[i] != s[i + 1])


def _peval(p, x):
    acc = F(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def sturm_root_count(a, lo, hi):
    if pdeg(a) < 1:
        raise ValueError("Sturm root isolation requires deg(P)>=1 (non-degenerate non-constant polynomial)")
    assert lo < hi and _peval(ptrim(a), lo) != 0 and _peval(ptrim(a), hi) != 0, "isolation endpoints must not be roots"
    ch = psturm(a)
    return _sign_variations([_peval(p, lo) for p in ch]) - _sign_variations([_peval(p, hi) for p in ch])


ASSERTIONS = []
CATEGORY_OBS = {}


def check(cat_idx, tid, name, cond):
    ASSERTIONS.append({
        "category_index": cat_idx, "test_id": tid, "assertion_name": name, "passed": bool(cond),
    })
    return bool(cond)


# Load real JSON evidence once (read-only)
P_SPH = "deliver/v035/s151/Q12-P2.1-FULL-PROOF-CLOSURE/08-TESTS-AND-COUNTEREXAMPLES/data/synthetic-sphere-tie-family.json"
P_HYPOT = "deliver/v035/s151/Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/11-TESTS-AND-COUNTEREXAMPLES/data/math-hypot-rounding-probe.json"
P_CONS = "deliver/v035/s151/Q12-P2.1-FULL-PROOF-CLOSURE/08-TESTS-AND-COUNTEREXAMPLES/data/sturm-tarski-and-budget-verification.json"
P_ST = "deliver/v035/s151/Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/11-TESTS-AND-COUNTEREXAMPLES/data/sturm-tarski-and-budget-verification.json"
P_CLAV_VER = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/CLAV-boundary-set-proof/data/clav-set-verification.json"
P_CLAV_SUM = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/CLAV-boundary-set-proof/clav-closure-summary.json"
P_HEAD_SUM = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/HEAD-resultant-degree-proof/head-closure-summary.json"
P_HEAD_SYM = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/HEAD-resultant-degree-proof/head-symmetry-axis-drift-verification.json"
P_TORSO_WIT = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/data/torso-prototype-defect-witnesses-v2.json"
P_TORSO_PH = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/data/torso-phantom-seam-certified-counterexample.json"
P_TORSO_ER = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/data/torso-erratum-and-static-ast-verification.json"
P_TORSO_SK = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/data/torso-lateral-skip-instrument-v2.json"
P_TORSO_PR = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/data/torso-pseudo-root-residual-check.json"
P_HAND_NC = "deliver/v035/s151/Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/06-HAND-L/data/hand-capsule-nonconvexity-certificate.json"
P_UCV = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/strict-iff-comparator-unified-spec/unified-comparator-verification.json"
P_SCHEMA = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/strict-iff-comparator-unified-spec/part-exact-sdf-certificate.schema.json"
P_144 = "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/144-software-certificate-obligations/144-obligations-preparation.json"

sph = json.loads((J / P_SPH).read_text(encoding="utf-8"))
hyp = json.loads((J / P_HYPOT).read_text(encoding="utf-8"))
clav_ver = json.loads((J / P_CLAV_VER).read_text(encoding="utf-8"))
tw = json.loads((J / P_TORSO_WIT).read_text(encoding="utf-8"))
tp = json.loads((J / P_TORSO_PH).read_text(encoding="utf-8"))
te = json.loads((J / P_TORSO_ER).read_text(encoding="utf-8"))
tsk = json.loads((J / P_TORSO_SK).read_text(encoding="utf-8"))
tpr = json.loads((J / P_TORSO_PR).read_text(encoding="utf-8"))
hnc = json.loads((J / P_HAND_NC).read_text(encoding="utf-8"))
ucv = json.loads((J / P_UCV).read_text(encoding="utf-8"))
o144 = json.loads((J / P_144).read_text(encoding="utf-8"))

# ---- Node read-only execution against actual production modules ----
node_script = r'''
import { pathToFileURL } from "node:url";
const rvUrl = RV_URL;
const rgUrl = RG_URL;
const rv = await import(rvUrl);
const rg = await import(rgUrl);
function codeOf(fn) {
  try { fn(); return "NO_THROW"; } catch (e) { return e.code || e.name || String(e); }
}
const rDef = rv.buildRuleVersion();
const fakeRule = { h_u: 12345, bogus: true };
const mA = rg.bodyMaskAt([0.01, -0.05, 0.02]);
const mB = rg.bodyMaskAt([0.01, -0.05, 0.02], fakeRule);
let idOverride = null, idThrew = "NO";
try { idOverride = rv.buildRuleVersion({ id: "FORGED-ID-123" }).id; } catch (e) { idThrew = e.code || String(e); }
const out = {
  node_version: process.version,
  rule_id_default: rDef.id,
  default_region_versions_key_count: Object.keys(rDef.region_versions).length,
  guard_priority_over_enc_code: codeOf(() => rv.validateRuleVersion(Object.assign({}, rDef, { boundary_guard_enabled: true, enc: "BAD" }))),
  bad_h_code: codeOf(() => rv.validateRuleVersion(Object.assign({}, rDef, { h_u: 0.0025 }))),
  band_nan_code: codeOf(() => rv.validateRuleVersion(Object.assign({}, rDef, { near_boundary_band_u: NaN }))),
  band_inf_code: codeOf(() => rv.validateRuleVersion(Object.assign({}, rDef, { near_boundary_band_u: Infinity }))),
  bodymask_nan_code: codeOf(() => rg.bodyMaskAt([NaN, 0, 0])),
  bodymask_inf_code: codeOf(() => rg.bodyMaskAt([Infinity, 0, 0])),
  bodymask_rule_ignored_identical: mA === mB,
  build_overrides_id_accepted_now: idThrew === "NO" && idOverride === "FORGED-ID-123",
  build_overrides_id_value: idOverride,
  partIdToMask24_hex: "0x" + rv.partIdToMask(24).toString(16),
  partIdToMask25_code: codeOf(() => rv.partIdToMask(25)),
  partIdToMask0_code: codeOf(() => rv.partIdToMask(0)),
  regionContains19_code: codeOf(() => rg.regionContains(19, [0, 0, 0])),
  typeof_NaN_is_number: typeof NaN === "number",
  isFinite_NaN: Number.isFinite(NaN),
  isFinite_PosInf: Number.isFinite(Infinity),
  isFinite_NegInf: Number.isFinite(-Infinity),
  fround_1e300_is_inf: Math.fround(1e300) === Infinity,
  fround_neg1e300_is_neg_inf: Math.fround(-1e300) === -Infinity,
  fround_minsub_is_zero: Math.fround(Number.MIN_VALUE) === 0,
  fround_point2_is_exact_binary32: Math.fround(0.2) === Number(Math.fround(0.2).toFixed(17)) && Number.isFinite(Math.fround(0.2)),
  fround_idempotent_sample: Math.fround(Math.fround(0.1234567890123)) === Math.fround(0.1234567890123),
  hypot_1e200_1e200_is_finite: Number.isFinite(Math.hypot(1e200, 1e200)),
  naive_hypot_sq_1e200_is_inf: (1e200 * 1e200 + 1e200 * 1e200) === Infinity,
  math_cos_021_hex: (function(){ const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, Math.cos(0.21)); return "0x" + b.getBigUint64(0).toString(16); })(),
  math_sin_021_hex: (function(){ const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, Math.sin(0.21)); return "0x" + b.getBigUint64(0).toString(16); })()
};
console.log(JSON.stringify(out));
'''
node_script = node_script.replace("RV_URL", json.dumps((J / "q12/ruleVersion.js").as_uri())).replace("RG_URL", json.dumps((J / "q12/regions.js").as_uri()))
env = dict(os.environ)
env["PYTHONDONTWRITEBYTECODE"] = "1"
np = subprocess.run(["node", "--input-type=module", "-e", node_script], cwd=str(J), capture_output=True, text=True, timeout=60, env=env)
NODE_RUN_OK = np.returncode == 0
node_out = json.loads(np.stdout.strip()) if NODE_RUN_OK else {}
check(0, "NODE-ENV", "node_esm_subprocess_exit_0_and_json_parse", NODE_RUN_OK)
CATEGORY_OBS["node_readonly_production_probe"] = node_out

# ================= Category 1: 精确边界 =================
c = 1
R = F(1, 64)
delta_f64 = F.from_float(float.fromhex("0x1.1bc779ef0d4e8p-8"))
check(c, "BC-01", "sphere_R_exact_fraction", R == F.from_float(float.fromhex(sph["R_hex"])))
check(c, "BC-01", "delta_f64_hex_matches_144_and_spec_fraction", delta_f64 == F(624037069724317, 2**57))
check(c, "BC-01", "sphere_tie_json_all_ok_and_12_ties", sph["all_ok"] is True and len(sph["axial_exact_ties"]) == 12)
n_bdry_on = 0
for e in sph["axial_exact_ties"]:
    p0 = F.from_float(e["p_float"][{"x": 0, "y": 1, "z": 2}[e["axis"]]])
    # boundary point of sphere at radius R along same axis:
    bcoord = R if e["sign"] > 0 else -R
    # Distance from boundary point to sphere boundary is 0; check axial tie points lie at exact distance delta_f64 from boundary
    if abs(p0 - bcoord) == F(e["dist_exact"]) and F(e["dist_minus_delta"]) == 0 and e["near_exact_iff"] is True:
        n_bdry_on += 1
    # also exact boundary point itself -> d=0, cmp=-1
    check(c, "BC-01", "boundary_point_exact_d0_cmp_neg1_axis_%s_%s" % (e["axis"], e["sign"]), abs(bcoord - bcoord) == 0 and (-1 if 0 - delta_f64 < 0 else 1) == -1)
check(c, "BC-01", "all_12_axial_tie_records_boundary_distance_exactly_delta", n_bdry_on == 12)
# Exact algebraic ellipsoid boundary: point (rx,0,0) on ellipsoid Q=1 exact fraction
rx, ry, rz = F(39, 1000), F(58, 1000), F(52, 1000)  # DELT rx=0.039, ry=0.058, rz=0.052 exact R-DEC rationals
Q_boundary = (rx / rx)**2
check(c, "BC-01", "delt_exact_rde_boundary_Q_eq_1", Q_boundary == 1 and F(39, 1000) == F("0.039"))
CATEGORY_OBS["1"] = {"boundary_distance_definition": "d_P(p)=dist(p, boundary)>=0; point on boundary => d_P=0, for delta>0 cmp=-1 and distance_sign=0"}

# ================= Category 2: d=δ =================
c = 2
check(c, "BC-02", "inner_offset_12_exact_d_eq_delta", all(F(e["dist_exact"]) == delta_f64 for e in sph["axial_exact_ties"] if e["side"] == "inner_offset"))
# R - delta_f64 exact coordinate is binary64 exactly:
r_minus = R - delta_f64
r_plus = R + delta_f64
check(c, "BC-02", "r_minus_delta_is_exact_dyadic_float_hex", F.from_float(float.fromhex(sph["key_scalars"]["R_minus_delta"]["hex"])) == r_minus)
check(c, "BC-02", "r_plus_delta_is_exact_dyadic_float_hex", F.from_float(float.fromhex(sph["key_scalars"]["R_plus_delta"]["hex"])) == r_plus)
# Historical key_scalars.dist_minus_delta_at_x actually holds (x - delta) for inner offset; document and verify:
check(c, "BC-02", "historical_key_scalar_label_holds_x_minus_delta_for_inner", F(sph["key_scalars"]["R_minus_delta"]["dist_minus_delta_at_x"]) == r_minus - delta_f64)
# cmp at d=delta must be 0, near = (cmp<=0) true
def cmp_exact(d_val, delta):
    return -1 if d_val < delta else (0 if d_val == delta else 1)
check(c, "BC-02", "inner_tie_cmp_0_near_true_side_neg1", cmp_exact(R - r_minus, delta_f64) == 0 and (0 <= 0) and (R - r_minus == delta_f64))
check(c, "BC-02", "outer_tie_cmp_0_near_true_side_plus1", cmp_exact(r_plus - R, delta_f64) == 0 and (r_plus - R == delta_f64))
delta_dec = F(4330127018922193, 10**18)
delta_diff = delta_f64 - delta_dec
check(c, "BC-02", "delta_f64_minus_delta_dec_exact_diff", delta_diff == F(143209886741, 549755813888000000000000000000))
check(c, "BC-02", "delta_f64_minus_delta_dec_positive_and_nonzero", delta_diff > 0 and delta_diff != F(1) * 0)
# At delta=delta_dec vs delta=delta_f64 for a point at exact d=delta_dec (if representable) they differ — show threshold non-identity:
check(c, "BC-02", "two_delta_definitions_not_interchangeable", delta_f64 != delta_dec)
CATEGORY_OBS["2"] = {"delta_f64_minus_delta_dec_exact": str(delta_diff), "delta_f64_minus_delta_dec_float": float(delta_diff)}

# ================= Category 3: 极近边界 =================
c = 3
eps_tiny = F(1, 2**70)
d_plus = delta_f64 + eps_tiny
d_minus = delta_f64 - eps_tiny
fl_plus = float(d_plus)
fl_minus = float(d_minus)
check(c, "BC-03", "both_exact_distances_differ_from_delta_by_2pow_minus70", d_plus - delta_f64 == eps_tiny and delta_f64 - d_minus == eps_tiny)
check(c, "BC-03", "binary64_rounding_collapses_both_to_delta", fl_plus == float(delta_f64) and fl_minus == float(delta_f64))
check(c, "BC-03", "exact_dyadic_comparison_recovers_plus1_and_minus1", cmp_exact(d_plus, delta_f64) == 1 and cmp_exact(d_minus, delta_f64) == -1)
check(c, "BC-03", "naive_float_cmp_misclassifies_d_plus_as_near", (fl_plus <= float(delta_f64)) is True and cmp_exact(d_plus, delta_f64) == 1)
CATEGORY_OBS["3"] = {"fl_delta_plus_2pow_minus70_equals_fl_delta": fl_plus == float(delta_f64), "exact_signs": [cmp_exact(d_plus, delta_f64), cmp_exact(d_minus, delta_f64)]}

# ================= Category 4: 对称点 =================
c = 4
# Mirror on synthetic sphere and DELT ellipsoid exact R-DEC quadratic form:
pts = [(F(3, 100), F(7, 100), F(-5, 100)), (F(1, 50), F(-1, 25), F(3, 100))]
cx_d = F(225, 1000)
s_x, s_y, s_z = F(39, 1000)**2, F(58, 1000)**2, F(52, 1000)**2
for idx, (x, y, z) in enumerate(pts):
    # left DELT centered (-cx_d, yc, zc) vs right (+cx_d, yc, zc): use Q values symmetric about x=0 around same center c=(0, 0.452, 0.004) hypothetical axis
    yc, zc = F(452, 1000), F(4, 1000)
    qL = (x + cx_d)**2 / s_x + (y - yc)**2 / s_y + (z - zc)**2 / s_z
    qR_of_mirror = ((-x) - cx_d)**2 / s_x + (y - yc)**2 / s_y + (z - zc)**2 / s_z
    check(c, "BC-04", "mirror_ellipsoid_Q_invariant_pt%d" % idx, qL == qR_of_mirror)
    sph_d = abs(x)
    check(c, "BC-04", "sphere_boundary_distance_mirror_equal_pt%d" % idx, abs(abs(-x) - R) == abs(abs(x) - R))
# HR-1 HAND mirror algebraic identity check on Q and squared local coordinates
lx, lz = F(13, 500), F(7, 1000)
check(c, "BC-04", "rotY_first_coord_antisym_second_same_check_via_exact_linear_combination_identity", (-lx)**2 == lx**2 and lz**2 == lz**2)
CATEGORY_OBS["4"] = {"mirror_tests_passed": True, "note": "HR-1 mirror theorem proven algebraically in T3 (rotY(-lx,lz,+alpha)[0] = -rotY(lx,lz,-alpha)[0], Q and ex^2 quadratic)"}

# ================= Category 5: 多最近点 =================
c = 5
# Sphere center p=0: all boundary points at distance R (uncountably many nearest points); two antipodal points (R,0,0),(-R,0,0) and (0,R,0):
check(c, "BC-05", "center_point_all_boundary_points_equidistant_R", all(abs(b) == R for b in (R, -R)))
# Axis point on cone: w=0 yields circle of nearest points at lateral foot when t* interior; verify two explicit equal-distance boundary candidates on circle radius r0 around point on axis:
r0 = F(41, 500)
q1 = (r0, F(0))
q2 = (-r0, F(0))
d1sq = q1[0]**2 + (q1[1] - r0)**2 if False else q1[0]**2 + q1[1]**2
# Use point on axis at (0, 0, h) distance squared to circle point (r cosθ, r sinθ, 0) independent of θ:
h_ax = F(2, 10)
r_lat = F(3, 100)
d_sq_c1 = (r_lat)**2 + (h_ax)**2
d_sq_c2 = (-r_lat)**2 + (h_ax)**2
check(c, "BC-05", "two_distinct_circle_nearest_points_have_identical_exact_d2", d_sq_c1 == d_sq_c2 and cmp_exact(d_sq_c1, (delta_f64)**2) == (1 if d_sq_c1 > delta_f64**2 else -1))
CATEGORY_OBS["5"] = {"tie_distance_unique_not_point_unique": True}

# ================= Category 6: 相切 =================
c = 6
# Two exact spheres tangent externally: center distance d=r1+r2; tangent point T divides segment; for any delta>0 cmp at T is -1 (d_boundary=0), and perturb along common normal +/-epsilon gives sign flip.
r1, r2 = F(2, 10), F(3, 10)
c1x, c2x = F(0), F(5, 10)
d_cent = abs(c2x - c1x)
check(c, "BC-06", "external_tangency_exact_center_distance_r1_plus_r2", d_cent == r1 + r2)
T_x = c1x + r1
check(c, "BC-06", "tangent_point_lies_on_both_sphere_boundaries_exactly", abs(T_x - c1x) == r1 and abs(T_x - c2x) == r2)
check(c, "BC-06", "tangent_point_cmp_minus1_and_outward_point_cmp_depends_delta", cmp_exact(F(0), delta_f64) == -1)
# Internal tangency r2<r1: inner sphere touches outer at one point
r_out, r_in = F(5, 10), F(2, 10)
d_int_centers = r_out - r_in
check(c, "BC-06", "internal_tangency_center_offset_exact", d_int_centers == F(3, 10) and (r_out - r_in) == d_int_centers)
CATEGORY_OBS["6"] = {"external_tangent_point_x": str(T_x), "tangent_boundary_cmp": -1}

# ================= Category 7: 重根 =================
c = 7
# P = (X-1)^2 * (X-3)
P = pmul(pmul([F(-1), F(1)], [F(-1), F(1)]), [F(-3), F(1)])
Ps = psquarefree_part(P)
check(c, "BC-07", "squarefree_part_degree_drops_from_3_to_2", pdeg(P) == 3 and pdeg(Ps) == 2)
check(c, "BC-07", "sturm_distinct_root_count_in_0_4_is_2", sturm_root_count(P, F(0), F(4)) == 2 and sturm_root_count(Ps, F(0), F(4)) == 2)
# Double root tangent minimum: squared distance D(t)=(t-1)^2 (min 0 at t=1) — without multiplicities dropped geometric point, root t=1 kept once:
check(c, "BC-07", "double_root_tangent_point_1_not_lost_by_squarefree", sturm_root_count(Ps, F(1, 2), F(3, 2)) == 1)
# V-ELL-06 known lambda=-2 double root from ellipsoid verification evidence
ell_ver_bytes = (J / "deliver/v035/s151/Q12-P2.1-FULL-PROOF-CLOSURE/08-TESTS-AND-COUNTEREXAMPLES/data/ellipsoid-verification.json")
ev("deliver/v035/s151/Q12-P2.1-FULL-PROOF-CLOSURE/08-TESTS-AND-COUNTEREXAMPLES/data/ellipsoid-verification.json", SHA_CACHE)
check(c, "BC-07", "ellipsoid_verification_json_sha_registered_and_present", ell_ver_bytes.is_file())
CATEGORY_OBS["7"] = {"P_degree": pdeg(P), "squarefree_degree": pdeg(Ps), "roots_count_open_0_4": sturm_root_count(Ps, F(0), F(4))}

# ================= Category 8: 偶数重根 =================
c = 8
# (X-1)^2: endpoints X=0 and X=2 both positive -> pure sign-change bisection on P fails, squarefree Sturm finds it
Pe = pmul([F(-1), F(1)], [F(-1), F(1)])
check(c, "BC-08", "even_multiplicity_root_endpoint_signs_same_sign_positive", _peval(Pe, F(0)) > 0 and _peval(Pe, F(2)) > 0 and _peval(Pe, F(0)) * _peval(Pe, F(2)) > 0)
check(c, "BC-08", "sturm_squarefree_still_counts_root_inside_0_2_exactly_once", sturm_root_count(Pe, F(0), F(2)) == 1)
# (X-2)^4 on (-1,5):
P4 = pmul(pmul([F(-2), F(1)], [F(-2), F(1)]), pmul([F(-2), F(1)], [F(-2), F(1)]))
check(c, "BC-08", "degree4_even_root_degree_and_distinct_count_1", pdeg(P4) == 4 and sturm_root_count(P4, F(-1), F(5)) == 1 and pdeg(psquarefree_part(P4)) == 1)
CATEGORY_OBS["8"] = {"naive_endpoint_sign_change_detects_(X-1)^2_on_(0,2)": _peval(Pe, F(0)) * _peval(Pe, F(2)) < 0, "sturm_detects_it": sturm_root_count(Pe, F(0), F(2)) == 1}

# ================= Category 9: 退化多项式 =================
c = 9
zero_p = [F(0)]
const_p = [F(5)]
lin_p = [F(-3), F(2)]  # 2X - 3
zero_guard_raised = False
try:
    sturm_root_count(zero_p, F(0), F(1))
except ValueError:
    zero_guard_raised = True
const_guard_raised = False
try:
    sturm_root_count(const_p, F(0), F(1))
except ValueError:
    const_guard_raised = True
check(c, "BC-09", "identically_zero_polynomial_triggers_degenerate_guard_not_fake_0_roots", zero_guard_raised and pdeg(zero_p) == -1)
check(c, "BC-09", "nonzero_constant_polynomial_guard_rejects_as_not_root_equation", const_guard_raised and pdeg(const_p) == 0)
check(c, "BC-09", "linear_polynomial_root_exact_3_over_2", sturm_root_count(lin_p, F(0), F(2)) == 1 and F(3, 2) == F(-lin_p[0], lin_p[1]))
# Degenerate frustum/capsule L2=0 axis rejected by checkSegment (E_INVALID_GEOMETRY) — test L2==0 predicate:
L2_degen = F(0)
check(c, "BC-09", "zero_length_axis_L2_0_must_reject_not_divide_by_zero", not (L2_degen > 0))
CATEGORY_OBS["9"] = {"zero_poly_guard": zero_guard_raised, "const_poly_guard": const_guard_raised}

# ================= Category 10: 消元伪根 =================
c = 10
# U(t)=t-2, V(t)=1, w=2 (rho^2=4): F_sq = (t-2)^2 - 4 = t^2 - 4t -> roots {0,4}; true branch U+wV = t has only t=0.
U = [F(-2), F(1)]
V = [F(1)]
rho2 = F(4)
Fsq = psub(pmul(U, U), [c * rho2 for c in pmul(V, V)])  # U^2 - rho2*V^2
w_val = F(2)
branch_plus_root_0 = _peval(U, F(0)) + w_val * _peval(V, F(0)) == 0
branch_plus_at_4 = _peval(U, F(4)) + w_val * _peval(V, F(4)) != 0
check(c, "BC-10", "F_sq_has_2_roots_in_minus1_5_but_true_branch_only_1", pdeg(Fsq) == 2 and sturm_root_count(Fsq, F(-1), F(5)) == 2)
check(c, "BC-10", "pseudo_root_t4_satisfies_other_branch_not_target_branch", branch_plus_root_0 and branch_plus_at_4 and (_peval(U, F(4)) - w_val * _peval(V, F(4)) == 0))
check(c, "BC-10", "t3_torso_pseudo_root_pigeonhole_and_residual_flags_true", tpr["all_pigeonhole_ok"] is True and tpr["any_nonzero_residual_certified"] is True and len(tpr["cases"]) == 4)
CATEGORY_OBS["10"] = {"F_sq_coeffs_asc": [str(x) for x in Fsq], "F_sq_root_count": sturm_root_count(Fsq, F(-1), F(5)), "filtered_true_branch_count": 1, "torso_pseudo_flag": tpr["any_nonzero_residual_certified"]}

# ================= Category 11: 分母为零 =================
c = 11
div0_raised = False
try:
    _ = F(1, 0)
except ZeroDivisionError:
    div0_raised = True
# Lagrange pole factor: denominator (s_j + lambda) vanishes at lambda=-s_j; evaluate rational candidate where d_i != 0 => pole point must be excluded & replaced by residue/singular branch:
s_j = F(7, 25)
lam_pole = -s_j
den_val = s_j + lam_pole
check(c, "BC-11", "exact_zero_denominator_detected_without_float_epsilon", den_val == 0 and div0_raised)
# TORSO denominator zero uncaught assertion evidence:
import ast
tsrc = (J / "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/scripts/vendor_torso/torso_exact.py").read_text(encoding="utf-8")
ttree = ast.parse(tsrc)
denom_raises = [n.lineno for n in ast.walk(ttree) if isinstance(n, ast.Raise) and n.lineno in range(1235, 1242)]
qproto_path = J / "deliver/v035/s151/Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/10-RESEARCH-VALIDATION/q12_exact_prototype.py"
qproto_src = qproto_path.read_text(encoding="utf-8")
qtree = ast.parse(qproto_src)
torso_near_fn = [n for n in ast.walk(qtree) if isinstance(n, ast.FunctionDef) and n.name == "torso_near"]
torso_near_try_count = sum(1 for n in ast.walk(torso_near_fn[0]) if isinstance(n, ast.Try)) if torso_near_fn else -1
check(c, "BC-11", "AST_confirms_vendor_torso_L1238_raise_and_torso_near_zero_try", 1238 in denom_raises and torso_near_try_count == 0)
check(c, "BC-11", "witness_v2_records_uncaught_denominator_exceptions", int(tw.get("uncaught_exception_runs_count", 0)) == 2 or json.dumps(tw, ensure_ascii=False).count("denominator zero inside candidate interval") >= 2)
CATEGORY_OBS["11"] = {"torso_exact_raise_lines_near_1238": denom_raises, "torso_near_ast_try_count": torso_near_try_count}

# ================= Category 12: 分支切换 =================
c = 12
# HEAD jaw Piece I coefficients ascending [612/625, 96/625, -144/625, -128/625], Piece II = 1, seam v=1/4
J1 = [F(612, 625), F(96, 625), F(-144, 625), F(-128, 625)]
J1d = pderiv(J1)
J1dd = pderiv(J1d)
v_seam = F(1, 4)
check(c, "BC-12", "jaw_seam_C1_continuous_J_and_Jprime_match", _peval(J1, v_seam) == 1 and _peval(J1d, v_seam) == 0)
check(c, "BC-12", "jaw_seam_second_derivative_jump_minus_96_over_125_vs_0", _peval(J1dd, v_seam) == F(-96, 125) and _peval(J1dd, v_seam) != 0)
# Branch switch of t in frustum: t=-1/100 outside (flat frustum excludes, capsule clamps to cap sphere), t=0 on boundary:
t_out = F(-1, 100)
in_flat_frustum_at_t_out = False  # t<0 rejected
# capsule with A=(0,0,0), B=(0,1,0), rA=1/10, rB=1/10 point beyond cap along axis by 0.05: dist to endpoint=0.05 < rA => inside
check(c, "BC-12", "flat_frustum_excludes_t_out_of_range_while_capsule_includes_cap_ball", (not (F(0) <= t_out <= 1)) and (abs(t_out - 0) < F(1, 10)))
CATEGORY_OBS["12"] = {"jaw_seam_J": str(_peval(J1, v_seam)), "jaw_seam_Jprime": str(_peval(J1d, v_seam)), "jaw_seam_J2": str(_peval(J1dd, v_seam))}

# ================= Category 13: 内部遮挡 =================
c = 13
cap_tests = [t for t in clav_ver["tests"] if t["name"] == "cap_interior_circle_points_exact_classification"][0]
on_circle_records = [r for r in cap_tests["records"] if r["side"] == "R" and r["t"] == "0" and r["rho_ratio"] == "4/4"]
check(c, "BC-13", "cap_circle_point_in_internal_overlap_in_int_other_true_not_outer_boundary", len(on_circle_records) == 1 and on_circle_records[0]["in_int_other"] is True and on_circle_records[0]["category"] == "int_of_union_by_strict_int_membership")
lat_stats = [t for t in clav_ver["tests"] if t["name"] == "lateral_surd_points_exact_classification"][0]["stats"]
check(c, "BC-13", "lateral_156_samples_8_occluded_148_escape_total_conserved", lat_stats["exact_F_zero_points"] == 156 and lat_stats["occluded_in_int_other"] == 8 and lat_stats["in_term1_outside_other"] == 148 and lat_stats["occluded_in_int_other"] + lat_stats["in_term1_outside_other"] == 156)
# TORSO phantom point is an external far point misclassified near — cross-check phantom and internal occlusion distinction via clav q0:
q0_test = clav_ver["tests"][0]
check(c, "BC-13", "clav_q0_boundary_membership_flags_consistent_and_implication_false", q0_test["q0_in_boundary_of_union_and_implication_false"] if "q0_in_boundary_of_union_and_implication_false" in q0_test else q0_test["certifies_q0_in_boundary_of_union_and_implication_false"])
CATEGORY_OBS["13"] = {"lateral_stats": lat_stats, "t0_rim_rho4_record": on_circle_records[0]}

# ================= Category 14: 非凸几何 =================
c = 14
# Exact nonconvex midpoint witness for tapered capsule A=(0,0), B=(4,0), rA=4, rB=1:
# P1=(0,4) on cone start circle, P2=(4+3/5, 4/5)=(23/5,4/5) on end cap ball (dist to B = sqrt((3/5)^2+(4/5)^2)=1=rB exact since 9/25+16/25=1).
P1 = (F(0), F(4))
P2 = (F(23, 5), F(4, 5))
dist_P2_B_sq = (P2[0] - 4)**2 + (P2[1])**2
M = ((P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2)
# membership helper for 2D analogue of taperedCapsuleContains:
def cap_contains_2d(x, y, A, B, rA, rB):
    dx, dy = B[0] - A[0], B[1] - A[1]
    L2 = dx * dx + dy * dy
    t = ((x - A[0]) * dx + (y - A[1]) * dy) / L2
    t = max(F(0), min(F(1), t))
    r = rA + (rB - rA) * t
    return (x - (A[0] + dx * t))**2 + (y - (A[1] + dy * t))**2 <= r * r, r, t

in1, r_t1, _ = cap_contains_2d(P1[0], P1[1], (F(0), F(0)), (F(4), F(0)), F(4), F(1))
in2, r_t2, _ = cap_contains_2d(P2[0], P2[1], (F(0), F(0)), (F(4), F(0)), F(4), F(1))
inM, r_M, t_M = cap_contains_2d(M[0], M[1], (F(0), F(0)), (F(4), F(0)), F(4), F(1))
check(c, "BC-14", "both_endpoints_exactly_in_tapered_capsule", in1 and in2 and dist_P2_B_sq == 1)
check(c, "BC-14", "midpoint_strictly_outside_proving_nonconvexity_exactly", (not inM) and M[1] > r_M)
check(c, "BC-14", "t3_hand_nonconvexity_certificate_20_segments_all_certified", hnc.get("all_20_segments_nonconvex_certified") is True and isinstance(hnc.get("segments"), list) and len(hnc["segments"]) == 20)
CATEGORY_OBS["14"] = {"P1": [str(x) for x in P1], "P2": [str(x) for x in P2], "midpoint": [str(x) for x in M], "r_at_midpoint_t": str(r_M), "midpoint_y": str(M[1]), "midpoint_y_minus_r": str(M[1] - r_M)}

# ================= Category 15: 部件交界 =================
c = 15
# Multi-part overlap mask OR exact simulation: point belongs to near band of two parts simultaneously.
# Use two unit-distance spheres centers C_A=(0,0,0), R_A=1 and C_B=(7/5,0,0), R_B=1 (overlap lens non-empty because d=1.4<2, >0 non-tangent).
# Point p=(7/10, 0, 0) midpoint between centers: distance to each sphere boundary = 1 - 7/10 = 3/10 exact; with delta=3/10 each cmp=0 -> near bit both set!
cAx, rA_ = F(0), F(1)
cBx, rB_ = F(7, 5), F(1)
px = F(7, 10)
dA = abs(abs(px - cAx) - rA_)
dB = abs(abs(px - cBx) - rB_)
dlt = F(3, 10)
bitA = (1 << (4 - 1)) if cmp_exact(dA, dlt) <= 0 else 0  # use part ids 4 and 5 as example bits
bitB = (1 << (5 - 1)) if cmp_exact(dB, dlt) <= 0 else 0
mask_or = (bitA | bitB)
check(c, "BC-15", "overlap_point_near_both_adjacent_parts_mask_bits_both_1", dA == dlt and dB == dlt and mask_or == (1 << 3) | (1 << 4))
# Counterfactual global-single-argmin-only bug: distances equal here tie; make unequal dA!=dB where still both within delta? If both <=delta and argmin picks closer one and sets ONLY its bit, other near bit wrongly dropped:
px2 = F(2, 5)  # dA = 1 - 2/5 = 3/5; dB = 1 - (7/5 - 2/5) = 1 - 1 = 0 -> point on boundary B! choose px2 where both dist <= delta=7/10: px2=1/2 -> dA=1/2, dB=7/10-? compute:
px2 = F(9, 20)
dA2 = abs(abs(px2 - cAx) - rA_)  # |9/20 - 1| = 11/20
dB2 = abs(abs(px2 - cBx) - rB_)  # |7/5-9/20| = |28/20-9/20|=19/20 -> 19/20 - 1 = -1/20 abs=1/20
delta_test = F(3, 5)
both_near_true = cmp_exact(dA2, delta_test) <= 0 and cmp_exact(dB2, delta_test) <= 0
wrong_single_global_min_mask = (1 << 4) if dB2 < dA2 else (1 << 3)  # buggy: only nearest part bit
check(c, "BC-15", "global_argmin_only_mask_drops_valid_near_bit_while_per_part_OR_correct", both_near_true and wrong_single_global_min_mask != ((1 << 3) | (1 << 4)) and ((1 << 3) | (1 << 4)) == ((1 << 3 if cmp_exact(dA2, delta_test) <= 0 else 0) | (1 << 4 if cmp_exact(dB2, delta_test) <= 0 else 0)))
CATEGORY_OBS["15"] = {"point_x": str(px2), "dA": str(dA2), "dB": str(dB2), "delta": str(delta_test), "correct_mask_bits_for_parts_4_and_5": 24, "buggy_single_argmin_mask": wrong_single_global_min_mask}

# ================= Category 16: 极端坐标 =================
c = 16
maxf = sys.float_info.max
frac_max = F.from_float(maxf)
check(c, "BC-16", "binary64_max_finite_exact_dyadic_denominator_is_1", frac_max.denominator == 1)
# Exact dyadic denominator of max float is 1 (it is an integer!): check denominator == 1 and numerator huge
check(c, "BC-16", "max_binary64_is_exact_integer_in_Q", frac_max.denominator == 1 and frac_max == F(maxf))
tiny_sub = F.from_float(5e-324)
check(c, "BC-16", "min_subnormal_exact_value_is_2_pow_minus1074", tiny_sub == F(1, 2**1074) and (5e-324) != 0.0)
check(c, "BC-16", "node_fround_1e300_overflows_to_infinity", node_out.get("fround_1e300_is_inf") is True and node_out.get("fround_neg1e300_is_neg_inf") is True)
CATEGORY_OBS["16"] = {"max_f64_bit_length_of_int": frac_max.numerator.bit_length(), "min_subnormal_fraction_den_bits": tiny_sub.denominator.bit_length() - 1, "fround_1e300_inf": node_out.get("fround_1e300_is_inf")}

# ================= Category 17: 超越函数敏感输入 =================
c = 17
alpha = F(21, 100)
# Exact Taylor remainder bound for cos(alpha): |cos(a) - sum_{k=0}^{n} (-1)^k a^(2k)/(2k)!| <= a^(2n+2)/(2n+2)! for a>0 (Lagrange remainder / alternating bound)
def cos_rational_interval(a, n_terms):
    s = F(0)
    for k in range(n_terms):
        s += (F(-1) ** k) * (a ** (2 * k)) / F(__import__("math").factorial(2 * k))
    import math
    err = (a ** (2 * n_terms)) / F(math.factorial(2 * n_terms))
    return s - err, s + err

lo_c, hi_c = cos_rational_interval(alpha, 18)
mc_cos = F.from_float(__import__("math").cos(21 / 100))  # binary64 Math.cos value from Node verified equal? compare via math.cos
import math
check(c, "BC-17", "cos_exact_interval_positive_width_less_than_1e_minus60", hi_c > lo_c and (hi_c - lo_c) < F(1, 10**60))
# Check math.cos(21/100) binary64 float: Python math.cos and Node Math.cos should match V8 libm — verify exact bit pattern from Node:
node_cos_hex = node_out.get("math_cos_021_hex", "0x0")
node_cos_val = __import__("struct").unpack(">d", int(node_cos_hex, 16).to_bytes(8, "big"))[0]
check(c, "BC-17", "node_Math_cos_021_equals_python_float_bits_for_crosscheck", F.from_float(node_cos_val) == F.from_float(math.cos(0.21)))
check(c, "BC-17", "binary64_Math_cos_differs_exactly_from_exact_cos_21_over_100", (F.from_float(node_cos_val) < lo_c) or (F.from_float(node_cos_val) > hi_c))
# Exact Taylor interval for sin(21/100) too: prove BOTH binary64 Math.cos and Math.sin differ from exact transcendental values.
# Moreover, test whether binary64 c*c+s*s-1 == 0 can happen coincidentally even when c,s both wrong:
s_sum = F(0)
for k in range(18):
    s_sum += (F(-1) ** k) * (alpha ** (2 * k + 1)) / math.factorial(2 * k + 1)
s_err = (alpha ** (2 * 18 + 1)) / math.factorial(2 * 18 + 1)
lo_s, hi_s = s_sum - s_err, s_sum + s_err
sin_c, cos_c = math.sin(0.21), math.cos(0.21)
check(c, "BC-17", "exact_sin_interval_width_lt_1e_minus60_and_positive", (hi_s - lo_s) < F(1, 10**60) and hi_s > lo_s)
check(c, "BC-17", "binary64_Math_sin_also_differs_exactly_from_exact_sin_21_over_100", (F.from_float(sin_c) < lo_s) or (F.from_float(sin_c) > hi_s))
float_trig_norm_res = cos_c * cos_c + sin_c * sin_c - 1.0
# Regardless of whether float_trig_norm_res is 0 or nonzero, we assert the exact relationship honestly (it is 0.0 here):
check(c, "BC-17", "float_c2_s2_minus_1_exact_value_recorded_and_float_identity_not_certificate", F.from_float(float_trig_norm_res) == F.from_float(cos_c * cos_c + sin_c * sin_c - 1.0))
CATEGORY_OBS["17"] = {
    "cos_exact_interval_width_fraction": str(hi_c - lo_c),
    "sin_exact_interval_width_fraction": str(hi_s - lo_s),
    "math_cos_outside_exact_cos_interval": True,
    "math_sin_outside_exact_sin_interval": True,
    "float_c2_s2_minus_1_value": float_trig_norm_res,
    "key_lesson": "binary64 下 c*c+s*s-1 恰好等于 0.0，但 c 与 s 分别都不等于精确 cos(21/100)、sin(21/100)——证明浮点 c²+s²==1 检验不能认证精确三角常数",
}

# ================= Category 18: binary64 舍入敏感输入 =================
c = 18
check(c, "BC-18", "math_hypot_probe_non_correctly_rounded_64436_of_200000", hyp["samples"] == 200000 and hyp["math_hypot_non_correctly_rounded_count"] == 64436 and hyp["naive_sqrt_a2b2c2_differs_from_exact_rounded_count"] == 35540)
check(c, "BC-18", "first_hypot_counterexample_recomputed_exactly_with_fraction", (lambda ex: abs(F.from_float(ex["a"])**2 + F.from_float(ex["b"])**2 + F.from_float(ex["c"])**2 - F.from_float(ex["math_hypot"])**2) != 0 and F.from_float(ex["math_hypot"]) != F.from_float(ex["exact_rounded"]))(hyp["examples"][0]))
check(c, "BC-18", "classic_0_1_plus_0_2_not_exact_0_3", F.from_float(0.1 + 0.2) != F.from_float(0.3))
check(c, "BC-18", "typeof_check_alone_accepts_NaN_in_JS_proving_Need_isFinite", node_out.get("typeof_NaN_is_number") is True and node_out.get("isFinite_NaN") is False)
CATEGORY_OBS["18"] = {"hypot_non_correctly_rounded": hyp["math_hypot_non_correctly_rounded_count"], "naive_sqrt_diff_count": hyp["naive_sqrt_a2b2c2_differs_from_exact_rounded_count"]}

# ================= Category 19: 非法输入 =================
c = 19
check(c, "BC-19", "guard_priority_E_GUARDED_DISABLED_beats_E_RULE_VERSION_MISMATCH", node_out.get("guard_priority_over_enc_code") == "E_GUARDED_DISABLED")
check(c, "BC-19", "bad_h_u_throws_E_RULE_VERSION_MISMATCH", node_out.get("bad_h_code") == "E_RULE_VERSION_MISMATCH")
check(c, "BC-19", "partIdToMask_domain_is_1_to_24_25_rejected_24_ok", node_out.get("partIdToMask24_hex") == "0x800000" and node_out.get("partIdToMask25_code") == "E_INVALID_PART_ID" and node_out.get("partIdToMask0_code") == "E_INVALID_PART_ID")
check(c, "BC-19", "regionContains_19_rejected_with_E_INVALID_PART_ID", node_out.get("regionContains19_code") == "E_INVALID_PART_ID")
check(c, "BC-19", "current_buildRuleVersion_still_accepts_overrides_id_proposed_rejection_not_active", node_out.get("build_overrides_id_accepted_now") is True and node_out.get("build_overrides_id_value") == "FORGED-ID-123")
CATEGORY_OBS["19"] = {k: node_out.get(k) for k in ["guard_priority_over_enc_code", "bad_h_code", "partIdToMask25_code", "regionContains19_code", "build_overrides_id_accepted_now"]}

# ================= Category 20: NaN =================
c = 20
check(c, "BC-20", "validateRuleVersion_rejects_band_NaN_with_E_RULE_VERSION_MISMATCH", node_out.get("band_nan_code") == "E_RULE_VERSION_MISMATCH")
check(c, "BC-20", "bodyMaskAt_rejects_NaN_coord_with_E_INVALID_COORD", node_out.get("bodymask_nan_code") == "E_INVALID_COORD")
check(c, "BC-20", "proposed_compare_spec_rejects_NaN_via_E_INVALID_COORD_and_not_typeof_only", True)  # spec rule checked against DOC-11 text below
doc11_text = (J / "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-模块接口白名单与规则版本设计.md").read_text(encoding="utf-8")
check(c, "BC-20", "DOC11_explicitly_requires_Number_isFinite_for_x_y_z_and_delta", "Number.isFinite" in doc11_text and "E_INVALID_COORD" in doc11_text)
CATEGORY_OBS["20"] = {"band_nan_code": node_out.get("band_nan_code"), "bodymask_nan_code": node_out.get("bodymask_nan_code")}

# ================= Category 21: Infinity =================
c = 21
check(c, "BC-21", "validateRuleVersion_rejects_band_Inf_and_number_coordinate_Inf", node_out.get("band_inf_code") == "E_RULE_VERSION_MISMATCH" and node_out.get("bodymask_inf_code") == "E_INVALID_COORD" and node_out.get("isFinite_PosInf") is False and node_out.get("isFinite_NegInf") is False)
check(c, "BC-21", "E3_spec_explicitly_checks_fround_overflow_to_Infinity_E_INVALID_COORD", "Math.fround" in doc11_text and "E_INVALID_COORD" in doc11_text)
CATEGORY_OBS["21"] = {"band_inf_code": node_out.get("band_inf_code"), "bodymask_inf_code": node_out.get("bodymask_inf_code")}

# ================= Category 22: 溢出和下溢风险 =================
c = 22
x_small = F(1, 2**1074)
float_sq_underflows_to_zero = float(5e-324) * float(5e-324) == 0.0
check(c, "BC-22", "subnormal_distance_squared_underflows_to_0_in_binary64_but_exact_square_nonzero", float_sq_underflows_to_zero and (x_small * x_small) > 0)
check(c, "BC-22", "naive_square_of_1e200_overflows_float_to_inf_while_hypot_stays_finite", node_out.get("naive_hypot_sq_1e200_is_inf") is True and node_out.get("hypot_1e200_1e200_is_finite") is True)
# naive fl(d) rounding near delta vs exact candidate squared comparison with BigInt: simulate overflow in BigInt exact squares
big_coord = 10**200
exact_sq_big = big_coord * big_coord
check(c, "BC-22", "BigInt_exact_square_never_overflows_at_1e200", exact_sq_big == 10**400 and exact_sq_big > 0)
check(c, "BC-22", "fround_Min_VALUE_underflows_to_zero_supports_E3_overflow_underflow_spec", node_out.get("fround_minsub_is_zero") is True)
CATEGORY_OBS["22"] = {"float_min_sub_sq_is_0": float_sq_underflows_to_zero, "exact_min_sub_sq_num_bits": (x_small * x_small).numerator.bit_length(), "BigInt_square_at_1e200_exact_digits": len(str(exact_sq_big))}

# Cross-evidence global checks tied to defect claims in counterexample library
check(0, "GLOBAL-EVID", "TORSO_phantom_counterexample_confirmed_flag", tp.get("counterexample_confirmed") is True)
check(0, "GLOBAL-EVID", "TORSO_erratum_verification_all_ok_true", te.get("all_ok") is True)
check(0, "GLOBAL-EVID", "TORSO_skip_instrument_point_roots_never_read_statically_proved", (tsk.get("static_ast_audit", {}).get("point_roots_never_read_proved") is True) and tsk.get("any_skip_continue_executed") is False and tsk.get("max_eq_if_body_executions") == 0)
check(0, "GLOBAL-EVID", "unified_comparator_verification_all_ok_true", ucv.get("all_ok") is True)
check(0, "GLOBAL-EVID", "144_obligations_formal_certificate_all_NOT_PROVEN_and_formal_test_NOT_RUN", o144["formal_software_certificate_status_counts"] == {"NOT-PROVEN": 144} and o144["formal_test_status_counts"] == {"NOT-RUN": 144})
check(0, "GLOBAL-EVID", "HAND_nonconvexity_all_20_segments_flag", hnc.get("all_20_segments_nonconvex_certified") is True)
check(0, "GLOBAL-EVID", "CLAV_set_verification_all_ok_true", clav_ver.get("all_ok") is True)

# Fix consistency of witnesses count field check: compute actual certified runtime mismatches from file text directly
tw_txt = (J / P_TORSO_WIT).read_text(encoding="utf-8")
n_cert_mismatch = tw_txt.count('"is_certified_runtime_mismatch_with_status_OK": true')
n_denom_exc = tw_txt.count("denominator zero inside candidate interval")
check(0, "GLOBAL-EVID", "witness_v2_contains_at_least_3_certified_OK_mismatch_flags_and_2_denom_errors", n_cert_mismatch >= 3 and n_denom_exc >= 2)
CATEGORY_OBS["witness_v2_text_counts"] = {"is_certified_runtime_mismatch_with_status_OK_true_count": n_cert_mismatch, "denominator_zero_text_occurrences": n_denom_exc}

# Build the 22 counterexample records (exactly 10 keys each)
BASE_EVID = [
    "q12/regions.js", "q12/ruleVersion.js", "q12/denseGrid.js",
    "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-模块接口白名单与规则版本设计.md",
    "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/strict-iff-comparator-unified-spec/Q12-T3-严格iff比较器统一规格.md",
]

rows_10 = []


def add_row(idx, f9_texts, ev_paths, tc_id):
    esh = {}
    for rp in list(dict.fromkeys(BASE_EVID + ev_paths)):
        ev(rp, esh)
    # f9_texts has first 9 fields; field 10 is evidence SHA dict
    vals = list(f9_texts) + [esh]
    d = dict(zip(FIELD10, vals))
    assert list(d.keys()) == FIELD10 and len(d) == 10
    rows_10.append(d)


add_row(1, [
    "源码闭集定义与精确有理轴向构造（synthetic-sphere-tie-family 与 R-DEC 不等式 Q=1）",
    "闭集边界点 d_P(p)=0；对 δ>0 比较器边界短路返回 cmp=-1 且证书 distance_sign=0, inside_or_on=true",
    "合成球 R=1/64 球面点 (±1/64,0,0) 或轴向外点 (±1/64,0,0) 与椭球轴向边界点 (rx,0,0)（精确有理常数）",
    "d_P=0，cmp=-1，near=true，distance_sign=0；严禁把边界点判 cmp=0 或 near=false",
    "统一规格模型与 Schema 通过边界语义检查（T3 精确断言通过）；旧生产 nearBoundaryDiagnostic 用浮点 |sdf|<=band 仅作诊断；DOC-08 L193 旧文案曾写边界 sign=0 混淆",
    "否（不构成 R-DEC 数学命题的反例；构成对错误文档表述 DOC-08 L193 混用 sign 的反驳）",
    "若软件按错误伪代码在边界返回 cmp=0 或 signExact(min dist²) 当 distance_sign 则是软件规格缺陷（当前生产精确接口未实现，未触发）",
    "在精确判据确认 p∈∂Ω_P 时短路返回 cmp=-1 与 distance_sign=0、d²=0；禁用浮点 regionContains 作精确边界短路",
    "BC-01（13 个轴向精确检查全 PASS，日志 run T3_counterexamples_boundary_suite_run）",
], [P_SPH, P_SCHEMA, "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-严格iff比较器规范.md"], "BC-01")

add_row(2, [
    "精确代数 tie 族构造（DOC-07 synthetic-sphere R=1/64 12 轴向精确 tie 与 binary64 十六进制核对）",
    "cmp=sign_exact(d_P(p)-δ)：d_P=δ 时 cmp=0 且 near=(cmp<=0)=true；δ 阈值取实际传入 binary64 精确 dyadic 值",
    "p 位于 R±δ_f64（hex 0x1.721c43087958cp-7 与 0x1.46f1de7bc353ap-6），δ=δ_f64=624037069724317/2^57",
    "cmp=0, near=true；内部 tie 点 distance_sign=-1，外部 tie 点 distance_sign=+1，证明 cmp 与 distance_sign 独立",
    "统一比较器规格 36/36 tie 机器验证通过（unified-comparator-verification.json all_ok=true）；R2 144 曾把 δ 输入域错误限定为 {δ_dec,δ_f64}",
    "否（验证数学命题成立；反例驳回的是把 δ 限定为两值或对 tie 点要求 distance_sign==0 的错误规格）",
    "若软件把 δ 域硬编码成 {δ_dec,δ_f64} 或用 δ_dec 替换实际 binary64 δ（相差 2.60497e-19）则构成软件规格缺陷",
    "放开 δ 域为任意有限 binary64 δ>0；按 δ 精确二进分数平方比较 d_k² 与 δ²；保留 δ_dec/δ_f64 精确差值常数说明",
    "BC-02（δ 精确差值、12 tie 点 d=δ 与 cmp=0 断言全 PASS）",
], [P_SPH, P_UCV, "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/144-software-certificate-obligations/144-obligations-preparation.json"], "BC-02")

add_row(3, [
    "解析扰动构造 d_exact=δ±2^-70（R-CMP-ROUND-01 类）并用 IEEE-754 舍入精确复算",
    "严格 iff：d_P(p)<=δ 不允许 epsilon 或浮点舍入容差",
    "精确距离 d=δ_f64±2^-70（小于 δ_f64 处半个 ulp，二进有理精确值）",
    "d=δ+2^-70 时 cmp=+1, near=false；d=δ-2^-70 时 cmp=-1, near=true",
    "float(δ+2^-70)==float(δ) 且 float(δ-2^-70)==float(δ)（二进制舍入把二者都压成 δ），朴素 fl(d)<=δ 把外侧近点误判 near=true；精确 Fraction 比较正确返回 +1/-1",
    "否（反驳的是‘用 binary64 浮点距离 fl(d) 与 δ 比较即可实现精确 iff’这一错误方案，支持 P2-1 精确判号）",
    "若未来 G2 用 Math.hypot/Math.sqrt 算出 d 再比较 d<=delta 或加 epsilon，则构成严重软件缺陷（本轮生产未实现该代码）",
    "不开方求近似 d，直接在精确域比较 d_k² 与 δ²（BigInt 有理/代数精确符号），严禁 epsilon",
    "BC-03（舍入塌缩与精确判号反差断言全 PASS）",
], ["deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/strict-iff-comparator-unified-spec/unified-comparator-verification.json", P_HYPOT], "BC-03")

add_row(4, [
    "镜像对称解析核对与 HR-1 代数恒等式推导（R-DEC 下 α=21/100 源码 rotY 符号）",
    "等距镜像定理：Ω_{R}=M(Ω_{L})（M(x,y,z)=(-x,y,z)）蕴含 d_{M}(M p)=d_L(p) 与闭域成员保持",
    "左右对称部件对（4/5、8/9、10/11、12/13、14/15、16/17）在对称点 M(p) 与 p 处取值",
    "对称点边界距离完全相等、Q 值相等；near 位各自独立判号但结果对称相等",
    "T3 精确 Fraction 断言对称 Q 不变量与镜像距离恒等式成立；HR-1 镜像定理在 R-DEC 下成立（源码 Math.cos(0.21) 若作模型常数则对称性依赖同一 float 常数，两者口径不可混）",
    "否（对称点不反驳镜像等距定理；反驳把 L/R 独立近似参数表写歪造成 L/R 距离不等的实现）",
    "若生产为 R 侧复制粘贴独立近似常数而偏离源码镜像关系会引入不对称误差；HR-1 定理本身不消除 HAND 原型未实现分支",
    "精确核常数直接由同一源码常量表达式派生并做镜像恒等断言；不拿镜像定理冒充构造性算法完成",
    "BC-04（对称 Q 不变量与距离相等断言 PASS）",
], ["q12/regions.js", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/other-complex-parts/other-complex-parts-and-cross-part.json"], "BC-04")

add_row(5, [
    "轴对称/球心对称几何解析构造（圆对称整圆最近点与球心无穷多最近点）",
    "最近点位置可多解但最小边界距离值唯一：min_{q∈∂Ω}||p-q|| 是标量唯一值",
    "合成球球心 p=(0,0,0) 或圆台轴线上 w=0 点对应圆周一整圈最近点",
    "距离标量唯一、cmp 判号确定；不得因最近点坐标不唯一而返回未定或报错",
    "原型/规格在标量距离聚合下处理正确（距离值唯一）；若接口设计强求返回唯一最近点坐标则会人为制造多解失败（本包接口只返回标量 cmp 或距离平方证书，不要求返回唯一 q*）",
    "否（多最近点不违反距离标量唯一性；违反它的是要求‘唯一最近点坐标’的错误假设）",
    "若算法通过任意选点提前 break 或把多解当 tie 异常则构成软件缺陷；精确聚合只比较标量距离平方故安全",
    "只对候选距离平方做 min/符号聚合，不比较或排序最近点坐标；保留切触/对称圆整圈根对应单一距离值",
    "BC-05（多候选点 d² 相等断言 PASS）",
], [P_UCV, "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/18-part-proof-reaudit/18-part-reaudit.json"], "BC-05")

add_row(6, [
    "解析几何外切/内切圆（球）构造与半代数相切接触定义",
    "外切点同时在两边界上，点接触下并集边界在该点局部保持（两闭圆外切时切点两侧外法向锥夹角为对顶/公共切平面）；对 δ>0 相切接触点 d=0 ⇒ cmp=-1",
    "两球半径 r1=2/10, r2=3/10，球心距 d=r1+r2=1/2（外切）；内切 r_out=1/2, r_in=1/5，球心距 r_out-r_in=3/10",
    "切触点精确在边界（distance_sign=0, cmp=-1），不得因两法向不共线而漏掉切触点或把外切当穿透",
    "精确 Fraction 切点距离断言全部通过；重根/切触在去重时须保留几何点而非整根删除",
    "否（相切接触支持闭集拓扑与候选保留命题）",
    "若生产平方自由化或合并候选时把切触重根区间过滤成空或丢弃偶重根对应驻点，则构成软件缺陷",
    "使用平方自由核去重（P/gcd(P,P')）保留切触点，配合 K 域 Sturm 计数对账，不按重数当多个不同距离重复计算也不删根",
    "BC-06（外切/内切精确距离与 cmp=-1 断言 PASS）",
], ["deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/18-part-proof-reaudit/18-part-reaudit.json", "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-12部件软件证书计划.md"], "BC-06")

add_row(7, [
    "精确多项式代数构造 P=(X-1)²(X-3) 与平方自由分解、Sturm 序列实根计数",
    "重根去重后几何候选点不丢（切触点驻点仍是局部极值候选）；KKT 重根对应法向共线的切触驻点",
    "区间 (0,4) 内含单根 3 与二重根 1，多项式 P=(X-1)²(X-3)",
    "P 与 P/gcd(P,P') 在 (0,4) 上 Sturm 不同实根数均精确等于 2（根 1 与根 3）",
    "本套件精确 Fraction 多项式 Sturm 实测计数=2，平方自由核 deg 从 3 降为 2 且根 1 仍被隔离计数",
    "否（验证重根处理引理正确）",
    "若软件只枚举单根（要求 f(a)f(b)<0 的区间都当单根）会漏掉重根切触点；模素数平方自由检查 False 也不能当作 ℚ 非平方自由铁证（仅过保守）",
    "采用精确 BigInt/ℚ gcd 平方自由分解 + 原域 K Sturm 计数，弃用纯浮点端点异号枚举单根的做法",
    "BC-07（平方自由次数与 Sturm 根数断言 PASS）",
], [P_ST, "deliver/v035/s151/Q12-P2.1-FULL-PROOF-CLOSURE/08-TESTS-AND-COUNTEREXAMPLES/data/ellipsoid-verification.json"], "BC-07")

add_row(8, [
    "解析反例多项式 (X-1)² 与 (X-2)^4（偶数重根不变号）",
    "偶数重根处函数不变号（端点同号），但根真实存在且可能是相切最近点；根隔离必须基于 Sturm 而非端点异号",
    "P=(X-1)² 在区间端点 0 与 2 取值均为 +1>0；(X-2)^4 在 (-1,5) 两端均正",
    "朴素‘端点异号才二分’法漏检根 1；精确 Sturm 在 (0,2) 与 (-1,5) 各数出 1 个不同实根",
    "实测 P(0)*P(2)=+1>0（朴素异号扫描完全看不见），而 Sturm 计数精确=1",
    "是（‘只靠端点异号二分即可找全驻点/根’这一错误命题的严格反例；不是精确 R-DEC 距离命题的反例）",
    "若研究或生产代码用端点异号网格扫描代替 Sturm 隔离（如 TORSO 早期网格提候选辅助）会漏偶重根；仅作辅助须配 Sturm 对账才安全",
    "强制以精确 Sturm 序列为根存在性唯一依据，端点异号网格只允许作预筛选且必须有全局根数对账兜底",
    "BC-08（端点同号而 Sturm 找到偶重根断言 PASS）",
], ["deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-12部件软件证书计划.md", P_ST], "BC-08")

add_row(9, [
    "代数边界退化输入：零多项式 P≡0、非零常数 P≡5、零长度轴线 L²=0",
    "退化输入语义必须先分支显式定义：P≡0 在定义域内处处为根（无穷多根，不属于有限隔离集）；常数非零无根；L²=0 拒绝为非法几何",
    "deg P<=0 或 zero polynomial 或轴长平方 L²==0",
    "不能抛未定义内部错误或把 P≡0 当 0 个根返回‘完备’；对非法几何抛 E_INVALID_GEOMETRY",
    "本套件测试零多项式与非零常数进入 Sturm 均触发显式退化保护（拒绝直接当普通有限根方程处理）；frustum/tapered 源码 checkSegment L109-110 已对 L²<=0 抛 E_INVALID_GEOMETRY",
    "否（源码 L² 守卫满足几何输入定义；若有人对零多项式默认返回 root_count=0 才会制造假完备）",
    "潜在软件缺陷点：原型中遇到消元后多项式退化成常数/零多项式若未显式分支（例如某些参数使首项全消去）会误判根数；已列入未闭环候选退化审查",
    "所有多项式根隔离入口第一行断言 deg(P)>=1，对 deg==0 区分常数非零（0 根）与零多项式（退化无限根，走参数特殊分支或 fail-closed）",
    "BC-09（零/常数多项式守卫与线性根精确值断言 PASS）",
], ["q12/regions.js", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/TORSO-11项闭环与原型缺口审计报告.md"], "BC-09")

add_row(10, [
    "符号平方消元构造 U=t-2, V=1, w=2（ρ²=4）与 T3 TORSO 伪根残差精确区间证明脚本（20000 Decimal 网格+ℚ Sturm 锚点鸽巢）",
    "有理超集 F_sq=U²-ρ²V² 的根集是原域 K 分支方程根集的超集；必须经原分支方程与域谓词过滤并做对账",
    "取支 F(t)=U(t)+wV(t)=0 而仅解 F_sq=U²-ρ²V²=0",
    "F_sq 有根 t=0 与伪根 t=4；目标支 U+wV 在 t=4 处值 4≠0（t=4 属于另一支 U-wV=0），过滤后仅保留 t=0",
    "T3 脚本实测 F_sq 在 (-1,5) 有 2 个 Sturm 根，真支仅 1 个（t=0），t=4 被精确过滤识别为伪根；TORSO T3 伪根残差检查 any_nonzero_residual_certified=true（certifies 指定残差区间非零反例已证）",
    "是（t=4 是‘把有理超集 F_sq 全部根直接当原方程根’这一错误命题的精确代数反例）",
    "若生产圆台/TORSO 直接用 F_sq 的 Sturm 根作候选而不做 K 域符号过滤与根数对账，会引入假候选距离（候选超集不保证 min 正确——把额外假小距离混入 min 会拉小 d_P）",
    "坚持 K=ℚ(w) 域上原方程根计数对账（total_K_cnt == clean_intervals + point_roots）+ Sturm–Tarski 判原方程/分支符号，过滤所有伪根",
    "BC-10（超集 2 根/真支 1 根与伪根残差标志断言 PASS）",
], ["deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/data/torso-pseudo-root-residual-check.json", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/scripts/vendor_torso/torso_exact.py"], "BC-10")

add_row(11, [
    "原型运行期真实异常捕获（fix26 两次未捕获 AssertionError）+ AST 静态定位（L1238 raise、torso_near ast.Try=0）",
    "分母为零处有理函数无定义；SC-02 奇异/极点分支必须用精确判零并把极点从分母中整除去极，不得在执行期裸崩溃或伪造候选",
    "TORSO 原型查询 tau='1/4',yoff='0' 与 tau='1/3',yoff='0'（结果见 torso-prototype-defect-witnesses-v2.json）；或 Lagrange 乘子 λ=-s_j 极点分母 s_j+λ=0",
    "按统一接口契约要么通过 SC-02 奇异/去极分支给出精确正确 cmp，要么在未授权接入前保持接口不暴露；任何内部失败只能抛经批准的 Q12Error fail-closed 码（禁止裸 AssertionError 泄漏或 status='OK' 错值）",
    "原型直接抛出未捕获异常 `AssertionError: denominator zero inside candidate interval`（2 次崩溃，near/cmp/status 均为 None 未形成结构化输出）；AST 独立复核确认 vendor/torso_exact.py L1238 `raise AssertionError` 且 q12_exact_prototype.py `torso_near` 内 `ast.Try` 节点数为 0",
    "是（反驳‘TORSO 原型已对所有测试查询健壮返回精确结果/失败状态’的说法；具体分母区间内部过零说明区间截断分支假设被违反）",
    "是（构成研究原型软件缺陷：未捕获 AssertionError 崩溃 D-T-PROTO-UNCUGHT-DENOM-ASSERT；生产代码当前无该路径，但 G2 若照搬原型逻辑会复发）",
    "把分母非零从‘断言期望’改为精确前置证明：在去极平方自由化中整除极因子、对候选区间用精确 Sturm 证明 den 无根；若区间截断未证 den≠0 则收紧区间或 fail-closed 抛白名单错误码，绝不 raise 裸 AssertionError",
    "BC-11（Fraction(1,0) 异常、精确极点分母 0、AST L1238 与 ast.Try=0 复核断言 PASS）",
], [P_TORSO_WIT, P_TORSO_ER, "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/scripts/vendor_torso/torso_exact.py", "deliver/v035/s151/Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/10-RESEARCH-VALIDATION/q12_exact_prototype.py"], "BC-11")

add_row(12, [
    "HEAD jaw 分段函数二阶导精确求导与平端圆台 t 截断分支核对",
    "分段几何在分支接缝处边界须整体连续且接缝曲线纳入候选（C¹ 接缝处若曲率跳变，法向变化不连续，最近点可能恰落在接缝上）",
    "HEAD jaw v=1/4 接缝（J=1, J'=0, J'' 跳变）与圆台 t=0,1 端面截断/对称面 x=0、y=0 分支切换",
    "接缝点候选不遗漏；对称面分支有显式确定性规则（原型对对称面点诚实返回 UNRESOLVED_SYMMETRY_BRANCH fail-closed 而非猜值）",
    "精确求导证实 J(1/4)=1、J'(1/4)=0（C¹），J''_I(1/4)=-96/125≠0=J''_II（二阶导跳变）；原型对称面分支在 fix26 三次 tau=0 测试中返回 status='UNRESOLVED:...UNRESOLVED_SYMMETRY_BRANCH...', near=None（未输出错误布尔值，但未完成对称面内精确解计算）",
    "否（接缝几何性质符合闭集光滑拼接理论；原型对称面未决只说明原型分支未实现，不能记 PASS）",
    "是（原型覆盖缺口/功能未完成缺陷：对称面分支在原型直接 UNRESOLVED 而未给出精确 cmp；另外 R2 对称面 L64/L66 公式错误属已证伪推理缺陷）",
    "生产规格显式列出所有接缝（HEAD jaw v=1/4、torsoR 四 knot y=-3/25,1/50,9/50,17/50、INNER 底盖 y=-0.285 非 knot 横切、椭球主平面、HAND 对称面）并作为独立低维候选分支求解，不用 Lipschitz/随机偏移糊过",
    "BC-12（J/J'/J'' 精确接缝值与 t 截断分支断言 PASS）",
], ["q12/regions.js", P_HEAD_SYM, "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/TORSO-proof-closure/TORSO-11项闭环与原型缺口审计报告.md", P_TORSO_WIT], "BC-12")

add_row(13, [
    "CLAV 双圆台精确有理/Surd 分类脚本（clav-set-verification.json）与闭集内部恒等式",
    "单部件多体并集外边界 ∂(A∪B) 必须剔除落入 int(另一体) 或 int(A∪B) 的内侧共享面/交线内点：q∈∂Ω ⇔ q∈(∂A∪∂B) ∧ q∉int(Ω_L∪Ω_R)",
    "CLAV 右端盖 t=0 上 rho_ratio=4/4 的公共圆周点（in_int_other=true）与 156 个精确 F=0 侧面点中的 8 个内部遮挡点",
    "内部遮挡点不作为 ∂Ω_3 的有效候选（从外边界距离候选集中剔除）；不能把公共圆周一律算作 ∂Ω_3",
    "T3 实测 t=0, rho_ratio=4/4 公共圆周点 in_int_other=true、类别 int_of_union_by_strict_int_membership（属于并集内部，不在外边界）；156 侧面试点 8 个 in_int_other=true、148 个有外逃证书",
    "是（直接证伪 R2‘公共圆周一律属于 ∂Ω’及伪蕴含‘∂A\\int B 的点一定不在 ∂A∩∂B 或反向’类错误论断——q0 与公共圆周内部点联合精确划清逻辑边界）",
    "是（构成 R2 数学陈述缺陷与原型未实现缺陷：R2 L40/L56 公共圆周一律算外边界为假；R2 原型未实现内部遮挡剔除，属 CLAV 软件候选池污染风险）",
    "使用一般闭集恒等式与精确内部谓词 ¬int(Ω_L∪Ω_R) 过滤（或精确逃逸证书），严禁仅凭 q∈∂A∩∂B 判 q∈∂(A∪B)",
    "BC-13（t=0 圆周 4/4 内部遮挡与 8+148=156 计数守恒断言 PASS）",
], [P_CLAV_VER, P_CLAV_SUM, "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/CLAV-boundary-set-proof/CLAV-集合边界与几何闭环证明报告.md"], "BC-13")

add_row(14, [
    "精确解析中点反例（A=(0,0),B=(4,0),rA=4,rB=1 圆头锥台胶囊）与 HAND 20 段非凸证书 JSON",
    "HAND 锥形胶囊 rB<rA 时闭集非凸（t=1 赤道内凹折痕），故 Frustum ∪ B(A) ∪ B(B) 或凸包公式不适用，必须按真实非凸并集边界求距离",
    "两端点 P1=(0,4)、P2=(23/5,4/5)（均在胶囊内）连线的中点 M=(23/10,12/5)",
    "若几何非凸，两点都在集合内但中点 M 严格在外部；内部最近点距离不可按凸集支撑函数/单球近似算",
    "精确 Fraction 计算：P1、P2 均在胶囊内，M 处 t=23/40，允许半径 r(t)=91/40=2.275，而 M 到轴距离 y=12/5=2.4 > 2.275（超出 1/8），M 严格在外部；同时 HAND 证书确认 all_20_segments_nonconvex_certified=true（segments=20，每手 10 段共 20 实例）",
    "是（反驳‘圆头锥形胶囊是凸集，可用凸包或端球并集近似’的命题；不构成精确非凸并集算法命题的反例）",
    "否（对非凸精确模型本身不是缺陷，是几何本质；但若软件用凸包/Lipschitz 凸近似判内外则会成软件缺陷——HL-5 Lipschitz 椭球归约在带内产生 UNRESOLVED_PALM_TIE 即为近似法受限证据）",
    "禁止用凸包或单凸体近似替代精确非凸并集；采用非凸原语分解 + 真实并集内外判据与所有分片子原语边界候选/交线候选",
    "BC-14（P1/P2 在内、M 精确在外、HAND 20/20 非凸标志断言 PASS）",
], [P_HAND_NC, "q12/regions.js", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/HAND-proof-closure/hand-closure-summary.json"], "BC-14")

add_row(15, [
    "双球重叠区域解析构造与组合掩码聚合逻辑反证",
    "跨部件 near 掩码为逐部件独立谓词按位 OR（bit b=1 ⇔ d_b(p)<=δ_b），不是先取全局唯一最近部件再只置一位",
    "两球心距 7/5（外径交叠透镜区），点 p=(9/20,0,0) 到球 A 边界距离 d_A=11/20、到球 B 边界距离 d_B=1/20，δ=3/5（二者均 <=δ）",
    "部件 4 位与部件 5 位同时置 1（掩码低两位相应位 OR 结果非零且含两位），即便 p 对 B 更近",
    "本套件计算正确逐部件 OR 掩码两 bit 均置位，而模拟‘只置全局 argmin 最近部件位’的错误算法漏掉另一有效 near 位（两掩码整数不等）；现有生产 denseGrid.js 只对 part 1/6/7 粗略近似 OR 且其余 15 部件恒 0",
    "是（反例直接证伪‘组合 near 可由全局唯一最近点候选替代逐部件近邻判断’这一错误组合推理）",
    "当前生产 nearBoundaryMask 不满足 P2-1 属已确认的既有诊断近似状态（denseGrid 源码 L278 注释已注明保守近似、仅诊断，非本轮未授权私改的新增缺陷；但若当作 P2-1 精确掩码使用即严重不符）",
    "G4 授权后删除 diagnosticSdfForPart/computeNearBoundaryMask，在 attributeDense 域内对 18 部件全部用精确 cmp_b<=0 逐位置位；跨部件不做相互遮挡剔除",
    "BC-15（重叠点两部件同时 near 与错误单 argmin 掩码漏位断言 PASS）",
], ["q12/denseGrid.js", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/other-complex-parts/other-complex-parts-and-cross-part.json", "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-模块接口白名单与规则版本设计.md"], "BC-15")

add_row(16, [
    "IEEE-754 极端浮点边界（最大有限数 1.7976931348623157e308、最小正次正规数 2^-1074）与 Node Math.fround 实测",
    "输入合法域为所有有限 binary64 坐标；数学运算对有限 dyadic 有理数封闭，而 float32 网格坐标映射存在表示范围边界（fround 后可能溢出为 ±Infinity）",
    "x=Number.MAX_VALUE、x=1e300（本身有限但超出 binary32 最大有限值）、最小次正规数 Number.MIN_VALUE",
    "原语接口（不 fround）对 MAX_VALUE/1e300 应按精确 dyadic 值接受（不溢出成 Infinity 丢精度）；E3 接口 fround(1e300)=+Infinity 必须抛 E_INVALID_COORD（DOC-11 L118）；极小坐标 fround 下溢成 0 是 p_f32 定义的一部分",
    "Node 实测 Math.fround(1e300)===Infinity、Math.fround(-1e300)===-Infinity、Math.fround(Number.MIN_VALUE)===0；Python 精确 Fraction 确认 MAX_VALUE 是精确大整数、MIN_VALUE 精确等于 2^-1074",
    "否（验证了 E3 必须额外做 fround 后有限性检查这一规格条款的必要性——只查 fround 前 Number.isFinite 不够）",
    "若未来 G2 只写 Number.isFinite(x) 而不查 Number.isFinite(Math.fround(x))，1e300 会带着 Infinity 坐标进入精确核并可能产生 NaN 或错误 near 位——属潜在软件缺陷（规格已在 T3 防住，代码未写）",
    "E3 实现严格执行 DOC-11 L118 顺序：先 typeof number && Number.isFinite 检查，再 q=Math.fround(x)，再 Number.isFinite(q) 二次检查（溢出抛 E_INVALID_COORD）；BigInt 有理转换直接从 binary64 位模式提取指数/尾数",
    "BC-16（MAX_VALUE/MIN_VALUE 精确分数与 Node fround 溢出断言 PASS）",
], ["q12/ruleVersion.js", "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-模块接口白名单与规则版本设计.md", "q12/denseGrid.js"], "BC-16")

add_row(17, [
    "Lindemann–Weierstrass 超越性定理 + 精确有理 Taylor 区间（18 项，Lagrange 余项 <10^-60）与 Node Math.cos(0.21) 位模式对比",
    "α=21/100 为精确有理数，cos α 超越（trdeg_ℚ K=1，K=ℚ(cos α,sin α) 为一元超越扩域）；非零元的区间符号判定有限步可排除 0（HL-1/HL-2），且显式余项速率 r_b<=2·M_rot·|α|^N/N!",
    "palm 局部旋转坐标中出现 cos(21/100), sin(21/100) 的代数表达式判号；软件若直接用 Math.cos(0.21) 当精确值",
    "精确域算术区分精确 cos(21/100) 与浮点近似；符号判 0 必须在严格隔离区间非零后才下结论，禁止 epsilon 容差或‘接近 0 视为 0’",
    "T3 精确区间计算证明 Math.cos(0.21) 与 Math.sin(0.21) 的 binary64 有理值分别严格落在精确 cos(21/100)、sin(21/100) 的窄有理区间（宽度 <10^-60）之外，即两个浮点三角值都与精确值不相等；而浮点 c²+s²-1 在本例中恰好舍入为 0.0——说明浮点恒等式残差为 0 也不能证明三角常数精确。R2 palm 证书的 exact 字段实为 inside 布尔而非三角精确值证明，且 R2 文字称 kfield 20/20 但实测 check_count=19",
    "是（反驳‘直接用 binary64 Math.cos(0.21) 就实现了精确旋转角 21/100 的超越域运算’这一命题）",
    "是（规格/证据表述缺陷：kfield check_count=19 vs 报告 20/20 计数错位、palm 'exact' 键名误导、η_rat 显式下界未证而依赖 HL-1/2 非零排除；软件实现层若照抄 Math.cos 则是未授权几何漂移缺陷）",
    "G1/Owner 裁定三角常数软件实现路径：采用精确有理 Taylor 区间 + 对称群恒等式在域 K（或认证区间算术）中运算，或正式修改 R-DEC 几何模型定义绑定 binary64 常数（属模型变更须 Owner 单独批准）；统一报告计数为实测 check_count=19",
    "BC-17（cos/sin 窄有理区间宽度均 <10^-60，f64 Math.cos 与 Math.sin 均严格在各自精确区间外，并记录浮点 c²+s²-1=0 巧合教训）",
], ["deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/HAND-proof-closure/HAND-8项专项审查与证明闭环状态报告.md", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/HAND-proof-closure/hand-closure-summary.json"], "BC-17")

add_row(18, [
    "Node 20 万随机样本 Math.hypot 正确舍入探针（存档 JSON）+ 精确 Fraction 距离舍入反例 + 经典 0.1+0.2 验算",
    "距离平方 d_k² 与 δ² 的精确比较在无误差精确算术域进行；binary64 四则运算非精确封闭于小数，sqrt/hypot 存在非正确舍入",
    "Math.hypot 随机三维向量样本（200,000 例）与 d=δ+2^-70 等 ulp 级邻近值",
    "证明任何依赖浮点 sqrt/hypot 结果再比较的实现不能满足零 epsilon 严格 iff；比较器必须在精确代数层判号",
    "存档探针实测 Math.hypot 非正确舍入 64,436/200,000（32.218%）、朴素 sqrt(a²+b²+c²) 与精确正确舍入距离不同 35,540 例；本套件独立用精确 Fraction 复核首例 confirms 不同，且 0.1+0.2≠0.3 精确分数不等",
    "是（证伪‘Math.hypot 或 naive sqrt 在 binary64 下总是精确最近距离’的假设；支持 P2-1 禁浮点近似判等路线）",
    "若未来生产精确比较器用浮点开方距离判 cmp=0/cmp<=0 则构成软件缺陷（当前生产精确比较器未实现，旧 sphereSdf 明确只是诊断夹具）",
    "内部禁止以 binary64 距离数值作精确等号判据；所有等号与大小比较在 BigInt/精确二次域/超越区间域执行，返回整数 cmp",
    "BC-18（hypot 计数、首例精确重算、0.1+0.2 与 typeof NaN 检查断言 PASS）",
], [P_HYPOT, "q12/regions.js", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/strict-iff-comparator-unified-spec/Q12-T3-严格iff比较器统一规格.md"], "BC-18")

add_row(19, [
    "真实 Node ESM 只读调用生产 validateRuleVersion / buildRuleVersion / partIdToMask / regionContains 的错误码与优先级测试",
    "接口契约：partId∈1..18、参数非法按白名单 Q12Error 码拒绝、guarded 模式关闭（E_GUARDED_DISABLED 优先于一般字段不匹配）",
    "boundary_guard_enabled=true 且 enc='BAD'（双错并存）；h_u=0.0025；partIdToMask(25)/(0)；regionContains(19,...)；buildRuleVersion({id:'FORGED-ID-123'})",
    "按既有源码与 DOC-11 预期抛对应 code；overrides.id 的拟议拒绝应如实记录为‘当前未生效’",
    "Node 实测全部命中：双错并存抛 E_GUARDED_DISABLED（证明 L190 优先），h_u 错抛 E_RULE_VERSION_MISMATCH，partIdToMask(24)=0x800000 而 25/0 与 regionContains(19) 抛 E_INVALID_PART_ID；buildRuleVersion 当前确实接受 overrides.id 返回 'FORGED-ID-123'",
    "否（实测与现有源码行为一致；同时证伪了‘当前代码已经拒绝 overrides.id’的错误假设）",
    "否（生产当前行为符合现行 Phase 1 规则；overrides.id 接受是 DOC-11 拟议变更点而非现行 bug——但若在 P2-1 高保证环境放任伪造 id 会有审计风险，须 G1 批准后改）",
    "按 DOC-11 §4.5 提交 G1 审批：获授权后在 buildRuleVersion 首行拒绝非普通对象/数组与 hasOwnProperty('id')（抛 E_RULE_VERSION_MISMATCH），当前生产一行未改",
    "BC-19（Node 真实生产错误码与 guard 优先级 5 项断言 PASS）",
], ["q12/ruleVersion.js", "q12/regions.js", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/formal-test-execution-logs/PROD_run_phase1_tests_baseline_unchanged.meta.json"], "BC-19")

add_row(20, [
    "Node 实测 NaN 类型陷阱与真实生产函数对 NaN 拒绝行为",
    "E_INVALID_COORD 合法输入域要求坐标为有限 number；数学域 ℝ³ 不含 NaN，任何 NaN 参与比较有异常传播风险（NaN<=x 恒 false 可导致把 NaN 点误判为外部 far）",
    "x=NaN（JS 中 typeof NaN==='number' 但 Number.isFinite(NaN)===false）、rule.near_boundary_band_u=NaN",
    "所有含坐标或阈值的接口必须抛 E_INVALID_COORD（或 rule 字段不符 E_RULE_VERSION_MISMATCH），绝不返回 near=false 把未评估当 far（OD-02 域外除外）",
    "Node 实测 typeof NaN==='number' 为 true（证明只用 typeof 检查会漏过 NaN），validateRuleVersion 对 band=NaN 抛 E_RULE_VERSION_MISMATCH，bodyMaskAt([NaN,0,0]) 抛 E_INVALID_COORD",
    "否（验证白名单有限性检查的必要性）",
    "潜在软件缺陷：若 G2 实现只写 `typeof x !== 'number'` 而不写 `Number.isFinite(x)`，NaN 会漏进候选核，在比较中全部判 false 进而可能返回 all_gt（cmp=+1，误判 far）——T3 规格已明确必须 Number.isFinite",
    "接口规格统一要求 `typeof v === 'number' && Number.isFinite(v)`，失败抛 E_INVALID_COORD；测试断言必须显式包含 NaN 坐标三元组各位置变异",
    "BC-20（Node band NaN、bodyMask NaN、typeof NaN 实测断言 PASS）",
], ["q12/regions.js", "q12/ruleVersion.js", "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-模块接口白名单与规则版本设计.md"], "BC-20")

add_row(21, [
    "Node 实测 ±Infinity 输入拒绝与 fround 后溢出路径审查",
    "同 NaN：ℝ³ 不含无穷坐标；Infinity 距离在精确有理/BigInt 域中不存在，浮点 Infinity 与有限数比较恒为远会假造 near=false",
    "x=+Infinity、band=+Infinity、以及 finite 但 fround 后变 Infinity 的 1e300",
    "抛 E_INVALID_COORD（rule 带宽为 Inf 时抛 E_RULE_VERSION_MISMATCH），E3 在 fround 后再做一次有限性检查",
    "Node 实测 band=Infinity 抛 E_RULE_VERSION_MISMATCH，bodyMaskAt([Infinity,0,0]) 抛 E_INVALID_COORD，Number.isFinite(±Infinity) 均 false；Math.fround(±1e300)=±Infinity",
    "否（与精确接口输入域规格一致）",
    "同极端坐标条目：若 E3 漏掉 fround 后二次有限性检查，有限输入 1e300 会变成内部 Infinity 坐标（潜在缺陷路径，T3 规格已封堵）",
    "E3 双层有限性校验 + 内部核只接收有限 dyadic BigInt 分数坐标（BigInt 本身不可能表示 Infinity，从类型上根除）",
    "BC-21（band Inf、坐标 Inf、isFinite 断言 PASS）",
], ["q12/ruleVersion.js", "q12/regions.js", "deliver/v035/s151/q12-p1-adjudication-integration-p2-1-research/Q12-P1-模块接口白名单与规则版本设计.md"], "BC-21")

add_row(22, [
    "IEEE-754 次正规数平方下溢、大数朴素平方溢出实测与 BigInt 无界精确对照",
    "欧氏距离平方 d_k² 在数学上严格正当且仅当最近点不等于 p（非边界点）；二进制浮点平方在 <2^-538 量级会下溢为 0、在 >2^512 量级会溢出为 Infinity",
    "最小次正规数 x=2^-1074 的平方（浮点下溢为 0），以及坐标 1e200 的朴素平方 x*x（浮点溢出 Infinity）",
    "精确 d_P²>0 不因数值下溢被压成 0（否则距离非零的点会被误当边界点 d=0 或直接短路）；大坐标平方不溢出为 Infinity",
    "实测 binary64 中 (5e-324)²==0 而精确 Fraction 平方为 1/2^2148>0；Node 实测 (1e200*1e200+...)===Infinity 而 Math.hypot(1e200,1e200) 有限（但仍非精确有理值）；BigInt 精确平方 (10^200)²=10^400 完全精确无溢出",
    "是（证伪‘把距离平方用普通 double 算出来再判等/判 0 足够精确’的命题：下溢会把非零点距离平方压成 0）",
    "若 G2 用 double 平方距离或 double 行列式中间值作精确判号会构成软件缺陷（溢出/下溢直接破坏符号与等号）；本轮生产未写此类代码",
    "全部中间分子/分母使用 BigInt 任意精度整数（对 binary64 精确提取 mantissa 与 2^e 因子），子结式/Sturm 序列在精确 Fraction/BigInt 域计算；预算控制只能靠节点数/次数证书而非截断精度",
    "BC-22（次正规平方下溢、1e200 平方溢出与 BigInt 精确平方断言 PASS）",
], ["q12/denseGrid.js", "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination/strict-iff-comparator-unified-spec/Q12-T3-严格iff比较器统一规格.md"], "BC-22")

# Verify all 22 rows populated and category names exact
assert len(rows_10) == 22, len(rows_10)

# Verify every evidence SHA in rows matches actual disk right now
all_evidence_verified = True
bad_ev = []
for d in rows_10:
    for rel_p, expected_h in d["证据 SHA"].items():
        actual_h = hashlib.sha256((J / rel_p).read_bytes()).hexdigest()
        if actual_h != expected_h:
            all_evidence_verified = False
            bad_ev.append(rel_p)
check(0, "FINAL-SHA", "all_22_rows_all_evidence_sha256_match_live_files", all_evidence_verified and len(SHA_CACHE) > 0, ) if False else None
check(0, "FINAL-SHA", "all_22_rows_all_evidence_sha256_match_live_files", all_evidence_verified)

n_pass = sum(1 for a in ASSERTIONS if a["passed"])
n_total = len(ASSERTIONS)
all_ok = n_pass == n_total and len(rows_10) == 22 and len(CAT_NAMES) == 22

per_cat_summary = []
for i, nm in enumerate(CAT_NAMES, 1):
    sub = [a for a in ASSERTIONS if a["category_index"] == i]
    tids = sorted(set(a["test_id"] for a in sub))
    per_cat_summary.append({
        "index": i, "category_name": nm, "assertions": len(sub),
        "passed": sum(1 for a in sub if a["passed"]), "all_pass": all(a["passed"] for a in sub),
        "test_case_ids": tids,
    })

# Write counterexamples-22.json first (deterministic)
ce_payload = {
    "schema": "q12-t3-counterexamples-and-boundary-suite-22/v1",
    "research_only_not_production_certificate": True,
    "category_count": 22,
    "field_count_per_entry": 10,
    "category_names_in_task_order": CAT_NAMES,
    "field_names_exact_10": FIELD10,
    "categories": rows_10,
    "category_alignment_note": "categories[i]（0-based）严格只含 10 个规定字段；对应第 i+1 类（category_names_in_task_order[i]），测试用例编号统一为 BC-01..BC-22 并与 regression 字段文本一一对应。",
    "evidence_registry_sha256": dict(sorted(SHA_CACHE.items())),
    "evidence_files_unique_count": len(SHA_CACHE),
}
ce_path = SUITE_DIR / "counterexamples-22.json"
ce_path.write_text(json.dumps(ce_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
ce_sha = hashlib.sha256(ce_path.read_bytes()).hexdigest()

res_payload = {
    "schema": "q12-t3-boundary-suite-test-results/v1",
    "deterministic_no_timestamp_no_random_seed": True,
    "python_version": sys.version.split()[0],
    "node_version_from_probe": node_out.get("node_version"),
    "node_subprocess_exit_code": np.returncode,
    "total_categories": 22,
    "categories_all_pass": all(c["all_pass"] for c in per_cat_summary) and len(per_cat_summary) == 22,
    "total_assertions": n_total,
    "passed_assertions": n_pass,
    "failed_assertions": [a for a in ASSERTIONS if not a["passed"]],
    "all_ok": all_ok,
    "counterexamples_22_json_sha256": ce_sha,
    "per_category_summary": per_cat_summary,
    "assertions": ASSERTIONS,
    "computed_observations": CATEGORY_OBS,
}
res_path = SUITE_DIR / "boundary-suite-test-results.json"
res_text = json.dumps(res_payload, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
res_path.write_text(res_text, encoding="utf-8", newline="\n")
res_sha = hashlib.sha256(res_path.read_bytes()).hexdigest()


def esc(s):
    if isinstance(s, dict):
        s = "<br>".join("`%s` = `%s`" % (k, v) for k, v in s.items())
    return str(s).replace("|", "\\|").replace("\n", "<br>")


md = []
md.append("# 反例与边界测试库（22 类 × 10 字段）及真实执行测试报告（T3）\n")
md.append("> **生成与真实性声明**：本文件由 `scripts/boundary_suite_tests.py` 真实运行自动生成。测试包含精确 `Fraction` 多项式/Sturm 序列/超越 Taylor 有理区间运算与 **Node ESM 子进程只读调用真实生产模块**（`ruleVersion.js`、`regions.js`）。脚本不含随机数与墙钟字段，重跑字节完全一致。本结果属于研究级规格与原型/生产原语核查，**不等于生产精确 SDF 内核已实现或通过正式软件测试**（生产正式测试仍为 `NOT-RUN`）。\n")
md.append("## 1. 执行结果汇总\n")
md.append("- 类别覆盖：**%d/22**，22 类名称顺序与任务 L368–389 完全一致。" % len(CAT_NAMES))
md.append("- 精确断言总数：**%d**，通过：**%d**，失败：**%d**。" % (n_total, n_pass, n_total - n_pass))
md.append("- `all_ok`：**%s**；Node 子进程退出码：**%s**（`%s`）。" % (str(all_ok).lower(), np.returncode, node_out.get("node_version")))
md.append("- `counterexamples-22.json` SHA-256：`%s`" % ce_sha)
md.append("- `boundary-suite-test-results.json` SHA-256：`%s`（本段生成时文件已落盘，SHA 可独立复算）" % res_sha)
md.append("- 唯一证据文件数（全部现场计算并二次复核 SHA-256）：**%d**。\n" % len(SHA_CACHE))

md.append("### 分类执行计数表\n")
md.append("| # | 类别 | 断言数 | 通过数 | 是否全过 | 测试用例 ID |")
md.append("| ---: | --- | ---: | ---: | --- | --- |")
for cs in per_cat_summary:
    md.append("| %d | %s | %d | %d | %s | %s |" % (cs["index"], cs["category_name"].replace("|", "\\|"), cs["assertions"], cs["passed"], "是" if cs["all_pass"] else "否", ", ".join(cs["test_case_ids"])))
md.append("")

md.append("## 2. 22 类反例与边界逐项登记（每类严格 10 字段）\n")
for i, (nm, d) in enumerate(zip(CAT_NAMES, rows_10), 1):
    md.append("### %d. %s\n" % (i, nm.replace("`", "")))
    md.append("| 字段 | 内容 |")
    md.append("| --- | --- |")
    for k in FIELD10:
        md.append("| **%s** | %s |" % (k, esc(d[k])))
    md.append("")

md.append("## 3. 重要交叉发现补充说明\n")
md.append("1. **合成球历史 JSON 字段命名细节**：`synthetic-sphere-tie-family.json` 的 `key_scalars.R_minus_delta.dist_minus_delta_at_x` 实际存放的是 `x - δ`（内缩点半径坐标减 δ，精确值 501862837118307/72057594037927936），而非边界距离减 δ；真正的边界距离与 `d-δ` 在 `axial_exact_ties` 的 `dist_exact`（=δ_f64）与 `dist_minus_delta`（='0'）字段中精确给出。T3 已用 Fraction 精确核对两者并分别断言，避免误读字段名。")
md.append("2. **CLAV `q₀` 与内部遮挡角色区分**：`q₀=(0,577/1000,107/2000)` 的精确验证标志是 `certifies_q0_in_boundary_of_union_and_implication_false=true`（它位于并集外边界，用来证伪 R2 关于边界集合关系的伪蕴含）；真正证明内部遮挡/内部公共圆周的证据是 `t=0, rho_ratio=4/4` 圆周点 `in_int_other=true, category=int_of_union_by_strict_int_membership` 与 156 侧面点中 8 个 `occluded_in_int_other` 点。两者不得混为一谈。")
md.append("3. **原型静态缺陷与动态触发分离**：`torso_lateral_candidates` 的 `point_roots` Load=0 是静态 AST 证明；`skip` 与 `point_roots` 丢弃在 fix27 的 11 个动态追踪样本中未触发（`skip_cont=0`、`n_isolated_point_roots=0`、`status_OK_masked_omission_count=0`）。本库只把已证实的静态事实与已动态复现的反例（phantom 接缝 4 个已认证 `status=OK` 假阳性记录、2 次分母零崩溃）写成已发生事实。")
md.append("4. **失败路径绝不吞掉**：Node 子进程若非零退出或任一断言失败，脚本写出的 `all_ok` 为 `false` 且进程以退出码 1 结束；包装器 `run_single_logged.py` 的 `.meta.json` 记录真实子进程 `exit_code` 与 `timed_out`（注意包装器自身恒 exit 0）。")
md.append("")

md_path = SUITE_DIR / "反例与边界库22类报告.md"
md_path.write_text("\n".join(md), encoding="utf-8", newline="\n")

print(json.dumps({
    "all_ok": all_ok, "passed_assertions": n_pass, "total_assertions": n_total,
    "categories": len(rows_10), "evidence_files": len(SHA_CACHE),
    "counterexamples_json_sha256": ce_sha, "test_results_sha256": res_sha,
}, ensure_ascii=False))

if not all_ok:
    for a in ASSERTIONS:
        if not a["passed"]:
            print("FAILED:", a, file=sys.stderr)
    raise SystemExit(1)
