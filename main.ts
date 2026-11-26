// news-image-20261126 entry (Node 22, standard library only).
// entry.png beside this file is a 1024x1024 infographic drawn by render.py
// from the verified news of Thursday 26 November 2026. This program checks
// the PNG gate (at most 1 MiB, at most 1024x1024, whole file with valid
// chunks) and copies it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
// Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync, chmodSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

// CRC-32 (IEEE) table, built once: lets the chunk walk verify every chunk's
// stored CRC instead of trusting the file's own length fields alone.
const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(bytes) {
  let crc = 0xffffffff;
  for (const byte of bytes) {
    crc = CRC_TABLE[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function fail(message) {
  throw new Error(`entry.png rejected: ${message}`);
}

function checkPng(bytes) {
  if (bytes.length < 8 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail('first bytes are not a PNG signature');
  }
  if (bytes.length > MAX_BYTES) {
    fail(`is ${bytes.length} bytes, over the 1 MiB gate`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width === 0 || height === 0 || width > MAX_SIDE || height > MAX_SIDE) {
    fail(`is ${width}x${height}, over the 1024x1024 gate`);
  }
  // Walk the chunks: each is length + type + data + CRC, ending in IEND.
  // The first chunk must be IHDR, and every chunk's CRC must match.
  let offset = 8;
  let sawIend = false;
  let first = true;
  while (offset + 8 <= bytes.length) {
    const size = bytes.readUInt32BE(offset);
    const type = bytes.subarray(offset + 4, offset + 8).toString('latin1');
    if (first && type !== 'IHDR') {
      fail('first chunk is not IHDR');
    }
    first = false;
    if (offset + 12 + size > bytes.length) {
      fail(`chunk ${type} runs past the end of the file`);
    }
    const stored = bytes.readUInt32BE(offset + 8 + size);
    const actual = crc32(bytes.subarray(offset + 4, offset + 8 + size));
    if (stored !== actual) {
      fail(`chunk ${type} has a bad CRC`);
    }
    offset += 12 + size;
    if (type === 'IEND') {
      sawIend = true;
      break;
    }
  }
  if (!sawIend || offset !== bytes.length) {
    fail('does not end with a complete IEND chunk');
  }
  return { width, height };
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(targetDir, 'entry.png');

const bytes = readFileSync(source);
const { width, height } = checkPng(bytes);
mkdirSync(targetDir, { recursive: true });
writeFileSync(target, bytes);
chmodSync(target, 0o644);

const written = readFileSync(target);
if (!written.equals(bytes)) {
  fail('copy back differs from the source');
}
console.log(`wrote ${target} (${width}x${height}, ${written.length} bytes)`);
