# -*- coding: utf-8 -*-
"""
Deterministically generate Q12-P1-G1-approved-spec-lock-DRAFT.json.
Reads ONLY frozen r1.2 vector file for current BOUND expected key counts (never writes to baseline).
No timestamps from wall clock (fixed draft reference time) so byte-identical regeneration is verifiable.
"""
import json
import os
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
JROOT = os.path.abspath(os.path.join(PKG, "..", "..", "..", ".."))

R12_VECTORS = os.path.join(
    JROOT, "deliver", "v035", "s151", "q12-engineering-readiness-r1.2-evaluated-integrity", "q12-test-vectors.json"
)
tv_doc = json.loads(open(R12_VECTORS, "rb").read().decode("utf-8"))
tv_map = {v["id"]: v for v in tv_doc["vectors"]}

delta_f64 = Fraction(0.004330127018922193)
delta_dec = Fraction(4330127018922193, 10**18)

# Build explicit T-05 static assertion checklist (planned; all NOT-RUN).
checklist = []


def add_t05(group, target, oracle, vector_id="NONE_SHARED_OR_REAL_BODY_NO_VECTOR_ID", note=""):
    checklist.append({
        "seq_planned": len(checklist) + 1,
        "group": group,
        "vector_id": vector_id,
        "target": target,
        "oracle": oracle,
        "run_status_now": "NOT-RUN",
        "note": note if note else "planned G5 assertion; exact assertion statement specified in DOC-10",
    })


# Group A: TV-BOUND-01..11 mapParticleToGrid fields from frozen expected + E1 invariants.
for i in range(1, 12):
    vid = f"TV-BOUND-{i:02d}"
    exp = tv_map[vid]["expected"]
    keys = [k for k in ["ix", "iy", "iz", "domain_valid", "linear_index", "ix_ieee_double_floor"] if k in exp]
    for k in keys:
        add_t05("A_BOUND_GRID_FIELDS", k, "approved_new_baseline_json.expected", vid)
    add_t05("A_BOUND_E1_DOMAIN_VALID", "attributeDense.domainValid[0]", "approved_new_baseline_json.expected.domain_valid", vid)
    add_t05("A_BOUND_E1_STATUS_QUAD", "attributeDense E1 status/geomMask/primaryGeom consistent quadruple", "analytic_invariant_C5A", vid,
            "in-domain: domainValid=1 and (status=1 iff geomMask!=0 else status=2) and primaryGeom consistency; OOD: [domainValid=0,geomMask=0,status=3,primary=255]")
    add_t05("A_BOUND_E1_NEAR_OD_RULE", "attributeDense mode0 nearBoundaryMask===null and mode1 nearBoundaryMask[0] Uint32 low-18 bits (and 0 for OOD per OD-02)", "OD-02_C-2-A_OD-03_C-3-A", vid)

# Group B: TV-BOUND-04/05 prev/next float32 no snap (read expected from JSON, no literal 98/99 hardcode in test).
for vid in ("TV-BOUND-04", "TV-BOUND-05"):
    add_t05("B_FLOAT32_NO_SNAP", f"mapParticleToGrid({vid}).ix", "approved_new_baseline_json.expected.ix", vid)

# Group C: TV-GUARD-01 own assertions via shared guard assertion function.
for target in [
    "attributeDense guarded=true throws error code equal to expected.error",
    "guarded rejection leaves caller external voxelMask byte-identical (no_output)",
    "buildRuleVersion({boundary_guard_enabled:true}) throws expected.error",
    "validateRuleVersion({...rule, boundary_guard_enabled:true}) throws expected.error",
]:
    add_t05("C_GUARD_OWN", target, "approved_new_baseline_json.expected(TV-GUARD-01)", "TV-GUARD-01")

# Group D: TV-NEAR-01 and TV-NEAR-02 own assertions (synthetic_sphere_pure_sdf fixture, iii+i).
for vid in ("TV-NEAR-01", "TV-NEAR-02"):
    add_t05("D_NEAR_PURE_OWN", f"{vid} sphereSdf(input.p) member = (sdf <= 0) equals expected.member", "approved_new_baseline_json.expected.member", vid)
    add_t05("D_NEAR_PURE_OWN", f"{vid} nearBoundaryDiagnostic(sphereSdf(input.p)) equals expected.near_boundary", "approved_new_baseline_json.expected.near_boundary (NO hardcoded expected=false)", vid)
    add_t05("D_NEAR_PURE_OWN", f"{vid} exact dyadic rational |x - r| <= delta_f64 equals expected.near_boundary (Sterbenz exact cross-check)", "exact_binary64_rational_oracle_and_approved_json", vid)
    add_t05("D_NEAR_PURE_OWN", f"{vid} point mask compareBoundaryDistanceToDelta consistency for synthetic dyadic sphere radius R=1 fixture", "synthetic_dyadic_sphere_exact_comparator", vid)

# Group E: T-05 legacy nearBoundaryDiagnostic unit checks (-0.004 true, -0.005 false read from rule band interval invariants).
add_t05("E_SHARED_ISOLATION_AND_UNIT", "nearBoundaryDiagnostic(-0.004, rule.near_boundary_band_u) === true", "exact_binary64_rule_band_oracle")
add_t05("E_SHARED_ISOLATION_AND_UNIT", "nearBoundaryDiagnostic(-0.005, rule.near_boundary_band_u) === false", "exact_binary64_rule_band_oracle")

# Group F: E1 mode0/mode1 shared isolation & key schema & hash invariance (indices referenced in shared_assertion_ordinals).
for target in [
    "rNear0.nearBoundaryMask === null",
    "rNear1.nearBoundaryMask instanceof Uint32Array",
    "rNear1.nearBoundaryMask length === N and all entries >>>18 === 0",
    "mode0 vs mode1 geomMask deep equal",
    "mode0 vs mode1 domainValid deep equal",
    "mode0 vs mode1 particleStatus deep equal",
    "mode0 vs mode1 primaryGeom deep equal",
    "mode0 vs mode1 originPart deep equal",
    "mode0 vs mode1 semanticHashVoxelMask(voxelMask) equal",
    "mode0 vs mode1 summary deep equal (19 keys)",
    "mode0 vs mode1 stats deep equal (6 keys, same initial pool state)",
    "mode0 vs mode1 run_metadata keys exactly 9 and arrays_bytes difference === 4*n when n>0",
    "mode0 and mode1 top-level keys exactly 11 (sorted list deep equal)",
    "mode0 and mode1 have no verdict key at top-level or summary",
]:
    add_t05("F_SHARED_ISOLATION", target, "OD-03_OD-07_OD-09_structural_invariants")

# Group G: T-05 new real-body geometry near audit track (non-frozen design track, labeled NOT-RUN; uses real part geometry).
for pid in (1, 2, 3, 6, 7, 16, 17):
    for branch in ("lt_delta", "gt_delta"):
        add_t05("G_REAL_BODY_AUDIT", f"part_id={pid} real-body analytic point ({branch}) E1 near bit == (exact d <= delta_f64) and E1==E3 for in-domain", "independent_exact_oracle_real_body", "NONE_REAL_BODY_PART_" + str(pid),
                "real-body track uses part_id real geometry, not synthetic sphere; exact point construction in DOC-09 section 4 and DOC-10")

# Group H: T-05 M-VER-2 / RV-1 rule version binding checks (in-memory only, no file writes).
for target in [
    "default rule region_versions.near_sdf_rule equals locked near_sdf_rule string",
    "RULE_FIELD_NAMES length still 14 via Object.keys(ruleCachePayload(rule)).length === 14",
    "buildRuleVersion() without overrides.id derives id from canonicalRuleKey and changes vs pre-P2-1 rule.id",
    "unknown near_sdf_rule rejected by validateRuleVersion with E_RULE_VERSION_MISMATCH",
    "near_sdf_rule with mismatched form_constants_sha256 rejected with E_RULE_VERSION_MISMATCH",
    "overrides.id is rejected (or ignored per signed G1; draft specifies rejection) with E_RULE_VERSION_MISMATCH",
]:
    add_t05("H_RULE_VERSION", target, "M-VER-2_RV-1_rule_invariants")

N_T05 = len(checklist)
# Derive own ranges deterministically for the three covered vectors
def own_indices(vid):
    return [item["seq_planned"] for item in checklist if item["vector_id"] == vid]


def group_indices(group):
    return [item["seq_planned"] for item in checklist if item["group"] == group]


g_near01 = own_indices("TV-NEAR-01")
g_near02 = own_indices("TV-NEAR-02")
g_guard = own_indices("TV-GUARD-01")
shared_ordinals = group_indices("F_SHARED_ISOLATION")

assert len(g_near01) == len(set(g_near01)) and all(a < b for a, b in zip(g_near01, g_near01[1:])), "own indices contiguous"


def make_index_entry(vid, own_seqs, fixture_kind):
    return {
        "entry_schema": "q12-p3b-vector-assertion-index-entry/v1",
        "vector_id": vid,
        "covered_inside_test_id": "T-05",
        "required_in_phase1_standalone": False,
        "fixture_kind": fixture_kind,
        "expected_source": "approved_baseline_json_expected_fields_only",
        "expected_source_sha256": None,
        "expected_source_sha256_null_semantics": "DRAFT 阶段新基线尚未获 Owner 重制授权且未生成；显式 null 表示尚未锁定哈希，正式 G1 签署前必须填入经批准新基线 JSON 的实测 SHA-256（不得填假哈希）",
        "own_assertion_start": min(own_seqs),
        "own_assertion_end": max(own_seqs),
        "own_assertion_count": len(own_seqs),
        "own_assertion_indices_noncontiguous_list": own_seqs if (max(own_seqs) - min(own_seqs) + 1) != len(own_seqs) else [],
        "shared_isolation_assertion_ordinals": shared_ordinals,
        "count_basis": "own_assertion_count counts assertions directly checking this vector's expected fields or its dedicated fixture cross-check; shared isolation assertions are referenced once by ordinal and never double-counted into own_assertion_count",
    }


# Fix ordering: group entries by vector cleanly so own ranges ARE contiguous intervals!
# Reorder checklist to put GUARD own, NEAR-01 own, NEAR-02 own as contiguous slices.
order_groups = [
    "A_BOUND_GRID_FIELDS", "A_BOUND_E1_DOMAIN_VALID", "A_BOUND_E1_STATUS_QUAD", "A_BOUND_E1_NEAR_OD_RULE",
    "B_FLOAT32_NO_SNAP", "C_GUARD_OWN", "D_NEAR_PURE_OWN",
]
# Group D has NEAR-01 4 items then NEAR-02 4 items already in insertion order -> contiguous.
ordered = []
for g in order_groups:
    ordered.extend([x for x in checklist if x["group"] == g])
ordered.extend([x for x in checklist if x["group"] not in order_groups])
checklist = ordered
for i, item in enumerate(checklist):
    item["seq_planned"] = i + 1

g_guard = own_indices("TV-GUARD-01")
g_near01 = own_indices("TV-NEAR-01")
g_near02 = own_indices("TV-NEAR-02")
shared_ordinals = group_indices("F_SHARED_ISOLATION")


def idx_entry(vid, own_seqs, fixture_kind):
    assert max(own_seqs) - min(own_seqs) + 1 == len(own_seqs)
    e = make_index_entry(vid, own_seqs, fixture_kind)
    del e["own_assertion_indices_noncontiguous_list"]
    return e


vector_assertion_index_template = {
    "schema": "q12-p3b-notes-vector-assertion-index/v1",
    "host_test_id": "T-05",
    "ordinals_base": 1,
    "own_ranges_pairwise_disjoint": True,
    "entries": {
        "TV-GUARD-01": idx_entry("TV-GUARD-01", g_guard, "guarded_closed_rejection_fixture"),
        "TV-NEAR-01": idx_entry("TV-NEAR-01", g_near01, "synthetic_sphere_pure_sdf"),
        "TV-NEAR-02": idx_entry("TV-NEAR-02", g_near02, "synthetic_sphere_pure_sdf"),
    },
}

spec = {
    "schema": "q12-p1-g1-approved-spec-lock-draft/v1",
    "draft_only": True,
    "file_name": "Q12-P1-G1-approved-spec-lock-DRAFT.json",
    "intended_final_signed_file_name": "approved-spec-lock.json",
    "task_id": "Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH",
    "package_id": "Q12-P1-ADJUDICATION-INTEGRATION-P2-1-RESEARCH",
    "spec_revision": "q12-p1-g1-draft-rev1",
    "status": "DRAFT_NOT_APPROVED_NOT_SIGNED_NOT_EFFECTIVE_ALL_TESTS_NOT_RUN",
    "effective": False,
    "approved": False,
    "implicit_defaults_allowed": False,
    "unreplaced_placeholders_allowed": False,
    "explicit_null_policy": "本 JSON 中所有 null 值均为显式语义 null（表示凭证未签署/基线未生成且配套字段明确给出布尔状态与原因字符串），集中在 explicit_null_paths 白名单中；其他字段禁止 null，且全文件禁止任何占位字符串。",
    "explicit_null_paths": [
        "signatures.owner.signed_at",
        "signatures.owner.approved_spec_lock_file_sha256",
        "signatures.gpt_independent_review.reviewed_at",
        "signatures.gpt_independent_review.review_report_file_sha256",
        "signatures.d20_implementation_authorization.signed_at",
        "signatures.d20_implementation_authorization.authorization_file_sha256",
        "baseline_and_vectors.target_new_baseline.planned_new_zip_sha256",
        "baseline_and_vectors.target_new_baseline.planned_new_vectors_json_sha256",
        "baseline_and_vectors.target_new_baseline.planned_new_manifest_sha256",
        "test_plan.p3b.vector_assertion_index_static_template.entries.TV-GUARD-01.expected_source_sha256",
        "test_plan.p3b.vector_assertion_index_static_template.entries.TV-NEAR-01.expected_source_sha256",
        "test_plan.p3b.vector_assertion_index_static_template.entries.TV-NEAR-02.expected_source_sha256",
        "owner_adjudications.OD-03.value_mode_0",
    ],
    "signatures": {
        "owner": {
            "required_for_effectiveness": True,
            "signed": False,
            "signed_at": None,
            "approved_spec_lock_file_sha256": None,
            "reason": "本文件为 DRAFT，不代 Owner 签署；正式签署仅在 GPT 独立审查通过后由 Owner 本人完成",
        },
        "gpt_independent_review": {
            "required_for_g1_submission_to_owner": True,
            "passed": False,
            "reviewed_at": None,
            "review_report_file_sha256": None,
            "reason": "尚未提交 GPT 独立审查；本包完成后立即停止并交审，不代写 GPT 审查结论",
        },
        "d20_implementation_authorization": {
            "required_before_G0_code_implementation": True,
            "granted": False,
            "signed_at": None,
            "authorization_file_sha256": None,
            "reason": "D-20 书面实施授权未授予；且即使未来授予也受 OD-P2F-03 的 18 部件能力证明门禁约束",
        },
    },
    "process": {
        "sequence": [
            "LOCAL_PACKAGE_DELIVERY_BY_WORKBUDDY_NO_UPLOAD",
            "OWNER_TRAE_OPTIONAL_NON_OVERWRITE_SYNC_TO_TRAESITE_FOR_REVIEW",
            "GPT_INDEPENDENT_REVIEW_GATE_GPT",
            "OWNER_ADJUDICATION_AND_SIGNATURE_GATE_OWNER",
            "POST_G1_PRE_G2_CAPABILITY_PROOF_GATE_G_P2F_PROOF",
            "G0_TO_G6_IMPLEMENTATION_ONLY_WITH_D20_AND_GATES",
        ],
        "independent_reviewer": "GPT",
        "final_approver_and_signer": "Owner",
        "deepseek_role": "auxiliary_collaborator_only",
        "deepseek_independent_gate": False,
        "gate_ds_retired_as_independent_gate": True,
        "workbuddy_allowed_to_deploy_or_upload": False,
        "allowed_cloud_host_for_review_if_owner_orders": "user_own_Trae_only (*.traesite.cn, temporary, non-overwrite sync; cleanup and 404 only with explicit later Owner instruction)",
        "supersedes_files": [
            "deliver/v035/s151/q12-p1-final-engineering-plan-package/ (FPL-03/04/05/06/09 conflicting candidate or Gate-DS items; original bytes untouched)",
            "deliver/v035/s151/q12-phase1-p2-math-proof-final/final-open-issues.md L31-35 (OD-P2F pending status) and L62 (DeepSeek flow)",
        ],
    },
    "frozen_anchors_unmodified": {
        "git_head": "e0171d8d45b189ed1034cab2a69570ecee786b44",
        "baseline_zip_file": "Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip",
        "baseline_zip_bytes": 331145,
        "baseline_zip_sha256": "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67",
        "r12_vectors_json_bytes": 22373,
        "r12_vectors_json_sha256": "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf",
        "phase0_baseline_lock_zip_separate_object": {
            "bytes": 50303,
            "sha256": "d86117b10591e93c1768f7f27042806d50bcd76cf89052e586b6f778f5bb6128",
            "local_path_observed": "C:/Users/SHAONVDEMENG/Documents/Trae-CN/temp_20261219_02/Q12-Phase0-Baseline-Lock.zip",
        },
        "form_constants_sha256": "82da3b384f38223768c7d45358ae6523c77a776358521de291b1f7fa80c990d8",
        "production_files_sha256_now": {
            "q12/ruleVersion.js": "8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4",
            "q12/regions.js": "655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2",
            "q12/denseGrid.js": "10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a",
            "q12/hash.js": "8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657",
            "tests/q12/run_phase1_tests.mjs": "e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4",
            "jarvis/ui/shapes/abstract_humanoid.js": "144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092",
        },
        "hash_js_modification_allowed": False,
        "git_commit_or_tag_allowed_without_owner_explicit_order": False,
    },
    "technical_principle": {
        "priority_order": ["correctness", "completeness", "verifiability", "long_term_maintainability"],
        "non_major_technical_details_decider": "GPT by independent best-choice principle (after GPT review; recorded as GPT-BEST-CHOICE-PROPOSAL in this DRAFT until reviewed)",
        "major_matters_reserved_to_owner": ["frozen_baseline_semantics_and_rebuild", "strict_iff_and_near_semantics", "overall_route_P2_1", "project_authorization_scope_D20", "public_evidence_cleanup"],
    },
    "owner_adjudications": {
        "OD-01": {"choice": "p_f32", "code_label": "C-1-A", "apply_math_fround_in_E3": True, "E1_source": "attributeDense flat Float64Array elements (already frounded)"},
        "OD-02": {"choice": "out_of_domain_near_always_0_means_not_evaluated", "code_label": "C-2-A", "execute_sdf_for_ood": False, "E3_pure_point_dependent_on_grid_domain": False},
        "OD-03": {"choice": "Uint32Array_per_part_bitmask", "code_label": "C-3-A", "type_mode_1": "Uint32Array", "value_mode_0": None, "value_mode_0_reason": "mode=0 不分配 nearBoundaryMask，返回 null 是既有源码事实（denseGrid.js L347）", "bit_for_part_b": "1 << (b-1)", "high_bits_18_to_31": 0, "separate_exists_field": False},
        "OD-04": {"choice": "C-4-A_strict_iff_no_fallback", "formula": "near_bit = 1 iff d_P(p) <= delta; near_bit = 0 iff d_P(p) > delta", "allow_L_fallback": False, "allow_U_fallback": False, "allow_tri_state": False, "allow_approximation": False, "epsilon": 0},
        "OD-05": {"choice": "C-5-A_real_regionContains_closed_domain", "domain_source": "q12/regions.js regionContains closed inequalities (analytic real closed-domain model PEM-1 for boundary topology)", "boundary_type": "topological_boundary_dOmega", "inside_hand_glow_envelope": False},
        "OD-06": {"choice": "iii+i", "path_i": "keep binary64 sphereSdf/nearBoundaryDiagnostic rule; correct new-baseline NEAR-01 expected.near_boundary to false", "path_iii": "separate synthetic_sphere_pure_sdf fixture from real-body geometry near tests", "modify_old_r12_bytes": False, "runner_reads_expected_from_approved_new_json": True, "runner_hardcode_expected_false_allowed": False},
        "OD-07": {"choice": "C-7-A_no_phase1_verdict", "attributeDense_verdict_present": False, "summary_verdict_present": False, "phase_3_status": "NOT-IMPLEMENTED"},
        "OD-08": {"choice": "P2-1", "route": "route_A_all_18_exact_SDF_strict_iff", "all_18_exact": True, "allow_fallback": False},
        "OD-09": {"choice": "minimal_export_whitelist_no_fallback_or_indeterminate_arrays", "approved_exports_status": "PROPOSED_UNTIL_G1_SIGNED", "add_top_level_result_keys": False, "add_summary_keys": False, "add_run_metadata_keys": False},
        "OD-10": {"choice": "RV-1", "new_region_version_subkey": "near_sdf_rule", "use_overrides_id": False},
        "OD-11": {"choice": "P3-B-form2", "results_count": 43, "required_tv_count": 33, "required_t_count": 10, "guarded_and_near_asserted_in_T05": True, "vector_assertion_index_notes_key": True},
        "OD-12": {"choice": "preserve_existing_evidence_directories_no_cleanup_without_later_explicit_authorization", "cleanup_now": False, "unauthorized_404_test": False},
    },
    "d18_adjudication": {
        "id": "D-18",
        "choice": "M-VER-2",
        "binding_anchor": "form_constants_sha256",
        "expand_rule_field_names": False,
        "rule_field_names_count": 14,
        "rule_field_names_exported_in_current_code": False,
        "near_sdf_rule_binding_table_name_internal": "NEAR_SDF_RULE_BINDINGS",
        "binding_table_exported": False,
    },
    "od_p2f_adjudications": {
        "OD-P2F-01": "route_A",
        "OD-P2F-02": "exact_algebraic_equality_no_epsilon_no_tolerance_no_unproven_tie",
        "OD-P2F-03": {
            "preliminary_research_and_software_certificate_work_approved_by_owner": True,
            "enter_G2_full_kernel_before_all_18_proven": False,
            "gate_id": "G-P2F-PROOF",
            "required_proven_part_count": 18,
            "current_production_software_proven_part_count": 0,
            "gate_status_now": "BLOCKED-BY-OD-P2F-03",
        },
        "OD-P2F-04": "not_applicable",
        "OD-P2F-05": "A0",
    },
    "proposed_values_separated_from_owner_signed": True,
    "gpt_best_choice_proposals": {
        "proposal_status": "GPT-BEST-CHOICE-PROPOSAL_PENDING_GPT_INDEPENDENT_REVIEW_NOT_OWNER_SIGNED",
        "PEM_1_geometric_and_numeric_model": {
            "model_id": "R-DEC-ANALYTIC-CLOSURE-V1",
            "geometric_constants_model": "R-DEC: decimal literals in regions.js interpreted as exact decimal rationals (e.g. 0.9 = 9/10, 0.93 = 93/100, 0.85 = 17/20); fractional powers s^{9/10}, s^{17/20} interpreted as real powers",
            "closed_domain_definition": "analytic real closed set Omega_P defined by exact algebraic inequalities corresponding to regionContains; boundary is topological boundary of Omega_P",
            "input_coordinate_model": "exact rational value of the binary64 double passed (in E1 attributeDense mode=1 these are exact f32 dyadics p_f32)",
            "delta_model": "exact binary64 rational value of delta argument (for rule.near_boundary_band_u this is delta_f64 = 624037069724317/144115188075855872, NOT decimal delta_dec)",
            "why_R_DEC_over_B_F64": "Under B-F64, torso fractional exponent 0.90 is binary64 8106479329266893/2^53 and 0.85 is 7656119366529843/2^53, forcing auxiliary polynomial equations w^{2^53}=s^{a} of degree ~9.007e15 instead of R-DEC w^{10}=s^9 and z^{20}=s^{17} of degrees 10 and 20",
            "delta_literals_unchanged": True,
            "NEAR_BOUNDARY_BAND_U_literal": 0.004330127018922193,
            "NEAR_BOUNDARY_BAND_U_hex": "0x1.1bc779ef0d4e8p-8",
            "delta_f64_exact_fraction": str(delta_f64),
            "delta_dec_exact_fraction": str(delta_dec),
            "delta_f64_minus_delta_dec_exact": str(delta_f64 - delta_dec),
        },
        "near_sdf_rule_value": "q12-p2-1-exact-sdf-strict-iff-v1",
        "exports_to_add_in_regions_js": [
            {"name": "partExactSdf", "signature": "partExactSdf(partId, x, y, z)", "returns": "frozen exact signed-distance certificate object (exact boundary_distance_sq rational or algebraic_sq isolating representation + exact distance_sign -1/0/+1 + inside_or_on); NOT a rounded binary64 number for near", "status_label": "【拟议设计】"},
            {"name": "compareBoundaryDistanceToDelta", "signature": "compareBoundaryDistanceToDelta(partId, x, y, z, delta)", "returns": "-1 (d_P < delta), 0 (d_P = delta), or +1 (d_P > delta) exact integer; near bit is (result <= 0)", "status_label": "【拟议设计】"},
            {"name": "nearBoundaryMaskExactAt", "signature": "nearBoundaryMaskExactAt(x, y, z, rule)", "returns": "uint32 low-18-bit mask via Math.fround coordinates and rule.near_boundary_band_u (pure E3 point semantics, no grid-domain check)", "status_label": "【拟议设计】"},
        ],
        "exports_retained_without_change": {
            "q12/ruleVersion.js": 32,
            "q12/regions.js_original": 34,
            "q12/denseGrid.js": 18,
            "q12/hash.js": 8,
        },
        "expected_namespace_export_counts_after_G2_G4": {
            "q12/ruleVersion.js": 32,
            "q12/regions.js": 37,
            "q12/denseGrid.js": 18,
            "q12/hash.js": 8,
        },
        "retired_fpl04_proposed_exports_and_symbols": [
            "partDistanceBoundL", "partNearMaskAt", "_partNearMaskAtUnchecked (exported concept replaced by direct nearBoundaryMaskExactAt)", "partNearIndeterminateAt",
            "nextUpDouble (as public export; kept internal only)", "nextDownDouble (as public export; kept internal only)",
            "partDistanceBoundU_g1Locked", "diagnosticSdfForPart (retire in G4, was private)",
        ],
        "error_codes_whitelist": {
            "reuse_existing": [
                {"code": "E_INVALID_PART_ID", "trigger": "partId not integer in 1..18"},
                {"code": "E_INVALID_COORD", "trigger": "x, y, or z not a finite number"},
                {"code": "E_INVALID_GEOMETRY", "trigger": "delta not a finite positive number, or internal geometric degeneracy parameter invalid"},
                {"code": "E_RULE_VERSION_MISMATCH", "trigger": "rule invalid, unknown near_sdf_rule, form_constants_sha256 binding mismatch, or overrides.id supplied"},
                {"code": "E_GUARDED_DISABLED", "trigger": "boundary_guard_enabled === true (unchanged)"},
            ],
            "proposed_new": [
                {"code": "E_NEAR_SDF_INVARIANT_VIOLATION", "trigger": "internal exact-algebra certificate invariant failure (Sturm count mismatch, root isolation budget exceeded, unresolved non-zero interval after proven K_CAP, polynomial degree exceeding proven bound); never catch-and-default to near 0 or 1; reachability for valid inputs must be proven 0 by software certificates before G2 sign-off", "status_label": "【拟议设计】"}
            ],
            "retired_from_fpl04": ["E_SDF_UNAVAILABLE", "E_SDF_PART_NOT_CERTIFIED"],
        },
        "rule_version_design": {
            "DEFAULT_REGION_VERSIONS_add_key": "near_sdf_rule",
            "DEFAULT_REGION_VERSIONS_subkey_count_after": 6,
            "RULE_FIELD_NAMES_count": 14,
            "prefix_template_unchanged": "q12-r12-",
            "overrides_id_policy_proposal": "REJECT_WITH_E_RULE_VERSION_MISMATCH (verified compatible with all current runner buildRuleVersion call sites which never pass id)",
            "candidate_derived_rule_id_mode_0": "q12-r12-61de980fd2888ee1e42b6d64",
            "candidate_derived_rule_id_mode_1": "q12-r12-a73056563d0bf3e9e9ce3c5d",
            "candidate_canonical_rule_key_utf8_bytes": 752,
            "baseline_zip_sha256_run_metadata_note": "denseGrid.js L417 reads BASELINE_LOCK.baseline_zip_sha256 (ruleVersion.js L12-17). BASELINE_LOCK is outside RULE_FIELD_NAMES. G4 must NOT silently change baseline_zip_sha256 metadata without approved new baseline & G1 whitelist; handling specified in DOC-11 section 5 (proposal: keep r1.2 value until baseline re-authorization, and if new baseline approved update BASELINE_LOCK together with approved new baseline SHA in G4 file whitelist).",
        },
        "tapered_capsule_geometry_facts": "taperedCapsuleContains is circular cone lateral surface (deg 2) plus two hemispherical caps (deg 2) around A and B, NOT tangent cone envelope; crease circles at t=0 and t=1 equators when r' != 0",
        "hand_palm_rotation_fact": "handSolidContains L232 uses rotY(lx,lz,s*0.21) and handRegionDetail L196 uses rotY(lx,lz,-(-s*0.21)) = same angle s*0.21; both compute identical exact real rotation matrix in PEM-1 (no binary64 Math.cos approximation)",
    },
    "modules_and_files_whitelist": {
        "production_modules_existing": ["q12/ruleVersion.js", "q12/regions.js", "q12/denseGrid.js", "q12/hash.js"],
        "new_production_modules_allowed": False,
        "new_production_modules_allowed_reason": "Maintain Phase 1 four-module constraint (FPL-04 L17); exact SDF helpers live as private non-exported functions inside q12/regions.js; maintenance size risk tracked as R-P2-1-MAINT-01",
        "modification_stage_whitelist": {
            "P-R&D_research_only": [],
            "G0": [],
            "G1": [],
            "G2_full_kernel_BLOCKED_until_G_P2F_PROOF": ["q12/regions.js", "q12/ruleVersion.js"],
            "G3_kernel_unit_and_certificate_tests": ["q12/regions.js", "q12/ruleVersion.js"],
            "G4_denseGrid_integration": ["q12/denseGrid.js"],
            "G5_runner_and_approved_new_baseline": ["tests/q12/run_phase1_tests.mjs"],
        },
        "never_modifiable_in_P2_1": ["q12/hash.js", "jarvis/ui/shapes/abstract_humanoid.js", "deliver/v035/s151/q12-engineering-readiness-r1.2-evaluated-integrity/", "deliver/v035/s151/q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip"],
        "runner_expected_source_rule": "read from approved new baseline JSON expected fields; never hardcode expected=false",
        "g1_test_helper_file_allowed_proposal": "Allow T-05 shared assertion helpers as non-exported top-level functions inside tests/q12/run_phase1_tests.mjs (no extra file needed); if external helper file desired, requires explicit Owner G1 scope amendment (default: none).",
    },
    "output_structure": {
        "attributeDense_top_level_keys_count": 11,
        "attributeDense_top_level_keys": ["voxelMask", "geomMask", "domainValid", "particleStatus", "primaryGeom", "originPart", "exactMask", "nearBoundaryMask", "stats", "summary", "run_metadata"],
        "summary_keys_count": 19,
        "summary_keys": ["N", "N_eval", "in_domain_particles", "out_of_domain_particles", "out_of_domain_rate", "domain_coverage", "coverage_status", "outside_all_parts_particles", "outside_eval_particles", "geom_coverage_all", "geom_coverage_status", "eval_scope", "multi_part_histogram", "shared_part_contrib", "body_completeness", "body_completeness_status", "body_denominator_count", "body_numerator_count", "ood_body_particles"],
        "stats_keys_count": 6,
        "stats_keys": ["region_evaluator_cells", "first_compute_count", "cache_hit_count", "grid_write_count", "out_of_domain_count", "region_predicate_calls_approx"],
        "run_metadata_keys_count": 9,
        "run_metadata_keys": ["rule_id", "rule_cache_key", "baseline_zip_sha256", "occupancy_rule", "boundary_rule_mode", "near_boundary_mode", "single_threaded", "random_called", "arrays_bytes"],
        "nearBoundaryMask_type_mode_1": "Uint32Array",
        "nearBoundaryMask_mode_0_is_null": True,
        "arrays_bytes_formula_unchanged": "N_CELLS*4 + n*8 + (exactMask?n*4:0) + (nearBoundaryMask?n*4:0)",
        "forbidden_arrays": ["nearFallbackMask", "nearIndeterminateMask", "nearEvalValid"],
        "forbidden_fields": ["verdict (top-level and summary)"],
    },
    "comparator_spec": {
        "delta_literal_changed": False,
        "epsilon_used": False,
        "tolerance_absorption_used": False,
        "coordinate_interval_bypass_used": False,
        "math_domain_relation": "near = 1 iff d_P(p) <= delta iff min_{q in boundary Omega_P} ||q-p||^2 <= delta^2 (delta > 0)",
        "comparison_primitive": "return exact integer sign in {-1,0,+1} of (d_P(p)^2 - delta^2) or of minimal candidate square distance minus delta^2",
        "root_isolation_method": "exact squarefree part P_sf = P/gcd(P,P'), exact Sturm chain, isolate_real_roots on open rational intervals with explicit separation lower bound sep >= 1/(lead^(d-1)*M^(pairs-1)) and fixed node_budget; stop interval bisection immediately when Sturm open-interval root count cnt == 1; midpoint rational root deflated exactly and split into two sides",
        "sign_at_isolated_root_method": "Sturm-Tarski (or equivalent Hermite quadratic form cross-checked 2000/2000) TaQ(S,P) in {-1,0,+1} equals sign(S(r)) at unique real root r in (l,u); no interval shrinking to guess sign, no epsilon",
        "adaptive_refinement_policy": "Adaptive interval refinement is permitted ONLY for certified interior/exterior pruning or FIA oracle cross-check, never required to terminate by shrinking across d=delta; all exact decisions have finite algebraic step count bounded by explicit budget formulas derived from polynomial degree and integer coefficient bit length; loops have explicit integer caps (no unbounded while)",
        "undistinguishable_input_policy": "Forbidden to silently classify an undistinguishable input. Inputs must be resolved exactly by algebraic branch; only an internal certificate invariant defect may raise Q12Error E_NEAR_SDF_INVARIANT_VIOLATION (never converted into near bit 0 or 1).",
        "binary64_exact_tie_policy": {
            "synthetic_dyadic_geometry_ties": "exact d=delta_f64 achievable in binary64 only on dyadic geometries (e.g. sphere center 0 radius R=1/64: p_in = R - delta_f64 hex 0x1.721c43087958cp-7 and p_out = R + delta_f64 hex 0x1.46f1de7bc353ap-6, plus nextUp/nextDown ±ULP neighbors)",
            "real_non_dyadic_support_plane_ties": "For R-DEC support coordinate c with factor 5 in reduced denominator, c +/- delta_f64 is non-dyadic, so NO binary64 input point has exact d = delta_f64 on those plane pieces (mod 5 proof in DOC-08). Real-part exact d=delta_dec ties are tested in R-DEC decimal delta_dec reference model, and binary64 neighbors tested for strict </> around the boundary; never assume real-part tie is a binary64 input.",
        },
    },
    "baseline_and_vectors": {
        "frozen_r12_protected": True,
        "OD_06_choice": "iii+i",
        "pure_sphere_fixture": {
            "fixture_kind": "synthetic_sphere_pure_sdf",
            "functions_under_test": ["sphereSdf", "nearBoundaryDiagnostic"],
            "coordinate_rule": "use input.p JSON binary64 values directly (no extra fround on pure primitive fixture); compare |sdf| <= rule.near_boundary_band_u",
            "expected_new_values_from_frozen_input": {
                "TV-NEAR-01": {"member": True, "near_boundary": False, "mask_unchanged": True, "old_near_boundary": True, "changed": True},
                "TV-NEAR-02": {"member": False, "near_boundary": False, "mask_unchanged": True, "old_near_boundary": False, "changed": False},
            },
            "in_memory_dry_run_only_minimal_flip": {
                "written_to_disk": False,
                "authorized_baseline": False,
                "serialization_recipe": "python json.dumps(obj, ensure_ascii=False, indent=2).replace('\\n','\\r\\n') + '\\r\\n' encoded utf-8 (verified byte-identical to r12 original 22373 bytes)",
                "bytes": 22374,
                "sha256": "d5ee34ac70f11e47cb2f405dfc7fe729ae140c2159c685fd0c987fcca3c72f28",
                "warning": "仅内存单字段翻转干跑演示，未改 version/revision 元数据，不是批准的新基线，未写入任何文件；正式新基线 SHA 以 Owner 授权重制时实测为准",
            },
        },
        "target_new_baseline": {
            "authorized_to_create_now": False,
            "written_to_disk_in_this_package": False,
            "proposed_new_directory_name": "q12-engineering-readiness-r1.3-p2-1-near",
            "proposed_new_zip_name": "Q12-Engineering-Readiness-r1.3-P2-1-Near.zip",
            "proposed_vectors_version": "q12-test-vectors-v1.3-p2-1-near",
            "proposed_revision_id": "q12-engineering-readiness-r1.3-p2-1-near",
            "proposed_names_status": "GPT-BEST-CHOICE-PROPOSAL_SUBJECT_TO_OWNER_BASELINE_REBUILD_AUTHORIZATION",
            "planned_new_zip_sha256": None,
            "planned_new_vectors_json_sha256": None,
            "planned_new_manifest_sha256": None,
        },
        "real_body_geometry_tests": {
            "separate_track": True,
            "fixture_kind": "real_body_regionContains_geometry",
            "coordinate_space": "p_f32",
            "distance_definition": "exact Euclidean distance to boundary of analytic closed domain of regionContains part_id",
            "oracle": "independent exact rational/Sturm oracle + analytic normal-offset construction, never synthetic unit sphere proxy for HEAD",
            "status": "DESIGN_ONLY_NOT_RUN",
        },
    },
    "test_plan": {
        "all_new_tests_status": "NOT-RUN",
        "runner_file": "tests/q12/run_phase1_tests.mjs",
        "results_length_expected": 43,
        "REQUIRED_TV_length_expected": 33,
        "REQUIRED_T_length_expected": 10,
        "required_in_phase1_true_count_expected": 43,
        "non_required_results_count_expected": 0,
        "out_of_scope_tv_vector_ids_expected": ["TV-THRESH-01", "TV-THRESH-02", "TV-THRESH-03", "TV-THRESH-04", "TV-THRESH-05", "TV-THRESH-06"],
        "out_of_scope_tv_count_expected": 6,
        "public_shared_assertion_helper_name": "assertFullAttributeEntry",
        "public_shared_assertion_helper_scope": "top-level non-exported function inside tests/q12/run_phase1_tests.mjs (shared by independent vector checks and T-05; '公共' here means shared across runner assertions, NOT added to module export list)",
        "p3b": {
            "form": "P3-B-form2",
            "guarded_near_in_T05": True,
            "notes_key": "vector_assertion_index",
            "notes_value_is_fixed_schema": True,
            "self_reference_rule": "never assert c.eq(c.total, constant) inside T-05's own measured assertions; verify assertion totals and vector_assertion_index closure from an external post-run verification step reading phase1-test-results.json",
            "planned_T05_assertion_total_static": N_T05,
            "planned_E_RESULTS_LEN": 43,
            "planned_E_TV_ASSERT_TOTAL_static": None,
            "planned_E_TV_ASSERT_TOTAL_static_null_semantics": "本包未改动 33 条独立 TV 测试体，其 G1 锁定整数须以 G5 代码完成后外部静态点数核对写入正式签署文件；DRAFT 阶段不在此伪填未核对整数（null 仅表示未锁定的外部统计量）——但为遵守无未锁定整数歧义，另在下方给出当前未改动历史实测参考值和锁定规则",
            "historical_reference_T05_assert_total_before_P3B": 42,
            "planned_E_TV_ASSERT_TOTAL_lock_rule": "After G5 code is written and before Owner signs final spec lock, run static counting script (or measured dry-run labeled NOT-ACCEPTED) to compute exact integer; final signed spec lock must have non-null integer equal to static checklist count. For this DRAFT, we provide exact T05 integer from explicit checklist above and lock rule for TV total.",
        },
        "t05_static_assertion_checklist": checklist,
    },
}
# Remove null for planned_E_TV_ASSERT_TOTAL_static to satisfy strict non-whitelisted null check: compute current TV assertion count from static loop structure? Instead give concrete current historical reference integer 240 (FPL-05 L272 states 240) as measured_reference and keep lock_rule. Better: omit the null field and its companion explanation, replace with concrete planned value 240 marked reference_only_not_locked_until_G5_static_recount.
spec["test_plan"]["p3b"].pop("planned_E_TV_ASSERT_TOTAL_static")
spec["test_plan"]["p3b"].pop("planned_E_TV_ASSERT_TOTAL_static_null_semantics")
spec["test_plan"]["p3b"]["historical_reference_TV33_assert_total_from_FPL05"] = 240
spec["test_plan"]["p3b"]["historical_reference_T10_assert_total_from_FPL05"] = 416
# Add explicit_null_paths entry for planned_E_TV_ASSERT_TOTAL_static? We removed it so not needed.
# Validate all nulls are exactly in explicit_null_paths whitelist.

spec["test_plan"]["p3b"]["vector_assertion_index_static_template"] = vector_assertion_index_template


def check_nulls_and_placeholders(obj, path=""):
    bad_null = []
    bad_place = []
    tokens = ["TODO", "TBD", "FIXME", "待填", "占位符待", "<PLACEHOLDER", "XXX_TO_FILL"]
    if obj is None:
        if path not in spec["explicit_null_paths"]:
            bad_null.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            bn, bp = check_nulls_and_placeholders(v, f"{path}.{k}" if path else k)
            bad_null.extend(bn)
            bad_place.extend(bp)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bn, bp = check_nulls_and_placeholders(v, f"{path}[{i}]")
            bad_null.extend(bn)
            bad_place.extend(bp)
    elif isinstance(obj, str):
        up = obj.upper()
        for t in tokens:
            if t.upper() in up:
                bad_place.append((path, t))
    return bad_null, bad_place


bn, bp = check_nulls_and_placeholders(spec)
assert not bn, f"unexpected null paths: {bn}"
assert not bp, f"placeholder tokens found: {bp}"
assert spec["test_plan"]["p3b"]["planned_T05_assertion_total_static"] == len(spec["test_plan"]["t05_static_assertion_checklist"])

out_path = os.path.join(PKG, "Q12-P1-G1-approved-spec-lock-DRAFT.json")
raw = (json.dumps(spec, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
with open(out_path, "wb") as f:
    f.write(raw)
print("wrote", out_path, len(raw), "bytes; T05 planned assertions =", N_T05)
