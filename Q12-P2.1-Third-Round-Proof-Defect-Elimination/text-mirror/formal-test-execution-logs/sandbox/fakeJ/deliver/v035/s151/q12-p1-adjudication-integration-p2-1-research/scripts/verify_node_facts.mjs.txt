// Research-only read-only verification of Node / production module facts.
// Never writes to any project directory; writes only to research-data/node-facts-verification.json.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PKG_ROOT = path.dirname(HERE);
// PKG_ROOT is deliver/v035/s151/<pkg> -> Jarvis root is 4 levels above the package directory
const JROOT = path.resolve(PKG_ROOT, "..", "..", "..", "..");

const rv = await import(pathToFileURL(path.join(JROOT, "q12/ruleVersion.js")).href);
const rg = await import(pathToFileURL(path.join(JROOT, "q12/regions.js")).href);
const dg = await import(pathToFileURL(path.join(JROOT, "q12/denseGrid.js")).href);
const hs = await import(pathToFileURL(path.join(JROOT, "q12/hash.js")).href);

const sha256File = (rel) => {
  const b = fs.readFileSync(path.join(JROOT, rel));
  return { file: rel, bytes: b.length, sha256: crypto.createHash("sha256").update(b).digest("hex") };
};

const canon = (v) => v === null || typeof v !== "object"
  ? JSON.stringify(v)
  : Array.isArray(v)
    ? "[" + v.map(canon).join(",") + "]"
    : "{" + Object.keys(v).sort().map((k) => JSON.stringify(k) + ":" + canon(v[k])).join(",") + "}";
const sha = (s) => crypto.createHash("sha256").update(s, "utf8").digest("hex");

// RULE_FIELD_NAMES is not exported; derive 14 keys from ruleCachePayload keys (Object.keys insertion order).
const payloadKeys = Object.keys(rv.ruleCachePayload(rv.DEFAULT_RULE_VERSION));
const DEFAULT_ID = rv.DEFAULT_RULE_VERSION.id;
const NEAR_SDF_RULE = "q12-p2-1-exact-sdf-strict-iff-v1";
const derived = {};
for (const mode of [0, 1]) {
  const merged = {};
  for (const k of payloadKeys) {
    merged[k] = k === "near_boundary_mode" ? mode : rv.DEFAULT_RULE_VERSION[k];
  }
  merged.region_versions = { ...rv.DEFAULT_REGION_VERSIONS, near_sdf_rule: NEAR_SDF_RULE };
  const ck = canon(merged);
  derived[`mode_${mode}`] = {
    derived_id: "q12-r12-" + sha(ck).slice(0, 24),
    canonical_utf8_bytes: Buffer.byteLength(ck, "utf8"),
  };
}

const curMode1 = rv.buildRuleVersion({ near_boundary_mode: 1 });
const defaultRV6 = { ...rv.DEFAULT_REGION_VERSIONS, near_sdf_rule: NEAR_SDF_RULE };
const candidateMerged0 = { ...rv.DEFAULT_RULE_VERSION };
delete candidateMerged0.id;
candidateMerged0.region_versions = defaultRV6;
const candCk0 = canon(candidateMerged0);
candidateMerged0.near_boundary_mode = 1;
const candCk1 = canon(candidateMerged0);

// attributeDense key and mask verification
const probeIn = [[0.0, 0.9, 0.01], [0.2, 0.2, 0.0]];
const probeOod = [[2, 0, 0], [-0.5 - 1e-3, 0, 0], [0.5, 0, 0]]; // x=0.5 is exact half-open upper boundary -> OOD
const r0 = dg.attributeDense(probeIn, [1, 2], rv.buildRuleVersion({ near_boundary_mode: 0 }));
const r1 = dg.attributeDense(probeIn, [1, 2], rv.buildRuleVersion({ near_boundary_mode: 1 }));
const rOod1 = dg.attributeDense(probeOod, [1, 1, 1], rv.buildRuleVersion({ near_boundary_mode: 1 }));

// overrides.id behavior check (read-only in-memory call)
const withOverrideId = rv.buildRuleVersion({ id: "caller-supplied-id", near_boundary_mode: 1 });

// NEAR-01/02 sphere values
const delta = rv.NEAR_BOUNDARY_BAND_U;
const nearCases = {};
for (const [id, x] of [["TV-NEAR-01", 0.9956698729810778], ["TV-NEAR-02", 1.0043301280189223]]) {
  const sdf = rg.sphereSdf(x, 0, 0, [0, 0, 0], 1.0);
  const pf = Math.fround(x);
  const sdfF = rg.sphereSdf(pf, 0, 0, [0, 0, 0], 1.0);
  nearCases[id] = {
    p_double: x, sdf_raw: sdf, abs_sdf_raw: Math.abs(sdf), band: delta,
    raw_abs_le_band: Math.abs(sdf) <= delta,
    member: sdf <= 0,
    nearBoundaryDiagnostic_raw: rg.nearBoundaryDiagnostic(sdf),
    innerX_double: 1.0 - delta, outerX_double: 1.0 + delta,
    coord_interval_near: (x >= (1.0 - delta) && x <= (1.0 + delta)),
    p_f32: pf, sdf_at_p_f32: sdfF, near_at_p_f32: Math.abs(sdfF) <= delta,
  };
}

// Export counts: count export declarations vs total exported bindings via namespace keys
const exportsCount = {
  ruleVersion_namespace_keys: Object.keys(rv).length,
  regions_namespace_keys: Object.keys(rg).length,
  denseGrid_namespace_keys: Object.keys(dg).length,
  hash_namespace_keys: Object.keys(hs).length,
  denseGrid_has_E_SDF_part_id_18_semantic_bit: (1 << 17) >>> 0,
  part_18_mask_hex: "0x" + rv.partIdToMask(18).toString(16).padStart(8, "0"),
};

import { execFileSync } from "node:child_process";
const gitActual = {
  head: execFileSync("git", ["rev-parse", "HEAD"], { cwd: JROOT, encoding: "utf8" }).trim(),
  tracked_diff_stat: execFileSync("git", ["diff", "--stat"], { cwd: JROOT, encoding: "utf8" }),
};

const out = {
  kind: "research_node_readonly_facts_verification_not_production_test",
  timestamp_utc: new Date().toISOString(),
  runtime: { node: process.version, v8: process.versions.v8 },
  jarvis_root: JROOT,
  git: gitActual,
  file_sha256: [
    "q12/ruleVersion.js", "q12/regions.js", "q12/denseGrid.js", "q12/hash.js",
    "tests/q12/run_phase1_tests.mjs", "jarvis/ui/shapes/abstract_humanoid.js",
    "deliver/v035/s151/q12-phase0-baseline-lock/baseline/Q12-Engineering-Readiness-r1.2-Evaluated-Integrity.zip",
  ].map(sha256File),
  exports_count: exportsCount,
  rule_fields_count: payloadKeys.length,
  rule_fields: payloadKeys,
  form_constants_sha256: rv.FORM_CONSTANTS_SHA256,
  default_rule_id: DEFAULT_ID,
  current_mode1_rule_id: curMode1.id,
  near_sdf_rule_candidate: NEAR_SDF_RULE,
  derived_rule_id_candidate: derived,
  derived_crosscheck_via_canonicalRuleKey: {
    mode0: "q12-r12-" + sha(candCk0).slice(0, 24),
    mode1: "q12-r12-" + sha(candCk1).slice(0, 24),
  },
  default_region_versions_keys: Object.keys(rv.DEFAULT_REGION_VERSIONS),
  validate_rule_version_observations: {
    unknown_near_sdf_rule_accepted_by_current_code: (() => {
      try { rv.validateRuleVersion({ ...rv.DEFAULT_RULE_VERSION, region_versions: { ...rv.DEFAULT_REGION_VERSIONS, near_sdf_rule: "unknown-unbound-rule" } }); return true; } catch (e) { return { threw: e.code }; }
    })(),
    region_versions_only_type_checked_currently: true,
    rule_field_names_exported: Object.prototype.hasOwnProperty.call(rv, "RULE_FIELD_NAMES"),
    overrides_id_overrides_derived_id_currently: withOverrideId.id === "caller-supplied-id",
  },
  attribute_dense_observations: {
    top_level_keys: Object.keys(r1),
    top_level_key_count: Object.keys(r1).length,
    summary_key_count: Object.keys(r1.summary).length,
    summary_keys: Object.keys(r1.summary),
    stats_key_count: Object.keys(r1.stats).length,
    stats_keys: Object.keys(r1.stats),
    run_metadata_keys: Object.keys(r1.run_metadata),
    run_metadata_key_count: Object.keys(r1.run_metadata).length,
    mode0_nearBoundaryMask: r0.nearBoundaryMask,
    mode1_nearBoundaryMask_is_Uint32Array: r1.nearBoundaryMask instanceof Uint32Array,
    arrays_bytes_mode0_n2: r0.run_metadata.arrays_bytes,
    arrays_bytes_mode1_n2: r1.run_metadata.arrays_bytes,
    arrays_bytes_diff_equals_4n: (r1.run_metadata.arrays_bytes - r0.run_metadata.arrays_bytes) === 4 * 2,
    ood_points: probeOod,
    ood_domainValid: Array.from(rOod1.domainValid),
    ood_nearBoundaryMask: Array.from(rOod1.nearBoundaryMask),
    ood_geomMask: Array.from(rOod1.geomMask),
    ood_particleStatus: Array.from(rOod1.particleStatus),
    ood_primaryGeom: Array.from(rOod1.primaryGeom),
    has_verdict_key: Object.prototype.hasOwnProperty.call(r1, "verdict"),
    summary_has_verdict: Object.prototype.hasOwnProperty.call(r1.summary, "verdict"),
    mode0_vs_mode1_geomMask_equal: Array.from(r0.geomMask).every((v, i) => v === r1.geomMask[i]),
    mode0_vs_mode1_semantic_hash_equal: hs.semanticHashVoxelMask(r0.voxelMask) === hs.semanticHashVoxelMask(r1.voxelMask),
    baseline_zip_sha256_in_run_metadata: r1.run_metadata.baseline_zip_sha256,
  },
  sphere_near_cases: nearCases,
};
delete out.git_unused;
// remove temp helper sha import noise
fs.writeFileSync(path.join(PKG_ROOT, "research-data", "node-facts-verification.json"), JSON.stringify(out, null, 2) + "\n", "utf8");
console.log(JSON.stringify({
  exports_count: out.exports_count,
  derived_rule_id_candidate: out.derived_rule_id_candidate,
  unknown_near_sdf_rule_accepted: out.validate_rule_version_observations.unknown_near_sdf_rule_accepted_by_current_code,
  overrides_id_overrides_derived_id: out.validate_rule_version_observations.overrides_id_overrides_derived_id_currently,
  top_keys: out.attribute_dense_observations.top_level_key_count,
  summary_keys: out.attribute_dense_observations.summary_key_count,
  ood_near: out.attribute_dense_observations.ood_nearBoundaryMask,
  near_cases: Object.fromEntries(Object.entries(nearCases).map(([k, v]) => [k, { raw_near: v.raw_abs_le_band, f32_near: v.near_at_p_f32, coord_near: v.coord_interval_near }])),
}, null, 2));
