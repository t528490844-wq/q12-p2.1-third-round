# -*- coding: utf-8 -*-
"""Independent verifier for semantic-mapping.json / MD. Read-only on mapped evidence; writes result JSON only."""
import os, json, hashlib, re

HERE = os.path.dirname(os.path.abspath(__file__))
MAP_DIR = os.path.dirname(HERE)
T3 = os.path.dirname(MAP_DIR)
J = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(T3))))

data = json.load(open(os.path.join(MAP_DIR, "semantic-mapping.json"), encoding="utf-8"))
md = open(os.path.join(MAP_DIR, "数学到软件语义映射与接口规格报告.md"), encoding="utf-8").read()

EXPECTED_STAGES = ["数学定义", "算法命题", "研究实现", "软件接口规格", "软件证书", "正式测试", "生产代码位置"]
EXPECTED_REVIEWS = [
    "数学中的实数运算与实际 binary64 运算。", "精确等号与浮点比较。", "平方距离与真实距离的关系。", "根隔离和根恢复。",
    "比较器的输入输出。", "规则版本。", "网格归属。", "部件归属。", "内外分类。", "阈值和 PENDING 状态。",
    "异常输入和失败行为。", "组合部件的调用顺序。",
]
EXPECTED_F11 = ["类型", "维度", "单位", "合法输入域", "输出值", "失败状态", "精确语义", "不变量", "对应数学证明", "对应测试", "未来生产实现约束"]

FROZEN = {
    "q12/ruleVersion.js": "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4",
    "q12/regions.js": "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2",
    "q12/denseGrid.js": "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a",
    "q12/hash.js": "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657",
    "tests/q12/run_phase1_tests.mjs": "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4",
    "jarvis/ui/shapes/abstract_humanoid.js": "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092",
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


checks = []
def ck(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})

ck("stages_exact_order_7", data["chain_stages_order"] == EXPECTED_STAGES)
chains = data["mapping_chains"]
ck("chains_cover_all_groups_and_7_stages_each", len(chains) >= 10 and all(list(c["stages"].keys()) == EXPECTED_STAGES for c in chains))
ck("review_points_exact_12_order", [r["review_point"] for r in data["review_points_12"]] == EXPECTED_REVIEWS)
ck("interface_11_field_keys_exact_all", all(list(i["specification_11_fields"].keys()) == EXPECTED_F11 for i in data["interfaces"]))
ck("interface_11_fields_nonempty", all(all(len(str(i["specification_11_fields"][k]).strip()) > 5 for k in EXPECTED_F11) for i in data["interfaces"]))

refs = data["references"]
missing_refs, bad_sha = [], []
used_keys = set()
for c in chains:
    used_keys.update(c["evidence_refs"])
for r in data["review_points_12"]:
    used_keys.update(r["evidence_refs"])
for i in data["interfaces"]:
    used_keys.update(i["evidence_refs"])

for k, v in refs.items():
    p = os.path.join(J, v["path_from_jarvis_root"].replace("/", os.sep))
    if not os.path.isfile(p):
        missing_refs.append(k)
    elif sha(p) != v["sha256"]:
        bad_sha.append(k)
for uk in used_keys:
    if uk not in refs:
        missing_refs.append("UNREGISTERED:" + uk)

ck("all_evidence_refs_exist", len(missing_refs) == 0, str(missing_refs))
ck("all_evidence_refs_sha256_match", len(bad_sha) == 0, str(bad_sha))

prod_ok = all(sha(os.path.join(J, k)) == v for k, v in FROZEN.items())
ck("production_and_runner_frozen_sha_unchanged", prod_ok)
ck("production_source_does_not_export_partExactSdf_yet", "function partExactSdf" not in open(os.path.join(J, "q12/regions.js"), encoding="utf-8").read())

# MD consistency
ck("md_contains_all_interface_ids", all(("### " + i["interface_id"]) in md for i in data["interfaces"]))
ck("md_contains_all_chain_ids", all(("### " + c["chain_id"]) in md for c in chains))
md_table_rows = [l for l in md.splitlines() if l.startswith("| IF-")]
ck("md_interface_section_has_11_field_tables", md.count("| **对应测试** |") == len(data["interfaces"]))
ck("summary_counts_recomputable", data["summary"]["interfaces_total"] == len(data["interfaces"]) and data["summary"]["review_points_count"] == 12 and data["summary"]["mapping_chains_count"] == len(chains))
# Explicit signature checks
part_sdf_if = next(i for i in data["interfaces"] if i["name"].startswith("partExactSdf"))
cmp_if = next(i for i in data["interfaces"] if i["name"].startswith("compareBoundaryDistanceToDelta"))
e3_if = next(i for i in data["interfaces"] if i["name"].startswith("nearBoundaryMaskExactAt"))
ck("partExactSdf_is_4_param_and_9_field", "4 个参数" in part_sdf_if["specification_11_fields"]["类型"] and "additionalProperties=false" in part_sdf_if["specification_11_fields"]["输出值"])
ck("compare_is_5_param_and_int_output", "5 个 Number 参数" in cmp_if["specification_11_fields"]["类型"])
ck("nearE3_is_4_param_and_validates_rule_first", "nearBoundaryMaskExactAt(x, y, z, rule)" in e3_if["name"] and "validateRuleVersion" in e3_if["specification_11_fields"]["失败状态"])

all_ok = all(c["ok"] for c in checks)
out = {"all_ok": all_ok, "passed": sum(1 for c in checks if c["ok"]), "total": len(checks), "checks": checks}
with open(os.path.join(MAP_DIR, "semantic-mapping-verification.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps({"all_ok": all_ok, "passed": out["passed"], "total": out["total"]}))
if not all_ok:
    raise SystemExit(1)
