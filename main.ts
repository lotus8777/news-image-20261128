// Entry point for "28 November 2026: The World in One Image".
//
// The poster itself is drawn ahead of time by build_poster.py and committed
// as entry.png next to this file. The grader's sandbox has no image library
// for Python, so this program only validates the committed PNG and copies
// it, byte for byte, into the output directory. Node stdlib only.

import { readFileSync, writeFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const MAX_BYTES = 1024 * 1024; // 1 MiB
const MAX_DIM = 1024;

function fail(message) {
  console.error(`entry check failed: ${message}`);
  process.exit(1);
}

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "entry.png");

let png;
try {
  png = readFileSync(sourcePath);
} catch {
  fail(`cannot read ${sourcePath}`);
}

if (png.length === 0 || png.length >= MAX_BYTES) {
  fail(`entry.png is ${png.length} bytes, must be under ${MAX_BYTES}`);
}

for (let i = 0; i < PNG_SIGNATURE.length; i++) {
  if (png[i] !== PNG_SIGNATURE[i]) {
    fail("entry.png does not start with the PNG signature");
  }
}

// IHDR is the first chunk: 8-byte signature, 4-byte length, "IHDR",
// then width and height as big-endian uint32 at offsets 16 and 20.
if (png.toString("ascii", 12, 16) !== "IHDR") {
  fail("entry.png has no IHDR chunk where one belongs");
}
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
if (width === 0 || height === 0 || width > MAX_DIM || height > MAX_DIM) {
  fail(`entry.png is ${width}x${height}, must fit ${MAX_DIM}x${MAX_DIM}`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR || here;
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");
writeFileSync(outPath, png);

const written = statSync(outPath).size;
if (written !== png.length) {
  fail(`wrote ${written} bytes, expected ${png.length}`);
}
console.log(`entry.png (${width}x${height}, ${png.length} bytes) -> ${outPath}`);
