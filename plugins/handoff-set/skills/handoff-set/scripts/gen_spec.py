"""Create a runnable Playwright Test spec next to the frozen baseline and manifest."""
import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
args = parser.parse_args()
src = Path(__file__).resolve().parent
assert all((args.directory / name).is_file() for name in ("baseline.json", "manifest.json")), "Capture a baseline first."
for name in ("runtime.mjs", "safety.mjs", "collect_values.mjs", "color.mjs"):
    shutil.copyfile(src / name, args.directory / name)
spec = """import { test, expect } from '@playwright/test';
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { capture, compare } from './runtime.mjs';
import { localBase } from './safety.mjs';

if (process.env.HANDOFF_CHROMIUM) {
  test.use({ launchOptions: { executablePath: process.env.HANDOFF_CHROMIUM } });
}
test('prototype acceptance contract at 1440 and 390 CSS px', async ({ browser }) => {
  test.setTimeout(120_000);
  const dir = process.env.HANDOFF_DIR || path.resolve('handoff');
  const get = (name: string) => fs.readFileSync(path.join(dir, name), 'utf8');
  const manifest = get('manifest.json'), baseline = get('baseline.json');
  const origin = localBase(process.env.HANDOFF_BASE_URL || '').origin;
  const actual = await capture(browser, origin, JSON.parse(manifest));
  const result = compare(JSON.parse(baseline), actual);
  expect(result.checks).toBeGreaterThan(0);
  expect(result.snags).toEqual([]);
  if (process.env.HANDOFF_RECORD_SELF_TEST === '1') {
    const hash = (s: string) => createHash('sha256').update(s).digest('hex');
    fs.writeFileSync(path.join(dir, 'spec-proof.json'), JSON.stringify({checks:result.checks, manifest:hash(manifest), baseline:hash(baseline)}) + '\\n');
  }
});
"""
(args.directory / "handoff.spec.ts").write_text(spec, encoding="utf-8")
