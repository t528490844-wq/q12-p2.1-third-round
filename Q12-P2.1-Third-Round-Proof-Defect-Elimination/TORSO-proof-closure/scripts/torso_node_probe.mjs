// torso_node_probe.mjs — 只读调用生产 regions.js / ruleVersion.js 做几何谓词批量交叉核验（零文件写入）
import { regionContains, torsoR, torsoTop, torsoInnerContains, torsoShellContains } from "file:///C:/Users/SHAONVDEMENG/Desktop/Jarvis/q12/regions.js";
import { NEAR_BOUNDARY_BAND_U } from "file:///C:/Users/SHAONVDEMENG/Desktop/Jarvis/q12/ruleVersion.js";
import fs from "node:fs";

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const out = [];
for (const [x, y, z] of input.points) {
  out.push({
    inner: regionContains(7, [x, y, z]),
    shell: regionContains(6, [x, y, z]),
    torsoR: torsoR(y),
    torsoTop: torsoTop(x),
  });
}
process.stdout.write(JSON.stringify({ near_band_u: NEAR_BOUNDARY_BAND_U, results: out }));
