#!/usr/bin/env node
/**
 * tab-trap: Real Chromium Tab / Shift+Tab keyboard accessibility audit + static fallback.
 * Portable Node ESM script. Resolves Playwright from standard Node resolution (or NODE_PATH).
 */

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

export function detectLoop(selectors, repeatThreshold = 3) {
  if (selectors.length < 3) return null;
  const n = selectors.length;
  // Immediate stuck on same element
  if (selectors[n - 1] === selectors[n - 2] && selectors[n - 2] === selectors[n - 3]) {
    return { kind: 'stuck', cycle: [selectors[n - 1]] };
  }
  // Short cycle of length 2 or 3 repeating
  for (let len = 2; len <= 3; len++) {
    if (n >= len * repeatThreshold) {
      const pattern = selectors.slice(n - len);
      let ok = true;
      for (let k = 1; k < repeatThreshold; k++) {
        const chunk = selectors.slice(n - len * (k + 1), n - len * k);
        if (chunk.join('|') !== pattern.join('|')) {
          ok = false;
          break;
        }
      }
      if (ok && new Set(pattern).size === len) {
        return { kind: 'cycle', cycle: pattern };
      }
    }
  }
  return null;
}

export function checkFocusVisibility(before, focused) {
  if (!before || !focused) return { visible: true, reason: 'missing-snapshot' };
  const hasVisibleOutline =
    focused.outlineStyle !== 'none' &&
    parseFloat(focused.outlineWidth || '0') > 0 &&
    focused.outlineColor !== 'rgba(0, 0, 0, 0)' &&
    focused.outlineColor !== 'transparent';
  const outlineChanged =
    hasVisibleOutline &&
    (before.outlineStyle !== focused.outlineStyle ||
      before.outlineWidth !== focused.outlineWidth ||
      before.outlineColor !== focused.outlineColor);
  const shadowChanged = before.boxShadow !== focused.boxShadow && focused.boxShadow !== 'none';
  const borderChanged =
    before.borderColor !== focused.borderColor || before.borderWidth !== focused.borderWidth;
  const bgChanged = before.backgroundColor !== focused.backgroundColor;
  const decoChanged = before.textDecorationLine !== focused.textDecorationLine;

  const visible = Boolean(
    hasVisibleOutline || outlineChanged || shadowChanged || borderChanged || bgChanged || decoChanged
  );
  return {
    visible,
    signals: { hasVisibleOutline, shadowChanged, borderChanged, bgChanged, decoChanged },
  };
}

export function checkFocusOrderJumps(steps) {
  const issues = [];
  for (let i = 0; i < steps.length; i++) {
    const cur = steps[i];
    if (typeof cur.tabIndex === 'number' && cur.tabIndex > 0) {
      issues.push({
        code: 'FOCUS_ORDER_JUMP',
        severity: 'hard',
        selector: cur.selector,
        detail: `Positive tabindex="${cur.tabIndex}" overrides natural DOM reading order.`,
      });
    }
    if (i > 0) {
      const prev = steps[i - 1];
      if (cur.rect && prev.rect) {
        const dy = cur.rect.top - prev.rect.top;
        const sameColumn = Math.abs(cur.rect.left - prev.rect.left) < 220;
        if (dy < -120 && sameColumn) {
          issues.push({
            code: 'FOCUS_ORDER_JUMP',
            severity: 'review',
            selector: cur.selector,
            detail: `Focus jumped upward by ${Math.round(-dy)} px from ${prev.selector} (y=${Math.round(prev.rect.top)}) to ${cur.selector} (y=${Math.round(cur.rect.top)}).`,
          });
        }
      }
    }
  }
  return issues;
}

export function classifyStaticIssues(text, filename = 'input') {
  const findings = [];
  const lines = text.split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (/outline\s*:\s*(none|0)\b/i.test(line) && !/focus-visible/i.test(text)) {
      findings.push({
        code: 'FOCUS_INVISIBLE',
        severity: 'hard',
        file: filename,
        line: i + 1,
        detail: 'Found outline: none/0 with no :focus-visible replacement in file.',
      });
    }
    const ti = line.match(/tabindex\s*=\s*["']?([1-9]\d*)["']?/i);
    if (ti) {
      findings.push({
        code: 'FOCUS_ORDER_JUMP',
        severity: 'hard',
        file: filename,
        line: i + 1,
        detail: `Positive tabindex="${ti[1]}" breaks natural keyboard order.`,
      });
    }
    if (/<(div|span)\b[^>]*\bonclick\s*=/i.test(line) && !/tabindex\s*=\s*["']?0["']?/i.test(line)) {
      findings.push({
        code: 'UNREACHABLE_CONTROL',
        severity: 'hard',
        file: filename,
        line: i + 1,
        detail: 'Clickable <div> or <span> with onclick and no tabindex="0" is unreachable via Tab.',
      });
    }
  }
  return findings;
}

function collectFiles(target) {
  const stat = fs.statSync(target);
  if (stat.isFile()) return [target];
  const out = [];
  for (const entry of fs.readdirSync(target, { withFileTypes: true })) {
    if (entry.name.startsWith('.') || entry.name === 'node_modules') continue;
    const full = path.join(target, entry.name);
    if (entry.isDirectory()) out.push(...collectFiles(full));
    else if (/\.(html?|css|jsx|tsx|vue|svelte)$/i.test(entry.name)) out.push(full);
  }
  return out;
}

export async function runBrowserAudit(url, options = {}) {
  const require = createRequire(import.meta.url);
  const { chromium } = require('playwright');
  const launchOpts = { headless: true };
  if (process.env.CHROME_PATH) launchOpts.executablePath = process.env.CHROME_PATH;

  const browser = await chromium.launch(launchOpts);
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();

  try {
    await page.goto(url, { waitUntil: 'networkidle', timeout: 20000 });

    // Tag visible interactive candidates & record baseline unfocused styles
    const candidates = await page.evaluate(() => {
      function cssSelector(el) {
        if (el.id) return '#' + el.id;
        const tag = el.tagName.toLowerCase();
        const cls = typeof el.className === 'string'
          ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.')
          : '';
        const siblings = el.parentElement
          ? Array.from(el.parentElement.children).filter(c => c.tagName === el.tagName)
          : [];
        const idx = siblings.length > 1 ? `:nth-of-type(${siblings.indexOf(el) + 1})` : '';
        return tag + (cls ? '.' + cls : '') + idx;
      }
      function isVisible(el) {
        const s = getComputedStyle(el);
        if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) === 0) return false;
        if (el.closest('[aria-hidden="true"], [inert]')) return false;
        const r = el.getBoundingClientRect();
        return r.width > 1 && r.height > 1;
      }
      function snapStyle(el) {
        const s = getComputedStyle(el);
        return {
          outlineStyle: s.outlineStyle,
          outlineWidth: s.outlineWidth,
          outlineColor: s.outlineColor,
          boxShadow: s.boxShadow,
          borderColor: s.borderColor,
          borderWidth: s.borderWidth,
          backgroundColor: s.backgroundColor,
          textDecorationLine: s.textDecorationLine,
        };
      }

      const nativeSel = 'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), summary, [role="button"], [role="link"], [tabindex]';
      const set = new Set();
      const list = [];
      let uid = 0;

      const addCandidate = (el, kind) => {
        if (set.has(el) || !isVisible(el)) return;
        set.add(el);
        const id = 'tt-' + (++uid);
        el.dataset.tabTrapId = id;
        const r = el.getBoundingClientRect();
        list.push({
          id,
          kind,
          selector: cssSelector(el),
          tag: el.tagName.toLowerCase(),
          text: (el.innerText || el.getAttribute('aria-label') || el.getAttribute('placeholder') || '').trim().slice(0, 60),
          tabIndex: el.hasAttribute('tabindex') ? parseInt(el.getAttribute('tabindex'), 10) : null,
          baseline: snapStyle(el),
          rect: { top: r.top + window.scrollY, left: r.left + window.scrollX, width: r.width, height: r.height },
        });
      };

      for (const el of document.querySelectorAll(nativeSel)) {
        // Skip tabindex="-1" containers like <main tabindex="-1"> unless interactive role
        if (el.getAttribute('tabindex') === '-1' && !el.matches('a[href], button, input, select, textarea, [role="button"], [role="link"]')) {
          continue;
        }
        addCandidate(el, 'native');
      }
      // Fake clickable elements: div/span with onclick or cursor: pointer
      for (const el of document.querySelectorAll('div, span, li, img, p')) {
        if (set.has(el) || !isVisible(el)) continue;
        if (el.closest('a[href], button, label, [role="button"], [role="link"]')) continue;
        const hasOnclick = el.hasAttribute('onclick');
        const cursor = getComputedStyle(el).cursor;
        if (hasOnclick || cursor === 'pointer') {
          addCandidate(el, 'fake-clickable');
        }
      }
      return list;
    });

    const candidateById = new Map(candidates.map(c => [c.id, c]));
    const maxSteps = options.maxSteps || Math.max(40, candidates.length * 3 + 10);
    const steps = [];
    const selectorTrace = [];
    const visitedIds = new Set();
    const findings = [];
    const seenFocusIssues = new Set();
    let trapDetected = null;

    // Ensure starting at document body
    await page.evaluate(() => {
      if (document.activeElement && document.activeElement !== document.body) {
        document.activeElement.blur();
      }
    });

    for (let step = 1; step <= maxSteps; step++) {
      await page.keyboard.press('Tab');
      const snap = await page.evaluate(() => {
        const el = document.activeElement;
        if (!el || el === document.body || el === document.documentElement) {
          return { atBody: true };
        }
        const s = getComputedStyle(el);
        const r = el.getBoundingClientRect();
        const cx = r.left + r.width / 2;
        const cy = r.top + r.height / 2;
        let obscuredBy = null;
        if (cx >= 0 && cy >= 0 && cx <= window.innerWidth && cy <= window.innerHeight) {
          const stack = document.elementsFromPoint(cx, cy);
          for (const topEl of stack) {
            if (topEl === el || el.contains(topEl) || topEl.contains(el)) break;
            const ts = getComputedStyle(topEl);
            if (ts.pointerEvents !== 'none' && parseFloat(ts.opacity) > 0.1) {
              const pos = ts.position;
              if (pos === 'fixed' || pos === 'sticky' || parseInt(ts.zIndex || '0', 10) > 0) {
                obscuredBy = topEl.id ? '#' + topEl.id : topEl.tagName.toLowerCase() + (topEl.className ? '.' + String(topEl.className).trim().split(/\s+/)[0] : '');
                break;
              }
            }
          }
        }
        return {
          atBody: false,
          id: el.dataset.tabTrapId || null,
          selector: el.id ? '#' + el.id : el.tagName.toLowerCase(),
          tag: el.tagName.toLowerCase(),
          tabIndex: el.hasAttribute('tabindex') ? parseInt(el.getAttribute('tabindex'), 10) : null,
          rect: { top: r.top + window.scrollY, left: r.left + window.scrollX, width: r.width, height: r.height },
          style: {
            outlineStyle: s.outlineStyle,
            outlineWidth: s.outlineWidth,
            outlineColor: s.outlineColor,
            boxShadow: s.boxShadow,
            borderColor: s.borderColor,
            borderWidth: s.borderWidth,
            backgroundColor: s.backgroundColor,
            textDecorationLine: s.textDecorationLine,
          },
          obscuredBy,
        };
      });

      if (snap.atBody) {
        // Wrapped back to browser chrome/body cleanly after visiting page
        if (steps.length > 0) break;
        continue;
      }

      const cand = snap.id ? candidateById.get(snap.id) : null;
      const sel = cand ? cand.selector : snap.selector;

      // Natural wrap-around to first visited element after visiting all reachable elements
      if (steps.length >= 2 && snap.id && snap.id === steps[0].id && visitedIds.size >= Math.max(2, candidates.filter(c => c.kind === 'native' && c.tabIndex !== -1).length)) {
        break;
      }

      selectorTrace.push(sel);
      if (snap.id) visitedIds.add(snap.id);
      steps.push({ step, id: snap.id, selector: sel, tabIndex: snap.tabIndex, rect: snap.rect });

      // Check focus visibility
      if (cand && !seenFocusIssues.has('vis:' + sel)) {
        const vis = checkFocusVisibility(cand.baseline, snap.style);
        if (!vis.visible) {
          seenFocusIssues.add('vis:' + sel);
          findings.push({
            code: 'FOCUS_INVISIBLE',
            severity: 'hard',
            selector: sel,
            step,
            detail: 'Element shows no measurable visual change on focus (outline, box-shadow, border, background, or text-decoration).',
          });
        }
      }

      // Check focus obscured
      if (snap.obscuredBy && !seenFocusIssues.has('obs:' + sel)) {
        seenFocusIssues.add('obs:' + sel);
        findings.push({
          code: 'FOCUS_OBSCURED',
          severity: 'hard',
          selector: sel,
          step,
          detail: `Focused element center is covered by ${snap.obscuredBy}.`,
        });
      }

      // Check trap
      const loop = detectLoop(selectorTrace);
      if (loop) {
        trapDetected = loop;
        findings.push({
          code: 'KB_TRAP',
          severity: 'hard',
          selector: loop.cycle[0],
          step,
          detail: `Tab traversal trapped (${loop.kind}) on: ${loop.cycle.join(' -> ')}.`,
        });
        break;
      }
    }

    // Check Shift+Tab backward movement from an actual focused element
    if (!trapDetected && steps.length >= 2) {
      let currentBefore = await page.evaluate(() => {
        const el = document.activeElement;
        if (!el || el === document.body || el === document.documentElement) return null;
        return el.id ? '#' + el.id : el.tagName.toLowerCase();
      });
      if (!currentBefore) {
        await page.keyboard.press('Shift+Tab');
        currentBefore = await page.evaluate(() => {
          const el = document.activeElement;
          if (!el || el === document.body || el === document.documentElement) return null;
          return el.id ? '#' + el.id : el.tagName.toLowerCase();
        });
      }
      if (currentBefore) {
        await page.keyboard.press('Shift+Tab');
        const afterShift = await page.evaluate(() => {
          const el = document.activeElement;
          if (!el || el === document.body || el === document.documentElement) return null;
          return el.id ? '#' + el.id : el.tagName.toLowerCase();
        });
        if (afterShift && afterShift === currentBefore) {
          findings.push({
            code: 'SHIFT_TAB_TRAP',
            severity: 'hard',
            selector: currentBefore,
            detail: 'Pressing Shift+Tab did not move focus backward.',
          });
        }
      }
    }

    // Check unreachable candidates (only when no trap aborted the sweep early)
    for (const cand of candidates) {
      if (!visitedIds.has(cand.id)) {
        if (trapDetected && cand.kind === 'native' && cand.tabIndex !== -1) {
          // Might have been blocked by the trap itself; still note fake-clickable controls
          continue;
        }
        findings.push({
          code: 'UNREACHABLE_CONTROL',
          severity: 'hard',
          selector: cand.selector,
          detail: cand.kind === 'fake-clickable'
            ? `Clickable <${cand.tag}> ("${cand.text}") is not keyboard-focusable.`
            : `Visible interactive <${cand.tag}> ("${cand.text}") was never reached by Tab (tabindex=${cand.tabIndex}).`,
        });
      }
    }

    // Focus order jumps
    const orderIssues = checkFocusOrderJumps(steps);
    findings.push(...orderIssues);

    return {
      url,
      mode: 'browser',
      candidatesCount: candidates.length,
      visitedCount: visitedIds.size,
      stepsTaken: steps.length,
      findings,
      hardCount: findings.filter(f => f.severity === 'hard').length,
      reviewCount: findings.filter(f => f.severity === 'review').length,
    };
  } finally {
    await browser.close();
  }
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length === 0 || args.includes('--help')) {
    console.log('Usage: node tab_audit.mjs <url> [output-dir] [--max-steps N]');
    console.log('       node tab_audit.mjs --static <file-or-dir>');
    process.exit(0);
  }
  if (args[0] === '--static') {
    const target = args[1];
    if (!target) {
      console.error('Provide a file or directory for --static.');
      process.exit(2);
    }
    const files = collectFiles(target);
    const findings = [];
    for (const f of files) {
      findings.push(...classifyStaticIssues(fs.readFileSync(f, 'utf8'), f));
    }
    const report = {
      mode: 'static',
      filesScanned: files.length,
      findings,
      hardCount: findings.filter(f => f.severity === 'hard').length,
      reviewCount: findings.filter(f => f.severity === 'review').length,
    };
    console.log(JSON.stringify(report, null, 2));
    return;
  }

  const url = args[0];
  let outDir = null;
  let maxSteps = undefined;
  for (let i = 1; i < args.length; i++) {
    if (args[i] === '--max-steps' && args[i + 1]) {
      maxSteps = parseInt(args[++i], 10);
    } else if (!args[i].startsWith('--') && !outDir) {
      outDir = args[i];
    }
  }

  const report = await runBrowserAudit(url, { maxSteps });
  if (outDir) {
    fs.mkdirSync(outDir, { recursive: true });
    fs.writeFileSync(path.join(outDir, 'tab-trap-report.json'), JSON.stringify(report, null, 2));
  }
  console.log(JSON.stringify(report, null, 2));
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  main().catch(err => {
    console.error(err);
    process.exit(1);
  });
}
