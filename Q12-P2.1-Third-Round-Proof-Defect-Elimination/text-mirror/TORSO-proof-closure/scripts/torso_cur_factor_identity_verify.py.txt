# -*- coding: utf-8 -*-
r"""torso_cur_factor_identity_verify.py — 从已保存原始结式缓存精确验证 cur 的平方自由分解结构：
  sf(res) = positive_unit * u * R_int * sfc(cur)
其中 sfc(cur) = cur / gcd_Q(cur, cur') 为 cur 的平方自由核（整数本原 PRS 精确计算）。
同时验证 R_int(u) = a + b u^q 在 [0,1] 严格正（a,b > 0）且 gcd(R_int, sfc(cur)) 次数为 0，
从而 (0,1) 内不同实根数与 Sturm(sf_open) 计数完全一致（u 的零点只在 u=0，已被端点剥离）。
"""
import sys, os, json, time
from fractions import Fraction as Fr
sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor_torso"))
import exact_math as em
import torso_exact as te

DATA = os.path.abspath(os.path.join(HERE, "..", "data"))

def divmod_poly(a, b):
    a = [Fr(c) for c in em.trim(a)]
    b = [Fr(c) for c in em.trim(b)]
    q = [Fr(0)] * max(1, (len(a) - len(b) + 1))
    while len(a) >= len(b) and not (len(a) == 1 and a[0] == 0):
        k = len(a) - len(b)
        c = a[-1] / b[-1]
        q[k] = c
        for j in range(len(b)):
            a[k + j] -= c * b[j]
        while len(a) > 1 and a[-1] == 0:
            a.pop()
        if len(a) == 1 and a[0] == 0:
            break
    return em.trim(q), em.trim(a)

def exact_div_poly(a, b):
    q, r = divmod_poly(a, b)
    assert len(r) == 1 and r[0] == 0
    return q

def mul_fr(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return em.trim(out)

def to_int_poly(p_fr):
    l = 1
    for c in p_fr:
        l = l * c.denominator // __import__("math").gcd(l, c.denominator)
    ip = [int(c * l) for c in p_fr]
    if ip and ip[-1] < 0:
        ip = [-v for v in ip]
    return ip

def strip_u_and_R(poly, R_int):
    cur = [Fr(c) for c in poly]
    ku = 0
    while len(cur) > 1 and cur[0] == 0:
        cur = cur[1:]
        ku += 1
    kR = 0
    while True:
        q, r = divmod_poly(cur, R_int)
        if len(r) != 1 or r[0] != 0:
            break
        cur = q
        kR += 1
    return cur, ku, kR

out = {"cases": [], "all_ok": True}
for qname in ("sample_round2", "degenerate_axis"):
    for sidx in (2, 5):
        t0 = time.time()
        raw = json.load(open(os.path.join(DATA, "torso-raw-resultant-%s-seg%d.json" % (qname, sidx)), encoding="utf-8"))
        res = [Fr(int(n), int(d)) for n, d in raw["res_coeffs_num_den"]]
        aud = json.load(open(os.path.join(DATA, "torso-res-audit-%s-seg%d.json" % (qname, sidx)), encoding="utf-8"))
        sf = [Fr(int(c)) for c in aud["sf_coeffs_asc"]]
        seg = te.SEGMENTS[1] if sidx == 2 else te.SEGMENTS[4]
        r0, rc = seg["r0"], seg["rc"]
        q = seg["q"]
        R_int = [Fr(0)] * (q + 1)
        R_int[0] = r0.numerator * rc.denominator
        R_int[q] = rc.numerator * r0.denominator
        cur, ku, kR = strip_u_and_R(res, R_int)
        # cur 的整数平方自由核
        ci = to_int_poly(cur)
        gci = te._ip_gcd(ci, te.ip_deriv(ci))
        sfc_fr = exact_div_poly(ci, gci)
        assert all(c.denominator == 1 for c in sfc_fr)
        sfc = [Fr(int(c)) for c in sfc_fr]
        # sfc 平方自由检查
        g2 = te._ip_gcd([int(c) for c in sfc], te.ip_deriv([int(c) for c in sfc]))
        sfc_is_squarefree = (len(g2) == 1)
        # 验证 sf(res) == unit * u * R_int * sfc(cur)
        rhs = [Fr(0)] + mul_fr(R_int, sfc)
        ident_ok = False
        if len(sf) == len(rhs):
            unit = sf[-1] / rhs[-1]
            ident_ok = (unit > 0) and all(sf[i] == unit * rhs[i] for i in range(len(sf)))
        # 验证 gcd(R_int, sfc) 次数 0（通过一次精确长除后 gcd 检查）
        Rint_int = to_int_poly(R_int)
        sfc_int = [int(c) for c in sfc]
        g_rs = te._ip_gcd(Rint_int, sfc_int)
        Rint_coprime_sfc = (len(g_rs) == 1)
        a_coef, b_coef = int(Rint_int[0]), int(Rint_int[-1])
        Rint_pos_01 = a_coef > 0 and b_coef > 0
        n_roots_01 = aud["sturm_distinct_real_roots_of_sf_in_open_0_1"]
        case = {
            "query_name": qname, "seg": sidx,
            "deg_res": em.deg(res), "k_u": ku, "k_R": kR, "deg_R_int": q,
            "deg_cur": em.deg(cur), "deg_gcd_cur_curp": len(gci) - 1,
            "deg_squarefree_cur": em.deg(sfc), "sfc_squarefree_verified": sfc_is_squarefree,
            "deg_sf_res": em.deg(sf),
            "identity_sf_res_eq_pos_unit_u_Rint_sfc": ident_ok,
            "gcd_Rint_sfc_degree": len(g_rs) - 1, "R_int_coprime_to_sfc": Rint_coprime_sfc,
            "R_int_strictly_positive_on_0_1": Rint_pos_01,
            "distinct_real_roots_of_cur_in_open_0_1": n_roots_01,
            "elapsed_s": round(time.time() - t0, 3),
        }
        case["all_ok"] = ident_ok and sfc_is_squarefree and Rint_coprime_sfc and Rint_pos_01
        out["cases"].append(case)
        out["all_ok"] = out["all_ok"] and case["all_ok"]
        print(json.dumps(case, ensure_ascii=False), flush=True)

with open(os.path.join(DATA, "torso-cur-factor-identity-verify.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("ALL_OK", out["all_ok"], flush=True)
