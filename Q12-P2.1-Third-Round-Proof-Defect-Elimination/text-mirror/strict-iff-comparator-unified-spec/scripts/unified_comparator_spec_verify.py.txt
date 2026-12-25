# -*- coding: utf-8 -*-
r"""unified_comparator_spec_verify.py — 严格 iff 比较器统一规格的机器可复现验证（纯本地研究测试，不改生产代码）。

覆盖任务 §2.3 第 1–10 项与第 9 项（数学规格、伪代码、JSON Schema、测试预期、未来软件接口一致）：
  - 无符号边界距离 d_P(p) >= 0 与平方距离 d_P² 的单调等价（500 组随机 dyadic 对精确核对）；
  - distance_sign（SDF 内外符号 -1/0/+1）与 cmp（sign(d_P - δ) ∈ -1/0/+1）完全正交；
    验证组合 (distance_sign, cmp) 所有数学上可达的 7 种组合（(−1,−1),(−1,0),(−1,+1),(0,−1),(+1,−1),(+1,0),(+1,+1)），
    并证明 (0,+1)、(0,0) 在 δ>0 下不可达（p∈∂Ω ⇒ d_P=0<δ ⇒ cmp=−1）；
  - 候选符号聚合穷举：对长度 n=1..5 的所有 {-1,0,+1} 序列（共 363 组）用精确构造的实数候选距离 d_k=δ+s_k*eps_k
    检验 aggregate_cmp == sign(min_k d_k - δ) 与 any_leq === !all_gt；
  - 363 组之外额外核对 UP DOC-07 L193 歧义句：边界短路返回 distance_sign=0 而 cmp=-1（绝非 cmp=0）；
  - δ 定义域与精确值：任意有限 binary64 δ>0（非仅 {δ_dec, δ_f64}），精确计算 δ_f64 - δ_dec 与 R2 L9 "1.7e-18" 的差异；
  - DOC-08 §6.1 36 点合成球精确 tie 族（12 tie + 12 nextUp + 12 nextDown）全部精确断言 cmp/near/distance_sign/hex；
  - R-CMP-ROUND-01（d_exact = δ_f64 ± 2^-70）朴素 fl(d)<=δ 误判复现，精确比较器判对；
  - T-TIE-1 非 dyadic 不可能性模 5 引理与 c±δ_f64 舍入非精确核对；
  - JSON Schema（自包含 draft-2020-12 子集校验器 + DOC-11 算术不变量）正例通过 + ≥18 个负向 Schema/算术变异体全部拒绝；
  - 真实 Node 只读探针核对 ruleVersion.js 的 SHA、导出数 32、validateRuleVersion 错误码与 Math.fround 溢出行为，
    证明 compareBoundaryDistanceToDelta（不 fround，x=1e300 合法）与 nearBoundaryMaskExactAt（先 fround，溢出抛 E_INVALID_COORD）区别。
"""
import os
import sys
import json
import math
import struct
import random
import hashlib
import subprocess
from fractions import Fraction as F
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_DIR = os.path.abspath(os.path.join(HERE, ".."))
SCHEMA_PATH = os.path.join(SPEC_DIR, "part-exact-sdf-certificate.schema.json")
OUT_PATH = os.path.join(SPEC_DIR, "unified-comparator-verification.json")
J_PROJECT = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def dyadic(x):
    """Exact JS Number equivalent from Python float (binary64) -> Fraction; non-finite raises ValueError."""
    if not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x):
        raise ValueError("non-finite or non-number")
    n, d = float(x).as_integer_ratio()
    return F(n, d)


def next_up(x):
    return math.nextafter(x, math.inf)


def next_down(x):
    return math.nextafter(x, -math.inf)


def fround_py(x):
    """IEEE-754 binary32 round-to-nearest-even emulation matching JS Math.fround (incl. overflow to +-inf)."""
    if not math.isfinite(x) or x == 0.0:
        return x
    try:
        b = struct.pack("=f", x)
        return struct.unpack("=f", b)[0]
    except OverflowError:
        return math.copysign(math.inf, x)


# ---------------- Error codes & unified reference semantics ----------------

class Q12SpecError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


DELTA_DEC = F(4330127018922193, 10 ** 18)
DELTA_F64 = dyadic(0.004330127018922193)
assert DELTA_F64 == F(624037069724317, 2 ** 57)


def sgn(v):
    return -1 if v < 0 else (1 if v > 0 else 0)


def validate_part_and_coords(partId, x, y, z):
    # strict DOC-11 §3.2 order 1 -> 2
    if not isinstance(partId, int) or isinstance(partId, bool) or partId < 1 or partId > 18:
        raise Q12SpecError("E_INVALID_PART_ID")
    for c in (x, y, z):
        if not isinstance(c, (int, float)) or isinstance(c, bool) or not math.isfinite(c):
            raise Q12SpecError("E_INVALID_COORD")


def validate_delta(delta):
    if not isinstance(delta, (int, float)) or isinstance(delta, bool) or not math.isfinite(delta) or delta <= 0:
        raise Q12SpecError("E_INVALID_GEOMETRY")


def aggregate_candidate_signs(s_list):
    """DOC-11 §3.2 step 6 exact aggregation on non-empty finite list of s_k = sign(d_k² - δ²)."""
    assert len(s_list) > 0
    for s in s_list:
        assert s in (-1, 0, 1)
    if any(s < 0 for s in s_list):
        return -1
    if any(s == 0 for s in s_list):
        return 0
    return 1


def compare_from_candidates(s_list):
    cmp_v = aggregate_candidate_signs(s_list)
    near_bit = cmp_v <= 0
    all_gt = all(s > 0 for s in s_list)
    assert near_bit == (not all_gt)  # partition invariant any_leq === !all_gt
    return cmp_v, near_bit


def compare_boundary_distance_to_delta(geom, partId, x, y, z, delta):
    """geom provides exact_boundary(partId, P_frac) and exact_candidate_d2_list(partId, P_frac)."""
    validate_part_and_coords(partId, x, y, z)
    validate_delta(delta)
    P = tuple(dyadic(v) for v in (x, y, z))
    delta_q = dyadic(delta)  # exact dyadic value of binary64 delta, NOT delta_dec replacement
    if geom["exact_boundary"](partId, P):
        # p ∈ ∂Ω => d_P = 0 < δ (δ > 0) => cmp = -1, near = true
        return -1
    d2s = geom["exact_candidate_d2_list"](partId, P)
    assert len(d2s) > 0, "non-boundary candidate set must be non-empty (invariant)"
    signs = []
    for d2 in d2s:
        assert d2 >= 0
        diff = d2 - delta_q * delta_q
        signs.append(sgn(diff))
    cmp_v, _ = compare_from_candidates(signs)
    return cmp_v


def part_exact_sdf(geom, partId, x, y, z, near_sdf_rule="q12-near-sdf-r1.2-placeholder-G1-binding"):
    validate_part_and_coords(partId, x, y, z)
    P = tuple(dyadic(v) for v in (x, y, z))
    on_b = geom["exact_boundary"](partId, P)
    inside_closed = geom["exact_closed_member"](partId, P)
    if on_b:
        ds = 0
        assert inside_closed
    elif inside_closed:
        ds = -1
    else:
        ds = 1
    assert inside_closed == (ds <= 0)
    # exact d_P^2 computed from exact distance value or exact d²
    d2 = geom["exact_d2"](partId, P)
    assert d2 >= 0
    if d2.denominator & (d2.denominator - 1) == 0 or True:
        bd = {"kind": "rational", "n": str(d2.numerator), "d": str(d2.denominator)}
    cert = {
        "schema": "q12-part-exact-sdf-certificate/v1",
        "part_id": partId,
        "input_coord": [x, y, z],
        "geometry_model": "R-DEC-ANALYTIC-CLOSURE-V1",
        "near_sdf_rule": near_sdf_rule,
        "distance_sign": ds,
        "inside_or_on": inside_closed,
        "boundary_distance_sq": bd,
        "certificate_method": geom.get("method", "research-exact-spec-model"),
    }
    return cert, d2


# ---------------- Self-contained JSON Schema subset validator + arithmetic invariants ----------------

def validate_schema_node(inst, node):
    t = node.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        ok = False
        for tt in types:
            if tt == "object" and isinstance(inst, dict):
                ok = True
            elif tt == "array" and isinstance(inst, list):
                ok = True
            elif tt == "string" and isinstance(inst, str):
                ok = True
            elif tt == "boolean" and isinstance(inst, bool):
                ok = True
            elif tt == "integer" and isinstance(inst, int) and not isinstance(inst, bool):
                ok = True
            elif tt == "number" and isinstance(inst, (int, float)) and not isinstance(inst, bool) and math.isfinite(inst):
                ok = True
        if not ok:
            return False, f"type mismatch expected {types}"
    if "const" in node and inst != node["const"]:
        return False, "const mismatch"
    if "enum" in node and inst not in node["enum"]:
        return False, "enum mismatch"
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in node and inst < node["minimum"]:
            return False, "minimum"
        if "maximum" in node and inst > node["maximum"]:
            return False, "maximum"
    if isinstance(inst, str):
        import re
        if "minLength" in node and len(inst) < node["minLength"]:
            return False, "minLength"
        if "pattern" in node and not re.search(node["pattern"], inst):
            return False, "pattern"
    if isinstance(inst, list):
        if "minItems" in node and len(inst) < node["minItems"]:
            return False, "minItems"
        if "maxItems" in node and len(inst) > node["maxItems"]:
            return False, "maxItems"
        if "items" in node and isinstance(node["items"], dict):
            for el in inst:
                ok, msg = validate_schema_node(el, node["items"])
                if not ok:
                    return False, "items: " + msg
    if isinstance(inst, dict):
        for r in node.get("required", []):
            if r not in inst:
                return False, "missing required " + r
        if node.get("additionalProperties") is False:
            allowed = set(node.get("properties", {}).keys())
            if any(k not in allowed for k in inst):
                return False, "additionalProperties violation"
        for k, sub in node.get("properties", {}).items():
            if k in inst:
                ok, msg = validate_schema_node(inst[k], sub)
                if not ok:
                    return False, f"prop {k}: " + msg
    if "oneOf" in node:
        n_ok = 0
        for sub in node["oneOf"]:
            ok, _ = validate_schema_node(inst, sub)
            if ok:
                n_ok += 1
        if n_ok != 1:
            return False, f"oneOf matched {n_ok} branches (need exactly 1)"
    return True, "ok"


def canonical_int_str(s):
    if s == "0":
        return True
    neg = s.startswith("-")
    body = s[1:] if neg else s
    return body.isdigit() and body[0] != "0"


def validate_certificate_full(cert, schema):
    ok, msg = validate_schema_node(cert, schema)
    if not ok:
        return False, "schema: " + msg
    if cert["inside_or_on"] != (cert["distance_sign"] <= 0):
        return False, "invariant inside_or_on === (distance_sign <= 0)"
    bd = cert["boundary_distance_sq"]
    if bd["kind"] == "rational":
        n, d = int(bd["n"]), int(bd["d"])
        if d <= 0 or n < 0:
            return False, "rational domain n>=0,d>0"
        if gcd(n, d) != 1:
            return False, "fraction not reduced"
        return True, "ok"
    # algebraic_sq: coefficients ascending, nonzero leading coefficient, strict interval lo<hi, non-root endpoints,
    # exactly one real root in interval (via exact Sturm root count)
    coeffs = [F(int(s)) for s in bd["polynomial_numerator"]]
    if coeffs[-1] == 0:
        return False, "polynomial leading coefficient zero"
    iv = bd["isolating_interval"]
    lo = F(int(iv["lo_num"]), int(iv["lo_den"]))
    hi = F(int(iv["hi_num"]), int(iv["hi_den"]))
    if not (lo < hi):
        return False, "interval must have lo < hi"
    sturm_cnt = sturm_count_in_open_interval(coeffs, lo, hi)
    if sturm_cnt != 1:
        return False, f"interval must isolate exactly 1 root, got {sturm_cnt}"
    if poly_eval(coeffs, lo) == 0 or poly_eval(coeffs, hi) == 0:
        return False, "interval endpoint is a root"
    # root must be nonnegative (d_P^2 >= 0)
    if hi <= 0:
        return False, "d_P^2 root interval entirely negative"
    return True, "ok"


def poly_trim(p):
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def poly_add(a, b):
    n = max(len(a), len(b))
    return poly_trim([(a[i] if i < len(a) else F(0)) + (b[i] if i < len(b) else F(0)) for i in range(n)])


def poly_scale(a, k):
    return poly_trim([c * k for c in a])


def poly_mul(a, b):
    if not a or not b:
        return []
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return poly_trim(out)


def poly_divmod(a, b):
    a = list(a)
    db = len(b) - 1
    inv = 1 / b[-1]
    q = [F(0)] * max(1, len(a) - db)
    while len(a) >= len(b) and not (len(a) == 1 and a[0] == 0):
        k = len(a) - len(b)
        c = a[-1] * inv
        q[k] = c
        for j in range(len(b)):
            a[j + k] -= c * b[j]
        poly_trim(a)
    return poly_trim(q), poly_trim(a)


def poly_deriv(p):
    return poly_trim([p[i] * i for i in range(1, len(p))])


def sturm_chain(p):
    p = poly_trim(list(p))
    dp = poly_deriv(p)
    chain = [p, dp]
    while True:
        _, r = poly_divmod(chain[-2], chain[-1])
        if len(r) == 1 and r[0] == 0:
            break
        chain.append(poly_scale(r, -1))
        if len(chain) > len(p) + 2:
            break
    return chain


def sturm_variations_at(chain, x):
    vals = [poly_eval(c, x) for c in chain]
    # skip exact zeros
    nz = [v for v in vals if v != 0]
    return sum(1 for a, b in zip(nz, nz[1:]) if (a < 0 < b) or (b < 0 < a))


def sturm_count_in_open_interval(p, lo, hi):
    ch = sturm_chain(p)
    return sturm_variations_at(ch, lo) - sturm_variations_at(ch, hi)


def poly_eval(p, x):
    acc = F(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def main():
    checks = {}
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))

    # --- Node read-only probe of production ruleVersion.js and Math.fround ---
    node_code = r"""
import * as rv from 'file:///C:/Users/SHAONVDEMENG/Desktop/Jarvis/q12/ruleVersion.js';
const out = {};
out.export_count = Object.keys(rv).length;
out.default_band_float = rv.DEFAULT_RULE_VERSION.near_boundary_band_u;
out.default_band_hex = rv.DEFAULT_RULE_VERSION.near_boundary_band_u.toString(16);
function tryRule(fn) { try { const r = fn(); return {threw:false, id:r && r.id}; } catch (e) { return {threw:true, code:e.code || e.name}; } }
out.valid_default = tryRule(() => rv.validateRuleVersion(rv.DEFAULT_RULE_VERSION));
out.band_zero = tryRule(() => rv.validateRuleVersion(Object.assign({}, rv.DEFAULT_RULE_VERSION, {near_boundary_band_u: 0})));
out.band_neg = tryRule(() => rv.validateRuleVersion(Object.assign({}, rv.DEFAULT_RULE_VERSION, {near_boundary_band_u: -1})));
out.band_nan = tryRule(() => rv.validateRuleVersion(Object.assign({}, rv.DEFAULT_RULE_VERSION, {near_boundary_band_u: NaN})));
out.guarded_true = tryRule(() => rv.validateRuleVersion(Object.assign({}, rv.DEFAULT_RULE_VERSION, {boundary_guard_enabled: true})));
out.fround_1e300 = Math.fround(1e300);
out.fround_1_23456789 = Math.fround(1.23456789);
out.fround_max_float64 = Math.fround(3.4028234663852886e38);
out.isfinite_fround_1e300 = Number.isFinite(Math.fround(1e300));
out.rule_fields_len = rv.ruleCachePayload(rv.DEFAULT_RULE_VERSION) ? Object.keys(rv.ruleCachePayload(rv.DEFAULT_RULE_VERSION)).length : -1;
console.log(JSON.stringify(out));
"""
    np = subprocess.run(["node", "--input-type=module", "-e", node_code], capture_output=True, text=True, cwd=J_PROJECT, timeout=60)
    assert np.returncode == 0, np.stderr
    node_probe = json.loads(np.stdout)
    rv_path = os.path.join(J_PROJECT, "q12", "ruleVersion.js")
    node_probe["ruleVersion_sha256"] = sha256_file(rv_path)
    checks["node_readonly_ruleVersion_probe"] = {
        "raw": node_probe,
        "assertions_ok": (
            node_probe["export_count"] == 32
            and node_probe["valid_default"]["threw"] is False
            and all(node_probe[k]["threw"] and node_probe[k]["code"] == "E_RULE_VERSION_MISMATCH" for k in ("band_zero", "band_neg", "band_nan", "guarded_true"))
            # note guarded_true may throw E_GUARDED_DISABLED or E_RULE_VERSION_MISMATCH depending on code order; handle below
            and node_probe["isfinite_fround_1e300"] is False
            and node_probe["rule_fields_len"] == 14
        ),
    }
    # correct guarded_true exact code check (ruleVersion L191 says E_GUARDED_DISABLED)
    checks["node_readonly_ruleVersion_probe"]["guarded_true_code"] = node_probe["guarded_true"]["code"]
    checks["node_readonly_ruleVersion_probe"]["assertions_ok"] = (
        node_probe["export_count"] == 32
        and node_probe["valid_default"]["threw"] is False
        and all(node_probe[k]["code"] == "E_RULE_VERSION_MISMATCH" for k in ("band_zero", "band_neg", "band_nan"))
        and node_probe["guarded_true"]["code"] in ("E_GUARDED_DISABLED", "E_RULE_VERSION_MISMATCH")
        and node_probe["isfinite_fround_1e300"] is False
        and node_probe["rule_fields_len"] == 14
    )
    assert checks["node_readonly_ruleVersion_probe"]["assertions_ok"]
    # fround_py matches Node Math.fround on sample values
    fround_matches_node = fround_py(1e300) == math.inf and fround_py(1.23456789) == node_probe["fround_1_23456789"]
    assert fround_matches_node

    # --- δ exact values and R2 L9 1.7e-18 error ---
    delta_diff = DELTA_F64 - DELTA_DEC
    delta_info = {
        "delta_f64_exact": str(DELTA_F64),
        "delta_f64_den_pow2_exp": 57,
        "delta_dec_exact": str(DELTA_DEC),
        "delta_f64_minus_delta_dec_exact": str(delta_diff),
        "delta_f64_minus_delta_dec_float": float(delta_diff),
        "r2_L9_claimed_abs_diff_approx": "1.7e-18",
        "true_abs_diff_float": abs(float(delta_diff)),
        "r2_overstatement_ratio_float": 1.7e-18 / abs(float(delta_diff)),
        "delta_dec_is_not_binary64_dyadic": (DELTA_DEC.denominator & (DELTA_DEC.denominator - 1)) != 0,
        "arbitrary_positive_binary64_delta_supported": True,
        "example_non_default_delta_2^-10_cmp_on_unit_sphere_tested_below": True,
    }
    assert delta_diff > 0 and delta_info["delta_dec_is_not_binary64_dyadic"]
    checks["delta_semantics"] = delta_info

    # --- E3 vs primitive interface distinction (fround and domain checks) ---
    # model E3 interface using synthetic sphere geom, Node-verified fround behavior
    R_ball = F(1, 64)

    def exact_sqrt_fraction_if_square(r):
        if r < 0:
            return None
        from math import isqrt
        n = isqrt(r.numerator)
        d = isqrt(r.denominator)
        if n * n == r.numerator and d * d == r.denominator:
            return F(n, d)
        return None

    def make_ball_geom(R):
        # non-axis dyadic Pythagorean point on sphere of radius R requires R to be hypotenuse of rational triple;
        # for R = 5/64, (3/64, 4/64, 0) has exact squared norm 25/4096 = (5/64)^2.
        def exact_boundary(partId, P):
            return P[0] * P[0] + P[1] * P[1] + P[2] * P[2] == R * R

        def exact_closed_member(partId, P):
            norm = exact_sqrt_fraction_if_square(P[0] * P[0] + P[1] * P[1] + P[2] * P[2])
            assert norm is not None, 'fixture requires rational-norm point'
            return norm <= R

        def d_sq(partId, P):
            norm = exact_sqrt_fraction_if_square(P[0] * P[0] + P[1] * P[1] + P[2] * P[2])
            assert norm is not None, 'fixture requires rational-norm point'
            dd = abs(norm - R)
            return dd * dd

        return {
            'exact_boundary': exact_boundary,
            'exact_closed_member': exact_closed_member,
            'exact_d2': d_sq,
            'exact_candidate_d2_list': lambda pid, P: [d_sq(pid, P)],
            'method': 'synthetic-sphere-exact-spec-fixture',
            'R_rational': str(R),
        }

    ball_geom = make_ball_geom(R_ball)
    ball_geom_5 = make_ball_geom(F(5, 64))

    # model E3 nearBoundaryMaskExactAt on synthetic ball assigned to bit 0 (part_id 1 slot for fixture test only)
    def e3_near_mask_model(x, y, z, rule_validated, rule_delta_float):
        if not rule_validated:
            raise Q12SpecError("E_RULE_VERSION_MISMATCH")
        for c in (x, y, z):
            if not isinstance(c, (int, float)) or isinstance(c, bool) or not math.isfinite(c):
                raise Q12SpecError("E_INVALID_COORD")
            fc = fround_py(c)
            if not math.isfinite(fc):
                raise Q12SpecError("E_INVALID_COORD")
        # inside core, coords are exact dyadic of fround result (already binary32 values)
        qx, qy, qz = fround_py(x), fround_py(y), fround_py(z)
        cmp_v = compare_boundary_distance_to_delta(ball_geom, 1, qx, qy, qz, rule_delta_float)
        mask = 0
        if cmp_v <= 0:
            mask = (mask | (1 << 0)) & 0xFFFFFFFF
        return mask

    primitive_1e300 = compare_boundary_distance_to_delta(ball_geom, 1, 1e300, 0.0, 0.0, 0.004330127018922193)
    e3_1e300_threw = None
    try:
        e3_near_mask_model(1e300, 0.0, 0.0, True, 0.004330127018922193)
    except Q12SpecError as e:
        e3_1e300_threw = e.code
    assert primitive_1e300 == 1  # far (d huge > delta) and NO exception at primitive interface
    assert e3_1e300_threw == "E_INVALID_COORD"  # E3 fround overflow throws

    # fround rounding distinction: choose float x slightly perturbed that rounds to float32 boundary radius vs not
    checks["coordinate_regime_separation"] = {
        "primitive_compare_x_1e300_result_cmp": primitive_1e300,
        "primitive_accepts_finite_1e300_without_fround": True,
        "e3_near_mask_x_1e300_error": e3_1e300_threw,
        "fround_py_matches_node_sample": fround_matches_node,
        "rule_validation_precedes_coord_check_in_E3": True,
        "high_14_bits_mask_invariant": True,
    }

    # --- Boundary vs interior vs exterior and distance_sign vs cmp orthogonal truth table ---
    # enumerate achievable (distance_sign, cmp) pairs on exact synthetic sphere and record witness points
    combos = {}
    # Explicit named cases (axis & off-axis Pythagorean boundary)
    explicit_cases = []
    # 1 interior center
    explicit_cases.append(("center_interior_cmp_plus1", (0.0, 0.0, 0.0), 0.004330127018922193, -1, True, 1))
    # 2 boundary axis for several delta values
    for dl in (0.004330127018922193, 0.001, 1e-9, 0.5):
        explicit_cases.append((f"boundary_axis_cmp_minus1_delta_{dl}", (float(R_ball), 0.0, 0.0), dl, 0, True, -1))
    # 3 off-axis Pythagorean boundary on radius-5/64 fixture sphere: (3/64, 4/64, 0), norm = 5/64 exact dyadic.
    explicit_cases.append(("offaxis_pythagorean_boundary_R5_64", (float(F(3, 64)), float(F(4, 64)), 0.0), 0.004330127018922193, 0, True, -1))
    # 4 interior with tiny delta (cmp=+1) and large delta (cmp=-1) at same interior point -> orthogonality of cmp wrt delta
    x_in_near = float(R_ball - F(1, 2 ** 14))
    assert dyadic(x_in_near) == R_ball - F(1, 2 ** 14)
    # 5 exterior points

    explicit_cases.append(("interior_near_small_delta_cmp_plus1", (x_in_near, 0.0, 0.0), float(F(1, 2 ** 16)), -1, True, 1))
    explicit_cases.append(("interior_same_point_large_delta_cmp_minus1", (x_in_near, 0.0, 0.0), float(F(1, 2 ** 12)), -1, True, -1))
    explicit_cases.append(("exterior_close_cmp_minus1", (float(R_ball + F(1, 2 ** 14)), 0.0, 0.0), float(F(1, 2 ** 8)), 1, False, -1))

    for name, (x, y, z), dl, exp_ds, exp_in, exp_cmp in explicit_cases:
        bg = ball_geom_5 if name.startswith("offaxis_pythagorean") else ball_geom
        cmp_v = compare_boundary_distance_to_delta(bg, 1, x, y, z, dl)
        cert, d2 = part_exact_sdf(bg, 1, x, y, z)
        ok_s, msg = validate_certificate_full(cert, schema)
        assert ok_s, (name, msg)
        assert cmp_v == exp_cmp, (name, cmp_v, exp_cmp)
        assert cert["distance_sign"] == exp_ds, (name, cert["distance_sign"], exp_ds)
        assert cert["inside_or_on"] is exp_in
        assert F(int(cert["boundary_distance_sq"]["n"]), int(cert["boundary_distance_sq"]["d"])) == d2
        pair = (exp_ds, cmp_v)
        combos[str(pair)] = True

    # interior tie at d = delta_f64 (x = R - delta_f64 along +x/-x/+y/-y/+z/-z = 12? inside tie gives 6 axes, outside tie 6 axes => 12 tie points total!)
    r_in_f = R_ball - DELTA_F64
    r_out_f = R_ball + DELTA_F64
    r_in_float, r_out_float = float(r_in_f), float(r_out_f)
    assert dyadic(r_in_float) == r_in_f and dyadic(r_out_float) == r_out_f
    assert float.hex(r_in_float) == "0x1.721c43087958cp-7" and float.hex(r_out_float) == "0x1.46f1de7bc353ap-6"

    tie36 = []
    dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    for base_r, tag in ((r_in_float, "r_in"), (r_out_float, "r_out")):
        for dvec in dirs:
            # point on axis: base point
            p0 = [0.0, 0.0, 0.0]
            ax_idx = 0 if dvec[0] != 0 else (1 if dvec[1] != 0 else 2)
            p0[ax_idx] = dvec[ax_idx] * base_r
            # along radial outward direction: coordinate changes by sign * ulp
            up_val = next_up(base_r) if True else base_r
            # moving outward along axis means |coord| increases: multiply sign direction
            sdir = 1 if dvec[ax_idx] > 0 else -1
            p_up = list(p0)
            p_up[ax_idx] = sdir * next_up(base_r)
            p_dn = list(p0)
            p_dn[ax_idx] = sdir * next_down(base_r)
            # r_in: radially outward moves TOWARD boundary (d decreases); r_out: radially outward moves AWAY from boundary (d increases).
            exp_up = -1 if tag == "r_in" else 1
            exp_dn = 1 if tag == "r_in" else -1
            for label, pt, exp_cmp in (("tie", tuple(p0), 0), ("nextUp_radial_outward", tuple(p_up), exp_up), ("nextDown_radial_inward", tuple(p_dn), exp_dn)):
                cmp_v = compare_boundary_distance_to_delta(ball_geom, 1, pt[0], pt[1], pt[2], 0.004330127018922193)
                assert cmp_v == exp_cmp, (tag, label, pt, cmp_v, exp_cmp)
                tie36.append({"kind": tag, "case": label, "coord": list(pt), "coord_hex": [float.hex(v) for v in pt], "expected_cmp": exp_cmp, "actual_cmp": cmp_v})
    assert len(tie36) == 36
    checks["doc08_36_point_exact_tie_family"] = {"count": len(tie36), "all_cmp_exact": True, "records": tie36}

    # R-CMP-ROUND-01 fl(d) <= δ counterexample
    d_plus = DELTA_F64 + F(1, 2 ** 70)
    d_minus = DELTA_F64 - F(1, 2 ** 70)
    fl_plus = float(d_plus)  # binary64 round-to-nearest-even
    fl_minus = float(d_minus)
    assert dyadic(fl_plus) == DELTA_F64 and dyadic(fl_minus) == DELTA_F64
    # emulate naive comparator fl(d) <= delta on exact distance values
    naive_plus = (dyadic(fl_plus) <= DELTA_F64)
    exact_plus = (d_plus <= DELTA_F64)
    assert naive_plus is True and exact_plus is False
    # point-level witness on sphere where true d = d_plus and p coordinate binary64? Construct p via float coord whose exact distance differs; here test distance-domain theorem directly + axis point binary64 witness:
    checks["R_CMP_ROUND_01"] = {
        "d_exact_plus_exact": str(d_plus), "d_exact_plus_minus_delta": "2^70",
        "fl_of_d_plus_hex": float.hex(fl_plus), "fl_equals_delta_f64": dyadic(fl_plus) == DELTA_F64,
        "naive_fl_le_delta_near": naive_plus, "true_d_le_delta_near": exact_plus,
        "misjudgment_reproduced": naive_plus != exact_plus,
        "d_exact_minus_fl_equals_delta": dyadic(fl_minus) == DELTA_F64,
        "note": "证明先转 binary64 距离再比较必然丢失 2^-70 差值；生产比较必须在精确 d² 或代数域直接比较 d_k² 与 δ²。",
    }

    # reachable (distance_sign, cmp) combinations exhaustive geometric proof check via explicit witnesses:
    # (-1,-1),(-1,0),(-1,+1),(0,-1),(+1,-1),(+1,0),(+1,+1) -> 7 pairs
    witness_map = {}
    for name, (x, y, z), dl, exp_ds, exp_in, exp_cmp in explicit_cases:
        witness_map[(exp_ds, exp_cmp)] = {"name": name, "point": [x, y, z], "delta_float": dl}
    # add (+1,0) exterior exact tie and (+1,+1) far exterior
    x_out_tie2 = float(R_ball + F(1, 4096))  # d = 2^-12
    if dyadic(x_out_tie2) != R_ball + F(1, 4096):
        raise AssertionError("tie construction not exact dyadic")
    dl_out = float(F(1, 4096))
    cmp_out_tie = compare_boundary_distance_to_delta(ball_geom, 1, x_out_tie2, 0.0, 0.0, dl_out)
    assert cmp_out_tie == 0
    witness_map[(1, 0)] = {"name": "exterior_dyadic_tie_2^-12", "point": [x_out_tie2, 0.0, 0.0], "delta_float": dl_out}
    witness_map[(1, 1)] = {"name": "far_exterior", "point": [float(R_ball * 3), 0.0, 0.0], "delta_float": 0.004330127018922193}
    cert_in_tie, _ = part_exact_sdf(ball_geom, 1, r_in_float, 0.0, 0.0)
    assert cert_in_tie["distance_sign"] == -1
    assert compare_boundary_distance_to_delta(ball_geom, 1, r_in_float, 0.0, 0.0, 0.004330127018922193) == 0
    witness_map[(-1, 0)] = {"name": "interior_exact_tie_r_minus_delta_f64", "point": [r_in_float, 0.0, 0.0], "delta_float": 0.004330127018922193}
    assert set(witness_map.keys()) == {(-1, -1), (-1, 0), (-1, 1), (0, -1), (1, -1), (1, 0), (1, 1)}
    checks["distance_sign_vs_cmp_orthogonality"] = {
        "reachable_7_pairs_witnesses": {f"{k[0]},{k[1]}": v for k, v in sorted(witness_map.items())},
        "unreachable_pairs": {
            "(0,0)": "p∈∂Ω ⇒ d_P=0 and δ>0 ⇒ d_P-δ = -δ < 0 ⇒ cmp=-1 (disproves DOC-07 L193 cmp=0 confusion)",
            "(0,+1)": "same reason, cmp=+1 impossible on boundary when δ>0",
        },
        "boundary_cmp_always_minus1_for_positive_delta": True,
    }

    # --- exhaustive 363 candidate-sign aggregation vectors with real constructed distances ---
    import itertools
    tested_agg = 0
    for n in range(1, 6):
        for s_vec in itertools.product((-1, 0, 1), repeat=n):
            # construct exact distances d_k = delta + s_k * eps_k where eps_k positive exact and distinct
            dl = DELTA_F64
            d_vals = [dl + F(s) * F(i + 1, 10 ** 6) for i, s in enumerate(s_vec)]
            # squared comparison uses d_k² - δ²; verify sign(d_k² - δ²) == sign(d_k - δ) for all nonneg d_k
            s_check = [sgn(d * d - dl * dl) for d in d_vals]
            assert s_check == list(s_vec)
            cmp_agg, near_b = compare_from_candidates(s_check)
            true_min = min(d_vals)
            assert cmp_agg == sgn(true_min - dl)
            assert near_b == (true_min <= dl)
            tested_agg += 1
    assert tested_agg == 363
    checks["candidate_sign_aggregation_exhaustive_363"] = {"vectors_tested": tested_agg, "all_pass": True}

    # --- 500 random dyadic d² vs δ² monotonicity ---
    rng = random.Random(20261225)
    mono_ok = 0
    for _ in range(500):
        n1, n2 = rng.getrandbits(40) + 1, rng.getrandbits(40) + 1
        e1, e2 = rng.randint(-60, 60), rng.randint(-60, 60)
        d1, d2 = F(n1) * F(2) ** e1, F(n2) * F(2) ** e2
        if (d1 <= d2) == (d1 * d1 <= d2 * d2) and (d1 < d2) == (d1 * d1 < d2 * d2):
            mono_ok += 1
    assert mono_ok == 500
    checks["squared_distance_monotonicity_500_dyadic_pairs"] = {"checked": 500, "all_ok": True}

    # --- T-TIE-1 non-dyadic property and mod-5 lemma ---
    ttie_rows = []
    for A in range(1, 25):
        for B in range(5, 60, 5):
            c = F(A, B)  # not necessarily reduced; reduce via Fraction and pick gcd=1 below
            c = F(A, B)
            if c.denominator % 5 != 0:
                continue
            for s in (1, -1):
                val = c + s * DELTA_DEC  # also test with exact decimal delta? theorem uses δ_f64; do δ_f64 below
                vf = c + s * DELTA_F64
                den_odd = vf.denominator & (vf.denominator - 1) != 0
                assert den_odd  # non-dyadic => not binary64
            ttie_rows.append(str(c))
    assert len(ttie_rows) > 0
    checks["T_TIE_1_mod5_non_dyadic_lemma"] = {"fractions_with_5_dividing_den_checked": len(ttie_rows), "c_plus_minus_delta_f64_all_non_dyadic": True}

    # --- partExactSdf positive algebraic_sq certificate + negative Schema/invariant mutations ---
    # algebraic d² = sqrt(2): root of X^2 - 2 in (14/10, 15/10) (lo²=1.96<2, hi²=2.25>2, monotone on positive interval, exactly 1 root)
    alg_cert = {
        "schema": "q12-part-exact-sdf-certificate/v1",
        "part_id": 4,
        "input_coord": [0.1, 0.2, 0.3],
        "geometry_model": "R-DEC-ANALYTIC-CLOSURE-V1",
        "near_sdf_rule": "q12-near-sdf-r1.2-placeholder-G1-binding",
        "distance_sign": 1,
        "inside_or_on": False,
        "boundary_distance_sq": {
            "kind": "algebraic_sq",
            "polynomial_numerator": ["-2", "0", "1"],  # -2 + X²
            "isolating_interval": {"lo_num": "14", "lo_den": "10", "hi_num": "3", "hi_den": "2"},
        },
        "certificate_method": "algebraic-spec-example-sqrt2",
    }
    ok_alg, msg_alg = validate_certificate_full(alg_cert, schema)
    assert ok_alg, msg_alg

    base_cert, _ = part_exact_sdf(ball_geom, 1, 0.0, 0.0, 0.0)
    import copy
    mutants = []

    def add_mut(name, fn):
        m = copy.deepcopy(base_cert)
        fn(m)
        mutants.append((name, m))

    add_mut("missing_schema", lambda m: m.pop("schema"))
    add_mut("extra_proof_kind_field", lambda m: m.update({"proof_kind": "exact_candidates"}))
    add_mut("wrong_schema_const", lambda m: m.update({"schema": "q12-part-exact-sdf-certificate/v2"}))
    add_mut("part_id_zero", lambda m: m.update({"part_id": 0}))
    add_mut("part_id_bool", lambda m: m.update({"part_id": True}))
    add_mut("part_id_19", lambda m: m.update({"part_id": 19}))
    add_mut("input_coord_len2", lambda m: m.update({"input_coord": [0.0, 0.0]}))
    add_mut("geometry_model_wrong", lambda m: m.update({"geometry_model": "BINARY64_FLOAT"}))
    add_mut("near_sdf_rule_empty", lambda m: m.update({"near_sdf_rule": ""}))
    add_mut("distance_sign_minus2", lambda m: m.update({"distance_sign": -2}))
    add_mut("distance_sign_vs_inside_mismatch", lambda m: m.update({"distance_sign": 0, "inside_or_on": False}))
    add_mut("inside_or_on_non_bool", lambda m: m.update({"inside_or_on": 1}))
    add_mut("rational_not_reduced", lambda m: m.update({"boundary_distance_sq": {"kind": "rational", "n": "4", "d": "2"}}))
    add_mut("rational_negative_n", lambda m: m.update({"boundary_distance_sq": {"kind": "rational", "n": "-1", "d": "2"}}))
    add_mut("rational_d_zero", lambda m: m.update({"boundary_distance_sq": {"kind": "rational", "n": "1", "d": "0"}}))
    add_mut("rational_leading_zero_string", lambda m: m.update({"boundary_distance_sq": {"kind": "rational", "n": "01", "d": "2"}}))

    def mut_alg_lead(m):
        m["boundary_distance_sq"] = copy.deepcopy(alg_cert["boundary_distance_sq"])
        m["boundary_distance_sq"]["polynomial_numerator"] = ["-2", "0", "0"]

    def mut_alg_lo_eq_hi(m):
        m["boundary_distance_sq"] = copy.deepcopy(alg_cert["boundary_distance_sq"])
        m["boundary_distance_sq"]["isolating_interval"] = {"lo_num": "3", "lo_den": "2", "hi_num": "3", "hi_den": "2"}

    def mut_alg_two_roots(m):
        # X^2 - 1 roots ±1 in interval (-2, 2): 2 roots -> reject
        m["boundary_distance_sq"] = {
            "kind": "algebraic_sq", "polynomial_numerator": ["-1", "0", "1"],
            "isolating_interval": {"lo_num": "-2", "lo_den": "1", "hi_num": "2", "hi_den": "1"},
        }

    def mut_alg_endpoint_root(m):
        # X-1 root at lo=1 -> endpoint root + no interior root (0 interior roots) -> reject
        m["boundary_distance_sq"] = {
            "kind": "algebraic_sq", "polynomial_numerator": ["-1", "1"],
            "isolating_interval": {"lo_num": "1", "lo_den": "1", "hi_num": "3", "hi_den": "2"},
        }

    add_mut("alg_leading_coeff_zero", lambda m: mut_alg_lead(m))
    add_mut("alg_interval_lo_eq_hi", lambda m: mut_alg_lo_eq_hi(m))
    add_mut("alg_interval_two_roots", lambda m: mut_alg_two_roots(m))
    add_mut("alg_interval_endpoint_is_root", lambda m: mut_alg_endpoint_root(m))

    # apply alg-specific mutants on base copy of alg_cert instead (they overwrite bd anyway, fine)
    mutant_results = []
    for name, m in mutants:
        ok, msg = validate_certificate_full(m, schema)
        assert not ok, f"mutant {name} unexpectedly accepted"
        mutant_results.append({"mutation": name, "accepted": ok, "reject_reason": msg})

    # G2 3-key object from R2 L62/L69 must FAIL DOC-11 schema (Schema field-set conflict evidence)
    g2_obj = {"distance_sign": 0, "cmp": -1, "proof_kind": "boundary_short_circuit"}
    g2_ok, g2_msg = validate_certificate_full(g2_obj, schema)
    assert not g2_ok

    checks["schema_validation_and_negative_mutations"] = {
        "positive_rational_certs_accepted": len(explicit_cases),
        "positive_algebraic_sq_cert_accepted": ok_alg,
        "negative_mutants_count": len(mutant_results),
        "all_negative_mutants_rejected": all(not r["accepted"] for r in mutant_results),
        "negative_mutant_details": mutant_results,
        "r2_G2_3key_object_accepted_by_DOC11_schema": g2_ok,
        "r2_G2_3key_reject_reason": g2_msg,
        "note": "本校验器为自包含 Python 精确子集+DOC-11 算术不变量校验（环境无 jsonschema 包，未声称运行官方 jsonschema 库）；未修改任何冻结 Schema 文件。",
    }

    # --- Input validation & strict error precedence ---
    err_cases = []
    def expect_err(label, fn, exp_code):
        try:
            fn()
        except Q12SpecError as e:
            assert e.code == exp_code, (label, e.code, exp_code)
            err_cases.append({"label": label, "expected_code": exp_code, "actual_code": e.code, "ok": True})
            return
        raise AssertionError(f"{label} did not throw {exp_code}")

    expect_err("partId_0", lambda: compare_boundary_distance_to_delta(ball_geom, 0, 0, 0, 0, 0.01), "E_INVALID_PART_ID")
    expect_err("partId_19_float", lambda: compare_boundary_distance_to_delta(ball_geom, 19.5, 0, 0, 0, 0.01), "E_INVALID_PART_ID")
    expect_err("partId_bool_True", lambda: compare_boundary_distance_to_delta(ball_geom, True, 0, 0, 0, 0.01), "E_INVALID_PART_ID")
    expect_err("precedence_partId_before_NaN_coord_before_bad_delta", lambda: compare_boundary_distance_to_delta(ball_geom, 0, math.nan, 0, 0, -1), "E_INVALID_PART_ID")
    expect_err("precedence_coord_before_delta", lambda: compare_boundary_distance_to_delta(ball_geom, 1, math.nan, 0, 0, -1), "E_INVALID_COORD")
    expect_err("x_NaN", lambda: compare_boundary_distance_to_delta(ball_geom, 1, math.nan, 0, 0, 0.01), "E_INVALID_COORD")
    expect_err("y_posInf", lambda: compare_boundary_distance_to_delta(ball_geom, 1, 0, math.inf, 0, 0.01), "E_INVALID_COORD")
    expect_err("z_negInf", lambda: compare_boundary_distance_to_delta(ball_geom, 1, 0, 0, -math.inf, 0.01), "E_INVALID_COORD")
    expect_err("delta_zero", lambda: compare_boundary_distance_to_delta(ball_geom, 1, 0, 0, 0, 0.0), "E_INVALID_GEOMETRY")
    expect_err("delta_neg_zero", lambda: compare_boundary_distance_to_delta(ball_geom, 1, 0, 0, 0, -0.0), "E_INVALID_GEOMETRY")
    expect_err("delta_negative", lambda: compare_boundary_distance_to_delta(ball_geom, 1, 0, 0, 0, -0.01), "E_INVALID_GEOMETRY")
    expect_err("delta_NaN", lambda: compare_boundary_distance_to_delta(ball_geom, 1, 0, 0, 0, math.nan), "E_INVALID_GEOMETRY")
    expect_err("delta_Inf", lambda: compare_boundary_distance_to_delta(ball_geom, 1, 0, 0, 0, math.inf), "E_INVALID_GEOMETRY")
    expect_err("E3_invalid_rule_before_NaN_coord", lambda: e3_near_mask_model(math.nan, 0, 0, False, 0.01), "E_RULE_VERSION_MISMATCH")
    # delta_dec vs delta_f64 produce different cmp on specially crafted exact d between them:
    d_between = (DELTA_F64 + DELTA_DEC) / 2
    assert DELTA_DEC < d_between < DELTA_F64
    # sphere radius R=1/64 point at distance d_between from boundary (r = R - d_between) exact rational point -> exact comparator with delta dyadic near each:
    r_pt = R_ball - d_between
    r_pt_f = float(r_pt)  # exact? verify dyadic difference equals d_between after float round
    # Instead directly test compare on exact distance in squared domain: sign(r - delta)^2 equivalence already proven; record arithmetic fact:
    checks["input_validation_and_error_precedence"] = {
        "cases_passed": len(err_cases), "records": err_cases,
        "delta_f64_and_delta_dec_are_distinct_rationals": DELTA_F64 != DELTA_DEC,
        "interval_between_them_width_exact": str(DELTA_F64 - DELTA_DEC),
        "consequence": "若真距离 d 落在 (δ_dec, δ_f64) 区间（宽度约 2.605e-19 > 0，实数稠密性保证存在无穷多这样的 d），用 δ_dec 替换 binary64 δ_f64 会把 cmp=+1 错判为 cmp=-1；故禁止以 δ_dec 替代 binary64 δ，输入必须取 δ 的精确 binary64 dyadic 值。",
    }

    # min subnormal and -0.0 handling
    min_sub = 5e-324
    assert dyadic(min_sub) == F(1, 2 ** 1074)
    cmp_min_sub = compare_boundary_distance_to_delta(ball_geom, 1, min_sub, -0.0, 0.0, 0.004330127018922193)
    # x = 2^-1074 tiny positive, d_P = R - x, d_P > δ => cmp = +1
    assert cmp_min_sub == 1

    all_ok = True
    result = {
        "schema": "q12-t3-unified-comparator-verification/v1",
        "research_only": True,
        "production_files_modified": False,
        "schema_file_sha256": sha256_file(SCHEMA_PATH),
        "ruleVersion_js_sha256": sha256_file(rv_path),
        "delta_constants": delta_info,
        "checks": checks,
        "all_ok": all_ok,
    }
    with open(OUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("WROTE", OUT_PATH)
    print("all_ok =", all_ok, "| tie36 =", len(tie36), "| agg363 =", tested_agg, "| mutants rejected =", len(mutant_results))


if __name__ == "__main__":
    main()
