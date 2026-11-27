// Entry point for the news-image-20261127 bounty.
//
// This program draws a one-page newspaper ("THE WORLD TODAY") that sums up
// 27 November 2026 world news, and saves it as a 1024x1024 PNG.
//
// The drawing itself lives in draw_entry.py (Pillow, standard library only,
// no network, no clock, no randomness). This file only launches it and
// points it at the output directory make.fun gives us.

import { execFile } from "node:child_process";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { promisify } from "node:util";

const run = promisify(execFile);

const root = import.meta.dirname;
const drawer = join(root, "draw_entry.py");

async function main(): Promise<void> {
  const target = process.env.MAKEFUN_OUTPUT_DIR;
  if (!target) {
    throw new Error("MAKEFUN_OUTPUT_DIR is not set");
  }
  await mkdir(target, { recursive: true });
  await run("python3", [drawer], {
    cwd: root,
    env: { ...process.env, MAKEFUN_OUTPUT_DIR: target },
  });
  console.log(`entry.png written to ${target}`);
}

main().catch((err: unknown) => {
  console.error("entry failed:", err instanceof Error ? err.message : err);
  process.exit(1);
});
