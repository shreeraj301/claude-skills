#!/usr/bin/env node
// CI-only comparison of exact measured widths. Neither intervals nor screenshots are proof.
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { REPORT_FORMAT, widthsFor } from './sweep.mjs';

const CHECKPOINTS = [390, 768, 1440];
const findingId = f => JSON.stringify([f.rule, f.code, f.selector, f.other || '']);
const canonical = value => JSON.stringify(value, (_, x) => x && typeof x === 'object' && !Array.isArray(x)
  ? Object.fromEntries(Object.entries(x).sort(([a], [b]) => a.localeCompare(b))) : x);
const validWidth = n => Number.isInteger(n) && n >= 200 && n <= 3840;
const same = (a, b) => canonical(a) === canonical(b);
const plain = s => String(s).replace(/[\u0000-\u001f\u007f-\u009f]/g, '');

function insist(condition, label, message) {
  if (!condition) throw Error(label + ': ' + message);
}

function collect(rows, label, min, max, category) {
  insist(Array.isArray(rows), label, 'missing ' + category + ' measurements');
  const byWidth = new Map();
  for (const row of rows) {
    const w = row?.width;
    insist(validWidth(w) && w >= min && w <= max && !byWidth.has(w) && Array.isArray(row.findings),
      label, 'invalid or duplicate ' + category + ' width');
    const ids = new Map();
    for (const f of row.findings) {
      insist(f && /^S[1-6](?:\.[1-3])?$/.test(f.rule || '') && typeof f.code === 'string' && f.code &&
        typeof f.selector === 'string' && (!f.other || typeof f.other === 'string') &&
        ['hard','advisory','review'].includes(f.severity),
        label, 'invalid ' + category + ' finding');
      insist((f.rule === 'S6') === (category === 'text spacing'), label, 'wrong finding category');
      if (f.severity === 'hard') ids.set(findingId(f), f);
    }
    byWidth.set(w, ids);
  }
  return byWidth;
}

function validated(run, label) {
  const c = run?.runConfig;
  const validUrl = val => typeof val === 'string' && /^https?:\/\//.test(val);
  insist(run?.format === REPORT_FORMAT && /^[0-9a-f]{64}$/.test(run.scanner || ''), label, 'needs an evidence report from the current scanner format; rerun both');
  insist(c && validWidth(c.min) && validWidth(c.max) && c.max >= c.min &&
    Number.isInteger(c.settle) && c.settle >= 100 && c.settle <= 3000 &&
    typeof c.checkMenus === 'boolean' && typeof c.breakpointAware === 'boolean' &&
    Array.isArray(c.hide) && c.hide.every(v => typeof v === 'string') &&
    Array.isArray(c.thresholds) && c.thresholds.every(v => typeof v === 'number' && v >= 1 && v <= 10000),
    label, 'missing or invalid run settings');
  insist(Number.isInteger(run.height) && run.height >= 250 && run.height <= 2400 &&
    Number.isInteger(run.step) && run.step >= 1 && run.step <= 512 &&
    run.exhaustive === (run.step === 1) &&
    validUrl(run.url) && validUrl(run.requestedUrl) &&
    ['chromium','webkit'].includes(run.browser?.engine) && typeof run.browser?.version === 'string' && run.browser.version,
    label, 'missing or invalid sweep identity');
  insist(run.readiness?.domReady === true && run.readiness?.fontsReady === true &&
    run.readiness?.sampledLargePage === false, label,
    'page or fonts did not settle, or layout was sampled because of page size');
  insist(run.safety?.unchangedUrl === true && run.safety?.formAttempts === 0 &&
    run.safety?.attemptedNavigations === 0 && run.safety?.blockedRequests === 0, label,
    'page navigation, form attempt or blocked write can invalidate the comparison');
  const layout = collect(run.layout, label, c.min, c.max, 'layout');
  const stress = collect(run.stress, label, c.min, c.max, 'text spacing');
  insist(Array.isArray(run.widths) && same([...layout.keys()].sort((a,b)=>a-b), [...run.widths].sort((a,b)=>a-b)),
    label, 'recorded widths do not agree with actual layout observations');
  insist(Array.isArray(run.sampledWidths) && new Set(run.sampledWidths).size === run.sampledWidths.length &&
    run.sampledWidths.every(w => validWidth(w) && layout.has(w)) &&
    widthsFor(c.min,c.max,run.step).every(w => run.sampledWidths.includes(w)), label, 'requested initial widths are missing');
  insist(same([...stress.keys()].sort((a,b)=>a-b), CHECKPOINTS.filter(w=>w>=c.min&&w<=c.max)),
    label, 'expected text-spacing checkpoints are missing');
  return {layout, stress};
}

export function compareRuns(before, after) {
  const base = validated(before, 'Baseline'), current = validated(after, 'Current');
  for (const k of ['requestedUrl', 'url', 'browser', 'scanner', 'height', 'step', 'exhaustive', 'runConfig']) {
    insist(same(before[k],after[k]), 'Comparison', k + ' differs; rerun both under the same scope and browser build');
  }
  const newHard = [], unverified = [];
  for (const channel of ['layout','stress']) {
    for (const [width, findings] of current[channel]) {
      const original = base[channel].get(width);
      for (const [id, finding] of findings) {
        if (!original) unverified.push({width, finding, channel});
        else if (!original.has(id)) newHard.push({width,finding,channel});
      }
    }
  }
  const missingWidths = before.widths.filter(width => !current.layout.has(width));
  return {newHard, unverified, missingWidths, commonWidths: [...base.layout.keys()].filter(w=>current.layout.has(w)).length};
}

function summarize(label, entries) {
  const groups = new Map();
  for (const {width, finding, channel} of entries) {
    const k = JSON.stringify([channel, findingId(finding)]);
    if (!groups.has(k)) groups.set(k,{finding,channel,widths:[]});
    groups.get(k).widths.push(width);
  }
  for (const {finding,channel,widths} of [...groups.values()].slice(0,25)) {
    const displayed = widths.sort((a,b)=>a-b).slice(0,12).join(', ');
    console.log(label + ': ' + plain(finding.rule) + ' ' + plain(finding.code) + ' ' + plain(finding.selector) +
      ' at ' + displayed + (widths.length>12?' …':'') + ' px (' + widths.length + ' ' + channel + ' observations)');
  }
  if(groups.size>25)console.log(label+': '+(groups.size-25)+' additional finding identities.');
}

async function main(){
  const [prior,current,...rest]=process.argv.slice(2);
  if(prior==='--help'&&!current) {
    console.log('Usage: node gate.mjs BASELINE_JSON CURRENT_JSON [inputs from sweep.mjs]');
    console.log('Exit 0: no newly verified hard findings. 1: new findings. 2: inconclusive or incompatible.');
    return;
  }
  if(!prior||!current||rest.length)throw Error('Usage: node gate.mjs BASELINE_JSON CURRENT_JSON');
  const result=compareRuns(...await Promise.all([prior,current].map(async p=>JSON.parse(await readFile(p,'utf8')))));
  summarize('New hard finding',result.newHard);
  summarize('No matching baseline measurement',result.unverified);
  if(result.missingWidths.length)console.log('Current sweep omitted '+result.missingWidths.length+' previously measured widths. Repeat with --compare.');
  if(result.unverified.length)console.log('Re-run both with the same explicit --breakpoint values or --exhaustive to verify these widths.');
  process.exitCode=result.newHard.length?1:(result.unverified.length||result.missingWidths.length)?2:0;
  if(process.exitCode===0)console.log('No newly verified hard findings at '+result.commonWidths+' shared viewport widths and matching text-spacing checkpoints.');
}
if(process.argv[1]&&import.meta.url===pathToFileURL(resolve(process.argv[1])).href)
 main().catch(e=>{console.error(e.message);process.exitCode=2;});
