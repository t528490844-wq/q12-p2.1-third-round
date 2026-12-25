# -*- coding: utf-8 -*-
"""Group A 两项沙箱缺输入失败项的补输入重跑（不覆盖原失败日志/meta）。

根因（attempt 1 已保留）：
- UP_verify_ellipsoid_exact：fakeJ 未复制相邻包 q12-phase1-p2-math-proof-final/validation-vectors.json（脚本只读外部输入）。
- UP_verify_node_facts：fakeJ 未复制 q12-phase0-baseline-lock/baseline/...zip（脚本只读做 SHA-256），
  且 fakeJ 稀疏工作树使 `git diff --stat` 把未复制文件算成删除。

修复方式（只改沙箱输入完备性与 git 只读指向，不改被测脚本一字节）：
- 把 validation-vectors.json 与冻结 ZIP 原字节复制到 fakeJ 相同相对路径，核对 SHA-256 一致；
- 对 verify_node_facts.mjs 仅设置 GIT_DIR / GIT_WORK_TREE 指向真实 Jarvis（git 只读 rev-parse/diff 查询真实工作树），
  node 的 fs 读取仍全部走 fakeJ 内同 SHA 文件，输出写到沙箱副本 research-data/，不碰真实历史包。
"""
import os, sys, json, time, shutil, hashlib, subprocess
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
JARVIS = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
S151 = os.path.join(JARVIS, "deliver", "v035", "s151")
FJ = os.path.join(os.environ["LOCALAPPDATA"], "Temp", "q12t3sbx", "fakeJ")
S151FJ = os.path.join(FJ, "deliver", "v035", "s151")
UP_NAME = "q12-p1-adjudication-integration-p2-1-research"
UPFJ = os.path.join(S151FJ, UP_NAME)
ART_ROOT = os.path.join(ROOT, "research-evidence-authenticity-audit", "sandbox-artifacts")

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()

extra_copies = []
for rel in [
    "q12-phase1-p2-math-proof-final/validation-vectors.json",
    "q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip",
]:
    src = os.path.join(S151, rel.replace("/", os.sep))
    dst = os.path.join(S151FJ, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    s1, s2 = sha256_file(src), sha256_file(dst)
    assert s1 == s2
    extra_copies.append({"rel": rel, "sha256": s1, "bytes": os.path.getsize(src)})

jobs = [
    ("UP_verify_ellipsoid_exact_sbxfix",
     [sys.executable, "-X", "utf8", "-B", os.path.join(UPFJ, "scripts", "verify_ellipsoid_exact.py")],
     os.path.join(UPFJ, "scripts"), UPFJ, False, 180),
    ("UP_verify_node_facts_sbxfix",
     ["node", os.path.join(UPFJ, "scripts", "verify_node_facts.mjs")],
     os.path.join(UPFJ, "scripts"), UPFJ, True, 120),
]
records = []
for cid, argv, cwd, pkg_dir, use_git_env, to in jobs:
    log_path = os.path.join(HERE, cid + ".log")
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    if use_git_env:
        env["GIT_DIR"] = os.path.join(JARVIS, ".git")
        env["GIT_WORK_TREE"] = JARVIS
    start_iso = datetime.now(timezone.utc).isoformat()
    tw = time.time()
    timed_out, exit_code = False, None
    with open(log_path, "w", encoding="utf-8", newline="\n") as lf:
        lf.write("=== COMMAND: " + " ".join(argv) + "\n=== CWD: " + cwd + "\n=== START_UTC: " + start_iso)
        lf.write("\n=== EXTRA SANDBOX INPUTS COPIED: " + json.dumps(extra_copies) + " ===")
        if use_git_env:
            lf.write("\n=== GIT_DIR/GIT_WORK_TREE set to real Jarvis for read-only git queries only ===")
        lf.write("\n\n")
        lf.flush()
        try:
            p = subprocess.run(argv, cwd=cwd, env=env, stdout=lf, stderr=subprocess.STDOUT, timeout=to)
            exit_code = p.returncode
        except subprocess.TimeoutExpired:
            timed_out = True
            lf.write("\n=== TIMEOUT ===\n")
    end_iso = datetime.now(timezone.utc).isoformat()
    dur = round(time.time() - tw, 4)
    rec = {
        "id": cid, "retry_of": cid.replace("_sbxfix", ""), "retry_reason": "attempt1 sandbox missing read-only inputs; original failure log/meta preserved",
        "command": argv, "cwd": cwd, "git_dir_env_override": use_git_env,
        "extra_sandbox_inputs": extra_copies,
        "start_utc": start_iso, "end_utc": end_iso, "duration_s": dur,
        "exit_code": exit_code, "timed_out": timed_out,
        "log_file": os.path.basename(log_path), "log_sha256": sha256_file(log_path),
        "log_bytes": os.path.getsize(log_path), "saved_artifacts": {},
    }
    art_dir = os.path.join(ART_ROOT, cid)
    os.makedirs(art_dir, exist_ok=True)
    for rel_dir in ("research-data",):
        rd = os.path.join(pkg_dir, rel_dir)
        if os.path.isdir(rd):
            for fn in sorted(os.listdir(rd)):
                fp = os.path.join(rd, fn)
                if os.path.isfile(fp) and fn.endswith(".json"):
                    # save only target output files of these two scripts to avoid confusion with preexisting copies
                    if (cid.startswith("UP_verify_ellipsoid") and fn == "ellipsoid-verification.json") or (cid.startswith("UP_verify_node") and fn == "node-facts-verification.json"):
                        dst = os.path.join(art_dir, "f000_" + fn[:50])
                        shutil.copy2(fp, dst)
                        rec["saved_artifacts"][rel_dir + "/" + fn] = {
                            "saved_relative_to_pkg_root": os.path.relpath(dst, ROOT).replace("\\", "/"),
                            "sha256": sha256_file(dst), "bytes": os.path.getsize(dst),
                        }
    with open(os.path.join(HERE, cid + ".meta.json"), "w", encoding="utf-8", newline="\n") as mf:
        json.dump(rec, mf, ensure_ascii=False, indent=1)
    records.append(rec)
    print(cid, "exit=", exit_code, "timeout=", timed_out, "dur=", dur, flush=True)

with open(os.path.join(HERE, "execution-index-A-sbxfix.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump({"group": "A-sbxfix", "jobs": records}, f, ensure_ascii=False, indent=1)
