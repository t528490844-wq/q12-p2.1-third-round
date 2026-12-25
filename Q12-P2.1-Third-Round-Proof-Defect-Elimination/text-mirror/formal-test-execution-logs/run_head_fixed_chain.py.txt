# -*- coding: utf-8 -*-
"""run_head_fixed_chain.py — 修正 jaw 常数项缺陷后的 HEAD 完整精确证据链串行重跑（每项独立日志/meta）。"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
PY = sys.executable
HDIR = os.path.join(ROOT, "HEAD-resultant-degree-proof")
SDIR = os.path.join(HDIR, "scripts")

STEPS = [
    ("OWNFIX_head_exact_Q", "head_exact_Q.py", 900),
    ("OWNFIX_head_chartB_check", "head_chartB_check.py", 120),
    ("OWNFIX_head_clean_roots", "head_clean_roots.py", 240),
    ("OWNFIX_head_symbolic_lc_and_globalmin", "head_symbolic_lc_and_globalmin.py", 180),
    ("OWNFIX_head_numeric_pattern", "head_numeric_pattern.py", 120),
    ("OWNFIX_head_degree_bounds", "head_degree_bounds.py", 300),
    ("OWNFIX_head_formal_sylvester_verify", "head_formal_sylvester_verify.py", 1800),
    ("OWNFIX_head_modular_3prime_check", "head_modular_3prime_check.py", 1200),
]
chain_summary = []
for jid, script, to in STEPS:
    argv = [PY, "-X", "utf8", "-u", "-B", os.path.join(SDIR, script)]
    runner = [PY, "-X", "utf8", "-B", os.path.join(HERE, "run_single_logged.py"),
              "--id", jid, "--cwd", SDIR, "--pkg-dir", HDIR, "--timeout", str(to), "--"] + argv
    p = subprocess.run(runner, cwd=HERE)
    import json
    m = json.load(open(os.path.join(HERE, jid + ".meta.json"), encoding="utf-8"))
    chain_summary.append({"id": jid, "script": script, "exit_code": m["exit_code"], "timed_out": m["timed_out"], "duration_s": m["duration_s"], "script_sha256_after": m["modified_file_sha256"].get(script) or ""})
    with open(os.path.join(HERE, "OWNFIX_chain_index.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(chain_summary, f, ensure_ascii=False, indent=1)
    if m["exit_code"] != 0:
        print("STEP FAILED", jid, m["exit_code"], flush=True)
        break
print("CHAIN DONE", all(c["exit_code"] == 0 and not c["timed_out"] for c in chain_summary) and len(chain_summary) == len(STEPS), flush=True)
