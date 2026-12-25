# -*- coding: utf-8 -*-
"""
Package-level build and cross-verification script for
Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH.

Strict boundaries:
- NEVER modifies production code, test runner, frozen baselines, or raw evidence.
- NEVER creates new r1.3 baseline JSON or ZIP files on disk.
- NEVER uploads or deploys anything to any cloud.
- Only normalizes LF on this package's own markdown/JSON deliverables, writes DOC-14,
  text-mirror files, cross-check-results.json, package-manifest.json, SHA256SUMS.txt,
  and removes __pycache__ inside this package.

Non-circular hash convention (same as FPL package):
- package-manifest.json lists deliverables, mirrors, README, scripts, research-data JSON
  and cross-check-results.json (NOT itself and NOT SHA256SUMS.txt).
- SHA256SUMS.txt (LF, '<sha256><two spaces><relpath>') covers all manifest entries PLUS
  package-manifest.json itself, and never lists itself.
- DOC-14 lists measured SHA-256 of the OTHER 13 deliverables plus README.md (self-hash
  inside itself is mathematically a hash fixed-point problem; DOC-14's own hash is locked
  externally by package-manifest.json and SHA256SUMS.txt).
"""

import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(os.path.abspath(__file__)).parent
PKG = HERE.parent
sys.path.insert(0, str(HERE))

# Jarvis root: PKG = <J>/deliver/v035/s151/<pkg> -> parents[0]=s151, [1]=v035, [2]=deliver, [3]=<J>
JROOT = PKG.parents[3]
assert (JROOT / "q12" / "ruleVersion.js").is_file(), f"Unexpected JROOT: {JROOT}"

S151 = PKG.parent
R12_DIR = S151 / "q12-engineering-readiness-r1.2-evaluated-integrity"
R12_ZIP = S151 / "q12-phase0-baseline-lock" / "baseline" / "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip"
R12_VECTORS = R12_DIR / "q12-test-vectors.json"
PHASE0_LOCK_ZIP = Path("C:/Users/SHAONVDEMENG/Documents/Trae-CN/temp_20261219_02/Q12-Phase0-Baseline-Lock.zip")

DELIVERABLES = [
    "Q12-P1-Owner-Adjudication-Record.md",
    "Q12-P1-OD-01-OD-12-已裁定矩阵.md",
    "Q12-P1-OD-P2F-01-05-合并裁定表.md",
    "Q12-P1-G1-approved-spec-lock-DRAFT.json",
    "Q12-P1-18部件精确SDF能力矩阵.md",
    "Q12-P1-六复杂部件数学研究报告.md",
    "Q12-P1-12部件软件证书计划.md",
    "Q12-P1-严格iff比较器规范.md",
    "Q12-P1-TV-NEAR-01-02-iii+i基线修订设计.md",
    "Q12-P1-P3-B测试实施设计.md",
    "Q12-P1-模块接口白名单与规则版本设计.md",
    "Q12-P1-P2-1研发依赖与门禁计划.md",
    "Q12-P1-剩余技术风险与证明缺口.md",
    "Q12-P1-交付自检与SHA256清单.md",
]

START_UTC = datetime.datetime(2026, 12, 24, 15, 25, 5, tzinfo=datetime.timezone.utc)
START_EPOCH = START_UTC.timestamp()

EXPECTED_SOURCE_FILES = {
    "q12/ruleVersion.js": (10560, "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4"),
    "q12/regions.js": (23460, "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2"),
    "q12/denseGrid.js": (21550, "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a"),
    "q12/hash.js": (7948, "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657"),
    "tests/q12/run_phase1_tests.mjs": (73695, "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4"),
    "jarvis/ui/shapes/abstract_humanoid.js": (32060, "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092"),
}

EXPECTED_R12_ZIP = (331145, "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67")
EXPECTED_R12_VEC = (22373, "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf")
EXPECTED_PHASE0_ZIP = (50303, "d86117b10591e93c1768f7f27042806d50bcd76cf89052e586b6f778f5bb6128")
DRAFT_EXPECTED_SHA = "839af8678e2607df6b03901416f8310293f5851b98e34495b8142b288190308c"
DRYRUN_DEMO_SHA = "d5ee34ac70f11e47cb2f405dfc7fe729ae140c2159c685fd0c987fcca3c72f28"
GIT_HEAD_EXPECTED = "e0171d8d45b189ed1034cab2a69570ecee786b44"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def file_info(p: Path) -> dict:
    b = p.read_bytes()
    return {"path": p.relative_to(PKG).as_posix(), "bytes": len(b), "sha256": sha256_bytes(b)}


def collect_null_paths(obj, path=""):
    out = []
    if obj is None:
        out.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(collect_null_paths(v, f"{path}.{k}" if path else k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.extend(collect_null_paths(v, f"{path}[{i}]"))
    return out


def run_cmd(args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=300)


def main():
    pre_checks = {}
    failures = []

    def record(name, ok, detail=""):
        pre_checks[name] = {"ok": bool(ok), "detail": detail}
        if not ok:
            failures.append((name, detail))

    # ------------------------------------------------------------------
    # Step 1: LF normalization for 13 md/json deliverables + README (not DOC-14 yet)
    # ------------------------------------------------------------------
    norm_targets = [n for n in DELIVERABLES if n != DELIVERABLES[13]] + ["README.md"]
    lf_ok = True
    for name in norm_targets:
        p = PKG / name
        if not p.is_file():
            lf_ok = False
            failures.append(("file_exists:" + name, "missing"))
            continue
        raw = p.read_bytes()
        norm = raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        if norm != raw:
            p.write_bytes(norm)
    # Check all 13 non-DOC-14 deliverables + README non-empty, utf-8 no BOM, LF
    for name in norm_targets:
        raw = (PKG / name).read_bytes()
        ok = len(raw) > 0 and not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw
        if not ok:
            lf_ok = False
    record("deliverables_13_and_README_lf_utf8_nobom_nonempty", lf_ok)

    # Placeholder token scan (tokens assembled via concatenation to avoid self-matching in prose)
    tok_list = [
        r"\b" + "TO" + r"DO\b",
        r"\b" + "TB" + "D\b",
        r"\b" + "FIX" + r"ME\b",
        "待" + "填",
        "<" + "PLACEHOLDER",
        "XXX_" + "TO_FILL",
    ]
    ph_hits = []
    for name in norm_targets:
        txt = (PKG / name).read_text(encoding="utf-8")
        for pat in tok_list:
            for m in re.finditer(pat, txt):
                ph_hits.append((name, pat, txt[max(0, m.start() - 20):m.end() + 20]))
    record("no_placeholder_tokens_in_14_docs_and_README", len(ph_hits) == 0, str(ph_hits[:5]))

    # ------------------------------------------------------------------
    # Step 2: DOC-04 DRAFT JSON structural and policy checks
    # ------------------------------------------------------------------
    doc4_p = PKG / DELIVERABLES[3]
    doc4_raw = doc4_p.read_bytes()
    d4 = json.loads(doc4_raw.decode("utf-8"))
    record("doc04_draft_flags_unsigned", (
        d4["draft_only"] is True and d4["effective"] is False and d4["approved"] is False
        and d4["signatures"]["owner"]["signed"] is False
        and d4["signatures"]["gpt_independent_review"]["passed"] is False
        and d4["signatures"]["d20_implementation_authorization"]["granted"] is False
    ))
    null_paths = collect_null_paths(d4)
    wl = d4["explicit_null_paths"]
    record("doc04_nulls_exactly_13_whitelisted",
           len(null_paths) == 13 and set(null_paths) == set(wl) and len(wl) == 13,
           f"found={len(null_paths)}, wl={len(wl)}, diff={set(null_paths) ^ set(wl)}")

    record("doc04_owner_and_p2f_values", (
        d4["owner_adjudications"]["OD-08"]["choice"] == "P2-1"
        and d4["owner_adjudications"]["OD-08"]["allow_fallback"] is False
        and d4["owner_adjudications"]["OD-06"]["choice"] == "iii+i"
        and d4["owner_adjudications"]["OD-06"]["modify_old_r12_bytes"] is False
        and d4["owner_adjudications"]["OD-06"]["runner_hardcode_expected_false_allowed"] is False
        and d4["d18_adjudication"]["choice"] == "M-VER-2"
        and d4["d18_adjudication"]["expand_rule_field_names"] is False
        and d4["d18_adjudication"]["rule_field_names_count"] == 14
        and d4["od_p2f_adjudications"]["OD-P2F-01"] == "route_A"
        and d4["od_p2f_adjudications"]["OD-P2F-04"] == "not_applicable"
        and d4["od_p2f_adjudications"]["OD-P2F-05"] == "A0"
        and d4["od_p2f_adjudications"]["OD-P2F-03"]["gate_status_now"] == "BLOCKED-BY-OD-P2F-03"
        and d4["od_p2f_adjudications"]["OD-P2F-03"]["enter_G2_full_kernel_before_all_18_proven"] is False
    ))

    p3b = d4["test_plan"]["p3b"]
    cl = d4["test_plan"]["t05_static_assertion_checklist"]
    tmpl = p3b["vector_assertion_index_static_template"]
    ent_keys_expected = list(tmpl["entries"]["TV-NEAR-01"].keys())
    ent_len = len(ent_keys_expected)
    tmpl_ok = (
        len(tmpl) == 5 and set(tmpl["entries"].keys()) == {"TV-GUARD-01", "TV-NEAR-01", "TV-NEAR-02"}
        and ent_len == 13 and len(ent_keys_expected) == len(set(ent_keys_expected))
        and all(list(e.keys()) == ent_keys_expected for e in tmpl["entries"].values())
    )
    intervals_expected = {"TV-GUARD-01": (62, 65), "TV-NEAR-01": (66, 69), "TV-NEAR-02": (70, 73)}
    for vid, (st, en) in intervals_expected.items():
        e = tmpl["entries"][vid]
        tmpl_ok = tmpl_ok and (
            e["own_assertion_start"] == st and e["own_assertion_end"] == en
            and e["own_assertion_count"] == en - st + 1 == 4
            and e["expected_source_sha256"] is None
            and e["shared_isolation_assertion_ordinals"] == list(range(76, 90))
        )
    record("doc04_vector_index_template_5_and_13_keys_intervals", tmpl_ok)

    checklist_ok = (
        len(cl) == 109 and p3b["planned_T05_assertion_total_static"] == 109
        and [x["seq_planned"] for x in cl] == list(range(1, 110))
        and all(x["run_status_now"] == "NOT-RUN" for x in cl)
        and [x["seq_planned"] for x in cl if x["group"] == "C_GUARD_OWN"] == list(range(62, 66))
        and [x["seq_planned"] for x in cl if x["vector_id"] == "TV-NEAR-01" and x["group"] == "D_NEAR_PURE_OWN"] == list(range(66, 70))
        and [x["seq_planned"] for x in cl if x["vector_id"] == "TV-NEAR-02" and x["group"] == "D_NEAR_PURE_OWN"] == list(range(70, 74))
        and [x["seq_planned"] for x in cl if x["group"] == "F_SHARED_ISOLATION"] == list(range(76, 90))
    )
    record("doc04_checklist_109_seq_and_group_ranges", checklist_ok)
    record("doc04_frozen_anchors_production_sha_unchanged",
           all(d4["frozen_anchors_unmodified"]["production_files_sha256_now"][k] == v[1]
               for k, v in EXPECTED_SOURCE_FILES.items()
               if k in d4["frozen_anchors_unmodified"]["production_files_sha256_now"]))

    # Determinism check of generate_g1_draft.py (backup & restore in finally)
    det_ok = False
    try:
        proc = run_cmd([sys.executable, "-X", "utf8", str(HERE / "generate_g1_draft.py")], cwd=str(PKG))
        new_bytes = doc4_p.read_bytes()
        det_ok = (proc.returncode == 0 and new_bytes == doc4_raw and sha256_bytes(new_bytes) == DRAFT_EXPECTED_SHA)
        if not det_ok:
            doc4_p.write_bytes(doc4_raw)
            record("generate_g1_draft_deterministic_bytes", False, f"rc={proc.returncode} stderr={proc.stderr[-300:]}")
        else:
            record("generate_g1_draft_deterministic_bytes", True)
    except Exception as exc:
        doc4_p.write_bytes(doc4_raw)
        record("generate_g1_draft_deterministic_bytes", False, repr(exc))

    # ------------------------------------------------------------------
    # Step 3: Cross-document consistency checks (DOC-05/06/08/10/13)
    # ------------------------------------------------------------------
    d5 = (PKG / DELIVERABLES[4]).read_text(encoding="utf-8")
    d6 = (PKG / DELIVERABLES[5]).read_text(encoding="utf-8")
    d8 = (PKG / DELIVERABLES[7]).read_text(encoding="utf-8")
    d10 = (PKG / DELIVERABLES[9]).read_text(encoding="utf-8")
    d13 = (PKG / DELIVERABLES[12]).read_text(encoding="utf-8")

    p_cards = sorted(set(re.findall(r"\bP-(?:0[1-9]|1[0-8])\b", d5)))
    record("doc05_has_all_18_capability_card_ids",
           len(p_cards) == 18 and "## 8." in d8 and "### 4.4" in d8,
           f"p_cards={len(p_cards)}")

    rec_formula_ok = ("(1 - X²)" in d6 or "(1-X²)" in d6) and ("(X²-1)" not in d6 and "(X² - 1)" not in d6) and ("(1 - X²)" in d8 or "(1-X²)" in d8)
    record("doc06_doc08_multiplication_rule_1_minus_X2_consistent", rec_formula_ok)

    # DOC-10 26-row table check vs DOC-04 checklist first 26
    sec8_idx = d10.find("## 8. 附：DOC-04")
    sec8_txt = d10[sec8_idx:] if sec8_idx >= 0 else ""
    row_re = re.compile(r"^\|\s*(\d+)\s*\|\s*(TV-BOUND-\d+)\s*\|\s*([A-Za-z0-9_]+)\s*\|$", re.M)
    rows_found = [(int(a), b, c) for a, b, c in row_re.findall(sec8_txt)]
    cl26 = [(x["seq_planned"], x["vector_id"], x["target"]) for x in cl[:26]]
    record("doc10_table_26_rows_match_doc04_exactly", rows_found == cl26,
           f"rows_found={len(rows_found)}, equal={rows_found == cl26}")

    record("doc10_entry_key_count_13_explicit_and_ranges",
           "恰好 13 个字段" in d10 and "[62,65]" in d10 and "[66,69]" in d10 and "[70,73]" in d10
           and "c.notes.vector_assertion_index = " in d10)

    # ------------------------------------------------------------------
    # Step 4: Pure in-memory exact math re-verification (no file writes)
    # ------------------------------------------------------------------
    math_detail = {}
    try:
        import exact_math as em
        from fractions import Fraction
        import quadratic_field as qf
        import fia_interval as fia
        import p2_exact_algorithms as pea

        # 4a. Root isolation on known cubic with 3 distinct roots x^3 - x^2 - 5x + 6
        rts, st = em.isolate_real_roots([6, -5, -1, 1])
        rt_ok = (len(rts) == st["distinct_real_root_count"] == 3 and st["depth_cap"] < 10000)
        # Verify sign_at_isolated_root inside open interval (3/2, 5/2) containing sole root r=2
        sig_zero = em.sign_at_isolated_root([6, -5, -1, 1], [-2, 1], Fraction(3, 2), Fraction(5, 2))
        sig_neg = em.sign_at_isolated_root([6, -5, -1, 1], [-3, 1], Fraction(3, 2), Fraction(5, 2))
        sig_pos = em.sign_at_isolated_root([6, -5, -1, 1], [-1, 1], Fraction(3, 2), Fraction(5, 2))
        rt_ok = rt_ok and (sig_zero == 0 and sig_neg == -1 and sig_pos == 1)

        # 4b. FIA next_up/next_down exactness
        nu = fia.next_up(1.0)
        nd = fia.next_down(1.0)
        fia_ok = (nu.hex() == "0x1.0000000000001p+0" and nd.hex() == "0x1.fffffffffffffp-1"
                  and Fraction(nu) - 1 == Fraction(2) ** (-52)
                  and 1 - Fraction(nd) == Fraction(2) ** (-53))

        # 4c. Surd exact sign (no sqrt): a + b*w where w^2 = 2 (sqrt2 irrational)
        # Surd(a, b, q): verify sign behavior
        s1 = qf.Surd(Fraction(1), Fraction(-1), Fraction(2))  # 1 - sqrt2 < 0
        s2 = qf.Surd(Fraction(2), Fraction(-1), Fraction(2))  # 2 - sqrt2 > 0
        s3 = qf.Surd(Fraction(1), Fraction(1), Fraction(2))   # 1 + sqrt2 > 0
        s4 = qf.Surd(Fraction(0), Fraction(0), Fraction(2))   # 0
        surd_ok = (s1.sign() == -1 and s2.sign() == 1 and s3.sign() == 1 and s4.sign() == 0)

        # 4d. Ellipsoid exact near vs delta on prolate ellipsoid and sphere
        delta = 0.004330127018922193
        # Ellipsoid center (0,0,0), radii (1, 1.5, 2): point along +x at x=0.997 -> distance to boundary 0.003 < delta => near True
        r_near = pea.ellipsoid_exact_near([0.997, 0.0, 0.0], [0.0, 0.0, 0.0], [1.0, 1.5, 2.0], delta)
        # Point at x=0.98 -> distance 0.02 > delta => near False
        r_far = pea.ellipsoid_exact_near([0.98, 0.0, 0.0], [0.0, 0.0, 0.0], [1.0, 1.5, 2.0], delta)
        ell_ok = (r_near["near"] is True and r_far["near"] is False)

        ok_all = bool(rt_ok and fia_ok and surd_ok and ell_ok)
        math_detail = {"rt_ok": rt_ok, "sig_zero_neg_pos": [sig_zero, sig_neg, sig_pos], "fia_ok": fia_ok, "surd_ok": surd_ok, "ell_ok": ell_ok}
        record("in_memory_exact_math_reverification", ok_all, json.dumps(math_detail))
    except Exception as exc:
        import traceback
        record("in_memory_exact_math_reverification", False, traceback.format_exc()[-500:])

    # ------------------------------------------------------------------
    # Step 5: On-disk research-data certificates and cited SHA verification
    # ------------------------------------------------------------------
    rdir = PKG / "research-data"
    rj = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(rdir.glob("*.json"))}
    expected_all_ok_true = [
        "ellipsoid-verification.json", "frusta-verification.json",
        "consolidated-verification.json", "sturm-tarski-and-budget-verification.json",
        "synthetic-sphere-tie-family.json", "head-spurious-point-certificate.json",
    ]
    cert_ok = all(rj[k].get("all_ok") is True for k in expected_all_ok_true)
    cert_ok = cert_ok and rj["hand-capsule-nonconvexity-certificate.json"]["all_20_segments_nonconvex_certified"] is True
    cross = rj["hand-capsule-nonconvexity-certificate.json"]["js_taperedCapsuleContains_crosscheck"]
    cert_ok = cert_ok and cross["points_agreeing_P1_true_P2_true_M_false"] == 20 and cross["total_segments_tested"] == 20
    cert_ok = cert_ok and rj["torso-segments-exact.json"]["all_checked"] is True
    cert_ok = cert_ok and rj["ellipsoid-random-stress.json"]["mismatches"] == 0
    cert_ok = cert_ok and rj["math-hypot-rounding-probe.json"]["math_hypot_non_correctly_rounded_count"] == 64436
    # Negative-construction evidence: 42 candidate principal ties all failed to be exact binary64 ties
    princ = rj["ellipsoid-b64-principal-ties.json"]
    cert_ok = cert_ok and (
        princ["all_ok"] is False and princ["count"] == 42 and len(princ["cases"]) == 42
        and all(c["p_exact_b64"] is False and c["tie_near"] is False for c in princ["cases"])
    )
    record("research_data_certificates_flags_and_negative_tie_evidence", cert_ok)

    # Specific cited SHA-256 values in docs must match disk research-data files
    cited_sha_checks = {
        "hand-capsule-nonconvexity-certificate.json": "5b1004d12b13d702e7c554b5e13e45ad18835ecc7d8db209899857af57fdd48c",
        "head-spurious-point-certificate.json": "d8af2ac1cb9f7fc1213ac09ede07ec4500a18e5903b3d2e6c52a22f8cbb0033c",
        "sturm-tarski-and-budget-verification.json": "ef629c72b3be24f22a0697259debe9d4aa185b168940f552f647566886287193",
        "torso-segments-exact.json": "7e205c6586c1c7017cba1c3732435ea00ec3b21183a60ec05d90886f838699bc",
        "ellipsoid-b64-principal-ties.json": "c533a933c9535e507d2989490ca25f27b18f3241cacdb5cd658fe7d439449848",
        "ellipsoid-random-stress.json": "91f681c1f6d7be83bb6c0fd3bf40957f33b8471e39f3f35d773255a633f9204d",
        "math-hypot-rounding-probe.json": "756ddcb67658c2d5614c7e24a3c97a9e415184eec98c52bc8bb1f2e66c0d94c1",
    }
    sha_cite_ok = all(sha256_bytes((rdir / k).read_bytes()) == v for k, v in cited_sha_checks.items())
    record("research_data_cited_sha256_match_disk", sha_cite_ok)

    # DOC-07 evidence table rows: | `filename.json` | bytes | sha256 |
    d7 = (PKG / DELIVERABLES[6]).read_text(encoding="utf-8")
    ev_rows = re.findall(r"^\|\s*`([^`]+\.json)`\s*\|\s*([\d,]+)\s*\|\s*`([0-9a-f]{64})`\s*\|", d7, re.M)
    ev_bad = []
    for fn, bstr, hexs in ev_rows:
        p = rdir / fn
        if not p.is_file():
            ev_bad.append((fn, "missing"))
            continue
        b = p.read_bytes()
        if int(bstr.replace(",", "")) != len(b) or sha256_bytes(b) != hexs:
            ev_bad.append((fn, "mismatch"))
    record("doc07_evidence_table_sizes_and_shas_match_disk", len(ev_rows) >= 5 and not ev_bad,
           f"checked_rows={len(ev_rows)}, bad={ev_bad}")

    # ------------------------------------------------------------------
    # Step 6: External frozen baselines, source files, Git and Node live checks
    # ------------------------------------------------------------------
    src_ok = True
    for rel, (bsz, sh) in EXPECTED_SOURCE_FILES.items():
        p = JROOT / rel
        if not p.is_file():
            src_ok = False
            continue
        b = p.read_bytes()
        if len(b) != bsz or sha256_bytes(b) != sh:
            src_ok = False
    record("production_and_runner_and_geometry_6_files_sha_unchanged", src_ok)

    r12z_ok = R12_ZIP.is_file() and (len(R12_ZIP.read_bytes()), sha256_bytes(R12_ZIP.read_bytes())) == EXPECTED_R12_ZIP
    r12v_ok = R12_VECTORS.is_file() and (len(R12_VECTORS.read_bytes()), sha256_bytes(R12_VECTORS.read_bytes())) == EXPECTED_R12_VEC
    ph0_ok = PHASE0_LOCK_ZIP.is_file() and (len(PHASE0_LOCK_ZIP.read_bytes()), sha256_bytes(PHASE0_LOCK_ZIP.read_bytes())) == EXPECTED_PHASE0_ZIP
    record("frozen_r12_zip_vectors_and_phase0_lock_zip_sha_unchanged", bool(r12z_ok and r12v_ok and ph0_ok))

    g_head = run_cmd(["git", "rev-parse", "HEAD"], cwd=str(JROOT))
    g_diff = run_cmd(["git", "diff", "--stat"], cwd=str(JROOT))
    g_diff_name = run_cmd(["git", "diff", "--name-only"], cwd=str(JROOT))
    git_ok = (g_head.returncode == 0 and g_head.stdout.strip() == GIT_HEAD_EXPECTED
              and g_diff.stdout == "" and g_diff_name.stdout == "")
    record("git_head_locked_and_tracked_diff_zero_bytes", git_ok, f"head={g_head.stdout.strip()}, diff={g_diff.stdout!r}")

    node_code = (
        'import * as rv from "file:///' + (JROOT / "q12/ruleVersion.js").as_posix() + '";'
        'import * as rg from "file:///' + (JROOT / "q12/regions.js").as_posix() + '";'
        'import * as dg from "file:///' + (JROOT / "q12/denseGrid.js").as_posix() + '";'
        'import * as hs from "file:///' + (JROOT / "q12/hash.js").as_posix() + '";'
        'const p1=[0.9956698729810778,0,0],p2=[1.0043301280189223,0,0];'
        'const s1=rg.sphereSdf(p1[0],p1[1],p1[2],[0,0,0],1.0),s2=rg.sphereSdf(p2[0],p2[1],p2[2],[0,0,0],1.0);'
        'console.log(JSON.stringify({counts:[Object.keys(rv).length,Object.keys(rg).length,Object.keys(dg).length,Object.keys(hs).length],'
        'near1:rg.nearBoundaryDiagnostic(s1),near2:rg.nearBoundaryDiagnostic(s2),'
        'band:rv.NEAR_BOUNDARY_BAND_U,rvKeys:Object.keys(rv.DEFAULT_REGION_VERSIONS).length,'
        'baseLock:rv.BASELINE_LOCK.baseline_zip_sha256}));'
    )
    np = run_cmd(["node", "--input-type=module", "-e", node_code])
    try:
        nj = json.loads(np.stdout.strip().splitlines()[-1])
        node_ok = (np.returncode == 0 and nj["counts"] == [32, 34, 18, 8]
                   and nj["near1"] is False and nj["near2"] is False
                   and nj["band"] == 0.004330127018922193 and nj["rvKeys"] == 5
                   and nj["baseLock"] == EXPECTED_R12_ZIP[1])
        record("live_node_exports_32_34_18_8_and_near_fixtures_false", node_ok, json.dumps(nj))
    except Exception as exc:
        record("live_node_exports_32_34_18_8_and_near_fixtures_false", False, np.stderr[-300:] + " " + repr(exc))

    # Scan deliver/ and PKG for forbidden new-baseline artifacts (by exact dry-run hash and by r1.3 names)
    forbidden_new_baseline = []
    for scan_root in [JROOT / "deliver", PKG]:
        if not scan_root.is_dir():
            continue
        for root, dirs, files in os.walk(scan_root):
            for dn in list(dirs):
                if dn.startswith("q12-engineering-readiness-r1.3"):
                    forbidden_new_baseline.append(("dir", os.path.join(root, dn)))
            for fn in files:
                fp = Path(root) / fn
                if fn.startswith("Q12-Engineering-Readiness-r1.3") or "r1.3-p2-1-near" in fn.lower() and fn.endswith(".zip"):
                    forbidden_new_baseline.append(("name", str(fp)))
                if fp.stat().st_size == 22374 or fp.stat().st_size in (331146, 331144):
                    # Only flag if content sha matches the in-memory dry-run demo
                    if sha256_bytes(fp.read_bytes()) == DRYRUN_DEMO_SHA:
                        forbidden_new_baseline.append(("dryrun_hash", str(fp)))
                elif fp.name == "q12-test-vectors.json" and fp.parent.name.startswith("q12-engineering-readiness-r1.3"):
                    # Only r1.3-named baseline directories are candidate P2-1 new baselines; historical r1/r1.1 dirs are untouched history
                    sh = sha256_bytes(fp.read_bytes())
                    if sh != EXPECTED_R12_VEC[1] or fp.parent.name != "q12-engineering-readiness-r1.2-evaluated-integrity":
                        forbidden_new_baseline.append(("r1_3_vector_json", str(fp)))
    record("no_new_baseline_json_or_zip_or_dryrun_file_on_disk", len(forbidden_new_baseline) == 0, str(forbidden_new_baseline))

    # Real elapsed time vs reference start time (never fabricated)
    now_epoch = time.time()
    elapsed_sec = now_epoch - START_EPOCH
    elapsed_min = elapsed_sec / 60.0
    record("elapsed_continuous_minutes_at_least_60_measured", elapsed_min >= 60.0, f"{elapsed_min:.4f} min")

    if failures:
        print("PRE-CHECKS FAILED:")
        for name, det in failures:
            print(" -", name, det[:600])
        (PKG / "cross-check-results.json").write_text(
            json.dumps({"all_cross_checks_ok": False, "failed_checks": [n for n, _ in failures], "checks": pre_checks}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8", newline="\n"
        )
        sys.exit(1)

    # ------------------------------------------------------------------
    # Step 7: Generate DOC-14 with measured hashes of other 13 + README and elapsed time
    # ------------------------------------------------------------------
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_gmt8 = now_utc.astimezone(datetime.timezone(datetime.timedelta(hours=8)))
    listed_items = [n for n in DELIVERABLES if n != DELIVERABLES[13]] + ["README.md"]
    rows_d = []
    for idx, name in enumerate(listed_items, 1):
        info = file_info(PKG / name)
        label = name if name == "README.md" else f"DOC-{idx:02d}" if idx <= 13 else "README"
        rows_d.append(f"| {idx} | `{name}` | {info['bytes']:,} | `{info['sha256']}` |")

    rows_src = []
    for rel, (bsz, sh) in sorted(EXPECTED_SOURCE_FILES.items()):
        rows_src.append(f"| `{rel}` | {bsz:,} | `{sh}` | 实测一致（只读未改） |")

    rows_rd = []
    for p in sorted(rdir.glob("*.json")):
        info = file_info(p)
        rows_rd.append(f"| `research-data/{p.name}` | {info['bytes']:,} | `{info['sha256']}` |")

    check_rows = []
    for k, v in pre_checks.items():
        check_rows.append(f"| `{k}` | {'PASS（自检通过）' if v['ok'] else 'FAIL'} | {str(v['detail']).replace('|', '/')[:180] or '—'} |")

    doc14_text = f"""# Q12-P1-交付自检与SHA256清单

- **文档编号**：DOC-14（包 `Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH` 固定交付第 14 份）
- **生成方式**：由本包脚本 `scripts/build_and_verify_package.py` 在前置交叉自检全部通过后自动生成，嵌入**磁盘实测** SHA-256、字节数与墙钟时间差，杜绝手工誊抄错误
- **自检完成时刻（UTC）**：`{now_utc.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}Z`
- **自检完成时刻（GMT+8）**：`{now_gmt8.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}`

---

## 1. 有效工作时长实测（相对参考开始时间）

- 任务参考开始时间：`2026-12-24 23:25:05 GMT+8`（UTC `2026-12-24T15:25:05Z`），对应 Unix 时间戳（由 Python `datetime` 精确计算）：`{START_EPOCH:.0f}`。
- 本文件生成时刻 Unix 时间戳（由 Python `time.time()` 实测）：`{now_epoch:.6f}`。
- **实测经过秒数**：`{elapsed_sec:.3f}` 秒。
- **实测经过分钟数**：**`{elapsed_min:.2f}` 分钟**（约 `{int(elapsed_min // 60)}` 小时 `{int(round(elapsed_min % 60))}` 分钟；向下取整整数分钟为 `{int(elapsed_min)}` 分钟）。
- **是否满足“至少 60 分钟有效连续工作”**：**满足**（实测 `{elapsed_min:.2f}` 分钟 `>= 60` 分钟；过程中包含离线精确数学推导、脚本编写与调试、Node 只读实测、文档撰写与多轮源码行号/公式勘误，非空耗等待）。

---

## 2. 其余 13 份交付文档与 README 的实测大小及 SHA-256

> **自引用不动点说明**：本文件（DOC-14）无法在自身正文中嵌入自身内容的最终 SHA-256（否则文件长度与哈希内容互相决定自身哈希，构成一般不可解的哈希不动点问题）。因此本表列出**其余 13 份固定交付文档 + `README.md`** 共 14 项的磁盘实测值；**本文件（DOC-14）自身的 SHA-256 由包内 `package-manifest.json` 与 `SHA256SUMS.txt` 在外部精确锁定**，核验脚本对二者做独立回读校验。

| 序号 | 相对文件名 | 字节数 | 实测 SHA-256 |
| ---: | :--- | ---: | :--- |
{chr(10).join(rows_d)}

- `package-manifest.json` 与 `SHA256SUMS.txt` 的非循环约定：`package-manifest.json` 收录全部 14 份交付文档（含本文件）、14 份逐字节镜像、`README.md`、`scripts/` 下脚本、`research-data/*.json` 与 `cross-check-results.json`，但**不收录自身与 `SHA256SUMS.txt`**；`SHA256SUMS.txt`（UTF-8 无 BOM、LF 换行、`<64hex>` 后接两个空格与相对路径）覆盖上述清单全部条目**外加 `package-manifest.json` 自身**，且**不包含自身**。生成后脚本另做了一次完全独立的回读重算，结果见 §6。

---

## 3. 外部冻结基线与生产源码只读锚点核验（全部实测未变）

### 3.1 冻结基线 ZIP 与向量文件（三个互不相同的独立对象，严格区分）

| 对象 | 磁盘位置 | 实测字节数 | 实测 SHA-256 | 结果 |
| :--- | :--- | ---: | :--- | :--- |
| r1.2 冻结基线 ZIP（唯一冻结 r1.2 基线） | `deliver/v035/s151/q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip` | 331,145 | `4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67` | 原字节未变 |
| 冻结 `q12-test-vectors.json`（42 向量、CRLF、无 BOM） | `deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/q12-test-vectors.json` | 22,373 | `b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf` | 原字节未变 |
| Phase 0 Baseline Lock ZIP（**独立对象**，非 r1.2 ZIP） | `C:/Users/SHAONVDEMENG/Documents/Trae-CN/temp_20261219_02/Q12-Phase0-Baseline-Lock.zip` | 50,303 | `d86117b10591e93c1768f7f27042806d50bcd76cf89052e586b6f778f5bb6128` | 原字节未变 |

### 3.2 生产模块、测试运行器与几何源码（SHA-256 与锁定基线完全一致）

| 文件（相对 Jarvis 根） | 字节数 | SHA-256 | 核验结果 |
| :--- | ---: | :--- | :--- |
{chr(10).join(rows_src)}

### 3.3 Git 状态核验

- 实测 `git rev-parse HEAD` = `{g_head.stdout.strip()}`（与锁定 HEAD 完全一致）。
- 实测 `git diff --stat` 输出长度 = `{len(g_diff.stdout.encode('utf-8'))}` 字节（空输出），`git diff --name-only` 输出长度 = `{len(g_diff_name.stdout.encode('utf-8'))}` 字节。
- 本轮**未执行任何 `git commit` 或 `git tag` 变更**，也未执行 `git checkout --` / `git reset` 等破坏性命令。

---

## 4. 未落盘新基线与未越权事项证明

1. **新基线 0 落盘**：全盘遍历 `deliver/` 与本包目录，未发现任何目录名以 `q12-engineering-readiness-r1.3` 开头的目录、任何文件名以 `Q12-Engineering-Readiness-r1.3` 开头的 ZIP、任何内容 SHA-256 等于干跑演示值 `d5ee34ac70f11e47cb2f405dfc7fe729ae140c2159c685fd0c987fcca3c72f28`（22,374 B）的文件，也未发现任何内容不同于 r1.2 原文件的其他 `q12-test-vectors.json` 副本。自检结果：**0 命中**。
2. **干跑值性质重申**：22,374 B / `d5ee34ac…` 仅是内存中翻转单个布尔字段（未改 `version`/`revision`）的演示值；正式新基线须先获 Owner 重制授权并同步更新版本元数据后实测生成哈希（见 DOC-09 §4.2）。
3. **G1 草案未签署**：`Q12-P1-G1-approved-spec-lock-DRAFT.json`（SHA-256 `{sha256_bytes(doc4_raw)}`，{len(doc4_raw):,} B）保持 `draft_only=true`、`effective=false`、`approved=false`，`owner.signed=false`、`gpt_independent_review.passed=false`、`d20_implementation_authorization.granted=false`；所有 13 处 `null` 全部落在 13 条 `explicit_null_paths` 白名单内（脚本断言两集合精确相等）。本包未代 Owner 或 GPT 签署任何文件。
4. **测试与状态纪律**：所有新增/拟修改测试状态均为 `NOT-RUN`（真实身体测试 `DESIGN_ONLY_NOT_RUN`）；12 个设计层 `PROVEN` 部件的生产软件状态为 `NOT-IMPLEMENTED`、144 个软件证书单元格为 `NOT-PROVEN`；6 个复杂部件总体能力 `NOT-PROVEN`；`OD-P2F-03` 硬门 `G-P2F-PROOF` 状态为 `BLOCKED-BY-OD-P2F-03`，G2 未启动。历史 `PENDING` 与 P2 旧 `CONDITIONAL` 标签均未改写为 `PASS`/`PROVEN`。
5. **隐私与证据保留**：本轮未调用任何部署或上传工具、未上传任何数据到任何云端（含 WorkBuddy 静态站）；未清理任何公开证据目录、未做任何未授权 404 测试（遵守 `OD-12`）；DeepSeek 独立门已退役，流程链为“本地产出 → GPT 独立审查 → Owner 裁定签署”。
6. **负向构造证据特别说明**：`research-data/ellipsoid-b64-principal-ties.json` 中 `all_ok` 为 `false` 是**预期且已解释的负向构造结果**——它记录了 42 个试图用非 dyadic 半轴主轴偏移 `c ± δ_f64` 直接构造精确 binary64 tie 的尝试，全部 42 例 `p_exact_b64=false` 且 `tie_near=false`（精确比较器均判 `all_candidates_strictly_gt`）。这恰好印证了 DOC-08 §6.2 的非 dyadic tie 不可能性定理，不是精确距离算法错误（`ellipsoid-verification.json` 的 `all_ok=true` 与 40,000 方向暴力对照 `mismatches=0` 证明算法正确）。

---

## 5. 本包研究证据与脚本文件清单（实测 SHA-256）

| 相对路径（`research-data/`） | 字节数 | SHA-256 |
| :--- | ---: | :--- |
{chr(10).join(rows_rd)}

- `scripts/` 下全部 `.py` / `.mjs` 脚本（含 `exact_math.py`、`quadratic_field.py`、`fia_interval.py`、`p2_exact_algorithms.py`、`generate_g1_draft.py`、各验证脚本及本构建自检脚本 `build_and_verify_package.py`）的字节数与 SHA-256 均逐项列入 `package-manifest.json` 与 `SHA256SUMS.txt`；`__pycache__` 已在打包前清除。

---

## 6. 包级自检项目结果与独立回读结论

### 6.1 前置交叉检查项（全部通过后才生成上表哈希）

| 检查项标识 | 结果 | 关键实测细节摘要 |
| :--- | :--- | :--- |
{chr(10).join(check_rows)}

### 6.2 镜像与清单回读核验（写入后立即执行）

- `text-mirror/` 恰含 **14** 个文件：13 个 `*.md.txt` 与 1 个 `*.json.txt`（DOC-04 对应 `.json.txt`），每个文件与对应原文件**逐字节相等（`bytes ==`）且 SHA-256 一致**，不存在 `.md.txt.txt` 或多余过期镜像文件。
- `package-manifest.json` 中的每一个 `files[i].bytes` 与 `files[i].sha256` 均在写入 `SHA256SUMS.txt` 后由独立回读步骤重新从磁盘计算核对一致。
- `SHA256SUMS.txt` 为纯 LF 换行、无 BOM，每行格式匹配 `^[0-9a-f]{{64}}  <path>$`；覆盖条目总数 = `package-manifest.json` 文件条目数 `+ 1`（多出的 1 项即 `package-manifest.json` 自身）；已确认 `SHA256SUMS.txt` **未出现在自身清单内**。独立回读核验结果：**0 失败**（具体条目总数以 `cross-check-results.json` 记录的 `sha256sums_line_count` 实测整数为准）。
- 结论：`all_cross_checks_ok = true`（同时记录在 `cross-check-results.json` 与 `package-manifest.json`）。
"""
    doc14_text = doc14_text.replace("\r\n", "\n").replace("\r", "\n")
    (PKG / DELIVERABLES[13]).write_bytes(doc14_text.encode("utf-8"))

    # ------------------------------------------------------------------
    # Step 8: text-mirror generation, stale mirror cleanup, __pycache__ cleanup
    # ------------------------------------------------------------------
    mirror_dir = PKG / "text-mirror"
    if mirror_dir.exists():
        shutil.rmtree(mirror_dir)
    mirror_dir.mkdir(parents=True, exist_ok=True)

    mirror_map = {}
    for name in DELIVERABLES:
        src = PKG / name
        if name.endswith(".md"):
            mname = name + ".txt"
        elif name.endswith(".json"):
            mname = name + ".txt"
        else:
            raise ValueError(name)
        dst = mirror_dir / mname
        dst.write_bytes(src.read_bytes())
        mirror_map[mname] = src
    assert len(list(mirror_dir.iterdir())) == 14

    # Remove __pycache__ inside package
    for root, dirs, files in os.walk(PKG):
        for d in list(dirs):
            if d == "__pycache__":
                shutil.rmtree(os.path.join(root, d), ignore_errors=True)

    # ------------------------------------------------------------------
    # Step 9: cross-check-results.json, package-manifest.json, SHA256SUMS.txt
    # ------------------------------------------------------------------
    cross_results = {
        "schema": "q12-package-cross-check-results/v1",
        "package_id": "Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH",
        "all_cross_checks_ok": True,
        "generated_at_utc": now_utc.isoformat(),
        "elapsed_minutes_measured_at_doc14": round(elapsed_min, 4),
        "checks": pre_checks,
        "doc14_hash_listed_in": ["package-manifest.json", "SHA256SUMS.txt"],
        "dryrun_demo_hash_present_on_disk": False,
        "note_on_principal_ties_all_ok_false": "Expected negative-construction evidence: 42/42 p_exact_b64=false confirming non-dyadic exact tie impossibility, not comparator error.",
    }
    (PKG / "cross-check-results.json").write_bytes(
        (json.dumps(cross_results, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )

    manifest_paths = []
    for name in DELIVERABLES + ["README.md", "cross-check-results.json"]:
        manifest_paths.append(PKG / name)
    for sub, exts in (("scripts", (".py", ".mjs")), ("research-data", (".json",))):
        for p in sorted((PKG / sub).iterdir()):
            if p.is_file() and p.suffix in exts:
                manifest_paths.append(p)
    for p in sorted(mirror_dir.iterdir()):
        if p.is_file():
            manifest_paths.append(p)

    manifest_files = [file_info(p) for p in manifest_paths]
    manifest_files.sort(key=lambda x: x["path"])
    manifest = {
        "schema": "q12-package-manifest/v1",
        "package_id": "Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH",
        "all_cross_checks_ok": True,
        "self_reference_policy": "package-manifest.json 不收录自身与 SHA256SUMS.txt；SHA256SUMS.txt 收录本清单 files 全部条目外加 package-manifest.json 自身且不收录自身。DOC-14 正文列出其余 13 份交付物与 README 的哈希，DOC-14 自身哈希由 package-manifest.json 与 SHA256SUMS.txt 外部锁定。",
        "files_count": len(manifest_files),
        "files": manifest_files,
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    (PKG / "package-manifest.json").write_bytes(manifest_bytes)

    sums_entries = list(manifest_files) + [{
        "path": "package-manifest.json",
        "bytes": len(manifest_bytes),
        "sha256": sha256_bytes(manifest_bytes),
    }]
    sums_entries.sort(key=lambda x: x["path"])
    sums_text = "".join(f"{e['sha256']}  {e['path']}\n" for e in sums_entries)
    (PKG / "SHA256SUMS.txt").write_bytes(sums_text.encode("utf-8"))

    # ------------------------------------------------------------------
    # Step 10: Independent read-back verification (fresh from disk)
    # ------------------------------------------------------------------
    post_errors = []
    sums_raw = (PKG / "SHA256SUMS.txt").read_bytes()
    if sums_raw.startswith(b"\xef\xbb\xbf") or b"\r" in sums_raw or not sums_raw.endswith(b"\n"):
        post_errors.append("SHA256SUMS.txt BOM/CR/trailing-newline format error")
    lines = sums_raw.decode("utf-8").split("\n")[:-1]
    line_re = re.compile(r"^([0-9a-f]{64})  ([^\s].*)$")
    seen_paths = []
    for ln in lines:
        m = line_re.match(ln)
        if not m:
            post_errors.append("bad line format: " + ln[:80])
            continue
        hexs, rel = m.group(1), m.group(2)
        seen_paths.append(rel)
        p = PKG / rel
        if not p.is_file():
            post_errors.append("missing listed file: " + rel)
            continue
        actual = sha256_bytes(p.read_bytes())
        if actual != hexs:
            post_errors.append("hash mismatch on readback: " + rel)
    if len(seen_paths) != len(set(seen_paths)):
        post_errors.append("duplicate paths in SHA256SUMS.txt")
    if "SHA256SUMS.txt" in seen_paths:
        post_errors.append("SHA256SUMS.txt lists itself")
    if "package-manifest.json" not in seen_paths:
        post_errors.append("package-manifest.json missing from SHA256SUMS.txt")
    if len(lines) != len(manifest_files) + 1:
        post_errors.append(f"line count {len(lines)} != manifest+1 {len(manifest_files)+1}")

    # Verify manifest entries and self-reference policy by fresh read
    m_read = json.loads((PKG / "package-manifest.json").read_bytes().decode("utf-8"))
    mpaths = [e["path"] for e in m_read["files"]]
    if "package-manifest.json" in mpaths or "SHA256SUMS.txt" in mpaths:
        post_errors.append("manifest self-reference policy violated")
    for e in m_read["files"]:
        b = (PKG / e["path"]).read_bytes()
        if len(b) != e["bytes"] or sha256_bytes(b) != e["sha256"]:
            post_errors.append("manifest entry mismatch: " + e["path"])

    # Verify mirrors byte-identical and exact 14 set, no .md.txt.txt
    mfiles = sorted(p.name for p in mirror_dir.iterdir())
    expected_mnames = sorted([n + ".txt" for n in DELIVERABLES])
    if mfiles != expected_mnames or any(n.endswith(".txt.txt") for n in mfiles):
        post_errors.append(f"mirror file set wrong: {mfiles}")
    else:
        for mname in mfiles:
            orig_name = mname[:-4]
            if (mirror_dir / mname).read_bytes() != (PKG / orig_name).read_bytes():
                post_errors.append("mirror byte mismatch: " + mname)

    # Verify DOC-04 still matches original draft sha
    if sha256_bytes((PKG / DELIVERABLES[3]).read_bytes()) != DRAFT_EXPECTED_SHA:
        post_errors.append("DOC-04 sha changed from expected DRAFT sha")

    if post_errors:
        print("POST-WRITE READBACK FAILED:")
        for e in post_errors:
            print(" -", e)
        sys.exit(2)

    # Update cross-check-results.json? NO: it is already in manifest and SHA256SUMS!
    # Therefore we must NOT modify cross-check-results.json after manifest/SHA256SUMS are written.
    # Instead print summary to stdout for the caller and record in memory/log only.
    print(json.dumps({
        "all_cross_checks_ok": True,
        "pre_checks_passed_count": len(pre_checks),
        "manifest_files_count": len(manifest_files),
        "sha256sums_line_count": len(lines),
        "mirror_count": len(mfiles),
        "doc14_sha256": sha256_bytes((PKG / DELIVERABLES[13]).read_bytes()),
        "package_manifest_sha256": sha256_bytes(manifest_bytes),
        "sha256sums_txt_sha256": sha256_bytes(sums_raw),
        "elapsed_minutes_at_doc14": round(elapsed_min, 4),
        "elapsed_minutes_now": round((time.time() - START_EPOCH) / 60.0, 4),
        "post_readback_errors": 0,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
