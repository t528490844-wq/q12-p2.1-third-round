// Research-only probe: is V8 Math.hypot guaranteed correctly rounded? Compare against exact BigInt sqrt rounding.
import fs from "node:fs";

function fracParts(x) {
  const dv = new DataView(new ArrayBuffer(8));
  dv.setFloat64(0, x);
  const bits = dv.getBigUint64(0);
  const exp = Number((bits >> 52n) & 0x7ffn);
  const mant = bits & ((1n << 52n) - 1n);
  if (exp === 0) return [mant, -1074];
  return [mant | (1n << 52n), exp - 1075];
}

function exactRoundedHypot(a, b, c) {
  const ts = [fracParts(a), fracParts(b), fracParts(c)];
  const es = ts.map((t) => t[1] * 2);
  const em = Math.min(...es);
  let S = (ts[0][0] * ts[0][0] << BigInt(es[0] - em)) +
          (ts[1][0] * ts[1][0] << BigInt(es[1] - em)) +
          (ts[2][0] * ts[2][0] << BigInt(es[2] - em));
  let E = em;
  if (((E % 2) + 2) % 2 !== 0) { S <<= 1n; E -= 1; }
  const T = S << 80n;
  let lo = 0n;
  let hi = 1n << BigInt(Math.ceil(S.toString(2).length / 2) + 42);
  while (lo < hi) {
    const m = (lo + hi + 1n) >> 1n;
    if (m * m <= T) lo = m; else hi = m - 1n;
  }
  const rExact = T - lo * lo;
  const bl = lo.toString(2).length;
  const shift = BigInt(bl - 53);
  const top = lo >> shift;
  const rem = lo - (top << shift);
  const half = 1n << (shift - 1n);
  let roundUp = false;
  if (rem > half) roundUp = true;
  else if (rem === half) {
    if (rExact > 0n) roundUp = true;
    else if ((top & 1n) === 1n) roundUp = true;
  }
  let mant = roundUp ? top + 1n : top;
  let ex = -40 + Math.trunc(E / 2) + Number(shift);
  while (mant >= (1n << 53n)) { mant >>= 1n; ex += 1; }
  return Number(mant) * Math.pow(2, ex);
}

let seed = 987654321;
function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
let nonCorrect = 0, naiveBetterOrDiff = 0, checked = 0;
const examples = [];
for (let i = 0; i < 200000; i++) {
  const a = rnd() * 2 - 1, b = rnd() * 2 - 1, c = rnd() * 2 - 1;
  const h = Math.hypot(a, b, c);
  const er = exactRoundedHypot(a, b, c);
  checked++;
  if (h !== er) {
    nonCorrect++;
    if (examples.length < 5) examples.push({ a, b, c, math_hypot: h, exact_rounded: er, hypot_hex: h.toString(16), exact_hex: er.toString(16) });
  }
  if (Math.sqrt(a * a + b * b + c * c) !== er) naiveBetterOrDiff++;
}
const out = {
  kind: "research_probe_math_hypot_rounding_not_production_test",
  runtime: process.version + " V8 " + process.versions.v8,
  samples: checked,
  math_hypot_non_correctly_rounded_count: nonCorrect,
  naive_sqrt_a2b2c2_differs_from_exact_rounded_count: naiveBetterOrDiff,
  examples,
};
fs.writeFileSync(new URL("../research-data/math-hypot-rounding-probe.json", import.meta.url), JSON.stringify(out, null, 2) + "\n", "utf8");
console.log(JSON.stringify(out, null, 2));
