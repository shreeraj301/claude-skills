import assert from 'node:assert/strict';
import http from 'node:http';
import crypto from 'node:crypto';
import {
  detectLoop,
  checkFocusVisibility,
  checkFocusOrderJumps,
  classifyStaticIssues,
  runBrowserAudit,
} from '../skills/tab-trap/scripts/tab_audit.mjs';

// --- Unit tests (no browser required) ---
assert.deepEqual(detectLoop(['#a', '#a', '#a']), { kind: 'stuck', cycle: ['#a'] });
assert.deepEqual(detectLoop(['#a', '#b', '#a', '#b', '#a', '#b']), { kind: 'cycle', cycle: ['#a', '#b'] });
assert.equal(detectLoop(['#a', '#b', '#c', '#d']), null);

const base = { outlineStyle: 'none', outlineWidth: '0px', outlineColor: 'rgb(0, 0, 0)', boxShadow: 'none', borderColor: 'rgb(0, 0, 0)', borderWidth: '1px', backgroundColor: 'rgb(255, 255, 255)', textDecorationLine: 'none' };
assert.equal(checkFocusVisibility(base, { ...base }).visible, false);
assert.equal(checkFocusVisibility(base, { ...base, outlineStyle: 'solid', outlineWidth: '2px', outlineColor: 'rgb(31, 79, 216)' }).visible, true);
assert.equal(checkFocusVisibility(base, { ...base, boxShadow: 'rgb(31, 79, 216) 0px 0px 0px 3px' }).visible, true);

const jumps = checkFocusOrderJumps([
  { selector: '#first', tabIndex: 5, rect: { top: 400, left: 40 } },
  { selector: '#second', tabIndex: null, rect: { top: 100, left: 40 } },
]);
assert.equal(jumps.length, 2);

const staticFinds = classifyStaticIssues('<style>button:focus{outline:none}</style><div onclick="go()">Go</div><a tabindex="2" href="#">X</a>', 'sample.html');
assert.ok(staticFinds.some(f => f.code === 'FOCUS_INVISIBLE'));
assert.ok(staticFinds.some(f => f.code === 'UNREACHABLE_CONTROL'));
assert.ok(staticFinds.some(f => f.code === 'FOCUS_ORDER_JUMP'));

if (process.argv.includes('--unit')) {
  console.log('tab-trap unit tests passed.');
  process.exit(0);
}

// --- Real Chromium fixture tests (planted, clean, lookalike) ---
const BROKEN_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Broken</title>
<style>
  body { margin: 0; font-family: sans-serif; padding-top: 90px; height: 2200px; }
  #sticky { position: fixed; top: 0; left: 0; right: 0; height: 80px; background: #121826; color: #fff; z-index: 999; display: flex; align-items: center; padding: 0 20px; }
  #no-ring:focus { outline: none; }
  #covered-link { position: fixed; top: 20px; left: 200px; z-index: 1; }
  .fake-btn { cursor: pointer; display: inline-block; padding: 8px 12px; background: #eee; }
</style></head><body>
  <header id="sticky">Header Bar</header>
  <a id="covered-link" href="#x">Hidden under sticky</a>
  <button id="no-ring" type="button">No focus ring</button>
  <div id="fake-action" class="fake-btn" onclick="window.__x=1">Fake Div Button</div>
  <button id="pos-order" tabindex="5" type="button">Out of order</button>
  <input id="trap-input" type="text" aria-label="Trapped field" />
  <script>
    document.getElementById('trap-input').addEventListener('keydown', e => {
      if (e.key === 'Tab') { e.preventDefault(); e.target.focus(); }
    });
  </script>
</body></html>`;

const CLEAN_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Clean</title>
<style>
  body { margin: 0; font-family: sans-serif; padding-top: 90px; }
  #sticky { position: fixed; top: 0; left: 0; right: 0; height: 64px; background: #121826; color: #fff; z-index: 10; }
  a, button, input { scroll-margin-top: 96px; margin: 12px; padding: 8px 12px; }
  a:focus-visible, button:focus-visible, input:focus-visible { outline: 2px solid #1F4FD8; outline-offset: 2px; }
</style></head><body>
  <header id="sticky">Clean Header</header>
  <main>
    <a id="nav-link" href="#docs">Docs</a>
    <button id="save-btn" type="button">Save</button>
    <input id="email-in" type="email" aria-label="Email" />
  </main>
</body></html>`;

const LOOKALIKE_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Lookalike</title>
<style>
  body { margin: 0; font-family: sans-serif; padding-top: 90px; }
  #sticky { position: fixed; top: 0; left: 0; right: 0; height: 60px; background: #121826; color: #fff; z-index: 10; }
  .custom-ring:focus, .custom-ring:focus-visible { outline: none; box-shadow: 0 0 0 3px #1F4FD8; }
  .card { padding: 16px; border: 1px solid #ddd; margin: 12px; }
</style></head><body>
  <header id="sticky">Lookalike Header</header>
  <main>
    <div class="card">Plain non-interactive card</div>
    <button id="shadow-btn" class="custom-ring" type="button">Custom shadow ring</button>
    <a id="plain-link" class="custom-ring" href="#about">About</a>
  </main>
</body></html>`;

const EXPECTED = {
  broken: ['FOCUS_INVISIBLE', 'FOCUS_OBSCURED', 'FOCUS_ORDER_JUMP', 'KB_TRAP', 'UNREACHABLE_CONTROL'],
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
const port = server.address().port;
const baseUrl = `http://127.0.0.1:${port}`;

try {
  const broken = await runBrowserAudit(`${baseUrl}/broken`);
  const brokenCodes = [...new Set(broken.findings.map(f => f.code))].sort();
  assert.deepEqual(brokenCodes, EXPECTED.broken, `Broken codes mismatch: ${JSON.stringify(brokenCodes)}`);

  const clean = await runBrowserAudit(`${baseUrl}/clean`);
  assert.equal(clean.findings.length, 0, `Clean should have 0 findings, got: ${JSON.stringify(clean.findings)}`);

  const lookalike = await runBrowserAudit(`${baseUrl}/lookalike`);
  assert.equal(lookalike.findings.length, 0, `Lookalike should have 0 findings, got: ${JSON.stringify(lookalike.findings)}`);

  console.log('tab-trap browser eval passed (broken: 5/5 planted, clean: 0, lookalike: 0).');
} finally {
  server.close();
}
