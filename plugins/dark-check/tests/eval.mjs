import assert from 'node:assert/strict';
import http from 'node:http';
import crypto from 'node:crypto';
import {
  parseCssColor,
  compositeOver,
  relativeLuminance,
  contrastRatio,
  classifyContrast,
  classifyStaticDarkLeaks,
  runBrowserAudit,
} from '../skills/dark-check/scripts/dark_audit.mjs';

// --- Unit tests ---
assert.deepEqual(parseCssColor('rgb(255, 255, 255)'), { r: 255, g: 255, b: 255, a: 1 });
const blended = compositeOver({ r: 0, g: 0, b: 0, a: 0.5 }, { r: 255, g: 255, b: 255, a: 1 });
assert.ok(Math.abs(blended.r - 127.5) < 0.1);
assert.ok(Math.abs(contrastRatio({ r: 0, g: 0, b: 0 }, { r: 255, g: 255, b: 255 }) - 21) < 0.05);
assert.equal(classifyContrast(4.6, 16, 400).pass, true);
assert.equal(classifyContrast(4.0, 16, 400).pass, false);
assert.equal(classifyContrast(3.2, 24, 400).pass, true);

const st = classifyStaticDarkLeaks('<div class="bg-white text-gray-900">Hi</div>', 'card.jsx');
assert.equal(st.length, 2);

if (process.argv.includes('--unit')) {
  console.log('dark-check unit tests passed.');
  process.exit(0);
}

// --- Browser fixture tests ---
const BROKEN_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Broken Dark</title>
<style>
  body { margin: 0; padding: 24px; font-family: sans-serif; background: #ffffff; color: #111111; }
  .bad-text { color: #1a1a1a; }
  .stuck-card { background: #ffffff; color: #111111; width: 280px; height: 90px; padding: 12px; margin: 12px 0; }
  .vanish-input { background: #f8fafc; border: 1px solid #475569; color: #111; padding: 8px; }
  @media (prefers-color-scheme: dark) {
    body { background: #121826; color: #f5f3ee; }
    .vanish-input { background: #141a29; border: 1px solid #1e2638; color: #f5f3ee; }
  }
</style></head><body>
  <p id="bad-p" class="bad-text">Hardcoded dark ink disappears in dark mode</p>
  <div id="stuck" class="stuck-card">White flashbang card</div>
  <input id="email-in" class="vanish-input" type="email" aria-label="Email" />
  <svg id="dark-icon" width="24" height="24" viewBox="0 0 24 24"><path fill="#111111" d="M2 2h20v20H2z"/></svg>
</body></html>`;

const CLEAN_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Clean Dark</title>
<style>
  :root { --bg: #f5f3ee; --surface: #ffffff; --text: #121826; --border: #475569; }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #121826; --surface: #1e293b; --text: #f5f3ee; --border: #94a3b8; }
  }
  body { margin: 0; padding: 24px; font-family: sans-serif; background: var(--bg); color: var(--text); }
  .card { background: var(--surface); color: var(--text); width: 280px; height: 90px; padding: 12px; margin: 12px 0; }
  input { background: var(--surface); border: 1px solid var(--border); color: var(--text); padding: 8px; }
</style></head><body>
  <p id="ok-p">Readable in both themes</p>
  <div class="card">Adapted card</div>
  <input id="ok-in" type="email" aria-label="Email" />
  <svg id="ok-icon" width="24" height="24" viewBox="0 0 24 24"><path fill="currentColor" d="M2 2h20v20H2z"/></svg>
</body></html>`;

const LOOKALIKE_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Lookalike Dark</title>
<style>
  body { margin: 0; padding: 24px; font-family: sans-serif; background: #f5f3ee; color: #121826; }
  .badge { display: inline-block; width: 48px; height: 24px; background: #ffffff; color: #121826; font-size: 12px; text-align: center; line-height: 24px; }
  @media (prefers-color-scheme: dark) {
    body { background: #121826; color: #f5f3ee; }
  }
</style></head><body>
  <span class="badge">NEW</span>
  <svg id="accent-icon" width="24" height="24" viewBox="0 0 24 24"><path fill="#60a5fa" d="M2 2h20v20H2z"/></svg>
</body></html>`;

const EXPECTED = {
  broken: ['DARK_TEXT_CONTRAST', 'INVISIBLE_SVG', 'STUCK_LIGHT_SURFACE', 'VANISHING_BOUNDARY'],
  clean: [],
  lookalike: [],
};
const expectedHash = crypto.createHash('sha256').update(JSON.stringify(EXPECTED)).digest('hex').slice(0, 16);
console.log('expected_hash:', expectedHash);

const server = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  if (req.url === '/broken') res.end(BROKEN_HTML);
  else if (req.url === '/clean') res.end(CLEAN_HTML);
  else res.end(LOOKALIKE_HTML);
});

await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const baseUrl = `http://127.0.0.1:${server.address().port}`;

try {
  const broken = await runBrowserAudit(`${baseUrl}/broken`);
  const brokenCodes = [...new Set(broken.findings.map(f => f.code))].sort();
  assert.deepEqual(brokenCodes, EXPECTED.broken, `Broken codes mismatch: ${JSON.stringify(brokenCodes)}`);
  assert.ok(broken.findings.some(f => f.code === 'DARK_TEXT_CONTRAST' && f.regressionFromLight === true), 'Expected regressionFromLight flag');

  const clean = await runBrowserAudit(`${baseUrl}/clean`);
  assert.equal(clean.findings.length, 0, `Clean should have 0 findings, got: ${JSON.stringify(clean.findings)}`);

  const lookalike = await runBrowserAudit(`${baseUrl}/lookalike`);
  assert.equal(lookalike.findings.length, 0, `Lookalike should have 0 findings, got: ${JSON.stringify(lookalike.findings)}`);

  console.log('dark-check browser eval passed (broken: 4/4 planted, clean: 0, lookalike: 0).');
} finally {
  server.close();
}
