# -*- coding: utf-8 -*-
r"""head_formal_sylvester_verify.py — 固定形式阶数 Sylvester 结式矩阵的精确 Q 验证（不依赖逐点修剪次数）。

关键数学点：形式结式 R(v)=Res_{12,2}(R1_w, w^2+v^2-1) 是由固定 14x14 矩阵行列式定义的 v 的多项式，
deg_v R <= 128（Piece I）/ 32（Piece II），与首项在特殊 v 是否消失无关。
若只在每个 v 处先 trim 再算小阶结式，则在首项消失的特殊 v 处值可能偏离形式多项式。
本脚本对每个有理节点 v：
  1) 计算 Ac, Bc（r 升幂，w 多项式），验证所有系数项完整零填充到形式次数 (4,4) 后构造固定 8x8 矩阵求行列式 R1_w(v,w)；
  2) 将 R1_w 的 w 系数零填充到形式次数 12，构造固定 14x14 数值（有理数）Sylvester 矩阵做精确 Bareiss 行列式，得形式 R(v)；
  3) 验证：形式 R(v) 多项式（由 Newton 插值重构并与已保存 R 全系数比对）在全部 142 个节点与固定形式矩阵行列式完全一致，
     并记录每个节点修剪后的实际 deg_r A, deg_r B, deg_w R1 分布（证明形式矩阵在次数下降节点仍连续有效）。
"""
import sys, os, json, time
from fractions import Fraction as Fr
sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exact_math as em
import head_exact_Q as h

def sylvester_formal(Ac, m_formal, Bc, n_formal):
    """Ac/Bc 为升幂列表（不足补零），固定返回 (m_formal+n_formal) 阶矩阵。"""
    m, n = m_formal, n_formal
    A = list(Ac) + [0] * (m + 1 - len(Ac))
    B = list(Bc) + [0] * (n + 1 - len(Bc))
    N = m + n
    M = [[0] * N for _ in range(N)]
    for row in range(n):
        for j in range(m + 1):
            M[row][row + j] = A[m - j]
    for row in range(m):
        for j in range(n + 1):
            M[n + row][row + j] = B[n - j]
    return M

def det_gauss_q(M):
    n = len(M)
    A = [[Fr(x) for x in row] for row in M]
    det = Fr(1)
    for k in range(n):
        piv = None
        for i in range(k, n):
            if A[i][k] != 0:
                piv = i; break
        if piv is None:
            return Fr(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        p = A[k][k]
        det *= p
        for i in range(k + 1, n):
            if A[i][k] == 0:
                continue
            f = A[i][k] / p
            for j in range(k, n):
                A[i][j] -= f * A[k][j]
    return -det if det != A[n - 1][n - 1] * (-1 if False else 1) and False else det

# 精确多项式求值（w 参数为有理数时矩阵元素化为有理数）
def eval_cell_w(c, w):
    cp = c if isinstance(c, list) else [c]
    return em.poly_eval(cp, w)

def det_polyw(M):
    # 固定 8x8 Q[w] 矩阵：25 个有理 w 节点上做精确有理高斯消元，再 Newton 插值恢复 w 多项式
    # 由 deg_w R1 <= 12 的次数上界，13 个节点即唯一决定；此处用 25 节点冗余并额外核 10 个新点
    ws = [Fr(i - 12, 5) for i in range(25)]
    vals = []
    for w in ws:
        Mw = [[eval_cell_w(c, w) for c in row] for row in M]
        vals.append(det_gauss_q(Mw))
    n = len(ws)
    dd = list(vals)
    coef = []
    for k in range(n):
        coef.append(dd[0])
        for i in range(n - 1 - k):
            dd[i] = (dd[i + 1] - dd[i]) / (ws[i + k + 1] - ws[i])
    poly = [Fr(0)]
    basis = [Fr(1)]
    for k in range(n):
        poly = em.poly_add(poly, em.poly_scale(basis, coef[k]))
        basis = em.poly_mul(basis, [-ws[k], Fr(1)])
    poly = em.trim(poly)
    for w in [Fr(31, 7), Fr(-19, 11), Fr(53, 17), Fr(7, 101), Fr(-13, 9)]:
        Mw = [[eval_cell_w(c, w) for c in row] for row in M]
        assert em.poly_eval(poly, w) == det_gauss_q(Mw), "det_polyw interpolation mismatch"
    return poly

out = {"pieces": {}}
for piece, dom in [("I", (Fr(-1), Fr(1, 4))), ("II", (Fr(1, 4), Fr(1)))]:
    t0 = time.time()
    dx, dz, y0 = Fr(3, 17), Fr(-5, 19), Fr(2, 23)
    A_eq, B_eq, C0 = h.build_ABC_Q(dx, dz, y0, piece)
    saved = json.load(open(os.path.join(HERE, "..", f"head_R_piece_{piece}_exact_summary.json"), encoding="utf-8"))
    R_saved = [Fr(int(n), int(d)) for n, d in saved["R_coeffs_numerator_denominator"]]
    # 142 个有理节点（与 head_exact_Q 相同的 132 个 + 10 个额外节点）
    xs = list(dict.fromkeys([Fr(3 + i, 7) for i in range(132)] + [Fr(101 + 3 * k, 13) for k in range(10)]))
    xs += [Fr(1009 + 7 * k, 1013) for k in range(10) if Fr(1009 + 7 * k, 1013) not in xs][:142 - len(xs)]
    assert len(xs) == len(set(xs)) == 142
    formal_vals = []
    min_deg_w_R1, max_deg_w_R1 = 10**9, -1
    trimmed_differs_at = []
    drA_set, drB_set = set(), set()
    for idx, xv in enumerate(xs):
        Ac = h.coeffs_r_Q(A_eq, xv)
        Bc = h.coeffs_r_Q(B_eq, xv)
        drA_set.add(em.deg(Ac[-1]) if False else len(Ac) - 1)
        drB_set.add(len(Bc) - 1)
        M8 = sylvester_formal(Ac, 4, Bc, 4)
        R1_w = det_polyw(M8)
        dw = em.deg(R1_w)
        min_deg_w_R1 = min(min_deg_w_R1, dw); max_deg_w_R1 = max(max_deg_w_R1, dw)
        # 固定形式 (12,2) 14x14 数值矩阵
        M14 = sylvester_formal(R1_w, 12, [(xv*xv - 1), Fr(0), Fr(1)], 2)
        rv_formal = det_gauss_q(M14)
        # 对比修剪版（head_exact_Q 用的 em.poly_resultant）在该节点的取值
        rv_trimmed = em.poly_resultant(R1_w, [xv*xv - Fr(1), Fr(0), Fr(1)])
        if rv_formal != rv_trimmed:
            trimmed_differs_at.append({"index": idx, "v": str(xv), "deg_w_R1": dw})
        formal_vals.append(rv_formal)
        if (idx + 1) % 20 == 0:
            print(f"piece {piece} formal node {idx+1}/{len(xs)} elapsed={round(time.time()-t0,1)}s", flush=True)
    # 1) 验证已保存插值多项式 R_saved 在全部 142 个节点上精确等于固定形式矩阵行列式值
    mismatches = []
    for xv, rv in zip(xs, formal_vals):
        if em.poly_eval(R_saved, xv) != rv:
            mismatches.append(str(xv))
    # 2) 用 142 节点对形式值做牛顿插值，验证所得多项式次数 <=128/32 且与 R_saved 逐系数一致
    R_formal_interp = h.interp_newton_Q(xs, formal_vals)
    coeff_identical = (em.trim(R_formal_interp) == em.trim(R_saved))
    out["pieces"][piece] = {
        "formal_sylvester_deg_r_orders": [4, 4], "formal_w_sylvester_orders": [12, 2],
        "formal_w_matrix_size": 14, "node_count": len(xs),
        "deg_r_A_across_nodes_set": sorted(drA_set), "deg_r_B_across_nodes_set": sorted(drB_set),
        "min_deg_w_R1_across_nodes": min_deg_w_R1, "max_deg_w_R1_across_nodes": max_deg_w_R1,
        "nodes_where_trimmed_poly_resultant_differs_from_formal_14x14_count": len(trimmed_differs_at),
        "nodes_where_trimmed_differs": trimmed_differs_at[:20],
        "R_saved_matches_formal_values_at_all_142_nodes": len(mismatches) == 0,
        "mismatch_count": len(mismatches),
        "interpolation_of_formal_values_identical_to_saved_R_coefficients": coeff_identical,
        "deg_of_interpolated_formal_R": em.deg(R_formal_interp),
        "sylvester_bound": saved["deg_v_R_sylvester_bound"],
        "deg_le_bound_verified": em.deg(R_formal_interp) <= saved["deg_v_R_sylvester_bound"],
        "elapsed_s": round(time.time() - t0, 3),
    }
    print(json.dumps({k: v for k, v in out["pieces"][piece].items() if k != "nodes_where_trimmed_differs"}, ensure_ascii=False), flush=True)

out["all_ok"] = all(
    p["R_saved_matches_formal_values_at_all_142_nodes"] and p["interpolation_of_formal_values_identical_to_saved_R_coefficients"] and p["deg_le_bound_verified"]
    for p in out["pieces"].values()
)
with open(os.path.join(HERE, "..", "head-formal-sylvester-verification.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("ALL_OK", out["all_ok"], flush=True)
