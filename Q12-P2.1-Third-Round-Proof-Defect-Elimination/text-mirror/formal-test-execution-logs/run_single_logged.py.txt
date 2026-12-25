# -*- coding: utf-8 -*-
"""run_single_logged.py — 单任务带完整元数据/快照/产物回收的执行器（用于长预算补跑）。"""
import sys, os, json, time, hashlib, subprocess, argparse
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
ART_ROOT = os.path.join(ROOT, "research-evidence-authenticity-audit", "sandbox-artifacts")

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()

def snapshot(d):
    out = {}
    for dp, dn, fn in os.walk(d):
        dn[:] = [x for x in dn if x != "__pycache__"]
        for f in fn:
            p = os.path.join(dp, f)
            try:
                out[os.path.relpath(p, d).replace("\\", "/")] = sha256_file(p)
            except OSError:
                pass
    return out

ap = argparse.ArgumentParser()
ap.add_argument("--id", required=True)
ap.add_argument("--cwd", required=True)
ap.add_argument("--pkg-dir", default=None)
ap.add_argument("--timeout", type=int, default=900)
ap.add_argument("cmd", nargs=argparse.REMAINDER)
args = ap.parse_args()
cmd = args.cmd[1:] if args.cmd and args.cmd[0] == "--" else args.cmd
pkg_dir = args.pkg_dir or args.cwd

before = snapshot(pkg_dir)
env = dict(os.environ)
env["PYTHONDONTWRITEBYTECODE"] = "1"
env["PYTHONIOENCODING"] = "utf-8"
start_iso = datetime.now(timezone.utc).isoformat()
t0 = time.time()
log_path = os.path.join(HERE, args.id + ".log")
timed_out, exit_code = False, None
with open(log_path, "w", encoding="utf-8", newline="\n") as lf:
    lf.write("=== COMMAND: " + " ".join(cmd) + "\n=== CWD: " + args.cwd + "\n=== START_UTC: " + start_iso + "\n\n")
    lf.flush()
    try:
        p = subprocess.run(cmd, cwd=args.cwd, env=env, stdout=lf, stderr=subprocess.STDOUT, timeout=args.timeout)
        exit_code = p.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        lf.write("\n=== TIMEOUT EXPIRED AFTER %s s ===\n" % args.timeout)
end_iso = datetime.now(timezone.utc).isoformat()
dur = round(time.time() - t0, 4)
after = snapshot(pkg_dir)
created = sorted(k for k in after if k not in before)
modified = sorted(k for k in after if k in before and after[k] != before[k])
deleted = sorted(k for k in before if k not in after)
art_dir = os.path.join(ART_ROOT, args.id)
os.makedirs(art_dir, exist_ok=True)
saved = {}
for idx, k in enumerate(created + modified):
    src = os.path.join(pkg_dir, k.replace("/", os.sep))
    if os.path.isfile(src) and os.path.getsize(src) < 20 * 1024 * 1024 and not k.endswith((".log", ".pyc")):
        dst = os.path.join(art_dir, "f%03d_%s" % (idx, os.path.basename(k)[:50]))
        shutil_ok = True
        try:
            import shutil
            shutil.copy2(src, dst)
        except OSError:
            shutil_ok = False
        if shutil_ok:
            saved[k] = {"saved_relative_to_pkg_root": os.path.relpath(dst, ROOT).replace("\\", "/"),
                        "sha256": sha256_file(dst), "bytes": os.path.getsize(dst)}
rec = {
    "id": args.id, "command": cmd, "cwd": args.cwd, "timeout_s": args.timeout,
    "python_version": sys.version.split()[0], "node_version": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip(),
    "start_utc": start_iso, "end_utc": end_iso, "duration_s": dur,
    "exit_code": exit_code, "timed_out": timed_out,
    "log_file": os.path.basename(log_path), "log_sha256": sha256_file(log_path), "log_bytes": os.path.getsize(log_path),
    "files_created": created, "files_modified": modified, "files_deleted": deleted,
    "created_file_sha256": {k: after[k] for k in created}, "modified_file_sha256": {k: after[k] for k in modified},
    "saved_artifacts": saved,
}
with open(os.path.join(HERE, args.id + ".meta.json"), "w", encoding="utf-8", newline="\n") as mf:
    json.dump(rec, mf, ensure_ascii=False, indent=1)
print(json.dumps({k: rec[k] for k in ("id", "exit_code", "timed_out", "duration_s", "files_created", "files_modified")}, ensure_ascii=False))
