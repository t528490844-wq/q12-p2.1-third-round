# -*- coding: utf-8 -*-
"""run_suite.py — 第三轮研究证据真实性实测执行器。
用法: python -X utf8 -B run_suite.py --group A|B|C|D
- 在 formal-test-execution-logs/sandbox/fakeJ 下建立与 Jarvis 相同相对深度的只读副本树（q12、runner、向量、历史包副本）。
- 每个任务记录: 完整 stdout/stderr 合并日志、命令、cwd、环境、Python/Node 版本、UTC 起止、耗时、退出码/超时、
  运行前后包目录全文件 SHA 快照差异（created/modified/deleted + 未变预存结果统计）。
- 不修改真实 Jarvis 生产文件与历史包；唯一在真实 Jarvis 下运行的 Phase 1 runner 通过 --out 指向本包目录。
"""
import sys, os, json, time, hashlib, subprocess, shutil, argparse
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
JARVIS = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
S151 = os.path.join(JARVIS, "deliver", "v035", "s151")
# 短路径沙箱避免 Windows 260 字符 MAX_PATH 限制；每组跑完将产物回收进包内
SB = os.path.join(os.environ.get("LOCALAPPDATA", r"C:\Users\SHAONVDEMENG\AppData\Local"), "Temp", "q12t3sbx")
FJ = os.path.join(SB, "fakeJ")
ART_ROOT = os.path.join(ROOT, "research-evidence-authenticity-audit", "sandbox-artifacts")
UP_NAME = "q12-p1-adjudication-integration-p2-1-research"
R2_NAME = "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS"
EXT_NAME = "Q12-P2.1-Second-Round-Full-Proof-Attack"

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def snapshot(d):
    out = {}
    for dp, dn, fn in os.walk(d):
        dn[:] = [x for x in dn if x != "__pycache__"]
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, d).replace("\\", "/")
            try:
                out[rel] = sha256_file(p)
            except OSError:
                pass
    return out

def copy_tree_clean(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

def setup_sandbox():
    os.makedirs(os.path.join(FJ, "deliver", "v035", "s151"), exist_ok=True)
    for d in ("q12", os.path.join("tests", "q12"), os.path.join("jarvis", "ui", "shapes")):
        os.makedirs(os.path.join(FJ, d), exist_ok=True)
    for f in ("ruleVersion.js", "regions.js", "denseGrid.js", "hash.js"):
        shutil.copy2(os.path.join(JARVIS, "q12", f), os.path.join(FJ, "q12", f))
    shutil.copy2(os.path.join(JARVIS, "tests", "q12", "run_phase1_tests.mjs"), os.path.join(FJ, "tests", "q12", "run_phase1_tests.mjs"))
    shutil.copy2(os.path.join(JARVIS, "jarvis", "ui", "shapes", "abstract_humanoid.js"), os.path.join(FJ, "jarvis", "ui", "shapes", "abstract_humanoid.js"))
    r12dst = os.path.join(FJ, "deliver", "v035", "s151", "q12-engineering-readiness-r1.2-evaluated-integrity")
    os.makedirs(r12dst, exist_ok=True)
    shutil.copy2(os.path.join(S151, "q12-engineering-readiness-r1.2-evaluated-integrity", "q12-test-vectors.json"), os.path.join(r12dst, "q12-test-vectors.json"))
    # gitdir 指针（只读 git rev-parse / git diff）
    with open(os.path.join(FJ, ".git"), "w", encoding="utf-8", newline="\n") as f:
        f.write("gitdir: " + os.path.join(JARVIS, ".git").replace("\\", "/") + "\n")
    s151fj = os.path.join(FJ, "deliver", "v035", "s151")
    for name in (UP_NAME, R2_NAME, EXT_NAME):
        copy_tree_clean(os.path.join(S151, name), os.path.join(s151fj, name))
    with open(os.path.join(FJ, ".sandbox_ready"), "w", encoding="utf-8") as mf:
        mf.write("ready\n")
    return s151fj

def get_jobs(group, s151fj):
    PY = [sys.executable, "-X", "utf8", "-B"]
    NODE = ["node"]
    jobs = []
    def add(jid, argv, cwd, timeout=240, pkg_dir=None):
        jobs.append({"id": jid, "argv": argv, "cwd": cwd, "timeout": timeout, "pkg_dir": pkg_dir or cwd})
    if group == "A":
        up = os.path.join(s151fj, UP_NAME)
        us = os.path.join(up, "scripts")
        for script, to in [
            ("verify_ellipsoid_exact.py", 180),
            ("verify_frusta_exact.py", 200),
            ("verify_complex_algebra_and_comparator.py", 240),
            ("verify_hand_capsule_nonconvexity.py", 120),
            ("verify_head_spurious_point.py", 120),
            ("verify_sturm_tarski_and_budget.py", 120),
        ]:
            add("UP_" + script[:-3], PY + [os.path.join(us, script)], us, to, up)
        add("UP_check_math_hypot_rounding", NODE + [os.path.join(us, "check_math_hypot_rounding.mjs")], us, 60, up)
        add("UP_verify_node_facts", NODE + [os.path.join(us, "verify_node_facts.mjs")], us, 120, up)
    elif group == "B":
        r2 = os.path.join(s151fj, R2_NAME)
        rv = os.path.join(r2, "10-RESEARCH-VALIDATION")
        for script, to in [
            ("verify_kfield.py", 120),
            ("verify_palm_exact.py", 120),
            ("run_cross_validation.py", 180),
            ("run_determinism_check.py", 180),
            ("run_prototype_suite.py", 300),
            ("run_tv_near_research.py", 60),
            ("verify_torso_sign_engine.py", 180),
            ("verify_torso_symmetry.py", 240),
            ("check_certificates_144.py", 60),
        ]:
            add("R2_" + script[:-3], PY + [os.path.join(rv, script)], rv, to, r2)
        add("R2_check_node_production_facts", NODE + [os.path.join(rv, "check_node_production_facts.mjs")], rv, 60, r2)
        # 必须最后单独运行：检验其读取 prev/ 还是新结果
        add("R2_make_validation_summary_AFTER_FRESH_RUNS", PY + [os.path.join(rv, "make_validation_summary.py")], rv, 60, r2)
    elif group == "C":
        ext = os.path.join(s151fj, EXT_NAME)
        er = os.path.join(ext, "research")
        add("EXT_clav_gamma_prototype", PY + [os.path.join(er, "clav_gamma_prototype.py")], er, 200, ext)
        add("EXT_head_kkt_prototype", PY + [os.path.join(er, "head_kkt_prototype.py")], er, 200, ext)
        add("EXT_torso_frac_tie_prototype", PY + [os.path.join(er, "torso_frac_tie_prototype.py")], er, 200, ext)
        # 真实生产基线 runner（只读运行生产模块，--out 指向本包）
        phase_out = os.path.join(HERE, "phase1-baseline-run")
        os.makedirs(phase_out, exist_ok=True)
        add("PROD_run_phase1_tests_baseline_unchanged",
            NODE + [os.path.join(JARVIS, "tests", "q12", "run_phase1_tests.mjs"), "--out=" + phase_out],
            JARVIS, 180, None)
    elif group == "D":
        hp = os.path.join(ROOT, "HEAD-resultant-degree-proof", "scripts")
        cl = os.path.join(ROOT, "CLAV-boundary-set-proof", "scripts")
        hd = os.path.abspath(os.path.join(hp, ".."))
        cld = os.path.abspath(os.path.join(cl, ".."))
        add("OWN_head_exact_Q", PY + [os.path.join(hp, "head_exact_Q.py")], hp, 300, hd)
        add("OWN_head_symbolic_lc_and_globalmin", PY + [os.path.join(hp, "head_symbolic_lc_and_globalmin.py")], hp, 120, hd)
        add("OWN_head_chartB_check", PY + [os.path.join(hp, "head_chartB_check.py")], hp, 60, hd)
        add("OWN_head_clean_roots", PY + [os.path.join(hp, "head_clean_roots.py")], hp, 120, hd)
        add("OWN_head_numeric_pattern", PY + [os.path.join(hp, "head_numeric_pattern.py")], hp, 120, hd)
        add("OWN_clav_set_verification", PY + [os.path.join(cl, "clav_set_verification.py")], cl, 120, cld)
    return jobs

def run_group(group):
    s151fj = os.path.join(FJ, "deliver", "v035", "s151")
    jobs = get_jobs(group, s151fj)
    records = []
    for j in jobs:
        cid = j["id"]
        log_path = os.path.join(HERE, cid + ".log")
        before = snapshot(j["pkg_dir"]) if j["pkg_dir"] else {}
        t_start_wall = time.time()
        start_iso = datetime.fromisoformat("2020-01-01T00:00:00+00:00").now(timezone.utc).isoformat() if False else datetime.now(timezone.utc).isoformat()
        timed_out = False
        exit_code = None
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        with open(log_path, "w", encoding="utf-8", newline="\n") as lf:
            lf.write("=== COMMAND: " + " ".join(j["argv"]) + "\n=== CWD: " + j["cwd"] + "\n=== START_UTC: " + start_iso + "\n\n")
            lf.flush()
            try:
                proc = subprocess.run(j["argv"], cwd=j["cwd"], env=env, stdout=lf, stderr=subprocess.STDOUT, timeout=j["timeout"])
                exit_code = proc.returncode
            except subprocess.TimeoutExpired:
                timed_out = True
                lf.write("\n=== TIMEOUT EXPIRED AFTER %s s ===\n" % j["timeout"])
        end_iso = datetime.now(timezone.utc).isoformat()
        dur = round(time.time() - t_start_wall, 4)
        after = snapshot(j["pkg_dir"]) if j["pkg_dir"] else {}
        created = sorted(k for k in after if k not in before)
        modified = sorted(k for k in after if k in before and after[k] != before[k])
        deleted = sorted(k for k in before if k not in after)
        unchanged_results = sorted(k for k in after if (k.endswith(".json") and ("/results/" in k or "research-data/" in k)) and k in before and before[k] == after[k])
        rec = {
            "id": cid, "command": j["argv"], "cwd": j["cwd"], "timeout_s": j["timeout"],
            "python_version": sys.version.split()[0], "node_version": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip(),
            "start_utc": start_iso, "end_utc": end_iso, "duration_s": dur,
            "exit_code": exit_code, "timed_out": timed_out,
            "log_file": os.path.basename(log_path), "log_sha256": sha256_file(log_path), "log_bytes": os.path.getsize(log_path),
            "files_created": created, "files_modified": modified, "files_deleted": deleted,
            "preexisting_json_unchanged": unchanged_results,
            "created_file_sha256": {k: after[k] for k in created},
            "modified_file_sha256": {k: after[k] for k in modified},
        }
        # 回收本次新产生/被修改的证据文件到包内短路径目录
        art_dir = os.path.join(ART_ROOT, cid)
        os.makedirs(art_dir, exist_ok=True)
        saved_map = {}
        for idx, k in enumerate(created + modified):
            src_f = os.path.join(j["pkg_dir"], k.replace("/", os.sep))
            if os.path.isfile(src_f) and os.path.getsize(src_f) < 10 * 1024 * 1024 and not k.endswith((".log", ".pyc")):
                bn = os.path.basename(k)[:50]
                dst_f = os.path.join(art_dir, f"f{idx:03d}_{bn}")
                shutil.copy2(src_f, dst_f)
                saved_map[k] = {
                    "saved_relative_to_pkg_root": os.path.relpath(dst_f, ROOT).replace("\\", "/"),
                    "sha256": sha256_file(dst_f), "bytes": os.path.getsize(dst_f),
                }
        rec["saved_artifacts"] = saved_map
        with open(os.path.join(HERE, cid + ".meta.json"), "w", encoding="utf-8", newline="\n") as mf:
            json.dump(rec, mf, ensure_ascii=False, indent=1)
        records.append(rec)
        print(f"[{group}] {cid}: exit={exit_code} timeout={timed_out} dur={dur}s created={len(created)} modified={len(modified)} unchanged_json={len(unchanged_results)}", flush=True)
    with open(os.path.join(HERE, f"execution-index-{group}.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"group": group, "jobs": records}, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", required=True, choices=["A", "B", "C", "D"])
    ap.add_argument("--setup-only", action="store_true")
    args = ap.parse_args()
    if args.setup_only:
        setup_sandbox()
        print("sandbox ready at", FJ, "cpus=", os.cpu_count())
    else:
        assert os.path.isfile(os.path.join(FJ, ".sandbox_ready")), "sandbox not initialized by --setup-only"
        run_group(args.group)
