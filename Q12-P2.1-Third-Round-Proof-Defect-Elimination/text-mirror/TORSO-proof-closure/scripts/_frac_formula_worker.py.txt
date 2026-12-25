
import sys, os, json, importlib.util
from fractions import Fraction as Fr
script_dir, script_path, vend_dir = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, vend_dir)
sys.path.insert(0, script_dir)
# 若 script_dir/vendor 存在也加入（不同版本布局兼容）
if os.path.isdir(os.path.join(script_dir, "vendor")):
    sys.path.insert(0, os.path.join(script_dir, "vendor"))
import xcore as xc
import torso_exact as te

spec = importlib.util.spec_from_file_location("target_proto", script_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def beval(A, t, u):
    s = Fr(0)
    for i, upoly in enumerate(A):
        v = Fr(0)
        for c in reversed(upoly):
            v = v * u + Fr(c)
        s += v * (t ** i)
    return s

seg = te.SEGMENTS[1]  # seg2 分式段
D2 = te.D2
res = []
for t, u, px, py, pz in [
    (Fr(9, 20), Fr(7, 10), Fr(3, 10), Fr(2, 5), Fr(1, 10)),
    (Fr(3, 10), Fr(5, 8), Fr(1, 5), Fr(3, 10), Fr(-1, 8)),
    (Fr(7, 10), Fr(11, 20), Fr(2, 7), Fr(1, 3), Fr(3, 20)),
]:
    E1, C, Nd, Dd = mod.build_frac_system(seg, px, py, pz)
    # 直接由闭式 x,z 计算
    R = te.b_add(te.b_const(seg["r0"]), te.b_scale(te.b_pow_u(te.b_u(), seg["q"]), seg["rc"]))
    y = te.b_add(te.b_const(seg["y0"]), te.b_scale(te.b_t(), seg["yt"]))
    # 用 build_E1_frac 获得同定义 A, N
    E1b, Cb, A, N, Rb, yb = te.build_E1_frac(seg, px, py, pz)
    Av, Nv, Rv, yv = beval(A, t, u), beval(N, t, u), beval(Rb, t, u), beval(yb, t, u)
    An = Av - Nv
    DAn = D2 * Av - Nv
    dx = px * Nv / An
    dz = pz * Nv / DAn
    d2_true = dx * dx + (yv - py) * (yv - py) + dz * dz
    d2_nd = beval(Nd, t, u) / beval(Dd, t, u)
    res.append({
        "t": str(t), "u": str(u), "px": str(px), "py": str(py), "pz": str(pz),
        "d2_true_from_dx_dz": str(d2_true), "Nd_over_Dd": str(d2_nd),
        "equal": d2_true == d2_nd, "difference_num_den": str(d2_nd - d2_true),
        "d2_true_float": float(d2_true), "Nd_over_Dd_float": float(d2_nd),
    })
# E1_curve 与 AN 形 E1 的比例互证也顺便检查代码路径是否可运行
out = {"script_sha256": sys.argv[4], "D2": str(D2), "points": res, "all_points_formula_equal": all(r["equal"] for r in res)}
print(json.dumps(out, ensure_ascii=False))
