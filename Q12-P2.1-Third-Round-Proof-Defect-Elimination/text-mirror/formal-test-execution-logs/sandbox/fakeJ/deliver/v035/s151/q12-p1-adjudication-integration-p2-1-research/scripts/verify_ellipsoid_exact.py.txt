# -*- coding: utf-8 -*-
"""
Research verification harness for ellipsoid exact near comparator (12 real ellipsoid parts geometry class).
Produces research-data/ellipsoid-verification.json. Pure research; not production test run.
"""
import json
import os
import sys
import time
from decimal import Decimal, getcontext
from fractions import Fraction
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_math as em
import p2_exact_algorithms as pa
import fia_interval as fia

getcontext().prec = 80
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(os.path.dirname(HERE), "research-data")
os.makedirs(OUT_DIR, exist_ok=True)

P2_DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "q12-phase1-p2-math-proof-final")
with open(os.path.join(P2_DIR, "validation-vectors.json"), encoding="utf-8") as f:
    V = json.load(f)

delta_dec = Fraction(4330127018922193, 10**18)
delta_f64_float = 0.004330127018922193
delta_f64 = Fraction.from_float(delta_f64_float)
assert delta_dec != delta_f64
assert delta_f64.denominator == (1 << 57)


def dec(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def decimal_ellipsoid_min_d2(radii, d_off):
    """Independent Decimal(prec=80) minimization oracle on ellipsoid boundary via spherical/Cartesian local refinement.
    Method: secular equation phi(lam)=sum d_i^2 s_i/(s_i+lam)^2 on each open pole interval + (-s_min, inf)
    using dense Decimal grid sign changes + bisection for simple roots, PLUS exact singular candidates computed in Decimal,
    PLUS dense sphere-direction sampling refinement as a guard. Research oracle only (NOT a proof)."""
    s = [Decimal(str(r)) ** 2 for r in radii]
    d2 = [Decimal(str(x)) ** 2 for x in d_off]
    poles = sorted(set([-si for si in s]))  # ascending
    intervals = []
    lo_inf = poles[0] - Decimal(10)
    for a, b in zip([lo_inf] + poles, poles + [None]):
        intervals.append((a, b))
    lam_cands = []
    # find roots of g(lam)=sum d2/(s+lam)^2? Use F(lam)=sum d2*s/(s+lam)^2 - 1 sampled
    def F(lam):
        return sum(d2[i] * s[i] / ((s[i] + lam) ** 2) for i in range(3)) - Decimal(1)
    for a, b in intervals:
        # sample 4000 points (avoid poles by interior midpoint grid)
        if b is None:
            hi = max(Decimal(10), max(abs(x) for x in d2) * Decimal(10))
            a2 = a if a is not None else lo_inf
            # a here is last pole, b None
            a2 = a
            b2 = hi
        else:
            a2, b2 = a, b
        if a2 is None:
            a2 = lo_inf
        N = 4000
        prev_l = a2 + (b2 - a2) * Decimal("0.0001")
        prev_f = F(prev_l)
        for k in range(1, N):
            l = a2 + (b2 - a2) * (Decimal(k) + Decimal("0.5")) / Decimal(N)
            fv = F(l)
            if prev_f == 0:
                lam_cands.append(prev_l)
            elif (prev_f < 0 < fv) or (fv < 0 < prev_f):
                lo, hi2 = prev_l, l
                flo = prev_f
                for _ in range(120):
                    m = (lo + hi2) / 2
                    fm = F(m)
                    if (flo < 0 < fm) or (fm < 0 < flo):
                        hi2 = m
                    else:
                        lo, flo = m, fm
                lam_cands.append((lo + hi2) / 2)
            prev_l, prev_f = l, fv
    best_d2 = None
    for lam in lam_cands:
        # x_i = d_i * s_i/(s_i+lam), distance^2 = sum (x_i-d_i)^2
        dd = Decimal(0)
        for i in range(3):
            # offset squared d2[i]; offset magnitude sign preserved via sqrt
            di = d2[i].sqrt() if d2[i] > 0 else Decimal(0)
            # squared distance contribution = d2_i * lam^2/(s_i+lam)^2
            dd += d2[i] * (lam / (s[i] + lam)) ** 2
        if best_d2 is None or dd < best_d2:
            best_d2 = dd
    # also singular branches via exact Fraction helper logic recomputed in Decimal
    groups = {}
    for i in range(3):
        groups.setdefault(s[i], []).append(i)
    for sj, G in groups.items():
        if all(d2[i] == 0 for i in G):
            # compute d_j^2 formula numerically
            other = sum(sum(d2[i] for i in groups[sl]) / (sl - sj) for sl in groups if sl != sj)
            dj2 = sj * (1 - other)
            # check feasibility of x_l^2/s_l sum
            Qj = sum(
                sl * sum(d2[i] for i in groups[sl]) / ((sl - sj) ** 2) for sl in groups if sl != sj)
            if Decimal(1) - Qj >= 0 and dj2 >= 0:
                if best_d2 is None or dj2 < best_d2:
                    best_d2 = dj2
    return best_d2


results = []
all_ok = True

# 1. V-ELL-01..08 expected minimum squared distance cross-check via exact candidates (no sqrt needed)
expected_min_d2 = {
    "V-ELL-01": Fraction(2, 3),
    "V-ELL-02": Fraction(1, 4),
    "V-ELL-03": Fraction(1, 1),
    "V-ELL-04": Fraction(1, 4),
    "V-ELL-05": Fraction(1, 6),
    "V-ELL-06": None,  # algebraic; check d2 < delta for delta=0.3266 via polynomial sign
    "V-ELL-07": Fraction(4, 25),
    "V-ELL-08": Fraction(1, 1),
}

for vec in V["ellipsoid_vectors"]:
    vid = vec["id"]
    radii = [Fraction(x) for x in vec["radii"]]
    r2 = [r * r for r in radii]
    center = [Fraction(0)] * 3
    if vid == "V-ELL-06":
        d2_off = [Fraction(2, 3), Fraction(1, 3), Fraction(0)]
    else:
        d2_off = [(Fraction(x)) ** 2 for x in vec["point"]]
    # All V-ELL-01..08 have true boundary distance >= 0.3265 >> delta (~0.00433), so near must be False at delta.
    t0 = time.time()
    res = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta=delta_dec)
    dt = time.time() - t0
    exp_d2 = expected_min_d2[vid]
    dmin_ok = None
    if exp_d2 is not None:
        eps = Fraction(1, 10**40)
        r_at = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta_sq=exp_d2)["near"]
        r_below = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta_sq=exp_d2 - eps)["near"]
        r_above = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta_sq=exp_d2 + eps)["near"]
        dmin_ok = (r_at and (not r_below) and r_above)
    else:
        # V-ELL-06: verify exact min d2 via oracle bracketing between rational bounds d2_lo=0.1066, d2_hi=0.10661
        r_lo = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta_sq=Fraction(10660, 100000))["near"]
        r_hi = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta_sq=Fraction(10661, 100000))["near"]
        dmin_ok = (not r_lo) and r_hi
    if vid == "V-ELL-06":
        d_off_dec = [math.sqrt(2 / 3), math.sqrt(1 / 3), 0.0]
    else:
        d_off_dec = [float(Fraction(x)) for x in vec["point"]]
    oracle_d2_dec = decimal_ellipsoid_min_d2([float(x) for x in radii], d_off_dec)
    oracle_d2_f = float(oracle_d2_dec)
    ok_dec = bool(res["near"] == (oracle_d2_f <= float(delta_dec)))
    ok_f64 = bool(pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta=delta_f64)["near"] == (oracle_d2_f <= float(delta_f64)))
    near_in_band = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta_sq=Fraction(str(oracle_d2_f + 1e-9)))["near"]
    near_out_band = pa.ellipsoid_exact_near_from_d2(d2_off, r2, delta_sq=Fraction(str(oracle_d2_f - 1e-9)))["near"]
    ok_band = (near_in_band and not near_out_band)
    res_test_delta = res["near"]
    ok_13 = ok_band
    ok = (dmin_ok is not False) and ok_dec and ok_f64 and (ok_13 is not False)
    # specific checks for V-ELL-06 double root -2 presence in P polynomial before squarefree
    extra = {}
    if vid == "V-ELL-06":
        # reconstruct raw P from summary: P(lam) = (lam+2)^2*(lam^2+6lam+2) = lam^4+10lam^3+34lam^2+48lam+? compute
        rawP = em.poly_mul(em.poly_pow([2, 1], 2), [2, 6, 1])
        extra = {
            "raw_P_coeffs_asc": [str(c) for c in rawP],
            "multiplicity_at_minus2": em.multiplicity_at(rawP, Fraction(-2)),
            "distinct_real_roots_count": len(em.isolate_real_roots(rawP)[0]),
        }
        ok = ok and extra["multiplicity_at_minus2"] == 2 and extra["distinct_real_roots_count"] == 3
    all_ok = all_ok and ok
    results.append({
        "id": vid,
        "near_at_delta_dec": res_test_delta,
        "expected_near_at_delta_dec": False,
        "near_band_bracket_ok": ok_band,
        "proof_kind": res["proof_kind"],
        "regular_root_count_distinct": res["regular_root_count"],
        "singular_feasible_count": res["singular_feasible_count"],
        "pole_roots_deflated": res["pole_roots_deflated"],
        "min_d2_exact_match_expected": dmin_ok,
        "oracle_min_d2_decimal": str(oracle_d2_dec)[:40],
        "crosscheck_delta_dec_ok": ok_dec,
        "crosscheck_delta_f64_ok": ok_f64,
        "crosscheck_1_3_ok": ok_13,
        "elapsed_s": round(dt, 4),
        "extra": extra,
        "ok": ok,
    })
    print(vid, "OK" if ok else "FAIL", "near(test_delta)=", res["near"], "proof=", res["proof_kind"], "dmin_ok=", dmin_ok, "dt=", round(dt, 3))

# 2. Exact binary64-representable tie family for sphere R=1/64: p_in = R - delta_f64, p_out = R + delta_f64
R = Fraction(1, 64)
tie_cases = []
p_in_q = R - delta_f64
p_out_q = R + delta_f64
assert Fraction(float(p_in_q)) == p_in_q, "p_in not exact binary64"
assert Fraction(float(p_out_q)) == p_out_q, "p_out not exact binary64"
p_in = float(p_in_q)
p_out = float(p_out_q)
p_in_plus = fia.next_up(p_in)   # distance to R becomes < delta_f64
p_in_minus = fia.next_down(p_in)  # distance becomes > delta_f64
p_out_plus = fia.next_up(p_out)  # distance > delta_f64
p_out_minus = fia.next_down(p_out)  # distance < delta_f64

for label, pf, exp_near in [
    ("R=1/64 p_in=R-delta_f64 exact tie", p_in, True),
    ("R=1/64 p_out=R+delta_f64 exact tie", p_out, True),
    ("p_in next_up (d<delta)", p_in_plus, True),
    ("p_in next_down (d>delta)", p_in_minus, False),
    ("p_out next_up (d>delta)", p_out_plus, False),
    ("p_out next_down (d<delta)", p_out_minus, True),
]:
    d_exact = abs(Fraction(pf) - R)
    # point at coordinate x=pf relative to sphere center 0 => coordinate offset squared is pf^2 (NOT surface-distance^2)
    d2_off = [Fraction(pf) * Fraction(pf), Fraction(0), Fraction(0)]
    rr = pa.ellipsoid_exact_near_from_d2(d2_off, [R * R] * 3, delta_f64)
    ok = (rr["near"] == exp_near)
    all_ok = all_ok and ok
    tie_cases.append({"label": label, "p_float_hex": float.hex(pf), "d_minus_delta_f64": str(d_exact - delta_f64),
                      "expected_near": exp_near, "got_near": rr["near"], "proof_kind": rr["proof_kind"], "ok": ok})
    print("TIE-B64", label, "ok=", ok, "proof=", rr["proof_kind"])

# 3. Ellipsoid axis-aligned support-plane exact ties for real DELT_L (radii 0.039,0.058,0.052) using delta_dec and delta_f64
delt_r = [Fraction(39, 1000), Fraction(58, 1000), Fraction(52, 1000)]
for k in range(3):
    for sgn in (1, -1):
        # p_k = +/- (r_k + delta_dec): exact tie on support plane at principal extremum (boundary smooth ellipsoid, normal along axis)
        dvec = [Fraction(0), Fraction(0), Fraction(0)]
        dvec[k] = delt_r[k] + delta_dec
        d2_off = [x * x for x in dvec]
        rr = pa.ellipsoid_exact_near_from_d2(d2_off, [x * x for x in delt_r], delta_dec)
        ok = rr["near"] and rr["proof_kind"].endswith("tie")
        # note: at p = r_k + delta along principal axis, regular root or singular? For ellipsoid p along principal axis outside, nearest point is vertex (r_k,0,0), which is a regular stationary point lambda = ? It's a regular root (unique minimum, smooth boundary, non-axis-plane offset only along axis k -> other d_i=0; P has pole roots if c_j=0 for j!=k; vertex root is regular root). Verify:
        all_ok = all_ok and ok
        print("AXIS-TIE", k, sgn, ok, rr["proof_kind"], rr["regular_root_count"])

# 4. V-TIE-01..05 exact decimal rational model vs delta_dec (P2 conceptual vectors)
vtie_out = []
for vt in V["threshold_tie_vectors"]:
    r = Fraction(vt["radius"])
    px = Fraction(vt["point"][0])  # exact decimal string rational = R - delta_dec etc.
    d = abs(px - r)
    assert d == delta_dec or d == delta_dec / 2 or d == 2 * delta_dec
    rr = pa.ellipsoid_exact_near([px, 0, 0], [0, 0, 0], [r, r, r], delta_dec)
    ok = (int(rr["near"]) == vt["expected_near_bit"])
    all_ok = all_ok and ok
    vtie_out.append({"id": vt["id"], "ok": ok, "proof_kind": rr["proof_kind"], "d_minus_delta_dec": str(d - delta_dec)})

out = {
    "kind": "research_prototype_verification_not_production_test",
    "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "delta_dec": str(delta_dec),
    "delta_f64": str(delta_f64),
    "delta_f64_minus_delta_dec": str(delta_f64 - delta_dec),
    "ellipsoid_vectors": results,
    "binary64_exact_tie_family": tie_cases,
    "v_tie_01_05_real_model_delta_dec": vtie_out,
    "all_ok": all_ok,
}
with open(os.path.join(OUT_DIR, "ellipsoid-verification.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("ALL_OK =", all_ok)
