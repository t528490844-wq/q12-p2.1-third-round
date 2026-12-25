/* ============================================================
 * Q-12 Phase 1 · q12/hash.js
 * 流式语义哈希 / 显式 little-endian 序列化（r1.2 §1.1、§1.1.1）
 *
 * - 纯 JavaScript 增量式 SHA-256（FIPS 180-4），无整表复制、无平台字节序依赖。
 * - voxelMask 语义哈希：按 idx 升序（0..7,199,999），逐元素写
 *   DataView.setUint32(off, (v & 0x0003FFFF) >>> 0, true)，剥离 EVALUATED 与保留位。
 * - 流式块大小 64 KiB（65,536 B = 16,384 个 uint32），单一复用 scratch 缓冲。
 * - voxelMaskStateSha256 为缓存态诊断哈希（含 EVALUATED），不用于几何语义判定。
 * - 逐粒子摘要：uint32_le(geomMask) || uint8(domainValid) || uint8(status) || uint8(primary)。
 * ============================================================ */

export const HASH_CHUNK_BYTES = 65536; // 64 KiB
export const SEMANTIC_MASK = 0x0003FFFF;

const K = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]);

/** 增量 SHA-256 实例（纯 JS、同步、跨平台字节序无关） */
export class Sha256 {
  constructor() {
    this.h = new Uint32Array([
      0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
      0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
    ]);
    this.buf = new Uint8Array(64);
    this.bufLen = 0;
    this.totalBytes = 0;
    this.w = new Uint32Array(64);
    this.finished = false;
  }

  _compress(block, offset) {
    const w = this.w, h = this.h;
    for (let i = 0; i < 16; i++) {
      const j = offset + i * 4;
      w[i] = ((block[j] << 24) | (block[j + 1] << 16) | (block[j + 2] << 8) | block[j + 3]) >>> 0;
    }
    for (let i = 16; i < 64; i++) {
      const x = w[i - 15], y = w[i - 2];
      const s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3);
      const s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
    }
    let a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
    for (let i = 0; i < 64; i++) {
      const S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      const ch = (e & f) ^ (~e & g);
      const t1 = (hh + S1 + ch + K[i] + w[i]) >>> 0;
      const S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      hh = g; g = f; f = e; e = (d + t1) >>> 0;
      d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0;
    h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
    h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0;
    h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
  }

  update(bytes) {
    if (this.finished) throw new Error("Sha256: update after digest");
    const u8 = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes.buffer || bytes, bytes.byteOffset || 0, bytes.byteLength);
    this.totalBytes += u8.length;
    let pos = 0;
    if (this.bufLen > 0) {
      const need = 64 - this.bufLen;
      const take = Math.min(need, u8.length);
      this.buf.set(u8.subarray(0, take), this.bufLen);
      this.bufLen += take;
      pos += take;
      if (this.bufLen === 64) {
        this._compress(this.buf, 0);
        this.bufLen = 0;
      }
    }
    while (pos + 64 <= u8.length) {
      this._compress(u8, pos);
      pos += 64;
    }
    if (pos < u8.length) {
      const rem = u8.subarray(pos);
      this.buf.set(rem, 0);
      this.bufLen = rem.length;
    }
    return this;
  }

  digestBytes() {
    if (this.finished) throw new Error("Sha256: digest called twice");
    const bitLen = BigInt(this.totalBytes) * 8n;
    const msgLen = this.bufLen;
    const totalTail = msgLen < 56 ? 64 : 128;
    const tail = new Uint8Array(totalTail);
    tail.set(this.buf.subarray(0, msgLen), 0);
    tail[msgLen] = 0x80;
    const dv = new DataView(tail.buffer);
    const hi = Number((bitLen >> 32n) & 0xffffffffn);
    const lo = Number(bitLen & 0xffffffffn);
    dv.setUint32(totalTail - 8, hi, false);
    dv.setUint32(totalTail - 4, lo, false);
    for (let off = 0; off < totalTail; off += 64) {
      this._compress(tail, off);
    }
    const out = new Uint8Array(32);
    const odv = new DataView(out.buffer);
    for (let i = 0; i < 8; i++) odv.setUint32(i * 4, this.h[i] >>> 0, false);
    this.finished = true;
    return out;
  }

  digestHex() {
    const b = this.digestBytes();
    let s = "";
    for (let i = 0; i < b.length; i++) s += b[i].toString(16).padStart(2, "0");
    return s;
  }
}

export function sha256Hex(bytes) {
  const h = new Sha256();
  h.update(bytes);
  return h.digestHex();
}

export function utf8Bytes(str) {
  return new TextEncoder().encode(str);
}

/**
 * voxelMask 语义哈希：idx 升序、uint32 LE、剥离 EVALUATED/保留位、64KiB 流式缓冲。
 * 不分配 7.2M 元素的副本（仅一块 65,536 B 复用缓冲）。
 */
export function semanticHashVoxelMask(voxelMask) {
  const total = voxelMask.length;
  const wordsPerChunk = HASH_CHUNK_BYTES >>> 2; // 16384
  const ab = new ArrayBuffer(HASH_CHUNK_BYTES);
  const u8 = new Uint8Array(ab);
  const dv = new DataView(ab);
  const h = new Sha256();
  let off = 0;
  for (let idx = 0; idx < total; idx++) {
    dv.setUint32(off, (voxelMask[idx] & SEMANTIC_MASK) >>> 0, true);
    off += 4;
    if (off === HASH_CHUNK_BYTES) {
      h.update(u8);
      off = 0;
    }
  }
  if (off > 0) h.update(u8.subarray(0, off));
  return h.digestHex();
}

/**
 * 缓存态诊断哈希（含 EVALUATED 位；仅诊断，永不进入几何语义/验收）。
 */
export function voxelMaskStateSha256(voxelMask) {
  const wordsPerChunk = HASH_CHUNK_BYTES >>> 2;
  const ab = new ArrayBuffer(HASH_CHUNK_BYTES);
  const u8 = new Uint8Array(ab);
  const dv = new DataView(ab);
  const h = new Sha256();
  let off = 0;
  for (let idx = 0; idx < voxelMask.length; idx++) {
    dv.setUint32(off, voxelMask[idx] >>> 0, true);
    off += 4;
    if (off === HASH_CHUNK_BYTES) {
      h.update(u8);
      off = 0;
    }
  }
  if (off > 0) h.update(u8.subarray(0, off));
  return h.digestHex();
}

/**
 * 逐粒子摘要哈希：uint32_le(geomMask)||uint8(domainValid)||uint8(status)||uint8(primary)
 * 按粒子索引顺序流式计算；断言所有值不含 EVALUATED/保留位。
 */
export function particleSummaryHash({ geomMask, domainValid, particleStatus, primaryGeom }) {
  const n = geomMask.length;
  const ab = new ArrayBuffer(HASH_CHUNK_BYTES);
  const u8 = new Uint8Array(ab);
  const dv = new DataView(ab);
  const h = new Sha256();
  let off = 0;
  for (let p = 0; p < n; p++) {
    if (off + 7 > HASH_CHUNK_BYTES) {
      h.update(u8.subarray(0, off));
      off = 0;
    }
    const m = (geomMask[p] & SEMANTIC_MASK) >>> 0;
    if ((geomMask[p] >>> 0) !== m) {
      throw new Error("E_HASH_INPUT_CONTAMINATED: geomMask contains non-semantic bits at p=" + p);
    }
    dv.setUint32(off, m, true);
    u8[off + 4] = domainValid[p] & 0xff;
    u8[off + 5] = particleStatus[p] & 0xff;
    u8[off + 6] = primaryGeom[p] & 0xff;
    off += 7;
  }
  if (off > 0) h.update(u8.subarray(0, off));
  return h.digestHex();
}
