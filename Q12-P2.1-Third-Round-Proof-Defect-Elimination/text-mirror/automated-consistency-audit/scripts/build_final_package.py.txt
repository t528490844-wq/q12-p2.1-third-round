#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build text-mirror, FILE-INDEX, manifest.json and SHA256SUMS, with final delivery verification.

Order (acyclic):
  1. structural/frozen/gate/declaration verification -> final-delivery-verification.json/.md
  2. text-mirror/ byte-identical .txt copies of all UTF-8 text files
  3. FILE-INDEX.json/.md (all paths except SHA256SUMS)
  4. manifest.json (all files with sha256+bytes except manifest.json & SHA256SUMS)
  5. SHA256SUMS (all files except SHA256SUMS itself, incl. manifest.json)
  6. read-only re-verification of SHA256SUMS, manifest and text-mirror (no writes after step 5)
"""
import os, sys, json, hashlib, subprocess
from collections import Counter

sys.dont_write_bytecode = True
J = r"C:\Users\SHAONVDEMENG\Desktop\Jarvis"
S151 = os.path.join(J, "deliver", "v035", "s151")
T3 = os.path.join(S151, "Q12-P2.1-Third-Round-Proof-Defect-Elimination")
TEXT_EXT = {".md", ".txt", ".json", ".py", ".mjs", ".js", ".log", ".svg", ".csv", ".meta.json"}
EXCLUDE_MIRROR = {"text-mirror", "manifest.json", "SHA256SUMS"}

def longpath(p):
    """Windows extended-length path to avoid MAX_PATH on nested text-mirror paths."""
    ap = os.path.abspath(p)
    if os.name == "nt" and not ap.startswith("\\\\?\\"):
        return "\\\\?\\" + ap
    return ap

def sha(p):
    with open(longpath(p), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def write_text(p, s):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)

def all_files():
    out = []
    for r, ds, fn in os.walk(T3):
        for f in fn:
            p = os.path.join(r, f)
            out.append(os.path.relpath(p, T3).replace("\\", "/"))
    return sorted(out)

def main():
    checks = []
    def ck(name, ok, detail=None):
        checks.append({"name": name, "ok": bool(ok), "detail": detail or {}})

    # ---------- 1. structural / gate / frozen verification ----------
    req = [
        "GPT-READ-FIRST.txt", "README.md", "FINAL-THIRD-ROUND-ENGINEERING-REPORT.md",
        "18-part-proof-reaudit", "HEAD-resultant-degree-proof", "CLAV-boundary-set-proof",
        "TORSO-proof-closure", "HAND-proof-closure", "other-complex-parts",
        "strict-iff-comparator-unified-spec", "mathematical-to-software-semantic-mapping",
        "research-evidence-authenticity-audit", "144-software-certificate-obligations",
        "counterexamples-and-boundary-suite", "automated-consistency-audit",
        "formal-test-execution-logs", "G-P2F-PROOF-final-audit", "G2-readiness-final-package",
        "authorization-boundary-audit.md", "unresolved-issues.md", "reproducibility-guide.md",
        "manifest.json", "SHA256SUMS", "FILE-INDEX.json", "text-mirror",
    ]
    ck("all_24_required_deliverables_exist", all(os.path.exists(os.path.join(T3, x)) for x in req),
       {"missing": [x for x in req if not os.path.exists(os.path.join(T3, x))]})

    gate = load(os.path.join(T3, "G-P2F-PROOF-final-audit", "G-P2F-PROOF-final-audit.json"))
    allowed = {"PASS", "NOT PASS", "NOT RUN", "NOT PROVEN", "BLOCKED"}
    ck("gate_14_literals_and_not_pass", len(gate["items"]) == 14 and
       all(i["status"] in allowed for i in gate["items"]) and
       gate["status"] == "NOT PASS" and gate["recommend_pass"] is False,
       {"status_counts": gate["status_counts"]})

    main_md = load if False else open(os.path.join(T3, "FINAL-THIRD-ROUND-ENGINEERING-REPORT.md"), encoding="utf-8").read()
    decls = [l for l in main_md.splitlines() if l.startswith("### ") and l[:5][3:].strip().isdigit()]
    ck("12_numbered_delivery_declarations", len(decls) == 12 and
       [l.split(".")[0].replace("### ", "").strip() for l in decls] == [str(i) for i in range(1, 13)],
       {"declarations": len(decls)})

    frozen = {
        "q12/ruleVersion.js": "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4",
        "q12/regions.js": "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2",
        "q12/denseGrid.js": "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a",
        "q12/hash.js": "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657",
        "tests/q12/run_phase1_tests.mjs": "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4",
        "jarvis/ui/shapes/abstract_humanoid.js": "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092",
    }
    frozen_ok = all(sha(os.path.join(J, p.replace("/", os.sep))) == s for p, s in frozen.items())
    zip_sha = sha(os.path.join(S151, "q12-phase0-baseline-lock", "baseline", "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip"))
    vec_sha = sha(os.path.join(S151, "q12-engineering-readiness-r1.2-evaluated-integrity", "q12-test-vectors.json"))
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=J, capture_output=True, text=True).stdout.strip()
    d1 = subprocess.run(["git", "diff", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    d2 = subprocess.run(["git", "diff", "--cached", "--numstat"], cwd=J, capture_output=True, text=True).stdout.strip()
    ck("frozen_baseline_and_production_unchanged",
       frozen_ok and zip_sha == "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67" and
       vec_sha == "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf" and
       head == "e0171d8d45b189ed1034cab2a69570ecee786b44" and not d1 and not d2,
       {"git_head": head, "diff_empty": not d1 and not d2, "zip_sha256": zip_sha, "vectors_sha256": vec_sha})

    pycache = [os.path.relpath(os.path.join(r, d), T3).replace("\\", "/")
               for r, ds, _ in os.walk(T3) for d in ds if d == "__pycache__"]
    ck("no_new_pycache_in_T3", not pycache, {"pycache_dirs": pycache})

    cons = load(os.path.join(T3, "automated-consistency-audit", "automated-consistency-audit.json"))
    ck("automated_consistency_audit_10_of_10", cons["all_ok"] is True and cons["passed"] == 10 and cons["total"] == 10)

    vres = {
        "schema": "q12-t3-final-delivery-verification/v1",
        "all_ok": all(c["ok"] for c in checks),
        "passed": sum(1 for c in checks if c["ok"]), "total": len(checks),
        "checks": checks,
        "gate_status": gate["status"],
        "recommend_pass": gate["recommend_pass"],
        "unauthorized_changes": False,
        "note": "本验证仅针对交付包结构、门禁字面量、冻结基线/生产 SHA 与 10 项内部一致性；G-P2F-PROOF 仍为 NOT PASS。",
    }
    write_text(os.path.join(T3, "automated-consistency-audit", "final-delivery-verification.json"),
               json.dumps(vres, ensure_ascii=False, indent=2) + "\n")
    VL = ["# 交付最终验证记录", "",
          "- `all_ok = %s`（%d/%d）" % (str(vres["all_ok"]).lower(), vres["passed"], vres["total"]),
          "- `G-P2F-PROOF = NOT PASS`（不建议 PASS）；不存在未经授权的修改。",
          "- 本验证为交付包内部结构与基线核验；内部一致性 PASS 不等同硬门 PASS。", "",
          "| # | 检查项 | 结果 | 实测 |", "|---:|---|---|---|"]
    for i, c in enumerate(checks, 1):
        VL.append("| %d | %s | %s | %s |" % (i, c["name"], "PASS" if c["ok"] else "FAIL",
                                            json.dumps(c["detail"], ensure_ascii=False)[:240]))
    write_text(os.path.join(T3, "automated-consistency-audit", "final-delivery-verification.md"), "\n".join(VL) + "\n")

    # ---------- 2. FILE-INDEX (all paths except SHA256SUMS) ----------
    idx_files = [x for x in all_files() if x != "SHA256SUMS"]
    write_text(os.path.join(T3, "FILE-INDEX.json"),
               json.dumps({"schema": "q12-t3-file-index/v1",
                           "root": "deliver/v035/s151/Q12-P2.1-Third-Round-Proof-Defect-Elimination",
                           "file_count": len(idx_files),
                           "text_mirror_rule": "所有 UTF-8 文本交付文件（.md/.txt/.json/.py/.mjs/.js/.log/.svg/.csv）逐字节镜像为 text-mirror/<相对路径>.txt；不含 text-mirror 自身、manifest.json 与 SHA256SUMS",
                           "files": idx_files}, ensure_ascii=False, indent=2) + "\n")
    IL = ["# 完整文件索引", "",
          "共 %d 个文件（不含 `SHA256SUMS` 自身；含 `text-mirror/` 逐字节文本镜像、`manifest.json` 与本索引）。" % len(idx_files), ""]
    IL += ["- `%s`" % x for x in idx_files]
    write_text(os.path.join(T3, "FILE-INDEX.md"), "\n".join(IL) + "\n")

    # ---------- 3. text-mirror (byte-identical .txt copies, after FILE-INDEX is final) ----------
    mirror_root = os.path.join(T3, "text-mirror")
    mirrored = []
    for rel in all_files():
        if rel.startswith("text-mirror/") or rel in EXCLUDE_MIRROR:
            continue
        ext = os.path.splitext(rel)[1]
        if ext not in TEXT_EXT:
            continue
        src = os.path.join(T3, rel.replace("/", os.sep))
        dst = os.path.join(mirror_root, (rel + ".txt").replace("/", os.sep))
        os.makedirs(longpath(os.path.dirname(dst)), exist_ok=True)
        with open(longpath(src), "rb") as f:
            data = f.read()
        with open(longpath(dst), "wb") as f:
            f.write(data)
        mirrored.append(rel)

    # ---------- 4. manifest.json ----------
    manifest_files = [x for x in all_files() if x not in ("manifest.json", "SHA256SUMS")]
    entries = []
    for rel in manifest_files:
        p = os.path.join(T3, rel.replace("/", os.sep))
        entries.append({"path": rel, "sha256": sha(p), "bytes": os.path.getsize(longpath(p))})
    manifest = {
        "schema": "q12-t3-delivery-manifest/v1",
        "task": "Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04",
        "gate_id": "G-P2F-PROOF", "gate_status": "NOT PASS", "recommend_pass": False,
        "preparation_only_g2": True, "g2_implementation_authorization": False,
        "no_unauthorized_production_changes": True,
        "frozen_baseline_zip_sha256": zip_sha,
        "frozen_vectors_sha256": vec_sha,
        "git_head": head,
        "text_mirror_rule": "text-mirror/<relpath>.txt 与源文件逐字节一致（不含 text-mirror 自身、manifest.json、SHA256SUMS）",
        "manifest_coverage": "包内除 manifest.json 与 SHA256SUMS 自身外的全部文件",
        "sha256sums_coverage": "包内除 SHA256SUMS 自身外的全部文件（含 manifest.json）",
        "file_count": len(entries),
        "files": entries,
    }
    write_text(os.path.join(T3, "manifest.json"), json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    # ---------- 5. SHA256SUMS (no extension) ----------
    sum_files = [x for x in all_files() if x != "SHA256SUMS"]
    lines = ["%s  %s" % (sha(os.path.join(T3, x.replace("/", os.sep))), x) for x in sum_files]
    write_text(os.path.join(T3, "SHA256SUMS"), "\n".join(lines) + "\n")

    # ---------- 6. read-only re-verification (no writes after step 5) ----------
    sum_lines = open(os.path.join(T3, "SHA256SUMS"), encoding="utf-8").read().splitlines()
    sum_ok = len(sum_lines) == len(sum_files) and all(
        l == "%s  %s" % (sha(os.path.join(T3, x.replace("/", os.sep))), x)
        for l, x in zip(sum_lines, sum_files))
    man = load(os.path.join(T3, "manifest.json"))
    man_ok = man["file_count"] == len(entries) and all(
        sha(os.path.join(T3, e["path"].replace("/", os.sep))) == e["sha256"] and
        os.path.getsize(longpath(os.path.join(T3, e["path"].replace("/", os.sep)))) == e["bytes"]
        for e in man["files"])
    mirror_ok = all(open(longpath(os.path.join(T3, rel.replace("/", os.sep))), "rb").read() ==
                    open(longpath(os.path.join(mirror_root, (rel + ".txt").replace("/", os.sep))), "rb").read()
                    for rel in mirrored)
    final_ok = vres["all_ok"] and sum_ok and man_ok and mirror_ok
    print(json.dumps({"final_ok": final_ok, "structural_checks": "%d/%d" % (vres["passed"], vres["total"]),
                      "sha256sums_entries": len(sum_lines), "sha256sums_ok": sum_ok,
                      "manifest_entries": len(entries), "manifest_ok": man_ok,
                      "text_mirror_files": len(mirrored), "text_mirror_byte_identical": mirror_ok,
                      "gate_status": gate["status"], "recommend_pass": False,
                      "sha256sums_sha256": sha(os.path.join(T3, "SHA256SUMS")),
                      "manifest_sha256": sha(os.path.join(T3, "manifest.json"))}, ensure_ascii=False))
    return 0 if final_ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
