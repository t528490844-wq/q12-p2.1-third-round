# -*- coding: utf-8 -*-
"""torso_exact_resultant_audit.py (attempt 2) — TORSO 分式段精确结式、剥离因子、平方自由化与 Sturm 域内实根审计。

全部数学判定为精确运算（无模素数概率性平方自由假设、无浮点近似）：
1) te.resultant_t 在 Q[u] 上做精确 Bareiss 结式（fraction-free Bareiss）；
2) 将 res 通分变为正标量倍的整系数多项式 P_int，用 vendor torso_exact._ip_gcd（带本原化的整数伪余式 Euclid，
   在 Q[u] 上精确）求 G = gcd(P_int, P_int')；再对 P_int 与 G 做一次精确长除得平方自由核 sf_int（零余式断言）；
3) Sturm 链用 vendor torso_exact._ip_sturm_chain（带内容正因子本原化的符号保持伪余式 Sturm，正标量倍数不改变变号数），
   开区间 (0,1) 不同实根数由 V(0)-V(1) 给出并检查端点非根；
4) 同时核对 res 的 u^k 与 R_int^k 剥离与精确重构恒等式。

attempt 1 因对次数 ~242/466 的 Fraction 多项式直接做 poly_gcd / sturm_chain 系数分母膨胀，运行 6m42s 无首项产出，
由本审计主动停止并改用整数本原 PRS；attempt 1 空日志已归档 formal-test-execution-logs/attempt1-failures/。
"""
import sys, os, json, time
from fractions import Fraction as Fr
sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(os.path.join(HERE, "..", "data"))
os.makedirs(OUT, exist_ok=True)
VEND = os.path.join(HERE, "vendor_torso")
sys.path.insert(0, VEND)
import exact_math as em
import torso_exact as te

def log(msg):
    print("[%s] %s" % (time.strftime("%H:%M:%S"), msg), flush=True)

def divmod_poly(a, b):
    a = [Fr(c) for c in em.trim(a)]
    b = [Fr(c) for c in em.trim(b)]
    assert any(b), "zero divisor"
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
    assert len(r) == 1 and r[0] == 0, "exact polynomial division remainder nonzero"
    return q

def to_int_poly(p_fr):
    l = 1
    for c in p_fr:
        l = l * c.denominator // __import__("math").gcd(l, c.denominator)
    ip = [int(c * l) for c in p_fr]
    if ip and ip[-1] < 0:
        ip = [-v for v in ip]
    return ip

def ip_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return te.ip_trim(out)

def ip_eval_frac(p, x):
    s = Fr(0)
    for c in reversed(p):
        s = s * x + c
    return s

def sturm_count_open_int(sf_int, lo=Fr(0), hi=Fr(1)):
    # 从平方自由核中除掉位于区间端点的线性因子，再算 (lo,hi) 开区间根数（开区间不含端点）
    q = list(sf_int)
    n_end_removed = 0
    for ep in (lo, hi):
        # (u - ep) 的整数原语多项式：ep = a/b -> b*u - a
        ep_lin = [-(ep.numerator), ep.denominator]
        while len(q) > 1 and ip_eval_frac(q, ep) == 0:
            # 在 Q 上精确长除
            qf, rf = divmod_poly(q, ep_lin)
            assert len(rf) == 1 and rf[0] == 0
            assert all(c.denominator == 1 for c in qf)
            q = [int(c) for c in qf]
            if q[-1] < 0: q = [-v for v in q]
            n_end_removed += 1
    assert ip_eval_frac(q, lo) != 0 and ip_eval_frac(q, hi) != 0
    ch = te._ip_sturm_chain(q)
    v0 = te._ip_variations(ch, lo)
    v1 = te._ip_variations(ch, hi)
    return v0 - v1, len(ch), len(q) - 1, n_end_removed

results = {"queries": [], "method": "exact Bareiss over Q[u] + primitive integer PRS gcd + integer signed-PRS Sturm"}
QUERIES = [
    ("sample_round2", (Fr(3, 10), Fr(2, 5), Fr(1, 10))),
    ("degenerate_axis", (Fr(0), Fr(2, 5), Fr(0))),
]
SEGS = {2: te.SEGMENTS[1], 5: te.SEGMENTS[4]}

for qname, (px, py, pz) in QUERIES:
    for sidx in (2, 5):
        tag = "%s seg%d" % (qname, sidx)
        seg = SEGS[sidx]
        log("START " + tag)
        t0 = time.time()
        E1, C, A, N, R, y = te.build_E1_frac(seg, px, py, pz)
        dt_E1, du_E1 = te.b_deg_t(E1), max(em.deg(r) for r in E1)
        dt_C, du_C = te.b_deg_t(C), max(em.deg(r) for r in C)
        log("built E1/C for %s dt_E1=%s du_E1=%s" % (tag, dt_E1, du_E1))
        raw_cache = os.path.join(OUT, "torso-raw-resultant-%s-seg%d.json" % (qname, sidx))
        loaded_cache = False
        if os.path.isfile(raw_cache):
            rcj = json.load(open(raw_cache, encoding="utf-8"))
            res = [Fr(int(n), int(d)) for n, d in rcj["res_coeffs_num_den"]]
            if em.deg(res) == rcj["deg_res_exact_Q"]:
                loaded_cache = True
        if not loaded_cache:
            res = em.trim(te.resultant_t(E1, C))
            with open(raw_cache, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"query_name": qname, "seg": sidx, "deg_res_exact_Q": em.deg(res),
                           "method": "te.resultant_t exact Q[u] Bareiss (no caching of intermediate)",
                           "res_coeffs_num_den": [[str(c.numerator), str(c.denominator)] for c in res]}, f, ensure_ascii=False)
        t_res = time.time() - t0
        log("resultant ready for %s deg=%d cache=%s in %.2fs" % (tag, em.deg(res), loaded_cache, t_res))

        t1 = time.time()
        P_int = to_int_poly(res)
        dp = te.ip_deriv(P_int)
        G = te._ip_gcd(P_int, dp)
        t_gcd = time.time() - t1
        log("integer gcd done for %s degG=%d in %.2fs" % (tag, len(G) - 1, t_gcd))

        t2 = time.time()
        # squarefree quotient in Q[u] via exact single long division of P_int by G
        sf_fr = exact_div_poly(P_int, G)
        sf_int = [int(c) for c in sf_fr]
        assert all(Fr(c).denominator == 1 for c in sf_fr)
        if sf_int[-1] < 0:
            sf_int = [-v for v in sf_int]
        # verify P_int is positive scalar times G * sf_int
        prod = ip_mul(G, sf_int)
        assert len(prod) == len(P_int)
        ratio = Fr(P_int[-1], prod[-1])
        assert ratio > 0 and all(Fr(P_int[i]) == ratio * prod[i] for i in range(len(P_int)))
        # also squarefree check of sf_int: gcd(sf_int, sf_int') degree 0
        G2 = te._ip_gcd(sf_int, te.ip_deriv(sf_int))
        assert len(G2) == 1
        n_real_01, chain_len, deg_sf_open, n_end_rm_sf = sturm_count_open_int(sf_int)
        t_sf = time.time() - t2
        log("sturm done for %s deg_sf=%d deg_sf_open=%d endpoint_roots_removed=%d roots_in_(0,1)=%d in %.2fs" % (tag, len(sf_int) - 1, deg_sf_open, n_end_rm_sf, n_real_01, t_sf))

        # strip u and R_int from original res
        k_u = 0
        cur = [Fr(c) for c in res]
        while len(cur) > 1 and cur[0] == 0:
            cur = cur[1:]
            k_u += 1
        r0, rc = seg["r0"], seg["rc"]
        R_int = [Fr(0)] * (seg["q"] + 1)
        R_int[0] = r0.numerator * rc.denominator
        R_int[seg["q"]] = rc.numerator * r0.denominator
        k_R = 0
        while True:
            qpoly, rem = divmod_poly(cur, R_int)
            if not (len(rem) == 1 and rem[0] == 0):
                break
            cur = qpoly
            k_R += 1
        recon = [Fr(c) for c in cur]
        for _ in range(k_R):
            prod2 = [Fr(0)] * (len(recon) + len(R_int) - 1)
            for i, x in enumerate(recon):
                for j, yc in enumerate(R_int):
                    prod2[i + j] += x * yc
            recon = prod2
        recon = [Fr(0)] * k_u + recon
        scalar = (res[em.deg(res)] / recon[em.deg(recon)]) if em.deg(res) == em.deg(recon) and em.deg(recon) >= 0 else None
        factor_identity_ok = scalar is not None and all(res[i] == scalar * recon[i] for i in range(len(res)))
        # compare sf degree to stripped cur degree
        sf_div_of_cur_rem = divmod_poly(cur, sf_fr)[1]

        entry = {
            "query_name": qname, "px": str(px), "py": str(py), "pz": str(pz), "seg": sidx,
            "deg_t_E1": dt_E1, "deg_u_E1": du_E1, "deg_t_C": dt_C, "deg_u_C": du_C,
            "sylvester_bound_deg_u": du_E1 * dt_C + dt_E1 * du_C,
            "deg_res_exact_Q": em.deg(res),
            "k_u_stripped": k_u, "k_R_stripped": k_R,
            "deg_cur_after_strip": em.deg(cur),
            "deg_squarefree_exact_Q": len(sf_int) - 1,
            "sf_divides_stripped_cur_exact": (len(sf_div_of_cur_rem) == 1 and sf_div_of_cur_rem[0] == 0),
            "loaded_from_raw_cache": loaded_cache,
            "deg_sf_open_after_endpoint_strip": deg_sf_open,
            "endpoint_roots_stripped_for_open_interval": n_end_rm_sf,
            "integer_gcd_degree": len(G) - 1,
            "sf_squarefree_verified_by_exact_gcd": True,
            "factor_identity_res_eq_scalar_u_k_R_k_cur": factor_identity_ok,
            "sturm_chain_length": chain_len,
            "sturm_distinct_real_roots_of_sf_in_open_0_1": n_real_01,
            "elapsed_s_note": "elapsed_resultant_s includes cache read time if loaded_from_raw_cache",
            "elapsed_resultant_s": round(t_res, 4), "elapsed_gcd_s": round(t_gcd, 4),
            "elapsed_sf_and_sturm_s": round(t_sf, 4),
            "res_coeffs_num_den": [[str(c.numerator), str(c.denominator)] for c in res] if em.deg(res) <= 500 else None,
            "sf_coeffs_asc": [str(c) for c in sf_int],
        }
        with open(os.path.join(OUT, "torso-res-audit-%s-seg%d.json" % (qname, sidx)), "w", encoding="utf-8", newline="\n") as f:
            json.dump(entry, f, ensure_ascii=False, indent=1)
        summary = {k: v for k, v in entry.items() if k not in ("res_coeffs_num_den", "sf_coeffs_asc")}
        print("SUMMARY " + json.dumps(summary, ensure_ascii=False), flush=True)
        results["queries"].append(summary)

with open(os.path.join(OUT, "torso-res-audit-summary.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
log("ALL DONE")
