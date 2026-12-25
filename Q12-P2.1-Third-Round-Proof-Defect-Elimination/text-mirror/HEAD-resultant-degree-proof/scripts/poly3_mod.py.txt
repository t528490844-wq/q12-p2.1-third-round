# -*- coding: utf-8 -*-
"""poly3_mod.py — 自包含三变量稀疏多项式（模素数 p 与有理域通用）运算与结式工具。
仅标准库。变量顺序固定 (v, w, r) 或指定子集；用于 HEAD 结式独立复算。
"""
import os, sys
from fractions import Fraction

def norm_c(c, p=None):
    if p is None:
        return c if isinstance(c, Fraction) else Fraction(c)
    return c % p

class P3:
    """dict {(i,j,k): coeff}，变量 (v,w,r)。"""
    def __init__(self, d=None, p=None):
        self.p = p
        self.d = {}
        if d:
            for k, c in d.items():
                c = norm_c(c, p)
                if c != 0:
                    self.d[tuple(int(x) for x in k)] = c

    @staticmethod
    def const(c, p=None):
        c = norm_c(c, p)
        return P3({} if c == 0 else {(0, 0, 0): c}, p)

    @staticmethod
    def var(idx, p=None):
        e = [0, 0, 0]; e[idx] = 1
        return P3({tuple(e): 1 % p if p else 1}, p)

    def trim(self):
        self.d = {k: v for k, v in self.d.items() if v != 0}
        return self

    def deg(self, idx):
        return max((k[idx] for k in self.d), default=-1)

    def deg2(self, i, j):
        return max((k[i] for k in self.d), default=-1)

    def copy(self):
        return P3(dict(self.d), self.p)

    def __add__(self, o):
        o = as_p3(o, self.p)
        d = dict(self.d)
        for k, v in o.d.items():
            d[k] = (d.get(k, 0) + v) % self.p if self.p else d.get(k, 0) + v
            if self.p == 0 and d[k] == 0:
                pass
        return P3(d, self.p).trim()

    def __neg__(self):
        return P3({k: (-v % self.p if self.p else -v) for k, v in self.d.items()}, self.p)

    def __sub__(self, o):
        return self + (-as_p3(o, self.p))

    def __mul__(self, o):
        o = as_p3(o, self.p)
        p = self.p
        if not self.d or not o.d:
            return P3({}, p)
        out = {}
        for (i1, j1, k1), c1 in self.d.items():
            for (i2, j2, k2), c2 in o.d.items():
                key = (i1 + i2, j1 + j2, k1 + k2)
                val = c1 * c2
                out[key] = (out.get(key, 0) + val) % p if p else out.get(key, 0) + val
        return P3(out, p).trim()

    def scale(self, s):
        s = norm_c(s, self.p)
        if s == 0 or not self.d:
            return P3({}, self.p)
        return P3({k: (v * s % self.p if self.p else v * s) for k, v in self.d.items()}, self.p).trim()

    def pow(self, n):
        r = P3.const(1, self.p)
        b = self
        while n:
            if n & 1:
                r = r * b
            b = b * b
            n >>= 1
        return r

    def diff(self, idx):
        out = {}
        for k, v in self.d.items():
            e = k[idx]
            if e:
                nk = list(k); nk[idx] -= 1
                out[tuple(nk)] = (v * e) % self.p if self.p else v * e
        return P3(out, self.p).trim()

    def subst_one(self, idx, poly1d):
        """poly1d: 一变量 P3（仅第 idx 个分量非零），用于变量替换 t -> f(t)。"""
        out = P3({}, self.p)
        for k, v in self.d.items():
            term = P3.const(v, self.p)
            e = k[idx]
            if e:
                term = term * poly1d.pow(e)
            for j in range(3):
                if j != idx and k[j]:
                    term = term * P3.var(j, self.p).pow(k[j])
            out = out + term
        return out

    def reduce_w2(self):
        """模 w^2 = 1 - v^2 约化（变量 w 为下标 1，v 为 0）。"""
        out = P3({}, self.p)
        for (i, j, k), c in self.d.items():
            if j == 0:
                out = out + P3({(i, 0, k): c}, self.p)
            else:
                # w^j = (1-v^2)^{j//2} * w^{j%2}
                q, rem = divmod(j, 2)
                base = P3({(0, 0, 0): 1}, self.p) - P3({(2, 0, 0): 1}, self.p)  # 1-v^2
                out = out + P3({(i, rem, k): c}, self.p) * base.pow(q)
        return out

    def eval_vwr(self, v, w, r):
        p = self.p
        s = 0
        for (i, j, k), c in self.d.items():
            s += c * (v ** i) * (w ** j) * (r ** k)
        return s % p if p else s

def as_p3(o, p):
    return o if isinstance(o, P3) else P3.const(o, p)

# ---------------- 单变量（模 p）工具 ----------------
def trim1(a, p):
    a = [x % p for x in a]
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a

def deg1(a, p):
    a = trim1(a, p)
    return -1 if a == [0] else len(a) - 1

def add1(a, b, p):
    n = max(len(a), len(b))
    return trim1([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)], p)

def sub1(a, b, p):
    n = max(len(a), len(b))
    return trim1([(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)], p)

def mul1(a, b, p):
    if trim1(a, p) == [0] or trim1(b, p) == [0]:
        return [0]
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x % p:
            for j, y in enumerate(b):
                out[i + j] = (out[i + j] + x * y) % p
    return trim1(out, p)

def rem1(a, b, p):
    a = trim1(a, p)
    b = trim1(b, p)
    inv = pow(b[-1], -1, p)
    while deg1(a, p) >= deg1(b, p) and a != [0]:
        d = deg1(a, p) - deg1(b, p)
        c = a[-1] * inv % p
        for j in range(len(b)):
            a[d + j] = (a[d + j] - c * b[j]) % p
        a = trim1(a, p)
    return a

def gcd1(a, b, p):
    a, b = trim1(a, p), trim1(b, p)
    while b != [0]:
        a, b = b, rem1(a, b, p)
    if a == [0]:
        return a
    inv = pow(a[-1], -1, p)
    return [(x * inv) % p for x in a]

def det_mod(M, p):
    """模 p 方阵行列式（带主元搜索的高斯消元，仅用于域 F_p）。"""
    n = len(M)
    A = [row[:] for row in M]
    det = 1 % p
    for k in range(n):
        piv = None
        for i in range(k, n):
            if A[i][k] % p:
                piv = i
                break
        if piv is None:
            return 0
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = (-det) % p
        pv = A[k][k] % p
        det = det * pv % p
        inv = pow(pv, -1, p)
        for i in range(k + 1, n):
            f = A[i][k] % p * inv % p
            if f:
                for j in range(k, n):
                    A[i][j] = (A[i][j] - f * A[k][j]) % p
    return det % p

def pmul_mat(M, p):
    n = len(M)
    A = [[norm_c(x, p) for x in row] for row in M]
    # 用 det 的 F_p 通用版本（上面已支持域）；此处保持别名
    return det_mod(A, p)

def sylvester_matrix(Fcoeff, Gcoeff, p):
    """Fcoeff[k] 为 x^k 系数（任意域元素）。构造 m+n 阶 Sylvester 矩阵。"""
    m, n = len(Fcoeff) - 1, len(Gcoeff) - 1
    N = m + n
    M = [[0] * N for _ in range(N)]
    for row in range(n):
        for j in range(m + 1):
            M[row][row + j] = Fcoeff[m - j] % p
    for row in range(m):
        for j in range(n + 1):
            M[n + row][row + j] = Gcoeff[n - j] % p
    return M

def resultant_scalar(Fcoeff, Gcoeff, p):
    Fc = Fcoeff[:]
    Gc = Gcoeff[:]
    while len(Fc) > 1 and Fc[-1] % p == 0: Fc.pop()
    while len(Gc) > 1 and Gc[-1] % p == 0: Gc.pop()
    if (len(Fc) == 1 and Fc[0] % p == 0) or (len(Gc) == 1 and Gc[0] % p == 0):
        return 0
    return det_mod(sylvester_matrix(Fc, Gc, p), p)

def lagrange_interp(xs, ys, p):
    """F_p 上插值：返回升幂系数列表（长度 n）。"""
    n = len(xs)
    # 牛顿差商后展开
    coef = [ys[i] % p for i in range(n)]
    for j in range(1, n):
        for i in range(n - 1, j - 1, -1):
            coef[i] = (coef[i] - coef[i - 1]) * pow((xs[i] - xs[i - j]) % p, -1, p) % p
    # 展开牛顿多项式
    out = [0] * n
    cur = [1]
    for j in range(n):
        for k in range(len(cur)):
            out[k] = (out[k] + coef[j] * cur[k]) % p
        if j < n - 1:
            nxt = [0] * (len(cur) + 1)
            for k, c in enumerate(cur):
                nxt[k] = (nxt[k] - xs[j] * c) % p
                nxt[k + 1] = (nxt[k + 1] + c) % p
            cur = nxt
    return trim1(out, p)
