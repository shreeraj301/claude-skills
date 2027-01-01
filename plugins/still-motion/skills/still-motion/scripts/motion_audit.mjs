#!/usr/bin/env node
/**
 * still-motion: Real Chromium prefers-reduced-motion & animation safety auditor + static fallback.
 * Portable Node ESM script.
 */

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const LAYOUT_PROPS = new Set([
  'width', 'height', 'top', 'left', 'right', 'bottom',
  'margin', 'margin-top', 'margin-left', 'margin-right', 'margin-bottom',
  'padding', 'padding-top', 'padding-left', 'padding-right', 'padding-bottom',
  'font-size', 'border-width',
]);

export function isLayoutThrashingProp(prop) {
  return LAYOUT_PROPS.has(String(prop || '').trim().toLowerCase());
}

export function classifyAnimationEffect(anim, reducedMode) {
  const issues = [];
  const dur = Number(anim.durationMs || 0);
  const infinite = anim.iterations === Infinity || anim.iterations === 'infinite';
  const props = (anim.properties || []).map(p => String(p).toLowerCase());

  if (reducedMode) {
    if (anim.running && (infinite || dur > 50)) {
      issues.push({
        code: 'REDUCED_MOTION_IGNORED',
        severity: 'hard',
        selector: anim.selector,
        detail: `Animation "${anim.name || 'web-animation'}" kept running under prefers-reduced-motion: reduce (duration=${dur}ms, iterations=${infinite ? 'infinite' : anim.iterations}).`,
      });
      if (anim.largeArea && props.some(p => /transform|translate|scale|rotate/.test(p))) {
        issues.push({
          code: 'VESTIBULAR_LARGE_MOTION',
          severity: 'hard',
          selector: anim.selector,
          detail: `Large element (${anim.areaDesc || '>=25% viewport'}) kept transform motion active under prefers-reduced-motion: reduce.`,
        });
      }
    }
  } else {
    if (anim.running && infinite && !anim.hasPauseControl) {
      issues.push({
        code: 'UNPAUSABLE_INFINITE',
        severity: 'hard',
        selector: anim.selector,
        detail: `Infinite animation "${anim.name || 'web-animation'}" has no visible pause or stop control.`,
      });
    }
    const badProps = props.filter(isLayoutThrashingProp);
    if (badProps.length > 0) {
      issues.push({
        code: 'LAYOUT_THRASH',
        severity: 'review',
        selector: anim.selector,
        detail: `Animation "${anim.name || 'keyframes'}" animates layout-thrashing properties: ${[...new Set(badProps)].join(', ')}.`,
      });
    }
  }
  return issues;
}

export function classifyStaticCssMotion(text, filename = 'input') {
  const findings = [];
  const hasReduce = /prefers-reduced-motion\s*:\s*reduce/i.test(text);
  const hasAnim = /@keyframes\s+([\w-]+)|animation(?:-name)?\s*:/i.test(text);
  const hasSmooth = /scroll-behavior\s*:\s*smooth/i.test(text);

  if (hasAnim && !hasReduce) {
    findings.push({
      code: 'REDUCED_MOTION_IGNORED',
      severity: 'hard',
      file: filename,
      detail: 'Found CSS animations or @keyframes with no @media (prefers-reduced-motion: reduce) rule in file.',
    });
  }
  if (hasSmooth && !hasReduce) {
    findings.push({
      code: 'FORCED_SMOOTH_SCROLL',
      severity: 'hard',
      file: filename,
      detail: 'Found scroll-behavior: smooth with no reduced-motion override in file.',
    });
  }
  const kfBlocks = [...text.matchAll(/@keyframes\s+([\w-]+)\s*\{([\s\S]*?)\}\s*\}/gi)];
  for (const m of kfBlocks) {
    const name = m[1];
    const body = m[2];
    const props = [...body.matchAll(/([a-z-]+)\s*:/gi)].map(p => p[1].toLowerCase()).filter(isLayoutThrashingProp);
    if (props.length > 0) {
      findings.push({
        code: 'LAYOUT_THRASH',
        severity: 'review',
        file: filename,
        detail: `@keyframes ${name} animates layout properties: ${[...new Set(props)].join(', ')}.`,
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
    else if (/\.(html?|css|scss|jsx|tsx|vue|svelte)$/i.test(entry.name)) out.push(full);
  }
  return out;
}

async function sampleMotion(browser, url, reducedMotion) {
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    reducedMotion,
  });
  const page = await context.newPage();
  try {
    await page.goto(url, { waitUntil: 'networkidle', timeout: 20000 });
    await page.waitForTimeout(120);

    return await page.evaluate(() => {
      function cssSelector(el) {
        if (!el || el.nodeType !== 1) return 'document';
        if (el.id) return '#' + el.id;
        const tag = el.tagName.toLowerCase();
        const cls = typeof el.className === 'string'
          ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.')
          : '';
        return tag + (cls ? '.' + cls : '');
      }
      function isVisible(el) {
        if (!el || el.nodeType !== 1) return false;
        const s = getComputedStyle(el);
        if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) === 0) return false;
        const r = el.getBoundingClientRect();
        return r.width > 1 && r.height > 1;
      }

      // Check whether page offers a pause/stop animation button
      const buttons = Array.from(document.querySelectorAll('button, [role="button"]'));
      const hasPagePauseBtn = buttons.some(b => {
        const txt = (b.innerText || b.getAttribute('aria-label') || '').toLowerCase();
        return /\b(pause|stop|freeze|reduce motion|disable animation)\b/.test(txt);
      });

      const smoothScroll =
        getComputedStyle(document.documentElement).scrollBehavior === 'smooth' ||
        getComputedStyle(document.body).scrollBehavior === 'smooth';

      // Extract animated CSS properties per @keyframes name from accessible stylesheets
      const kfProps = {};
      for (const sheet of Array.from(document.styleSheets)) {
        let rules;
        try { rules = sheet.cssRules; } catch { continue; }
        for (const rule of Array.from(rules || [])) {
          if (rule.type === CSSRule.KEYFRAMES_RULE) {
            const props = new Set();
            for (const kr of Array.from(rule.cssRules || [])) {
              for (const p of Array.from(kr.style || [])) props.add(p.toLowerCase());
            }
            kfProps[rule.name] = Array.from(props);
          }
        }
      }

      const anims = [];
      for (const anim of document.getAnimations({ subtree: true })) {
        const target = anim.effect && anim.effect.target;
        if (!isVisible(target)) continue;
        const timing = anim.effect.getComputedTiming ? anim.effect.getComputedTiming() : {};
        const dur = typeof timing.duration === 'number' ? timing.duration : 0;
        const iters = timing.iterations === Infinity ? 'infinite' : (timing.iterations || 1);
        const running = anim.playState === 'running';
        const name = anim.animationName || anim.id || 'web-animation';
        const r = target.getBoundingClientRect();
        const largeArea = (r.width / window.innerWidth) >= 0.25 || (r.height / window.innerHeight) >= 0.25;

        let properties = [];
        if (anim.animationName && kfProps[anim.animationName]) {
          properties = kfProps[anim.animationName];
        } else if (anim.effect && anim.effect.getKeyframes) {
          const pset = new Set();
          for (const kf of anim.effect.getKeyframes()) {
            for (const k of Object.keys(kf)) {
              if (!['offset', 'computedOffset', 'easing', 'composite'].includes(k)) {
                pset.add(k.replace(/[A-Z]/g, m => '-' + m.toLowerCase()));
              }
            }
          }
          properties = Array.from(pset);
        }

        anims.push({
          selector: cssSelector(target),
          name,
          durationMs: dur,
          iterations: iters,
          running,
          largeArea,
          areaDesc: `${Math.round(r.width)}x${Math.round(r.height)}px`,
          properties,
          hasPauseControl: hasPagePauseBtn,
        });
      }

      const autoplayVideos = [];
      for (const v of document.querySelectorAll('video[autoplay]')) {
        if (!isVisible(v)) continue;
        autoplayVideos.push({
          selector: cssSelector(v),
          hasControls: v.hasAttribute('controls') || hasPagePauseBtn,
        });
      }

      return { smoothScroll, anims, autoplayVideos };
    });
  } finally {
    await context.close();
  }
}

export async function runBrowserAudit(url) {
  const require = createRequire(import.meta.url);
  const { chromium } = require('playwright');
  const launchOpts = { headless: true };
  if (process.env.CHROME_PATH) launchOpts.executablePath = process.env.CHROME_PATH;

  const browser = await chromium.launch(launchOpts);
  try {
    const normal = await sampleMotion(browser, url, 'no-preference');
    const reduced = await sampleMotion(browser, url, 'reduce');

    const findings = [];
    for (const a of normal.anims) {
      findings.push(...classifyAnimationEffect(a, false));
    }
    for (const v of normal.autoplayVideos) {
      if (!v.hasControls) {
        findings.push({
          code: 'UNPAUSABLE_INFINITE',
          severity: 'hard',
          selector: v.selector,
          detail: 'Auto-playing <video> has no native controls or visible pause button.',
        });
      }
    }
    for (const a of reduced.anims) {
      findings.push(...classifyAnimationEffect(a, true));
    }
    if (reduced.smoothScroll) {
      findings.push({
        code: 'FORCED_SMOOTH_SCROLL',
        severity: 'hard',
        selector: 'html',
        detail: 'scroll-behavior: smooth remained active under prefers-reduced-motion: reduce.',
      });
    }

    return {
      url,
      mode: 'browser',
      normalActiveCount: normal.anims.filter(a => a.running).length,
      reducedActiveCount: reduced.anims.filter(a => a.running).length,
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
    console.log('Usage: node motion_audit.mjs <url> [output-dir]');
    console.log('       node motion_audit.mjs --static <file-or-dir>');
    process.exit(0);
  }
  if (args[0] === '--static') {
    const target = args[1];
    if (!target) { console.error('Provide a file or directory for --static.'); process.exit(2); }
    const files = collectFiles(target);
    const findings = [];
    for (const f of files) findings.push(...classifyStaticCssMotion(fs.readFileSync(f, 'utf8'), f));
    console.log(JSON.stringify({ mode: 'static', filesScanned: files.length, findings, hardCount: findings.filter(f => f.severity === 'hard').length, reviewCount: findings.filter(f => f.severity === 'review').length }, null, 2));
    return;
  }
  const url = args[0];
  const outDir = args[1] && !args[1].startsWith('--') ? args[1] : null;
  const report = await runBrowserAudit(url);
  if (outDir) {
    fs.mkdirSync(outDir, { recursive: true });
    fs.writeFileSync(path.join(outDir, 'still-motion-report.json'), JSON.stringify(report, null, 2));
  }
  console.log(JSON.stringify(report, null, 2));
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  main().catch(err => { console.error(err); process.exit(1); });
}
