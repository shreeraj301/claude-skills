import assert from 'node:assert/strict';
import http from 'node:http';
import crypto from 'node:crypto';
import {
  isLayoutThrashingProp,
  classifyAnimationEffect,
  classifyStaticCssMotion,
  runBrowserAudit,
} from '../skills/still-motion/scripts/motion_audit.mjs';

// --- Unit tests ---
assert.equal(isLayoutThrashingProp('left'), true);
assert.equal(isLayoutThrashingProp('width'), true);
assert.equal(isLayoutThrashingProp('transform'), false);
assert.equal(isLayoutThrashingProp('opacity'), false);

const r1 = classifyAnimationEffect({ selector: '#m', name: 'spin', durationMs: 1000, iterations: 'infinite', running: true, largeArea: true, properties: ['transform'], hasPauseControl: false }, true);
assert.ok(r1.some(f => f.code === 'REDUCED_MOTION_IGNORED'));
assert.ok(r1.some(f => f.code === 'VESTIBULAR_LARGE_MOTION'));

const r2 = classifyAnimationEffect({ selector: '#m', name: 'grow', durationMs: 1000, iterations: 'infinite', running: true, largeArea: false, properties: ['width', 'left'], hasPauseControl: false }, false);
assert.ok(r2.some(f => f.code === 'UNPAUSABLE_INFINITE'));
assert.ok(r2.some(f => f.code === 'LAYOUT_THRASH'));

const st = classifyStaticCssMotion('html { scroll-behavior: smooth; } @keyframes slide { from { left: 0; } to { left: 100px; } }', 'app.css');
assert.ok(st.some(f => f.code === 'REDUCED_MOTION_IGNORED'));
assert.ok(st.some(f => f.code === 'FORCED_SMOOTH_SCROLL'));
assert.ok(st.some(f => f.code === 'LAYOUT_THRASH'));

if (process.argv.includes('--unit')) {
  console.log('still-motion unit tests passed.');
  process.exit(0);
}

// --- Browser fixture tests ---
const BROKEN_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Broken Motion</title>
<style>
  html { scroll-behavior: smooth; }
  body { margin: 0; padding: 24px; font-family: sans-serif; }
  @keyframes marquee { from { transform: translateX(0); } to { transform: translateX(40px); } }
  @keyframes thrash { from { left: 0px; width: 100px; } to { left: 20px; width: 140px; } }
  #hero-banner { width: 640px; height: 220px; background: #1F4FD8; color: #fff; animation: marquee 2s linear infinite; }
  #janky-box { position: relative; height: 40px; background: #121826; animation: thrash 1.5s ease-in-out infinite; }
</style></head><body>
  <div id="hero-banner">Big moving banner</div>
  <div id="janky-box"></div>
</body></html>`;

const CLEAN_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Clean Motion</title>
<style>
  html { scroll-behavior: smooth; }
  body { margin: 0; padding: 24px; font-family: sans-serif; }
  @keyframes subtle { from { opacity: 0.85; transform: translateY(0); } to { opacity: 1; transform: translateY(-4px); } }
  #badge { width: 120px; height: 40px; background: #1F4FD8; color: #fff; animation: subtle 2s ease-in-out infinite alternate; }
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    #badge { animation: none; }
  }
</style></head><body>
  <button type="button">Pause animation</button>
  <div id="badge">Live</div>
</body></html>`;

const LOOKALIKE_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Lookalike Motion</title>
<style>
  body { margin: 0; padding: 24px; font-family: sans-serif; }
  @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
  #toast { width: 160px; height: 40px; background: #121826; color: #fff; animation: fadeIn 300ms ease-out 1; }
  @media (prefers-reduced-motion: reduce) {
    #toast { animation: none; }
  }
</style></head><body>
  <div id="toast">Saved</div>
  <video autoplay muted loop controls width="160" height="90"></video>
</body></html>`;

const EXPECTED = {
  broken: ['FORCED_SMOOTH_SCROLL', 'LAYOUT_THRASH', 'REDUCED_MOTION_IGNORED', 'UNPAUSABLE_INFINITE', 'VESTIBULAR_LARGE_MOTION'],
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

  const clean = await runBrowserAudit(`${baseUrl}/clean`);
  assert.equal(clean.findings.length, 0, `Clean should have 0 findings, got: ${JSON.stringify(clean.findings)}`);

  const lookalike = await runBrowserAudit(`${baseUrl}/lookalike`);
  assert.equal(lookalike.findings.length, 0, `Lookalike should have 0 findings, got: ${JSON.stringify(lookalike.findings)}`);

  console.log('still-motion browser eval passed (broken: 5/5 planted, clean: 0, lookalike: 0).');
} finally {
  server.close();
}
