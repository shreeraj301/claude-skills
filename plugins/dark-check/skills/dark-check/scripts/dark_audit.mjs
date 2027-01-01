#!/usr/bin/env node
/**
 * dark-check: Real Chromium light-vs-dark theme & WCAG contrast auditor + static fallback.
 * Portable Node ESM script.
 */

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

export function parseCssColor(str) {
  if (!str || str === 'transparent') return { r: 0, g: 0, b: 0, a: 0 };
  const m = str.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+%?))?\s*\)/i);
  if (m) {
    let a = 1;
    if (m[4] !== undefined) {
      a = m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]);
    }
    return { r: parseFloat(m[1]), g: parseFloat(m[2]), b: parseFloat(m[3]), a };
  }
  const srgb = str.match(/color\(srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+))?\)/i);
  if (srgb) {
    return {
      r: parseFloat(srgb[1]) * 255,
      g: parseFloat(srgb[2]) * 255,
      b: parseFloat(srgb[3]) * 255,
      a: srgb[4] !== undefined ? parseFloat(srgb[4]) : 1,
    };
  }
  return { r: 0, g: 0, b: 0, a: 0 };
}

export function compositeOver(fg, bg) {
  const a = Math.max(0, Math.min(1, fg.a));
  return {
    r: fg.r * a + bg.r * (1 - a),
    g: fg.g * a + bg.g * (1 - a),
    b: fg.b * a + bg.b * (1 - a),
    a: 1,
  };
}

export function relativeLuminance(rgb) {
  const chan = [rgb.r, rgb.g, rgb.b].map(v => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * chan[0] + 0.7152 * chan[1] + 0.0722 * chan[2];
}

export function contrastRatio(c1, c2) {
  const l1 = relativeLuminance(c1);
  const l2 = relativeLuminance(c2);
  const hi = Math.max(l1, l2);
  const lo = Math.min(l1, l2);
  return (hi + 0.05) / (lo + 0.05);
}

export function classifyContrast(ratio, fontSizePx, fontWeight) {
  const weight = parseInt(String(fontWeight), 10) || 400;
  const isLarge = fontSizePx >= 24 || (fontSizePx >= 18.66 && weight >= 700);
  const required = isLarge ? 3.0 : 4.5;
  return { pass: ratio >= required, required, isLarge };
}

export function classifyStaticDarkLeaks(text, filename = 'input') {
  const findings = [];
  const lines = text.split(/\r?\n/);
  const hasDarkMedia = /prefers-color-scheme\s*:\s*dark|\.dark\b|\[data-theme\s*=\s*["']dark["']\]/i.test(text);
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (/\b(bg-white|bg-slate-50|bg-gray-50)\b/.test(line) && !/\bdark:bg-/.test(line)) {
      findings.push({
        code: 'STUCK_LIGHT_SURFACE',
        severity: 'hard',
        file: filename,
        line: i + 1,
        detail: 'Light-only utility background class without a dark:bg-* counterpart.',
      });
    }
    if (/\b(text-black|text-gray-900|text-slate-900)\b/.test(line) && !/\bdark:text-/.test(line)) {
      findings.push({
        code: 'DARK_TEXT_CONTRAST',
        severity: 'hard',
        file: filename,
        line: i + 1,
        detail: 'Dark-only utility text class without a dark:text-* counterpart.',
      });
    }
  }
  if (!hasDarkMedia && /color\s*:\s*#(000|111|1a1a1a|222)/i.test(text)) {
    findings.push({
      code: 'NO_DARK_ADAPTATION',
      severity: 'review',
      file: filename,
      line: 1,
      detail: 'Hardcoded dark text colors found with no dark-mode media query or .dark override in file.',
    });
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

async function sampleTheme(browser, url, scheme, opts = {}) {
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    colorScheme: scheme,
  });
  const page = await context.newPage();
  try {
    await page.goto(url, { waitUntil: 'networkidle', timeout: 20000 });
    if (scheme === 'dark') {
      if (opts.darkClass) {
        await page.evaluate(cls => document.documentElement.classList.add(cls), opts.darkClass);
      }
      if (opts.darkAttr) {
        const [k, v] = opts.darkAttr.split('=');
        await page.evaluate(([ak, av]) => document.documentElement.setAttribute(ak, av || 'dark'), [k, v]);
      }
    }

    const data = await page.evaluate(isDark => {
      function parseCol(str) {
        if (!str || str === 'transparent') return { r: 0, g: 0, b: 0, a: 0 };
        const m = str.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+%?))?\s*\)/i);
        if (!m) return { r: 0, g: 0, b: 0, a: 0 };
        let a = 1;
        if (m[4] !== undefined) a = m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]);
        return { r: parseFloat(m[1]), g: parseFloat(m[2]), b: parseFloat(m[3]), a };
      }
      function comp(fg, bg) {
        const a = Math.max(0, Math.min(1, fg.a));
        return { r: fg.r * a + bg.r * (1 - a), g: fg.g * a + bg.g * (1 - a), b: fg.b * a + bg.b * (1 - a), a: 1 };
      }
      const canvas = isDark ? { r: 18, g: 18, b: 18, a: 1 } : { r: 255, g: 255, b: 255, a: 1 };
      function effectiveBg(el) {
        const chain = [];
        let cur = el;
        while (cur && cur.nodeType === 1) {
          chain.push(parseCol(getComputedStyle(cur).backgroundColor));
          cur = cur.parentElement;
        }
        let bg = canvas;
        for (let i = chain.length - 1; i >= 0; i--) {
          if (chain[i].a > 0) bg = comp(chain[i], bg);
        }
        return bg;
      }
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
        const r = el.getBoundingClientRect();
        return r.width > 1 && r.height > 1;
      }

      const rootBg = effectiveBg(document.body);
      const texts = [];
      const surfaces = [];
      const controls = [];
      const svgs = [];

      for (const el of document.querySelectorAll('body *')) {
        if (!isVisible(el)) continue;
        const tag = el.tagName.toLowerCase();
        if (['script', 'style', 'noscript', 'template'].includes(tag)) continue;
        const s = getComputedStyle(el);
        const r = el.getBoundingClientRect();
        const sel = cssSelector(el);

        // Direct text check
        const directText = Array.from(el.childNodes)
          .filter(n => n.nodeType === 3)
          .map(n => n.textContent.trim())
          .join(' ')
          .trim();
        if (directText.length > 0) {
          const bg = effectiveBg(el);
          const fg = comp(parseCol(s.color), bg);
          texts.push({
            selector: sel,
            text: directText.slice(0, 50),
            fg,
            bg,
            fontSize: parseFloat(s.fontSize) || 16,
            fontWeight: s.fontWeight,
          });
        }

        // Large surface check
        if (['div', 'section', 'article', 'main', 'aside', 'header', 'footer', 'form', 'table', 'card', 'input', 'textarea', 'select'].includes(tag)) {
          const ownBg = parseCol(s.backgroundColor);
          if (ownBg.a > 0.5 && r.width >= 120 && r.height >= 36) {
            surfaces.push({
              selector: sel,
              tag,
              bg: effectiveBg(el),
              width: Math.round(r.width),
              height: Math.round(r.height),
            });
          }
        }

        // Form controls boundary check
        if (['input', 'textarea', 'select'].includes(tag) && el.type !== 'hidden') {
          const parentBg = el.parentElement ? effectiveBg(el.parentElement) : rootBg;
          const ownBg = effectiveBg(el);
          const bw = parseFloat(s.borderTopWidth) || 0;
          const borderCol = bw > 0 ? comp(parseCol(s.borderTopColor), parentBg) : null;
          controls.push({ selector: sel, tag, parentBg, ownBg, borderWidth: bw, borderCol });
        }

        // Inline SVG icon check
        if (tag === 'svg' && Math.max(r.width, r.height) <= 64) {
          const bg = effectiveBg(el);
          const shape = el.querySelector('path, circle, rect, line, polyline, polygon') || el;
          const ss = getComputedStyle(shape);
          const fillStr = ss.fill && ss.fill !== 'none' ? ss.fill : ss.stroke;
          if (fillStr && fillStr !== 'none') {
            const fillCol = comp(parseCol(fillStr), bg);
            svgs.push({ selector: sel, bg, fillCol });
          }
        }
      }

      return { rootBg, texts, surfaces, controls, svgs };
    }, scheme === 'dark');

    return data;
  } finally {
    await context.close();
  }
}

export async function runBrowserAudit(url, opts = {}) {
  const require = createRequire(import.meta.url);
  const { chromium } = require('playwright');
  const launchOpts = { headless: true };
  if (process.env.CHROME_PATH) launchOpts.executablePath = process.env.CHROME_PATH;

  const browser = await chromium.launch(launchOpts);
  try {
    const light = await sampleTheme(browser, url, 'light', opts);
    const dark = await sampleTheme(browser, url, 'dark', opts);

    const lightPassMap = new Map();
    for (const t of light.texts) {
      const ratio = contrastRatio(t.fg, t.bg);
      const cls = classifyContrast(ratio, t.fontSize, t.fontWeight);
      lightPassMap.set(t.selector + '|' + t.text, cls.pass);
    }

    const findings = [];
    const darkRootLum = relativeLuminance(dark.rootBg);
    const lightRootLum = relativeLuminance(light.rootBg);

    if (darkRootLum > 0.85) {
      findings.push({
        code: 'NO_DARK_ADAPTATION',
        severity: 'hard',
        selector: 'body',
        detail: `Page root stayed near-white in dark mode (luminance ${darkRootLum.toFixed(2)}).`,
      });
    }

    // 1. Dark text contrast
    for (const t of dark.texts) {
      const ratio = contrastRatio(t.fg, t.bg);
      const cls = classifyContrast(ratio, t.fontSize, t.fontWeight);
      if (!cls.pass) {
        const passedInLight = lightPassMap.get(t.selector + '|' + t.text) === true;
        findings.push({
          code: 'DARK_TEXT_CONTRAST',
          severity: 'hard',
          selector: t.selector,
          regressionFromLight: passedInLight,
          ratio: Number(ratio.toFixed(2)),
          required: cls.required,
          detail: `Text "${t.text}" has ${ratio.toFixed(2)}:1 contrast in dark mode (needs ${cls.required}:1)${passedInLight ? ' [regressed from light mode]' : ''}.`,
        });
      }
    }

    // 2. Stuck-light surfaces
    if (darkRootLum < 0.25) {
      for (const sf of dark.surfaces) {
        const lum = relativeLuminance(sf.bg);
        if (lum > 0.80) {
          findings.push({
            code: 'STUCK_LIGHT_SURFACE',
            severity: 'hard',
            selector: sf.selector,
            detail: `Surface <${sf.tag}> (${sf.width}x${sf.height}px) stayed near-white (luminance ${lum.toFixed(2)}) on a dark page.`,
          });
        }
      }
    }

    // 3. Vanishing input boundaries (WCAG 1.4.11)
    for (const c of dark.controls) {
      const fillRatio = contrastRatio(c.ownBg, c.parentBg);
      const borderRatio = c.borderCol ? contrastRatio(c.borderCol, c.parentBg) : 1.0;
      if (fillRatio < 3.0 && borderRatio < 3.0) {
        findings.push({
          code: 'VANISHING_BOUNDARY',
          severity: 'hard',
          selector: c.selector,
          detail: `Control <${c.tag}> boundary vanishes in dark mode (border contrast ${borderRatio.toFixed(2)}:1, fill contrast ${fillRatio.toFixed(2)}:1; needs >= 3.0:1).`,
        });
      }
    }

    // 4. Invisible dark SVGs
    for (const sv of dark.svgs) {
      const bgLum = relativeLuminance(sv.bg);
      const fgLum = relativeLuminance(sv.fillCol);
      const ratio = contrastRatio(sv.fillCol, sv.bg);
      if (bgLum < 0.15 && fgLum < 0.15 && ratio < 3.0) {
        findings.push({
          code: 'INVISIBLE_SVG',
          severity: 'hard',
          selector: sv.selector,
          detail: `Inline SVG icon is dark-on-dark in dark mode (contrast ${ratio.toFixed(2)}:1, needs >= 3.0:1).`,
        });
      }
    }

    return {
      url,
      mode: 'browser',
      lightRootLuminance: Number(lightRootLum.toFixed(3)),
      darkRootLuminance: Number(darkRootLum.toFixed(3)),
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
    console.log('Usage: node dark_audit.mjs <url> [output-dir] [--dark-class cls] [--dark-attr k=v]');
    console.log('       node dark_audit.mjs --static <file-or-dir>');
    process.exit(0);
  }
  if (args[0] === '--static') {
    const target = args[1];
    if (!target) { console.error('Provide a file or directory for --static.'); process.exit(2); }
    const files = collectFiles(target);
    const findings = [];
    for (const f of files) findings.push(...classifyStaticDarkLeaks(fs.readFileSync(f, 'utf8'), f));
    console.log(JSON.stringify({ mode: 'static', filesScanned: files.length, findings, hardCount: findings.filter(f => f.severity === 'hard').length, reviewCount: findings.filter(f => f.severity === 'review').length }, null, 2));
    return;
  }
  const url = args[0];
  let outDir = null, darkClass = null, darkAttr = null;
  for (let i = 1; i < args.length; i++) {
    if (args[i] === '--dark-class' && args[i + 1]) darkClass = args[++i];
    else if (args[i] === '--dark-attr' && args[i + 1]) darkAttr = args[++i];
    else if (!args[i].startsWith('--') && !outDir) outDir = args[i];
  }
  const report = await runBrowserAudit(url, { darkClass, darkAttr });
  if (outDir) {
    fs.mkdirSync(outDir, { recursive: true });
    fs.writeFileSync(path.join(outDir, 'dark-check-report.json'), JSON.stringify(report, null, 2));
  }
  console.log(JSON.stringify(report, null, 2));
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  main().catch(err => { console.error(err); process.exit(1); });
}
