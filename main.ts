// main.ts — entry program for "Funniest Screenshot On Your Phone"
// (make.fun bounty u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
//
// Writes one image to $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
//
// The image is a WhatsApp-style chat screen drawn from scratch by the
// bundled render.py (PIL). It is a rendered illustration made by this
// program — NOT a real phone screenshot — and nothing in this entry
// claims that it is.
//
// How it works:
//   1. Try to run render.py with python3, which draws the chat image
//      fresh and writes it straight to the output path.
//   2. If python3/PIL is unavailable in the sandbox, fall back to copying
//      the bundled entry.png asset (rendered by the same render.py during
//      the build session), so the entry still produces a valid image.
//   3. Verify the result: PNG magic bytes, size at most 1 MiB, and
//      dimensions at most 1024x1024, per the bounty gate.

import { execFileSync } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  statSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576;
const MAX_DIM = 1024;

const HERE = dirname(fileURLToPath(import.meta.url));
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const OUTPUT_PATH = join(OUTPUT_DIR, "entry.png");

function readPngSize(path: string): { width: number; height: number } {
  const buf = readFileSync(path);
  if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") {
    throw new Error(`${path} is not a PNG file`);
  }
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function verify(path: string): void {
  const { size } = statSync(path);
  if (size > MAX_BYTES) {
    throw new Error(`entry.png is ${size} bytes, over the 1 MiB gate`);
  }
  const { width, height } = readPngSize(path);
  if (width > MAX_DIM || height > MAX_DIM) {
    throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 gate`);
  }
  console.log(`verified entry.png: ${width}x${height}, ${size} bytes`);
}

function main(): void {
  mkdirSync(OUTPUT_DIR, { recursive: true });
  const renderer = join(HERE, "render.py");
  const fallback = join(HERE, "entry.png");

  let rendered = false;
  try {
    execFileSync("python3", [renderer, OUTPUT_PATH], { stdio: "inherit" });
    // A zero-byte output means the render did not really happen.
    rendered = existsSync(OUTPUT_PATH) && statSync(OUTPUT_PATH).size > 0;
  } catch (err) {
    console.log(`render.py failed (${(err as Error).message}); using fallback asset`);
  }

  if (!rendered) {
    if (!existsSync(fallback)) {
      throw new Error("render.py failed and no fallback entry.png is bundled");
    }
    copyFileSync(fallback, OUTPUT_PATH);
    console.log("copied bundled entry.png to output");
  }

  verify(OUTPUT_PATH);
  console.log(`wrote ${OUTPUT_PATH}`);
}

main();
