# -*- coding: utf-8 -*-
"""head_jaw_exact.py — HEAD 下颌函数的唯一天然精确多项式定义（与 regions.js L155-162 一致）。

源码：jy = (y - 0.9)/0.14，记 v = jy ∈ [-1, 1]；
jaw(v) = 0.80 + 0.20 * smoothstep(-1, 0.25, v) = 4/5 + (1/5) * t^2 (3 - 2t)，
其中 t = clamp((v - (-1))/(1/4 - (-1)), 0, 1) = (v + 1)/(5/4) = (4/5)(v + 1)。
在 Piece I: v ∈ [-1, 1/4] 上 t ∈ [0,1]，无需 clamp 截断：
  jaw(v) 为 v 的三次有理多项式，升幂系数为 [612/625, 96/625, -144/625, -128/625]；
在 Piece II: v ∈ [1/4, 1] 上 t ≥ 1 被 clamp 为 1，jaw(v) = 1（常数多项式）。
接缝 v = 1/4 两侧均为 1 且导数均为 0（C^1 接缝）；端点 jaw(-1) = 4/5 > 0（恒正，从不为 0）。

历史教训（本包如实保留修订记录）：早期脚本误写 `jc = [4/5 + S[i]/5 for i in range(4)]`，
把常数 4/5 加到了全部 4 个幂次系数而非仅常数项，导致符号/模素数脚本与数值 smoothstep 脚本几何不一致。
本模块通过直接计算 `4/5 + (1/5)*(3t^2-2t^3)` 的精确多项式组合并在 7 个有理点断言等于真值，杜绝复发。
"""
from fractions import Fraction as Fr

def _pmul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out

def _padd(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else Fr(0)) + (b[i] if i < len(b) else Fr(0)) for i in range(n)]

def _pscale(a, s):
    s = Fr(s)
    return [x * s for x in a]

def _peval(p, x):
    s = Fr(0)
    for c in reversed(p):
        s = s * x + c
    return s

def piece_I_jaw_coeffs():
    t_poly = [Fr(4, 5), Fr(4, 5)]  # t = 4/5 + 4/5 * v
    t2 = _pmul(t_poly, t_poly)
    t3 = _pmul(t2, t_poly)
    S = _padd(_pscale(t2, 3), _pscale(t3, -2))  # 3t^2 - 2t^3
    jaw = _padd([Fr(4, 5)], _pscale(S, Fr(1, 5)))  # 常数 4/5 只加常数项！
    # 7 点精确前置断言
    for k in range(7):
        v = Fr(-1) + Fr(5, 24) * k  # 均匀覆盖 [-1, 1/4]
        t = (v + 1) * Fr(4, 5)
        expected = Fr(4, 5) + Fr(1, 5) * (3 * t * t - 2 * t * t * t)
        assert _peval(jaw, v) == expected, (v, _peval(jaw, v), expected)
    assert jaw == [Fr(612, 625), Fr(96, 625), Fr(-144, 625), Fr(-128, 625)]
    assert len(jaw) == 4 and jaw[3] != 0
    return jaw

def piece_jaw_coeffs(piece):
    if piece == "I":
        return piece_I_jaw_coeffs()
    if piece == "II":
        return [Fr(1)]
    raise ValueError(piece)

def jaw_float(v):
    t = (float(v) + 1.0) / 1.25
    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
    return 0.8 + 0.2 * (t * t * (3.0 - 2.0 * t))
