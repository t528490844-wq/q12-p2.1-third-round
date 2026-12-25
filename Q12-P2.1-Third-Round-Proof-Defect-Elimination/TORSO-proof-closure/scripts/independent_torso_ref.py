# -*- coding: utf-8 -*-
r"""independent_torso_ref.py — T3 自写独立精确有理区间参考距离界（不导入、不调用 R2 任何原型代码）。

目的：为 TORSO_SHELL (part_id=6) / TORSO_INNER (part_id=7) 提供独立于 R2 结式/区间原型代码的
数学下界 LB（∂Ω_part 上距离平方下界，superset-over-approximation 保证 lb <= 真实最小距离²）
与显式边界点见证上界 UB（精确有理点 q ∈ ∂Ω_part，||p-q||² = d² 精确值）。

几何来源：q12/regions.js L41–88（R-DEC 精确十进制字面量 + 精确代数指数 9/10、17/20，非 Math.pow 浮点）：
  R(y) 五段（分段接缝 y = -3/10, -3/25, 1/50, 9/50, 17/50, 1/2）；
  depth D = C.TORSO.depth —— 由脚本调用方传入精确值（源码 ruleVersion.js C.TORSO.depth，运行时核对）；
  torsoTop(x) = 1/2 - 3/40 * smoothstep(7/200, 13/50, |x|)；
  SHELL: 0.93 <= rho <= 1, -0.3 <= y <= 0.5, y <= T(x) => ∂Ω 由 rho=1 外侧、rho=0.93 内侧（在 y<=T(x) 限制内）、
         y=-0.3 底环面 rho∈[0.93,1]、y=T(x) 曲顶 rho∈[0.93,1]、y=0.5 平顶环面（|x|<=0.035）组成；
  INNER: rho<=0.86, -0.285<=y<=0.47, y<=T(x) => 边界由 rho=0.86 侧面、y=-0.285 底圆盘、y=0.47 平顶（T(|x|)>=0.47）、
         y=T(x) 曲顶（rho<=0.86, T<=0.47）组成。

下界原理：对每一边界 patch 的参数域取参数区间盒 B，用纯有理区间算术求坐标区间 [Xlo,Xhi],[Ylo,Yhi],[Zlo,Zhi]，
则对 B 内任意参数对应的点 q，||p-q||² >= sum_i min_{v∈[Iv_lo,Iv_hi]} (v-p_i)² =: lb(B)。
因 patch(B) ⊆ patch_superset(B)，min_{q∈patch} ||p-q||² >= min_{q∈patch_superset} ||p-q||² >= min_B lb(B)。
所有计算为 Fraction 精确算术，无任何 epsilon 判等、无浮点、无采样冒充全域。
"""
from fractions import Fraction as F

D_DEFAULT = F(31, 50)


class IV:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = F(lo) if hi is None else F(hi)
        if self.lo > self.hi:
            raise ValueError("invalid interval")

    def __add__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        return IV(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return IV(-self.hi, -self.lo)

    def __sub__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        return IV(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return (o if isinstance(o, IV) else IV(o)) - self

    def __mul__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        vals = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return IV(min(vals), max(vals))

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("interval division crosses zero")
        return self * IV(1 / o.hi, 1 / o.lo)

    def sq(self):
        if self.lo <= 0 <= self.hi:
            return IV(F(0), max(self.lo * self.lo, self.hi * self.hi))
        return IV(min(self.lo * self.lo, self.hi * self.hi), max(self.lo * self.lo, self.hi * self.hi))

    def min_sq(self):
        return self.sq().lo


def smoothstep_iv(e0, e1, x):
    # only called on intervals not crossing knot e0/e1 after domain split, or monotone clamp handled by subdivision
    t = (x - e0) / (e1 - e0)
    # clamp to [0,1] conservatively
    tlo = max(F(0), min(F(1), t.lo))
    thi = max(F(0), min(F(1), t.hi))
    t = IV(tlo, thi)
    return t.sq() * (IV(3) - 2 * t)


def _rat_pow_root_bounds(s_lo, s_hi, num_pow, den_pow):
    """Return [wl, wh] with wl^num_pow <= s_lo^den_pow and wh^num_pow >= s_hi^den_pow, 0<=wl<=wh<=1."""
    # w = s^(den_pow/num_pow), monotone increasing for s>=0
    sl = max(F(0), s_lo) ** den_pow
    sh = min(F(1), max(F(0), s_hi)) ** den_pow
    lo, hi = F(0), F(1)
    for _ in range(32):
        m = (lo + hi) / 2
        if m ** num_pow <= sl:
            lo = m
        else:
            hi = m
    wl = lo
    lo2, hi2 = F(0), F(1)
    for _ in range(32):
        m = (lo2 + hi2) / 2
        if m ** num_pow >= sh:
            hi2 = m
        else:
            lo2 = m
    wh = hi2
    assert wl ** num_pow <= sl and wh ** num_pow >= sh
    return wl, wh


R_KNOTS = sorted(set([F(-3, 10), F(-3, 25), F(1, 50), F(9, 50), F(17, 50), F(1, 2)]))


def R_interval(y_iv):
    """Exact interval enclosure of R(y) on y_iv (splits at exact knots internally via caller)."""
    y0, y1 = y_iv.lo, y_iv.hi
    if y0 >= F(17, 50):  # [0.34, 0.5]
        s = smoothstep_iv(F(17, 50), F(1, 2), y_iv)
        return F(28, 125) - F(7, 250) * s
    if y0 >= F(9, 50):  # [0.18, 0.34]: 0.17 + 0.054 * S^0.9
        s = smoothstep_iv(F(9, 50), F(17, 50), y_iv)
        wl, wh = _rat_pow_root_bounds(s.lo, s.hi, 10, 9)
        return F(17, 100) + F(27, 500) * IV(wl, wh)
    if y0 >= F(1, 50):  # [0.02, 0.18]
        s = smoothstep_iv(F(1, 50), F(9, 50), y_iv)
        return F(7, 50) + F(3, 100) * s
    if y0 >= F(-3, 25):  # [-0.12, 0.02]
        s = smoothstep_iv(F(1, 50), F(-3, 25), y_iv)
        return F(7, 50) + F(9, 500) * s
    # [-0.30, -0.12]: 0.085 + 0.073 * t^0.85
    t = smoothstep_iv(F(-3, 10), F(-3, 25), y_iv)
    wl, wh = _rat_pow_root_bounds(t.lo, t.hi, 20, 17)
    return F(17, 200) + F(73, 1000) * IV(wl, wh)


def T_interval(x_iv):
    # T(x) = 1/2 - 3/40 * smoothstep(7/200, 13/50, |x|); exact via |x| interval
    ax = IV(min(abs(x_iv.lo), abs(x_iv.hi)), max(abs(x_iv.lo), abs(x_iv.hi)))
    if x_iv.lo <= 0 <= x_iv.hi:
        ax = IV(F(0), max(abs(x_iv.lo), abs(x_iv.hi)))
    s = smoothstep_iv(F(7, 200), F(13, 50), ax)
    return F(1, 2) - F(3, 40) * s


def R_exact_at_knot(y):
    assert y in R_KNOTS
    vals = {F(-3, 10): F(17, 200), F(-3, 25): F(79, 500), F(1, 50): F(7, 50), F(9, 50): F(17, 100), F(17, 50): F(28, 125), F(1, 2): F(49, 250)}
    return vals[y]


def _split_y_intervals(y_lo, y_hi, max_boxes_y=24):
    cuts = sorted(set([y_lo, y_hi] + [k for k in R_KNOTS if y_lo < k < y_hi]))
    out = []
    for a, b in zip(cuts, cuts[1:]):
        if a == b:
            continue
        # subdivide each knot-free segment uniformly into <= max_boxes_y pieces (adaptive count)
        n = min(max_boxes_y, max(1, int((b - a) * 40) + 1))
        for i in range(n):
            lo = a + (b - a) * i / n
            hi = a + (b - a) * (i + 1) / n
            out.append(IV(lo, hi))
    return out


def R_exact(y):
    """Exact R(y) at rational y where S(y)^(q/p) is rational (at knots always exact rational)."""
    if y in R_KNOTS:
        return R_exact_at_knot(y)
    raise ValueError("use explicit y with rational R (e.g. knots) for exact rational witnesses")


def lateral_point(y, tau, c_scale, D=D_DEFAULT):
    """Exact point (x, y, z) on rho=c_scale ellipse at knot y using rational tau = tan(theta/2)."""
    Rv = R_exact(y)
    Rc = Rv * c_scale
    den = 1 + tau * tau
    x = Rc * (1 - tau * tau) / den
    z = D * Rc * (2 * tau) / den
    return (x, y, z)


def verify_point_on_part_boundary(part_id, q, D=D_DEFAULT):
    """Exact verification that rational point q lies on ∂Ω_part (sufficient exact certificate)."""
    x, y, z = q
    if part_id == 6:
        if not (F(-3, 10) < y < F(1, 2)):
            return False
        Rv = R_interval(IV(y))
        if Rv.lo != Rv.hi:
            return False
        # rho = 1 outer lateral and -0.3 < y < T(x) => q on smooth outer lateral boundary
        rho2_scaled = (x * x + z * z / (D * D)) / (Rv.lo * Rv.lo)
        T_x = F(1, 2) - F(3, 40) * _smoothstep_exact(F(7, 200), F(13, 50), abs(x))
        if rho2_scaled == 1 and y < T_x and F(-3, 10) < y:
            return True
        # inner lateral rho = 0.93 with -0.3 < y < T(x): inner side of shell also on ∂Ω_6
        if rho2_scaled == F(93, 100) ** 2 and y < T_x:
            return True
        return False
    elif part_id == 7:
        if not (F(-285, 1000) < y < F(47, 100)):
            return False
        Rv = R_interval(IV(y))
        if Rv.lo != Rv.hi:
            return False
        rho2_scaled = (x * x + z * z / (D * D)) / (Rv.lo * Rv.lo)
        T_x = F(1, 2) - F(3, 40) * _smoothstep_exact(F(7, 200), F(13, 50), abs(x))
        if rho2_scaled == F(86, 100) ** 2 and y < T_x:
            return True
        return False
    return False


def _smoothstep_exact(e0, e1, x):
    t = (x - e0) / (e1 - e0)
    t = max(F(0), min(F(1), t))
    return t * t * (3 - 2 * t)


def certified_distance_bounds(part_id, p, delta, D=D_DEFAULT, depth_budget=6000, init_y_boxes=18):
    """Compute (lb_d2, ub_d2, ub_witness_q, detail) for d(p, ∂Ω_part)².
    Invariant (proved by construction): lb_d2 <= true_min_d2 <= ub_d2 (when ub_witness is not None).
    near=True & cmp=-1 certified iff ub_d2 < delta² (or exact equality ub==delta² gives cmp<=0 / near=True with cmp∈{-1,0});
    near=False & cmp=+1 certified iff lb_d2 > delta².
    """
    px, py, pz = p
    delta2 = delta * delta
    # --- initial coarse partition over patches and tau charts ---
    boxes = []  # (lb_d2, tag, box)
    tau_charts = [("R", IV(F(-1), F(1))), ("L", IV(F(-1), F(1)))]  # chart L uses cos -> -cos

    def lateral_lb(c_scale, ylo, yhi):
        for yiv in _split_y_intervals(ylo, yhi, init_y_boxes):
            Rv = R_interval(yiv)
            for tname, tiv0 in tau_charts:
                # subdivide tau into 4 initial intervals
                for k in range(4):
                    tl = tiv0.lo + (tiv0.hi - tiv0.lo) * k / 4
                    th = tiv0.lo + (tiv0.hi - tiv0.lo) * (k + 1) / 4
                    boxes.append((None, ("lat", c_scale, tname), (yiv, IV(tl, th))))

    # lateral patches
    if part_id == 6:
        lateral_lb(F(1), F(-3, 10), F(1, 2))
        lateral_lb(F(93, 100), F(-3, 10), F(1, 2))
    else:
        lateral_lb(F(86, 100), F(-285, 1000), F(47, 100))

    # bottom patch lower bound (parameterize rho or radial u)
    if part_id == 6:
        yb = F(-3, 10)
        Rb = R_exact(yb)
        rho_ranges = [(F(93, 100), F(1))]
    else:
        yb = F(-285, 1000)
        Rb = R_exact(yb)
        rho_ranges = [(F(0), F(86, 100))]
    for rlo, rhi in rho_ranges:
        for ir in range(3):
            r_iv = IV(rlo + (rhi - rlo) * ir / 3, rlo + (rhi - rlo) * (ir + 1) / 3)
            for tname in ("R", "L"):
                for k in range(6):
                    tl, th = F(-1) + F(2 * k, 6), F(-1) + F(2 * (k + 1), 6)
                    boxes.append((None, ("cap", yb, Rb, r_iv, tname), (None, IV(tl, th))))

    # top flat cap (y=0.5 shell, y=0.47 inner): over-approximate by ignoring |x| / T restriction (superset -> sound LB)
    if part_id == 6:
        yt = F(1, 2)
        Rt = R_exact(yt)
        for tname in ("R", "L"):
            for k in range(4):
                tl, th = F(-1) + F(2 * k, 4), F(-1) + F(2 * (k + 1), 4)
                boxes.append((None, ("cap", yt, Rt, IV(F(93, 100), F(1)), tname), (None, IV(tl, th))))
    else:
        yt = F(47, 100)
        # R(0.47) exact rational: 0.224 - 0.028*smoothstep(0.34,0.5,0.47) is rational (S rational -> smoothstep rational, no pow)
        yt_val = R_at_y_exact_polynomial(yt)
        for tname in ("R", "L"):
            for k in range(4):
                tl, th = F(-1) + F(2 * k, 4), F(-1) + F(2 * (k + 1), 4)
                boxes.append((None, ("cap", yt, yt_val, IV(F(0), F(86, 100)), tname), (None, IV(tl, th))))

    # curved top patch y = T(x) over x in [0.035, 0.26], rho within shell/core radial band:
    # parameterize (x, s) with z = s * zmax(x) via 2D boxes: represent x interval and z interval directly (superset box of (x,z) domain!)
    # Simpler & sound: a 3D axis-aligned box of points on plane-patch is NOT subset of surface for lower bound?
    # For lower bound on min over surface S of ||p-q||², we can take ANY geometric region G ⊇ S: min_{q∈S} f(q) >= min_{q∈G} f(q).
    # A 3D axis-aligned box G containing a surface patch also gives a sound LB via coordinate min_sq! Use 3D boxes directly.
    t_lo_x, t_hi_x = F(7, 200), F(26, 100)
    for side in (1, -1):
        for ix in range(4):
            xl = t_lo_x + (t_hi_x - t_lo_x) * ix / 4
            xh = t_lo_x + (t_hi_x - t_lo_x) * (ix + 1) / 4
            if side < 0:
                xl, xh = -xh, -xl
            xiv = IV(xl, xh)
            tiv = T_interval(xiv)
            # rho constraint z range: |z| <= D * c_max * R(T(x)) (over-approximate R by max R over y range)
            # R on [T(xh), T(xl)] subset [0.4, 0.5] => R <= 28/125
            zmax = D * (F(1) if part_id == 6 else F(86, 100)) * F(28, 125)
            # 3D box (x, y in T range, z in [-zmax, zmax]) contains curved top patch
            gbox = (xiv, tiv, IV(-zmax, zmax))
            lb = _box3_lb(p, gbox)
            boxes.append((lb, ("curved3d",), gbox))

    def eval_lb(entry):
        lb0, tag, payload = entry
        kind = tag[0]
        if kind == "curved3d":
            return _box3_lb(p, payload)
        if kind == "lat":
            c_scale = tag[1]
            yiv, tiv = payload
            Rv = R_interval(yiv)
            Rc = Rv * c_scale
            den = IV(1) + tiv.sq()
            if tag[2] == "R":
                xiv = Rc * (IV(1) - tiv.sq()) / den
            else:
                xiv = -Rc * (IV(1) - tiv.sq()) / den
            ziv = D * Rc * (IV(2) * tiv) / den
            return (xiv - px).min_sq() + (yiv - py).min_sq() + (ziv - pz).min_sq()
        if kind == "cap":
            _, yb, Rb, r_iv, tname = tag
            Rc = Rb * r_iv
            tiv = tiv_of(payload)
            den = IV(1) + tiv.sq()
            if tname == "R":
                xiv = Rc * (IV(1) - tiv.sq()) / den
            else:
                xiv = -Rc * (IV(1) - tiv.sq()) / den
            ziv = D * Rc * (IV(2) * tiv) / den
            return (xiv - px).min_sq() + (IV(yb) - py).min_sq() + (ziv - pz).min_sq()
        raise ValueError(tag)

    def split_entry(tag, payload):
        kind = tag[0]
        out = []
        if kind == "lat":
            yiv, tiv = payload
            # split wider relative dimension
            ym, tm = (yiv.lo + yiv.hi) / 2, (tiv.lo + tiv.hi) / 2
            if (yiv.hi - yiv.lo) > (tiv.hi - tiv.lo) / 4:
                out = [(tag, (IV(yiv.lo, ym), tiv)), (tag, (IV(ym, yiv.hi), tiv))]
            else:
                out = [(tag, (yiv, IV(tiv.lo, tm))), (tag, (yiv, IV(tm, tiv.hi)))]
        elif kind == "cap":
            _, yb, Rb, r_iv, tname = tag
            tiv = tiv_of(payload)
            tm = (tiv.lo + tiv.hi) / 2
            out = [(tag, (None, IV(tiv.lo, tm))), (tag, (None, IV(tm, tiv.hi)))]
        elif kind == "curved3d":
            xiv, yiv, ziv = payload
            widths = (xiv.hi - xiv.lo, yiv.hi - yiv.lo, ziv.hi - ziv.lo)
            idx = widths.index(max(widths))
            ivs = [xiv, yiv, ziv]
            m = (ivs[idx].lo + ivs[idx].hi) / 2
            a, b = IV(ivs[idx].lo, m), IV(m, ivs[idx].hi)
            ivs1, ivs2 = list(ivs), list(ivs)
            ivs1[idx], ivs2[idx] = a, b
            out = [(tag, tuple(ivs1)), (tag, tuple(ivs2))]
        return out

    import heapq
    heap = []
    seq = 0
    for e in boxes:
        lb = eval_lb(e)
        heapq.heappush(heap, (lb, seq, e[1], e[2]))
        seq += 1
    # global lower bound over ALL boundary patches: minimum of lbs of a cover that covers entire ∂Ω
    # IMPORTANT: min-heap pops smallest lb first; we track global lb as minimum over current unpruned boxes PLUS pruned boxes lbs.
    # To keep global LB valid while splitting boxes into children (children union == parent domain!), replacing a box by its children
    # in a partition preserves the cover and global min of current box lbs is non-decreasing and always <= true min!
    current_min_lb = min(b[0] for b in heap)

    # explicit rational witness search for UB: sample knot heights and rational tau values on verified patches
    ub = None
    ub_q = None
    witness_ys = [k for k in R_KNOTS if (F(-3, 10) < k < F(1, 2) if part_id == 6 else F(-285, 1000) < k < F(47, 100))]
    taus = [F(i, 12) for i in range(-12, 13)] + [F(3, 2), F(-3, 2), F(5, 2), F(-5, 2)]
    for y in witness_ys:
        scales = [F(1), F(93, 100)] if part_id == 6 else [F(86, 100)]
        for cs in scales:
            for t in taus:
                q = lateral_point(y, t, cs, D)
                if verify_point_on_part_boundary(part_id, q, D):
                    d2 = (q[0] - px) ** 2 + (q[1] - py) ** 2 + (q[2] - pz) ** 2
                    if ub is None or d2 < ub:
                        ub, ub_q = d2, q

    processed = 0
    while heap and processed < depth_budget:
        lb_min = heap[0][0]
        if lb_min > delta2:
            # every remaining box in heap has lb >= lb_min > delta2, and cover is complete => global LB > delta2
            current_min_lb = lb_min
            break
        if ub is not None and ub < delta2 and lb_min > delta2:
            current_min_lb = lb_min
            break
        lb, _, tag, payload = heapq.heappop(heap)
        # stop splitting a box once its own lb > delta2 (can hold it fixed as pruned box by putting in pruned list)
        processed += 1
        children = split_entry(tag, payload)
        for ch_tag, ch_payload in children:
            ch_lb = eval_lb((None, ch_tag, ch_payload))
            heapq.heappush(heap, (ch_lb, seq, ch_tag, ch_payload))
            seq += 1
    current_min_lb = min(h[0] for h in heap) if heap else F(10**9)
    return {
        "lb_d2": current_min_lb,
        "ub_d2": ub,
        "ub_witness_q": [str(v) for v in ub_q] if ub_q else None,
        "heap_remaining": len(heap),
        "boxes_processed": processed,
    }


def tiv_of(payload):
    return payload[1]


def R_at_y_exact_polynomial(y):
    # exact R(y) for y in segments without algebraic power (or rational S with pow handled separately)
    # used only at y=0.47 in [0.34,0.5]: polynomial smoothstep
    if y >= F(17, 50):
        t = (y - F(17, 50)) / (F(1, 2) - F(17, 50))
        s = t * t * (3 - 2 * t)
        return F(28, 125) - F(7, 250) * s
    raise ValueError("unsupported exact y")


def _box3_lb(p, gbox):
    return (gbox[0] - p[0]).min_sq() + (gbox[1] - p[1]).min_sq() + (gbox[2] - p[2]).min_sq()
