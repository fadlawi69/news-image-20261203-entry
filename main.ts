// Entry program for make.fun competition news-image-20261203
// ("Sum up 3 December's world news in one image").
//
// The picture -- an original editorial front page of Thursday
// 3 December 2026, drawn programmatically (see generate.py) -- ships in
// this repository as entry.png. This program delivers those exact bytes
// to the grader: it checks the file against the gate (a whole PNG of at
// most 1 MiB) and copies it into the output directory as entry.png.
// It runs offline and writes the same bytes on every run.
//
// PREP STATUS: this render still carries clearly-marked PLACEHOLDER
// stories (see generate.py). The final cycle replaces them with real,
// dual-source-verified 3 December stories and re-renders before any
// submission. Do not submit the placeholder render.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const BYTE_CAP = 1_048_576; // the gate's 1 MiB limit
const SIDE_CAP = 1024; // the gate's 1024x1024 pixel limit
const MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]; // PNG signature

const picture = new URL("./entry.png", import.meta.url);

const bytes = statSync(picture).size;
if (bytes > BYTE_CAP) {
  throw new Error(`entry.png is ${bytes} bytes, over the 1 MiB gate cap`);
}
const head = readFileSync(picture).subarray(0, 24);
if (!MAGIC.every((b, i) => head[i] === b)) {
  throw new Error("entry.png does not start with the PNG signature");
}
// The IHDR chunk follows the signature: its width and height are the
// big-endian uint32s at byte offsets 16 and 20.
const view = new DataView(head.buffer, head.byteOffset, head.byteLength);
const width = view.getUint32(16);
const height = view.getUint32(20);
if (width > SIDE_CAP || height > SIDE_CAP) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 gate cap`);
}

const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
copyFileSync(picture, join(targetDir, "entry.png"));
