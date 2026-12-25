# -*- coding: utf-8 -*-
r"""clav_set_verification.py — CLAV 集合证明的精确机器检查（Surd 精确二次域，零浮点断言）。
1. 构造精确在圆台侧面/端盖内/端盖圆周上的点（坐标属于同一二次域 Q(sqrt(N))）。
2. 用精确 int 成员判据与精确射线外逃证书（二进开单元 + 开区间精确正性判据）分类遮挡/公共边界。
3. 给出第二轮错误蕴含 q in dA minus int(B) => q not in dA cap dB 的 CLAV 精确有理反例及外逃证书。
4. 在闭集拓扑可实现的布尔组合上核对一般恒等式与不交并分解。
"""
import sys, os, json
from fractions import Fraction as Fr
from collections import Counter
sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "data"))
os.makedirs(OUT_DIR, exist_ok=True)

def sgn_int(x): return (x > 0) - (x < 0)

class S:
    """a + b*sqrt(q)，q 为固定正有理非平方常数（本脚本 q = |w_R|^2 = |w_L|^2）。"""
    __slots__ = ("a", "b", "q")
    q_default = None
    def __init__(self, a=0, b=0, q=None):
        self.a = Fr(a); self.b = Fr(b)
        self.q = Fr(q) if q is not None else S.q_default
    def __add__(self, o):
        o = o if isinstance(o, S) else S(o, 0, self.q)
        assert self.q == o.q
        return S(self.a + o.a, self.b + o.b, self.q)
    __radd__ = __add__
    def __neg__(self): return S(-self.a, -self.b, self.q)
    def __sub__(self, o):
        o = o if isinstance(o, S) else S(o, 0, self.q)
        return self + (-o)
    def __rsub__(self, o): return S(o, 0, self.q) + (-self)
    def __mul__(self, o):
        o = o if isinstance(o, S) else S(o, 0, self.q)
        assert self.q == o.q
        return S(self.a * o.a + self.b * o.b * self.q, self.a * o.b + self.b * o.a, self.q)
    __rmul__ = __mul__
    def inv(self):
        den = self.a * self.a - self.b * self.b * self.q
        assert den != 0, "division by exact zero"
        return S(self.a / den, -self.b / den, self.q)
    def __truediv__(self, o):
        o = o if isinstance(o, S) else S(o, 0, self.q)
        return self * o.inv()
    def sgn(self):
        if self.b == 0: return sgn_int(self.a)
        if self.a == 0: return sgn_int(self.b)
        if (self.a > 0 and self.b > 0) or (self.a < 0 and self.b < 0): return sgn_int(self.a)
        lhs, rhs = self.b * self.b * self.q, self.a * self.a
        if lhs > rhs: return sgn_int(self.b)
        if lhs < rhs: return sgn_int(self.a)
        return 0
    def __eq__(self, o):
        o = o if isinstance(o, S) else S(o, 0, self.q)
        return (self - o).sgn() == 0
    def __lt__(self, o): return (self - (o if isinstance(o, S) else S(o, 0, self.q))).sgn() < 0
    def __le__(self, o): return (self - (o if isinstance(o, S) else S(o, 0, self.q))).sgn() <= 0
    def __gt__(self, o): return (self - (o if isinstance(o, S) else S(o, 0, self.q))).sgn() > 0
    def __ge__(self, o): return (self - (o if isinstance(o, S) else S(o, 0, self.q))).sgn() >= 0
    def __repr__(self): return f"{self.a}+{self.b}*sqrt({self.q})" if self.b else str(self.a)
    def to_str(self): return f"({self.a})+({self.b})*sqrt({self.q})"

def to_s(x, q): return x if isinstance(x, S) else S(x, 0, q)

# 几何常量（精确有理，来自 regions.js CLAV 分支）
a = (Fr(0), Fr(23, 40), Fr(0))
bR = (Fr(29, 125), Fr(117, 250), Fr(1, 250))
bL = (Fr(-29, 125), Fr(117, 250), Fr(1, 250))
ra, rb = Fr(29, 500), Fr(3, 50)
LR = tuple(bR[i] - a[i] for i in range(3))
LL = tuple(bL[i] - a[i] for i in range(3))
L2 = sum(c * c for c in LR)

def add(u, v): return tuple(x + y for x, y in zip(u, v))
def mul(s, u): return tuple(s * x for x in u)

wR = (LR[1], -LR[0], Fr(0))
wL = (LL[1], -LL[0], Fr(0))
NR = sum(x*x for x in wR)
NL = sum(x*x for x in wL)
assert NR == NL
QVAL = NR
S.q_default = QVAL

def svec(qt): return tuple(to_s(x, QVAL) for x in qt)
aS = svec(a); LRS = svec(LR); LLS = svec(LL)

def vdot(u, v): return sum((x * y for x, y in zip(u, v)), S(0, 0, QVAL))
def vsub(u, v): return tuple(x - y for x, y in zip(u, v))
def vadd(u, v): return tuple(x + y for x, y in zip(u, v))
def vscale(s, u): return tuple(s * x for x in u)

def fparams(qs, Ls):
    qa = vsub(qs, aS)
    t = vdot(qa, Ls) / S(L2)
    c = vadd(aS, vscale(t, Ls))
    d = vsub(qs, c)
    rho2 = vdot(d, d)
    r = S(ra) + S(rb - ra) * t
    return t, rho2, r, rho2 - r * r

def closed_in(qs, side):
    t, rho2, r, F = fparams(qs, LRS if side == "R" else LLS)
    return t.sgn() >= 0 and (t - S(1)).sgn() <= 0 and (rho2 - r * r).sgn() <= 0

def int_in(qs, side):
    t, rho2, r, F = fparams(qs, LRS if side == "R" else LLS)
    return t.sgn() > 0 and (t - S(1)).sgn() < 0 and (rho2 - r * r).sgn() < 0

def quad_pos_on_open_interval(c2, c1, c0, l, u):
    """精确判定二次函数 g(s)=c2 s^2+c1 s+c0 在开区间 (l,u) 上恒有 g(s)>0。
    端点极限允许为 0（因端点不属于开区间）；若极小值点在区间内部，则极小值本身属于开区间，必须严格 >0。"""
    L = c2 * l * l + c1 * l + c0
    U = c2 * u * u + c1 * u + c0
    if L.sgn() < 0 or U.sgn() < 0:
        return False
    if c2.sgn() > 0:
        sv = -c1 / (S(2) * c2)
        if (sv - l).sgn() > 0 and (sv - u).sgn() < 0:
            gv = c2 * sv * sv + c1 * sv + c0
            if gv.sgn() <= 0:
                return False
    elif c2.sgn() == 0 and c1.sgn() == 0 and L.sgn() == 0:
        return False  # 恒零函数在开区间上不满足 >0
    return True

def ray_escape_cert(qs, v_rat, s0, max_depth=44):
    """严格证明：对一切 s in (0,s0)，qs + s*v_rat 均不在闭并集 Omega_L cup Omega_R 内。
    对二进开单元 (l,u)：t(s) 为一次函数，开区间取值严格介于 tl,tu 之间（或恒等），故
      t(s)<0 对一切 s∈(l,u) 成立 <=> max(tl,tu)<=0；t(s)>1 对一切 s∈(l,u) 成立 <=> min(tl,tu)>=1。
    F(s) 为二次函数，用 quad_pos_on_open_interval 精确判定。
    若全部开单元与 L、R 闭圆台均不交，则 (0,s0) 去掉可数端点集后与闭并集不交；闭并集为闭集，
    其补集为开集且包含该稠密子集，故包含整个 (0,s0)。无浮点、无假阳性。"""
    s0S = S(s0)
    vrS = svec(v_rat)
    polys = []
    for side, Ls in (("L", LLS), ("R", LRS)):
        t0 = fparams(qs, Ls)[0]
        slope = fparams(vadd(qs, vrS), Ls)[0] - t0
        vals = [fparams(vadd(qs, vscale(S(sv), vrS)), Ls)[3] for sv in (0, 1, 2)]
        c0 = vals[0]
        c2 = (vals[2] - S(2) * vals[1] + vals[0]) / S(2)
        c1 = vals[1] - c0 - c2
        polys.append((side, "t", [t0, slope]))
        polys.append((side, "F", [c0, c1, c2]))
    stack = [(Fr(0), Fr(1), 0)]
    cells_total = 0
    max_dep_used = 0
    while stack:
        af, bf, dep = stack.pop()
        l = s0S * S(af); u = s0S * S(bf)
        ok_L = False; ok_R = False
        for side, kind, cs in polys:
            if kind == "t":
                tl = cs[0] + cs[1] * l
                tu = cs[0] + cs[1] * u
                tmin = tl if tl < tu else tu
                tmax = tu if tl < tu else tl
                outside_t = (tmax.sgn() <= 0) or ((tmin - S(1)).sgn() >= 0)
                if outside_t:
                    if side == "L": ok_L = True
                    else: ok_R = True
            else:
                if quad_pos_on_open_interval(cs[2], cs[1], cs[0], l, u):
                    if side == "L": ok_L = True
                    else: ok_R = True
        cells_total += 1
        if ok_L and ok_R:
            continue
        if dep >= max_depth:
            return False, {"cells_visited": cells_total, "failed_depth": dep}
        mid = (af + bf) / 2
        stack.append((af, mid, dep + 1))
        stack.append((mid, bf, dep + 1))
        if dep + 1 > max_dep_used: max_dep_used = dep + 1
    return True, {"cells_visited": cells_total, "max_depth_used": max_dep_used}

def closed_union(qs):
    return closed_in(qs, "L") or closed_in(qs, "R")

escape_dirs = []
for vx in (-2, -1, 0, 1, 2):
    for vy in (-2, -1, 0, 1, 2):
        for vz in (-2, -1, 0, 1, 2):
            if vx == 0 and vy == 0 and vz == 0: continue
            escape_dirs.append((Fr(vx), Fr(vy), Fr(vz)))

def find_escape(qs, s0=Fr(1, 20000)):
    for v in escape_dirs:
        ok, meta = ray_escape_cert(qs, v, s0)
        if ok:
            return True, [str(x) for x in v], meta
    return False, None, None

report = {"tests": [], "method": "exact Fraction and Surd(QVAL) arithmetic; closed-set density for open-cell cover"}

# Test 1: 精确有理反例 + 外逃证书
d_line = (Fr(0), LR[2], -LR[1])
q0 = add(a, mul(Fr(1, 2), d_line))
q0S = svec(q0)
tL0 = fparams(q0S, LLS)[0]; tR0 = fparams(q0S, LRS)[0]
rho2_0 = fparams(q0S, LRS)[1]; ra2 = S(ra) * S(ra)
v_escape = tuple(-(LR[i] + LL[i]) for i in range(3))
esc0, esc0_meta = ray_escape_cert(q0S, v_escape, Fr(1, 20000))
res1 = {
    "name": "CLAV_exact_counterexample_to_round2_implication",
    "q0": [str(x) for x in q0],
    "q0_on_cap_intersection_line_t0": tL0.sgn() == 0 and tR0.sgn() == 0,
    "rho2_less_than_ra2_exact": (rho2_0 - ra2).sgn() < 0,
    "tL0": str(tL0), "tR0": str(tR0),
    "q0_in_int_cap_disk_of_R": (tR0.sgn() == 0) and (fparams(q0S, LRS)[3].sgn() < 0),
    "q0_not_in_int_L": not int_in(q0S, "L"),
    "q0_in_dR_minus_intL": closed_in(q0S, "R") and (not int_in(q0S, "R")) and (not int_in(q0S, "L")),
    "q0_in_dR_cap_dL": (not int_in(q0S, "R")) and (not int_in(q0S, "L")) and closed_in(q0S, "R") and closed_in(q0S, "L"),
    "ray_escape_direction": [str(x) for x in v_escape],
    "ray_escape_cert_ok": esc0,
    "ray_escape_cert_meta": esc0_meta,
    "q0_in_closed_union": closed_union(q0S),
}
res1["certifies_q0_in_boundary_of_union_and_implication_false"] = (
    res1["q0_in_dR_minus_intL"] and res1["q0_in_dR_cap_dL"] and esc0 and res1["q0_in_closed_union"])
report["tests"].append(res1)

# Test 2: 侧面 Surd 点（精确 F=0）
def make_lateral_point(side, t_rat, sign=1):
    Ls = LRS if side == "R" else LLS
    wS = svec(wR if side == "R" else wL)
    rt = ra + (rb - ra) * t_rat
    s = S(0, sign * rt / QVAL, QVAL)
    qs = vadd(vadd(aS, vscale(S(t_rat), Ls)), vscale(s, wS))
    assert (fparams(qs, Ls)[3]).sgn() == 0
    return qs

lat_stats = {"exact_F_zero_points": 0, "occluded_in_int_other": 0, "in_term1_outside_other": 0, "in_P_with_escape_certificate": 0, "in_P_no_certificate_found": 0}
for side in ("R", "L"):
    other = "L" if side == "R" else "R"
    for k in range(1, 40):
        t = Fr(k, 40)
        for sgn in (1, -1):
            qs = make_lateral_point(side, t, sgn)
            lat_stats["exact_F_zero_points"] += 1
            if int_in(qs, other):
                lat_stats["occluded_in_int_other"] += 1
                # 遮挡点若在 int(A∪B) 则不在 ∂Ω；由 int B ⊆ int(A∪B) 直接严格推出，无需外逃
            elif not closed_in(qs, other):
                lat_stats["in_term1_outside_other"] += 1
                ok, _, _ = find_escape(qs)
                assert ok, "boundary point in term1 failed ray escape certificate"
            else:
                # q in B \ int B = dB（闭凸体边界等式），故 q in dA cap dB = P
                assert not int_in(qs, other) and closed_in(qs, other)
                ok, _, _ = find_escape(qs)
                if ok:
                    lat_stats["in_P_with_escape_certificate"] += 1
                else:
                    lat_stats["in_P_no_certificate_found"] += 1
report["tests"].append({"name": "lateral_surd_points_exact_classification", "stats": lat_stats})
assert lat_stats["in_P_no_certificate_found"] == 0, "some P points lacked escape certificate"

# Test 3: 端盖内点与圆周点（精确 Surd）
cap_stats = []
for side in ("R", "L"):
    wS = svec(wR if side == "R" else wL)
    Ls = LRS if side == "R" else LLS
    other = "L" if side == "R" else "R"
    for tc in (Fr(0), Fr(1)):
        rc = ra if tc == 0 else rb
        for frac_num in (0, 1, 2, 3, 4):
            s = S(0, frac_num * rc / (4 * QVAL), QVAL)
            qs = vadd(vadd(aS, vscale(S(tc), Ls)), vscale(s, wS))
            Fval = fparams(qs, Ls)[3]
            expected_F = (rc * frac_num / 4)**2 - rc**2
            assert Fval.sgn() == sgn_int(Fr(expected_F))
            in_int_other = int_in(qs, other)
            in_c = closed_union(qs)
            if int_in(qs, side) or in_int_other:
                cat = "int_of_union_by_strict_int_membership"
            else:
                ok, _, _ = find_escape(qs) if in_c else (False, None, None)
                cat = "boundary_of_union_by_exact_escape_cert" if ok else ("outside_union" if not in_c else "UNRESOLVED_NO_CERT")
            cap_stats.append({"side": side, "t": str(tc), "rho_ratio": f"{frac_num}/4", "in_int_other": in_int_other, "category": cat})
report["tests"].append({"name": "cap_interior_circle_points_exact_classification", "records": cap_stats})
assert all(c["category"] != "UNRESOLVED_NO_CERT" for c in cap_stats), "cap point unresolved"

# Test 4: 闭集拓扑可实现的布尔组合真值表核对
# 必要拓扑约束（A,B 闭集，Omega=A∪B）：
# C1 intA⊆A, intB⊆B；C2 intA∪intB ⊆ intU ⊆ A∪B；
# C3 若 q∉A 且 q∈intU，则 q∈intB（补集为开集：取小球 Bδ(q)⊆(X\A)∩intU⊆B）；
# C4 若 q∉B 且 q∈intU，则 q∈intA（对称）。
logic_checks = 0
rhs2_overlap_cases = 0
for inA in (0, 1):
    for inIntA in (0, 1):
        if inIntA and not inA: continue
        for inB in (0, 1):
            for inIntB in (0, 1):
                if inIntB and not inB: continue
                for inIntU in (0, 1):
                    if (inIntA or inIntB) and not inIntU: continue
                    if inIntU and not (inA or inB): continue
                    if (not inA) and inIntU and (not inIntB): continue
                    if (not inB) and inIntU and (not inIntA): continue
                    lhs_boundary = (inA or inB) and (not inIntU)
                    dA = inA and not inIntA
                    dB = inB and not inIntB
                    t1, t2, t3 = (dA and not inB), (dB and not inA), (dA and dB and not inIntU)
                    rhs1 = t1 or t2 or t3
                    rhs2 = ((dA and not inIntB) or (dB and not inIntA) or (dA and dB)) and not inIntU
                    assert lhs_boundary == rhs1 == rhs2, f"boolean mismatch {(inA,inIntA,inB,inIntB,inIntU)}"
                    assert not ((t1 and t2) or (t1 and t3) or (t2 and t3))
                    u1, u2, u3 = (dA and not inIntB), (dB and not inIntA), (dA and dB)
                    if int(sum([bool(u1), bool(u2), bool(u3)])) > 1:
                        rhs2_overlap_cases += 1
                    logic_checks += 1
report["boolean_identity_cases_checked"] = logic_checks
report["rhs2_inner_three_terms_overlap_cases"] = rhs2_overlap_cases
report["cap_category_counts"] = dict(Counter(c["category"] for c in cap_stats))
report["all_ok"] = all(t.get("certifies_q0_in_boundary_of_union_and_implication_false", True) for t in report["tests"])
with open(os.path.join(OUT_DIR, "clav-set-verification.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print(json.dumps({"all_ok": report["all_ok"], "logic_checks": logic_checks, "rhs2_overlap_cases": rhs2_overlap_cases, "cap_counts": report["cap_category_counts"], "test1": res1, "lat_stats": lat_stats}, ensure_ascii=False, indent=1))
