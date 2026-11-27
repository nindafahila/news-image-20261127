/**
 * news-image-20261127 entrypoint (Node 22).
 *
 * Runs draw_entry.py (Pillow + stdlib, no network) and writes the
 * 1024x1024 newspaper image to $MAKEFUN_OUTPUT_DIR/entry.png.
 * Deterministic: the drawing script takes no clock, random or network
 * input, so repeated runs write identical bytes.
 */
import { spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));

const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  console.error("MAKEFUN_OUTPUT_DIR is not set");
  process.exit(1);
}

const result = spawnSync(
  "python3",
  [join(here, "draw_entry.py")],
  {
    cwd: here,
    env: { ...process.env, MAKEFUN_OUTPUT_DIR: outDir },
    stdio: "inherit",
  },
);

if (result.error) {
  console.error("failed to run draw_entry.py:", result.error.message);
  process.exit(1);
}
process.exit(result.status ?? 1);
