// The World Today — Sunday 29 November 2026 (news-image-20261129).
//
// Node 22, standard library only, no network. The front page lives in
// entry.png next to this file (painted at build time by gen_image.py).
// This program checks the file is a whole, well-formed 1024x1024 PNG
// under the 1 MiB cap, then copies it to the output directory. Run it
// twice and the two outputs are byte for byte the same.
//
// Local check:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { accessSync, constants, copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';

const SOURCE = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const TARGET = join(OUT_DIR, 'entry.png');
const MAX_BYTES = 1048576;
const PNG_MAGIC = '89504e470d0a1a0a';

const png = readFileSync(SOURCE);

if (png.length < 33 || png.subarray(0, 8).toString('hex') !== PNG_MAGIC) {
  throw new Error('entry.png does not start with the PNG magic bytes');
}
const picWidth = png.readUInt32BE(16);
const picHeight = png.readUInt32BE(20);
if (picWidth !== 1024 || picHeight !== 1024) {
  throw new Error(`entry.png is ${picWidth}x${picHeight}, not 1024x1024`);
}
if (png.length > MAX_BYTES) {
  throw new Error(`entry.png is ${png.length} bytes, over the 1 MiB limit`);
}

// Build the CRC-32 table once, then walk the chunk list from the header
// to the end of the file: every chunk's stored CRC must match the bytes
// it covers, and the file must end exactly on its IEND chunk. A file
// that only has a good header but corrupt or missing image data fails
// here, so count the IDAT payload too — an empty shell has none.
const table: number[] = Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});
function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (const byte of buf) c = table[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

let pos = 8;
let chunks = 0;
let idatPayload = 0;
let ended = false;
const idatParts: Buffer[] = [];
while (pos + 12 <= png.length) {
  const size = png.readUInt32BE(pos);
  const kind = png.toString('latin1', pos + 4, pos + 8);
  if (pos + 12 + size > png.length) {
    throw new Error(`PNG chunk ${kind} runs past the end of the file`);
  }
  const storedCrc = png.readUInt32BE(pos + 8 + size);
  if (crc32(png.subarray(pos + 4, pos + 8 + size)) !== storedCrc) {
    throw new Error(`PNG chunk ${kind} has a bad CRC`);
  }
  chunks += 1;
  if (kind === 'IDAT') {
    idatPayload += size;
    idatParts.push(png.subarray(pos + 8, pos + 8 + size));
  }
  pos += 12 + size;
  if (kind === 'IEND') {
    ended = true;
    break;
  }
}
if (!ended || pos !== png.length) {
  throw new Error('entry.png does not end cleanly at its IEND chunk');
}
if (idatPayload === 0) {
  throw new Error('entry.png carries no IDAT image data');
}

// A CRC-clean PNG can still be a blank page: inflate the image data and
// check the decoded scanlines actually vary. The front page is RGB,
// 8 bits per channel, so the raw stream must hold one filter byte plus
// 3 bytes per pixel on each of the 1024 rows; count the distinct byte
// values across it and refuse a near-uniform picture.
const bitDepth = png[24];
const colourType = png[25];
const channels = colourType === 6 ? 4 : colourType === 2 ? 3 : 0;
if (bitDepth !== 8 || channels === 0) {
  throw new Error(`entry.png is bit depth ${bitDepth}, colour type ${colourType} — expected 8-bit RGB/RGBA`);
}
const raw = inflateSync(Buffer.concat(idatParts));
const expectedRaw = picHeight * (1 + picWidth * channels);
if (raw.length !== expectedRaw) {
  throw new Error(`decoded image data is ${raw.length} bytes, expected ${expectedRaw}`);
}
const seen = new Set<number>();
for (const byte of raw) {
  seen.add(byte);
  if (seen.size > 64) break;
}
if (seen.size < 16) {
  throw new Error(`decoded pixels use only ${seen.size} distinct byte values — the page looks blank`);
}

// The grader's /output is writable, but say so plainly if it is not,
// instead of failing halfway through the copy with a bare OS error.
mkdirSync(OUT_DIR, { recursive: true });
try {
  accessSync(OUT_DIR, constants.W_OK);
} catch {
  throw new Error(`cannot write to output directory ${OUT_DIR}`);
}
copyFileSync(SOURCE, TARGET);

const written = statSync(TARGET);
if (!written.isFile() || written.size !== png.length) {
  throw new Error('output entry.png is not an exact copy of the source');
}
const hash = (path: string): string =>
  createHash('sha256').update(readFileSync(path)).digest('hex');
if (hash(TARGET) !== hash(SOURCE)) {
  throw new Error('copied entry.png does not match the source file');
}

console.log('The World Today — Sunday, 29 November 2026');
console.log(`wrote ${TARGET} (${written.size} bytes, sha256 ${hash(TARGET).slice(0, 16)}…)`);
console.log(`source verified: ${picWidth}x${picHeight} PNG, ${chunks} chunks, ${idatPayload} bytes of IDAT data, ${seen.size > 64 ? '64+' : seen.size} distinct pixel byte values`);
