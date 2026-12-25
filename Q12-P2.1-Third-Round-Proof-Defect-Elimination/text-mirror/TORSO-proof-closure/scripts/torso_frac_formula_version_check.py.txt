# -*- coding: utf-8 -*-
r"""torso_frac_formula_version_check.py — 精确核验外部 torso_frac_tie_prototype 两版本 Nd/Dd 闭式。

对任意有理 (t, u)（u 独立取值，检验闭式作为 (t,u) 多项式恒等式的代数正确性）：
由 torso_exact.eval_candidate_distance_sq_frac 推导的 Lagrange 切向/轴向坐标差公式：
  x_surf = px / (1 - kappa), z_surf = pz * D2 / (D2 - kappa), kappa = N / A
  dx = x_surf - px = px * N / An  (An = A - N)
  dz = z_surf - pz = pz * N / DAn (DAn = D2*A - N)
  d2_exact = dx^2 + dy^2 + dz^2, dy = y - py。
上式在 d1=1-kappa != 0 且 D2-kappa != 0 时有理精确成立；Nd/Dd（Dd = den = An^2 DAn^2）应与上式相等。
（注意：这是闭式代数恒等式检验，不要求 (t,u) 为 E1=0 驻点；跨截面 x_surf^2/R^2 + ... 仅在 E1=0 时等于 1。）
在子进程中分别加载旧版（沙箱 14:47 快照，SHA e35eb06f...）与当前原版（14:50 改写，SHA 39e389d6...）。
"""
import sys, os, json, hashlib, subprocess, importlib.util
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_JSON = os.path.join(ROOT, "data", "torso-frac-Nd-version-check.json")
PY = sys.executable

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()

WORKER = r'''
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
'''

WORKER_PATH = os.path.join(HERE, "_frac_formula_worker.py")
with open(WORKER_PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(WORKER)

S151 = os.path.dirname(ROOT)  # deliver/v035/s151
EXT_REAL = os.path.join(S151, "Q12-P2.1-Second-Round-Full-Proof-Attack")
SBX_EXT = os.path.join(os.environ["LOCALAPPDATA"], "Temp", "q12t3sbx", "fakeJ", "deliver", "v035", "s151", "Q12-P2.1-Second-Round-Full-Proof-Attack")

versions = [
    ("snapshot_1447_oldver", os.path.join(SBX_EXT, "research"), os.path.join(SBX_EXT, "research", "torso_frac_tie_prototype.py"), os.path.join(SBX_EXT, "research", "vendor")),
    ("current_1450_rewritten", os.path.join(EXT_REAL, "research"), os.path.join(EXT_REAL, "research", "torso_frac_tie_prototype.py"), os.path.join(EXT_REAL, "research", "vendor")),
]
out = {"purpose": "exact rational check of Nd/Dd closed-form across concurrent versions of external torso_frac_tie_prototype.py", "versions": {}}
for label, sdir, spath, vdir in versions:
    sha = sha256(spath)
    p = subprocess.run([PY, "-X", "utf8", "-B", "-I", WORKER_PATH, sdir, spath, vdir, sha], capture_output=True, text=True, encoding="utf-8", timeout=120)
    entry = {"script_path": spath, "script_sha256": sha, "returncode": p.returncode}
    if p.returncode == 0:
        entry.update(json.loads(p.stdout.strip()))
    else:
        entry["stderr_tail"] = p.stderr[-1500:]
    out["versions"][label] = entry

os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps({k: {"sha": v["script_sha256"], "rc": v["returncode"], "all_equal": v.get("all_points_formula_equal")} for k, v in out["versions"].items()}, ensure_ascii=False, indent=1))
