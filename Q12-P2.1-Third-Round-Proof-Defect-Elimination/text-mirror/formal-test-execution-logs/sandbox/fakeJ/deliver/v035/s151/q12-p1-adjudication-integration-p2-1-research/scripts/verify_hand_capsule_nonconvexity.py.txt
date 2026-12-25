# -*- coding: utf-8 -*-
"""
Pure offline research certificate (NOT production code):
For all 10 HAND taperedCapsule segments (R-DEC exact decimal rational model):
1. Verify slope rB - rA == -1/1000 for every segment.
2. Construct EXACT RATIONAL points P1, P2 in Omega_seg such that their midpoint M is OUTSIDE Omega_seg,
   proving Omega_seg is NON-CONVEX (reentrant crease at t=1 seam).
   All predicates are exact Fraction inequalities with NO sqrt / hypot / float in the proof itself.
3. Emit exact parameters and witness certificates to research-data/hand-capsule-nonconvexity-certificate.json.
"""
import json
import os
from fractions import Fraction as F

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "research-data", "hand-capsule-nonconvexity-certificate.json")

palm_x, palm_y, palm_z = F("0.252"), F("-0.14"), F("0.068")


def segs_for_s(s):
    out = []
    fingers = [("finger0", "-1.5", "0.082"), ("finger1", "-0.5", "0.095"),
               ("finger2", "0.5", "0.088"), ("finger3", "1.5", "0.07")]
    for name, fd_f, ln in fingers:
        fv, ln = F(fd_f), F(ln)
        x0 = palm_x + fv * F("0.019")
        x1 = palm_x + fv * F("0.038")
        y0 = F("-0.186")
        y1 = y0 - ln
        z0 = palm_z + F("0.002")
        z1 = palm_z + F("0.008")
        xm = (x0 + x1) * F("0.5") + fv * F("0.001")
        ym = y0 + (y1 - y0) * F("0.46")
        zm = z0 + F("0.006")
        A = [F(s) * x0, y0, z0]
        M = [F(s) * xm, ym, zm]
        T = [F(s) * x1, y1, z1]
        out.append((name + "_seg0", A, M, F("0.009"), F("0.008")))
        out.append((name + "_seg1", M, T, F("0.008"), F("0.007")))
    ta = [F(s) * F("0.222"), F("-0.118"), F("0.072")]
    tb = [F(s) * F("0.196"), F("-0.15"), F("0.082")]
    tc = [F(s) * F("0.186"), F("-0.18"), F("0.088")]
    out.append(("thumb_seg0", ta, tb, F("0.01"), F("0.009")))
    out.append(("thumb_seg1", tb, tc, F("0.009"), F("0.008")))
    return out


def tapered_contains_exact(p, A, B, rA, rB):
    d = [B[i] - A[i] for i in range(3)]
    L2 = sum(v * v for v in d)
    t = sum((p[i] - A[i]) * d[i] for i in range(3)) / L2
    if t < 0:
        t = F(0)
    elif t > 1:
        t = F(1)
    c = [A[i] + d[i] * t for i in range(3)]
    r = rA + (rB - rA) * t
    diff = [p[i] - c[i] for i in range(3)]
    dist2 = sum(v * v for v in diff)
    return dist2 <= r * r, {"t_clamped": str(t), "dist_sq": str(dist2), "r_sq": str(r * r), "margin_r2_minus_dist2": str(r * r - dist2)}


def build_witness(A, B, rA, rB):
    d = [B[i] - A[i] for i in range(3)]
    L2 = sum(v * v for v in d)
    # rational vector w perpendicular to d: choose cross(d, e1) = (0, dz, -dy), fallback cross(d, e2)
    w = [F(0), d[2], -d[1]]
    w2 = sum(v * v for v in w)
    if w2 == 0:
        w = [-d[2], F(0), d[0]]
        w2 = sum(v * v for v in w)
    assert w2 > 0 and sum(w[i] * d[i] for i in range(3)) == 0

    # Use exact rational h, eta and find rational mu1, mu2 by rational bisection on quadratic upper bounds.
    # Choose h small enough so that reentrant margin exceeds arithmetic sizes.
    best = None
    for h_exp in range(1, 9):
        h = F(1, 10 ** h_exp)
        eta = h  # symmetric parameter offsets give t_M = 1 exactly
        # P1 = A + (1-h)*d + mu1*w, P2 = A + (1+eta)*d + mu2*w
        # P1 condition: mu1^2 * w2 <= r(1-h)^2
        # P2 condition: mu2^2 * w2 <= rB^2 - eta^2 * L2
        r1_sq = (rB - (rB - rA) * h) ** 2  # r(1-h) = rA + (rB-rA)(1-h) = rB - (rB-rA)*h? Check: r(1-h)=rA+(rB-rA)-(rB-rA)h = rB + (rA-rB)*h
        r1_sq = (rB + (rA - rB) * h) ** 2
        p2_cap = rB * rB - eta * eta * L2
        if p2_cap <= 0:
            continue
        # Search rational mu1, mu2 via integer-scaled grid to maximize M radius margin
        scale = 10 ** 9
        # largest rational mu1 with mu1^2*w2 <= r1_sq, mu1 >= 0
        # compute floor of sqrt(r1_sq / w2) * scale using integer isqrt
        import math
        V1 = r1_sq / w2
        mu1 = F(math.isqrt((V1.numerator * scale * scale) // V1.denominator), scale)
        V2 = p2_cap / w2
        mu2 = F(math.isqrt((V2.numerator * scale * scale) // V2.denominator), scale)
        # Back off one ulp of scale to guarantee strict interior rational inequalities
        mu1 = max(F(0), mu1 - F(1, scale))
        mu2 = max(F(0), mu2 - F(1, scale))

        P1 = [A[i] + (1 - h) * d[i] + mu1 * w[i] for i in range(3)]
        P2 = [A[i] + (1 + eta) * d[i] + mu2 * w[i] for i in range(3)]
        M = [(P1[i] + P2[i]) / 2 for i in range(3)]
        ok1, det1 = tapered_contains_exact(P1, A, B, rA, rB)
        ok2, det2 = tapered_contains_exact(P2, A, B, rA, rB)
        okM, detM = tapered_contains_exact(M, A, B, rA, rB)
        if ok1 and ok2 and (not okM):
            best = {
                "h": str(h), "eta": str(eta),
                "mu1": str(mu1), "mu2": str(mu2),
                "P1": [str(x) for x in P1], "P2": [str(x) for x in P2], "M_midpoint": [str(x) for x in M],
                "P1_in_segment": ok1, "P2_in_segment": ok2, "M_in_segment": okM,
                "P1_detail": det1, "P2_detail": det2, "M_detail": detM,
            }
            break
    return best


def main():
    results = []
    all_ok = True
    for s in (1, -1):
        segs = segs_for_s(s)
        for name, A, B, rA, rB in segs:
            d = [B[i] - A[i] for i in range(3)]
            L2 = sum(v * v for v in d)
            slope = rB - rA
            assert slope == F(-1, 1000), (name, slope)
            wit = build_witness(A, B, rA, rB)
            ok = wit is not None and wit["P1_in_segment"] and wit["P2_in_segment"] and not wit["M_in_segment"]
            if not ok:
                all_ok = False
            results.append({
                "side_s": s, "segment": name,
                "A": [str(x) for x in A], "B": [str(x) for x in B],
                "rA": str(rA), "rB": str(rB), "slope_rB_minus_rA": str(slope), "L_sq": str(L2),
                "a_quadratic_coeff": "0 (linear radius)",
                "convex": False if ok else "NOT-PROVEN",
                "nonconvexity_midpoint_witness": wit,
                "crease_at_t0_type": "convex ridge (left profile slope 0 from sphere cap, right slope (rB-rA)/L < 0; r'<0 so interior dihedral angle < pi)",
                "crease_at_t1_type": "reentrant crease (left profile slope (rB-rA)/L < 0, right profile tangent slope 0 from sphere cap => radial profile R_max(s) not concave at s=L)",
            })
    doc = {
        "kind": "hand-tapered-capsule-nonconvexity-exact-certificate/v1",
        "model": "R-DEC exact decimal rational interpretation of regions.js L132-140 taperedCapsuleContains",
        "proof_method": "Exact Fraction squared-distance inequalities only; no sqrt/hypot/float used in membership proof. Each witness has P1 in Omega_seg, P2 in Omega_seg, and midpoint M=(P1+P2)/2 NOT in Omega_seg, which by definition disproves convexity.",
        "conclusion": "All 10 tapered capsule segments per HAND (20 segment instances across HAND_L and HAND_R) are NON-CONVEX closed sets due to reentrant crease at t=1 equator when rB < rA. They are NOT the convex hull of endpoint balls and NOT equal to Frustum U B(A) U B(B) (for t in (0,1), sphere-A sliver outside cone is excluded).",
        "all_20_segments_nonconvex_certified": all_ok,
        "segments": results,
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"all_20_segments_nonconvex_certified": all_ok, "count": len(results)}, ensure_ascii=False))
    if results and results[0]["nonconvexity_midpoint_witness"]:
        w0 = results[0]["nonconvexity_midpoint_witness"]
        print("sample segment 0 margins (r^2 - dist^2):",
              "P1:", F(w0["P1_detail"]["margin_r2_minus_dist2"]) > 0,
              "P2:", F(w0["P2_detail"]["margin_r2_minus_dist2"]) > 0,
              "M (dist^2 - r^2 > 0):", -F(w0["M_detail"]["margin_r2_minus_dist2"]) > 0)


if __name__ == "__main__":
    main()
