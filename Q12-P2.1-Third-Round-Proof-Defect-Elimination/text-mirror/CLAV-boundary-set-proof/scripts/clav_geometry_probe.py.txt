# -*- coding: utf-8 -*-
"""clav_geometry_probe.py — 精确探查 CLAV 两圆台的端盖平面、相交区域、Γ 与 I_0 结构。"""
import sys, os, json
from fractions import Fraction as Fr
sys.set_int_max_str_digits(0)

a = (Fr(0), Fr(23, 40), Fr(0))
bR = (Fr(29, 125), Fr(117, 250), Fr(1, 250))
bL = (-bR[0], bR[1], bR[2])
ra, rb, rM = Fr(29, 500), Fr(3, 50), Fr(59, 1000)
LR = tuple(bR[i] - a[i] for i in range(3))
LL = tuple(bL[i] - a[i] for i in range(3))
L2 = sum(c*c for c in LR)

def dot(u, v): return sum(x*y for x, y in zip(u, v))
def sub(u, v): return tuple(x-y for x, y in zip(u, v))
def cross(u, v):
    return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])

def info_frustum(q, L):
    qa = sub(q, a)
    t = dot(qa, L) / L2
    c = tuple(a[i] + t*L[i] for i in range(3))
    d = sub(q, c)
    rho2 = dot(d, d)
    r = ra + (rb - ra)*t  # 已验证 rMid=(ra+rb)/2 时 rA-2rM+rB=0
    return t, rho2, r, rho2 - r*r

def in_closed(q):
    tR, _, _, fR = info_frustum(q, LR)
    tL, _, _, fL = info_frustum(q, LL)
    inR = (0 <= tR <= 1) and (fR <= 0)
    inL = (0 <= tL <= 1) and (fL <= 0)
    return inR, inL, inR or inL

print("L2 =", L2, "float", float(L2))
print("LR =", LR, "LL =", LL)
print("L_R . L_L =", dot(LR, LL), "L_R x L_L =", cross(LR, LL))

# 起点端盖圆盘 D_R^0：t_R=0, rho<=ra。测试圆心 a 与偏离 a 的若干点的小邻域覆盖情况
# 用局部方向枚举：在 q 周围取 26 个精确方向点 q ± eps*e_k（eps 很小）检查是否全部 in_closed
def check_ball_in_union(q, eps, grid=3):
    # 用 [-eps,eps] 网格采样（辅助证据），并辅以局部锥判定（见下）
    samples = 0; inside = 0
    n = grid
    for i in range(n + 1):
        for j in range(n + 1):
            for k in range(n + 1):
                dq = (q[0] - eps + 2*eps*i/n, q[1] - eps + 2*eps*j/n, q[2] - eps + 2*eps*k/n)
                samples += 1
                if in_closed(dq)[2]: inside += 1
    return inside, samples

# 线 ℓ_0：两起始端盖平面的交线方向 cross(LR, LL)
d0 = cross(LR, LL)
print("start cap planes intersection line direction =", tuple(str(x) for x in d0))

# 检查 D_R^0 内部点 q = a + s * u（u 在平面 t_R=0 内）的小球覆盖比例
uR = cross(LR, (Fr(1), Fr(0), Fr(0)))  # 平面内一向量
# 找平面内两正交方向
e1 = cross(LR, (Fr(0), Fr(0), Fr(1)))
e2 = cross(LR, e1)
for s in [Fr(0), Fr(1, 20), Fr(1, 5), Fr(1, 2)]:
    for sign in [1, -1]:
        q = tuple(a[i] + sign*s*e2[i] for i in range(3))  # 距 a 距离 = |s|*|e2|
        # 计算径向距离与 ra 比值
        _, rho2, r, fR = info_frustum(q, LR)
        tL, _, _, fL = info_frustum(q, LL)
        inside_union = in_closed(q)[2]
        # 局部精确内部测试：对 q 周围极小球用线性化必要条件（或 6x6 采样辅助）
        ins, tot = check_ball_in_union(q, Fr(1, 10**7), grid=8)
        print(f"q in D_R^0 dir s={s} sign={sign}: rho/ra={float((rho2/r**2))**0.5:.4f}, tL={float(tL):.5f}, fL={float(fL):.6f}, in_union={inside_union}, ball_grid_in_union={ins}/{tot}")

# 用精确法找 Γ：在 x-z 或参数化射线方向上求侧面方程交点（用数值求根辅助再精化为有理点）
# 更简单：在 t_R 固定参数截面或对称面 x=0 上求两圆台边界
# 对称面 x=0：由对称性，q=(0,y,z)，若 t_R 与 t_L 相同（因为 L_R 与 L_L 的 y,z 分量相同、x 分量相反）！
# 当 q_x = 0 时：t_R(q) = ((q-a)·L_R)/L^2 与 t_L(q) 相同（x 差为 0）！故 t_L=t_R=t，c_L 与 c_R 的 y,z 相同、x=±dx*t。
# 径向平方 rho_R^2 = (x - dx*t)^2 + ...，在 x=0 时为 (dx*t)^2 + dy_perp^2 —— 即两圆台在 x=0 平面上的截面圆心分别在 (±|dx|*t? 不对 c_R x = 0+ t*L_R[0] = 0.232t, c_L x = -0.232t)
print("--- x=0 symmetry plane slice ---")
for tnum in [0, 1, 10, 25, 50, 100]:
    t = Fr(tnum, 100)
    # 取 y,z 使 q 在平面 x=0 上且为 t 参数对应中心截面的垂足？ 直接在平面 x=0 上扫描 z 方向距离
    q_c = (Fr(0), a[1] + t*LR[1], a[2] + t*LR[2])
    # 沿 z 方向（垂直于轴的 x=0 分量？LR 在 x=0 平面内投影方向为 (0, LR[1], LR[2])，平面内法向为 (0, LR[2], -LR[1])）
    n_yz = (Fr(0), LR[2], -LR[1])
    norm2 = dot(n_yz, n_yz)
    found = []
    # 解 rho_R^2 = r(t)^2 沿 q = q_c + s*n_yz（注意 n_yz 垂直于 LR 的 y,z 分量，所以沿 n_yz 移动时 t 不变！）
    # 检查 dot(n_yz, LR) = LR[2]*LR[1] + (-LR[1])*LR[2] = 0 -> 确实 t 不变！
    # rho_R^2 = (0 - t*LR[0])^2 + s^2 * norm2 = t^2*LR[0]^2 + s^2*norm2
    for sgn in [1, -1]:
        # 二分求 s 使 rho_R^2 = r(t)^2
        lo, hi = Fr(0), Fr(1)
        for _ in range(80):
            mid = (lo + hi) / 2
            val = t*t*LR[0]*LR[0] + mid*mid*norm2 - (ra + Fr(2,1000)*t)**2
            if val > 0: hi = mid
            else: lo = mid
        s = (lo + hi) / 2
        q = tuple(q_c[i] + sgn*s*n_yz[i] for i in range(3))
        inR, inL, inU = in_closed(q)
        fR = info_frustum(q, LR)[3]
        fL = info_frustum(q, LL)[3]
        found.append((float(s), inR, inL, float(fR), float(fL)))
    print(f"t={float(t):.2f}: sgn+ and sgn-:", found)
