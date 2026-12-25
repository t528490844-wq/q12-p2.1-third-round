# -*- coding: utf-8 -*-
"""head_modular_3prime_check.py — 修正 jaw 后，在 3 个素数模域对 3 组查询点做独立结式次数复核并写 JSON。"""
import sys, os, json, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import head_resultant_mod as hm

PRIMES = [1000000007, 1000000009, 1000000033]
CONFIGS = [
    ("sample_general", (Fr(3, 17), Fr(-5, 19), Fr(2, 23))),
    ("dz_zero_degree_drop", (Fr(1, 7), Fr(0), Fr(-1, 5))),
    ("axis_px_dz_zero", (Fr(0), Fr(0), Fr(0))),
]
out = {"primes": PRIMES, "jaw_fix_applied": True, "results": []}
t0 = time.time()
for cname, (dx, dz, y0) in CONFIGS:
    for piece in ("I", "II"):
        row = {"config": cname, "dx": str(dx), "dz": str(dz), "y0": str(y0), "piece": piece, "by_prime": []}
        for p in PRIMES:
            t1 = time.time()
            r = hm.compute_R_for_point(dx, dz, y0, piece, p)
            r["elapsed_s"] = round(time.time() - t1, 3)
            row["by_prime"].append(r)
        degs = set(r["deg_R"] for r in row["by_prime"])
        row["all_3_primes_same_deg_R"] = len(degs) == 1
        row["deg_R_mod"] = list(degs)[0] if len(degs) == 1 else None
        out["results"].append(row)
        print(cname, piece, "degR_mod=", row["deg_R_mod"], "same3=", row["all_3_primes_same_deg_R"], flush=True)

out["all_3prime_consistent_all_configs"] = all(r["all_3_primes_same_deg_R"] for r in out["results"])
out["elapsed_total_s"] = round(time.time() - t0, 3)
with open(os.path.join(HERE, "..", "head-modular-3prime-results.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("DONE modular", out["all_3prime_consistent_all_configs"], flush=True)
