# -*- coding: utf-8 -*-
"""head_chartB_check.py — 图卡 B（u = tan((theta-pi)/2)，cos=(u^2-1)/(1+u^2), sin=-2u/(1+u^2)）次数界核对与 JSON 清理。"""
import sys, os, json
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_exact_Q as h
import head_jaw_exact as hj

out = {}
for piece in ["I", "II"]:
    jc = hj.piece_jaw_coeffs(piece)
    jaw = {(i,0,0): c for i, c in enumerate(jc) if c}
    A_u, B_u = h.p3_scale(jaw, Fr(49,400)), h.p3_scale(jaw, Fr(31,250))
    r, w, v = h.p3_v(2), h.p3_v(1), h.p3_v(0)
    den = h.p3_add(h.p3_c(1), h.p3_pow(r, 2))
    u2 = h.p3_pow(r, 2)
    X = h.p3_sub(h.p3_mul(h.p3_mul(w, A_u), h.p3_sub(u2, h.p3_c(1))), h.p3_scale(den, Fr(3,17)))
    # sin = -2r/(1+r^2): Z = w*B_u*(-2r) - dz*(1+r^2)
    Z = h.p3_sub(h.p3_mul(h.p3_mul(w, B_u), h.p3_scale(r, -2)), h.p3_scale(den, Fr(-5,19)))
    G = h.p3_add(h.p3_pow(X, 2), h.p3_pow(Z, 2))
    A_eq = h.p3_sub(h.p3_mul(h.p3_diff(G, 2), den), h.p3_scale(h.p3_mul(r, G), 4))
    Y = h.p3_sub(h.p3_scale(v, Fr(7,50)), h.p3_c(Fr(2,23)))
    B_raw = h.p3_add(h.p3_mul(w, h.p3_diff(G, 0)), h.p3_neg(h.p3_mul(v, h.p3_diff(G, 1))), h.p3_mul(h.p3_mul(h.p3_scale(Y, Fr(7,25)), w), h.p3_pow(den, 2)))
    B_eq = h.p3_reduce_w2(B_raw)
    dvA, dwA, drA = max((k[0] for k in A_eq), default=-1), max((k[1] for k in A_eq), default=-1), max((k[2] for k in A_eq), default=-1)
    dvB, dwB, drB = max((k[0] for k in B_eq), default=-1), max((k[1] for k in B_eq), default=-1), max((k[2] for k in B_eq), default=-1)
    vR1 = drB*dvA + drA*dvB
    wR1 = drB*dwA + drA*dwB
    vR = 2*vR1 + wR1*2
    out[piece] = {"deg_A": [dvA, dwA, drA], "deg_B": [dvB, dwB, drB], "vR1_bound": vR1, "wR1_bound": wR1, "vR_sylvester_bound": vR}
    print("chart B", piece, out[piece])

with open(os.path.join(os.path.dirname(__file__), "..", "head-chartB-degree-bounds.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
# 纯核对脚本：不修改 head_R_piece_*_exact_summary.json（由 head_exact_Q.py 独占生成）
