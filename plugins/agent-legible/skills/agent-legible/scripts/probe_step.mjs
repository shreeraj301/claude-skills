#!/usr/bin/env node
/**
 * Participant-Mode Playwright runner for agent-legible.
 *
 * Captures paired Human Screenshots (.png) and Agent Accessibility Snapshots
 * (.yml via ariaSnapshot + .ax.json via CDP Accessibility.getFullAXTree +
 * DOM-vs-A11y delta diagnostics) while executing tasks strictly via
 * accessibility primitives (role, label, keyboard).
 *
 * Usage:
 *   node probe_step.mjs capture --url http://localhost:4173 --out run/probe
 *   node probe_step.mjs run --tasks tasks.json --out run/before --record-video
 *
 * Run mode keeps going after a STUCK step so every blocker in a task is logged
 * (later failures are marked after_stuck). Pass --stop-on-stuck to stop early.
 */

import fs from "node:fs";
import path from "node:path";
import { execSync } from "node:child_process";
import { createRequire } from "node:module";

function parseArgs(argv) {
  const [cmd, ...rest] = argv;
  const opts = { _: cmd || "" };
  for (let i = 0; i < rest.length; i++) {
    const tok = rest[i];
    if (!tok.startsWith("--")) continue;
    const key = tok.slice(2);
    const next = rest[i + 1];
    if (!next || next.startsWith("--")) {
      opts[key] = true;
    } else {
      opts[key] = next;
      i++;
    }
  }
  return opts;
}

async function loadPlaywright() {
  for (const mod of ["playwright", "playwright-core"]) {
    try {
      const m = await import(mod);
      if (m.chromium) return m;
    } catch {}
  }

  const req = createRequire(import.meta.url);
  const candidates = [];
  if (process.env.NODE_PATH) {
    for (const p of process.env.NODE_PATH.split(path.delimiter)) {
      if (p) candidates.push(p);
    }
  }
  candidates.push(path.join(process.cwd(), "node_modules"));

  const localAppData = process.env.LOCALAPPDATA || "";
  const msLinksDir = path.join(localAppData, "ms-playwright", ".links");
  if (localAppData && fs.existsSync(msLinksDir)) {
    for (const entry of fs.readdirSync(msLinksDir)) {
      try {
        const linked = fs.readFileSync(path.join(msLinksDir, entry), "utf8").trim();
        if (linked) candidates.push(path.dirname(linked));
      } catch {}
    }
  }

  try {
    const globalRoot = execSync("npm root -g", { stdio: ["ignore", "pipe", "ignore"] }).toString().trim();
    if (globalRoot) candidates.push(globalRoot);
  } catch {}

  for (const base of candidates) {
    for (const mod of ["playwright", "playwright-core"]) {
      const target = path.join(base, mod);
      if (fs.existsSync(target)) {
        const loaded = req(target);
        if (loaded.chromium) return loaded;
      }
    }
  }

  throw new Error(
    "Playwright could not be resolved. Install playwright/playwright-core locally or set NODE_PATH."
  );
}

function findSystemBrowserExecutable() {
  const paths = [
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ];
  return paths.find((p) => fs.existsSync(p)) || null;
}

async function launchBrowser(pw, headless) {
  try {
    return await pw.chromium.launch({ headless });
  } catch (err) {
    for (const channel of ["chrome", "msedge"]) {
      try {
        return await pw.chromium.launch({ headless, channel });
      } catch {}
    }
    const exe = findSystemBrowserExecutable();
    if (exe) {
      return await pw.chromium.launch({ headless, executablePath: exe });
    }
    throw err;
  }
}

/**
 * Navigate without depending on "networkidle" (sites that poll, stream or keep
 * websockets open may never reach it). Waits for DOMContentLoaded, then gives
 * "load" and a short network-quiet window a best-effort chance.
 */
async function gotoWithFallback(page, url, timeoutMs = 30000) {
  await page.goto(url, { waitUntil: "domcontentloaded", timeout: timeoutMs });
  try {
    await page.waitForLoadState("load", { timeout: Math.min(10000, timeoutMs) });
  } catch {}
  try {
    await page.waitForLoadState("networkidle", { timeout: 3000 });
  } catch {}
}

async function captureAriaSnapshot(page) {
  try {
    return await page.locator("body").ariaSnapshot({ mode: "ai" });
  } catch {
    return await page.locator("body").ariaSnapshot();
  }
}

async function collectDiagnostics(page) {
  let cdpSummary = null;
  try {
    const cdp = await page.context().newCDPSession(page);
    const ax = await cdp.send("Accessibility.getFullAXTree");
    const ignored = [];
    let interactiveCount = 0;
    const interactiveRoles = new Set([
      "button", "link", "textbox", "combobox", "listbox", "option",
      "checkbox", "radio", "switch", "tab", "menuitem", "searchbox",
    ]);
    for (const node of ax.nodes || []) {
      const role = node.role?.value;
      if (interactiveRoles.has(role) && !node.ignored) {
        interactiveCount++;
      }
      if (node.ignored && node.ignoredReasons?.length) {
        const reasons = node.ignoredReasons.map((r) => r.name).filter(Boolean);
        if (reasons.length && ignored.length < 40) {
          ignored.push({ role: role || "unknown", reasons });
        }
      }
    }
    cdpSummary = {
      total_ax_nodes: (ax.nodes || []).length,
      active_interactive_nodes: interactiveCount,
      sample_ignored: ignored.slice(0, 15),
    };
    await cdp.detach();
  } catch (e) {
    cdpSummary = { error: String(e.message || e) };
  }

  // Post-step telemetry only: compare visual interactive elements vs accessibility semantics
  const domDelta = await page.evaluate(() => {
    const isVisible = (el) => {
      const s = getComputedStyle(el);
      if (s.display === "none" || s.visibility === "hidden" || parseFloat(s.opacity) === 0) return false;
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    };

    const namelessButtons = [];
    for (const btn of document.querySelectorAll("button, [role='button'], a[href]")) {
      if (!isVisible(btn)) continue;
      const aria = (btn.getAttribute("aria-label") || "").trim();
      const labelledBy = btn.getAttribute("aria-labelledby");
      const title = (btn.getAttribute("title") || "").trim();
      const txt = (btn.innerText || "").trim();
      const alt = Array.from(btn.querySelectorAll("img[alt]")).map((i) => i.alt.trim()).join(" ").trim();
      const effectiveName = aria || alt || txt || title;
      const numericOnly = !!effectiveName && /^[\d\s×xX+•·.,:;!?/\\|-]+$/.test(effectiveName);
      if ((!aria && !labelledBy && !txt && !alt && !title) || (!aria && !labelledBy && numericOnly)) {
        const r = btn.getBoundingClientRect();
        namelessButtons.push({
          tag: btn.tagName.toLowerCase(),
          name: effectiveName,
          box: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
        });
      }
    }

    const divSoup = [];
    for (const el of document.querySelectorAll("div, span, li")) {
      if (!isVisible(el)) continue;
      const s = getComputedStyle(el);
      const hasInlineClick = el.hasAttribute("onclick");
      const hasRole = el.hasAttribute("role");
      if ((hasInlineClick || s.cursor === "pointer") && !hasRole && !el.closest("button, a, label, select")) {
        const txt = (el.innerText || "").trim().slice(0, 40);
        const r = el.getBoundingClientRect();
        divSoup.push({
          tag: el.tagName.toLowerCase(),
          text: txt,
          box: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
        });
      }
    }

    const unlabeledInputs = [];
    for (const inp of document.querySelectorAll("input, select, textarea")) {
      if (!isVisible(inp)) continue;
      const type = (inp.getAttribute("type") || "text").toLowerCase();
      if (["hidden", "submit", "button", "reset"].includes(type)) continue;
      const hasAria = !!(inp.getAttribute("aria-label") || inp.getAttribute("aria-labelledby"));
      const hasLabelFor = !!(inp.id && document.querySelector(`label[for="${CSS.escape(inp.id)}"]`));
      const wrappedLabel = !!inp.closest("label");
      if (!hasAria && !hasLabelFor && !wrappedLabel) {
        unlabeledInputs.push({
          tag: inp.tagName.toLowerCase(),
          type,
          placeholder: inp.getAttribute("placeholder") || "",
        });
      }
    }

    const hoverOnlyControls = [];
    for (const el of document.querySelectorAll("button, a, [role='button'], [role='menuitem']")) {
      const cls = typeof el.className === "string" ? el.className : "";
      const s = getComputedStyle(el);
      const hiddenByOpacity = parseFloat(s.opacity) === 0 || s.visibility === "hidden";
      if ((hiddenByOpacity || /group-hover:|hover:/.test(cls)) && !/focus-within:/.test(cls)) {
        hoverOnlyControls.push({
          tag: el.tagName.toLowerCase(),
          text: (el.innerText || el.getAttribute("aria-label") || "").trim().slice(0, 40),
        });
      }
    }

    // CSS :hover rules that reveal hidden controls (e.g. .card:hover .qa { display:block })
    const seen = new Set(hoverOnlyControls.map((h) => h.text));
    const revealRe = /(display\s*:\s*(?!none)[a-z-]+|visibility\s*:\s*visible|opacity\s*:\s*(?:1|0?\.\d+))/i;
    const walkRules = (rules) => {
      for (const rule of Array.from(rules || [])) {
        if (rule.cssRules && !rule.selectorText) {
          walkRules(rule.cssRules);
          continue;
        }
        const sel = rule.selectorText || "";
        if (!sel.includes(":hover") || sel.includes(":focus")) continue;
        if (!revealRe.test(rule.style ? rule.style.cssText : "")) continue;
        for (const part of sel.split(",")) {
          if (!part.includes(":hover")) continue;
          const target = part.replace(/:hover/g, "").trim();
          if (!target) continue;
          let els = [];
          try { els = Array.from(document.querySelectorAll(target)); } catch { continue; }
          for (const el of els) {
            if (isVisible(el)) continue;
            const interactive = el.matches("button, a[href], input, select, textarea, [role='button'], [role='menuitem'], [role='link']")
              || el.querySelector("button, a[href], input, select, textarea, [role='button'], [role='menuitem']");
            if (!interactive) continue;
            const text = (el.innerText || el.textContent || el.getAttribute("aria-label") || "").trim().slice(0, 40);
            if (seen.has(text)) continue;
            seen.add(text);
            hoverOnlyControls.push({ tag: el.tagName.toLowerCase(), text, css_rule: sel.slice(0, 80) });
          }
        }
      }
    };
    for (const sheet of Array.from(document.styleSheets)) {
      try { walkRules(sheet.cssRules); } catch {}
    }

    return {
      nameless_controls: namelessButtons,
      div_soup_controls: divSoup,
      unlabeled_inputs: unlabeledInputs,
      hover_only_controls: hoverOnlyControls,
    };
  });

  return { cdp: cdpSummary, dom_delta: domDelta };
}

async function saveStepArtifacts(page, outDir, index, meta) {
  const stem = `step_${String(index).padStart(2, "0")}`;
  const pngFile = `${stem}.png`;
  const ymlFile = `${stem}.yml`;
  const axFile = `${stem}.ax.json`;

  await page.screenshot({ path: path.join(outDir, pngFile) });
  const aria = await captureAriaSnapshot(page);
  fs.writeFileSync(path.join(outDir, ymlFile), aria.trim() + "\n", "utf8");
  const diag = await collectDiagnostics(page);
  fs.writeFileSync(path.join(outDir, axFile), JSON.stringify(diag, null, 2) + "\n", "utf8");

  return {
    ...meta,
    screenshot: pngFile,
    aria_file: ymlFile,
    ax_file: axFile,
    diagnostics_summary: {
      nameless_controls: diag.dom_delta.nameless_controls.length,
      div_soup_controls: diag.dom_delta.div_soup_controls.length,
      unlabeled_inputs: diag.dom_delta.unlabeled_inputs.length,
      hover_only_controls: diag.dom_delta.hover_only_controls.length,
    },
  };
}

async function resolveA11yLocator(page, step) {
  const exact = Boolean(step.exact);
  if (step.label) {
    return page.getByLabel(step.label, { exact });
  }
  if (step.role) {
    const opts = step.name !== undefined ? { name: step.name, exact } : {};
    return page.getByRole(step.role, opts);
  }
  if (step.text) {
    return page.getByText(step.text, { exact });
  }
  throw new Error("Step must specify label, role, or text in Participant Mode");
}

async function executeParticipantStep(page, step) {
  const timeout = Number(step.timeoutMs || 2500);
  if (step.action === "press") {
    await page.keyboard.press(step.key);
    return { status: "PASS", detail: `Pressed key ${step.key}` };
  }

  const loc = await resolveA11yLocator(page, step);
  // Give late-rendering controls (async data, transitions) a short chance to
  // appear before calling them "not exposed". Not finding one is still STUCK.
  try {
    await loc.first().waitFor({ state: "attached", timeout: Math.min(timeout, Number(step.appearMs || 2000)) });
  } catch {}
  const count = await loc.count();
  if (count === 0) {
    const targetDesc = step.label
      ? `label "${step.label}"`
      : `role=${step.role || "text"} name="${step.name ?? step.text ?? ""}"`;
    return {
      status: "STUCK",
      reason: `Control not exposed in accessibility tree (${targetDesc}).`,
    };
  }
  if (step.nth === undefined && step.index !== undefined) step.nth = Number(step.index);
  if (count > 1 && step.nth === undefined) {
    return {
      status: "STUCK",
      reason: `Ambiguous control: ${count} matches found for ${step.label || step.name || step.role}. Add "nth" (0-based) only if the task genuinely means a specific one.`,
    };
  }

  const target = step.nth !== undefined ? loc.nth(step.nth) : loc.first();
  try {
    await target.waitFor({ state: "visible", timeout });
  } catch {
    return {
      status: "STUCK",
      reason: `Control exists in DOM/tree but remained hidden or occluded (${step.label || step.name || step.role}).`,
    };
  }

  try {
    if (step.action === "click") {
      await target.click({ timeout });
      return { status: "PASS", detail: `Clicked ${step.role || "control"} "${step.name || step.label || ""}"` };
    }
    if (step.action === "fill") {
      await target.fill(String(step.value ?? ""), { timeout });
      return { status: "PASS", detail: `Filled "${step.label || step.name}"` };
    }
    if (step.action === "selectOption") {
      const tag = await target.evaluate((el) => el.tagName.toLowerCase());
      if (tag !== "select") {
        return {
          status: "STUCK",
          reason: `Target "${step.label || step.name}" is <${tag}>, not a native <select> option list.`,
        };
      }
      await target.selectOption(String(step.value ?? ""), { timeout });
      return { status: "PASS", detail: `Selected "${step.value}" in "${step.label || step.name}"` };
    }
    if (step.action === "expectVisible") {
      return { status: "PASS", detail: `Verified "${step.name || step.label || step.text}" is visible` };
    }
    return { status: "STUCK", reason: `Unsupported Participant Mode action: ${step.action}` };
  } catch (err) {
    return { status: "STUCK", reason: String(err.message || err).split("\n")[0] };
  }
}

async function cmdCapture(opts) {
  if (!opts.url || !opts.out) throw new Error("capture requires --url and --out");
  const outDir = path.resolve(opts.out);
  fs.mkdirSync(outDir, { recursive: true });
  const headless = opts.headless !== "false";
  const pw = await loadPlaywright();
  const browser = await launchBrowser(pw, headless);

  try {
    const context = await browser.newContext({
      viewport: { width: Number(opts.width || 1280), height: Number(opts.height || 800) },
    });
    const page = await context.newPage();
    await gotoWithFallback(page, opts.url, Number(opts["timeout-ms"] || 30000));
    await page.waitForTimeout(Number(opts["wait-ms"] || 400));

    const stepRecord = await saveStepArtifacts(page, outDir, 1, {
      step: 1,
      task_id: "probe",
      goal: `Inspect initial state of ${opts.url}`,
      status: "CAPTURED",
      detail: "Initial snapshot captured in Participant Mode.",
    });

    const trace = {
      url: opts.url,
      mode: "capture",
      tasks: [],
      steps: [stepRecord],
    };
    fs.writeFileSync(path.join(outDir, "trace.json"), JSON.stringify(trace, null, 2) + "\n", "utf8");
    await context.close();
    console.log(JSON.stringify({ ok: true, out: outDir, diagnostics: stepRecord.diagnostics_summary }));
  } finally {
    await browser.close();
  }
}

async function cmdRun(opts) {
  if (!opts.tasks || !opts.out) throw new Error("run requires --tasks and --out");
  const spec = JSON.parse(fs.readFileSync(path.resolve(opts.tasks), "utf8"));
  const outDir = path.resolve(opts.out);
  fs.mkdirSync(outDir, { recursive: true });
  const headless = opts.headless !== "false";
  const recordVideo = Boolean(opts["record-video"]);
  // Default: keep going after a STUCK step so one run lists every blocker in a
  // task. Steps after the first STUCK are flagged "after_stuck" because they may
  // fail only because an earlier step did. --stop-on-stuck restores old behaviour.
  const stopOnStuck = Boolean(opts["stop-on-stuck"]);
  const navTimeout = Number(opts["timeout-ms"] || spec.timeoutMs || 30000);
  const viewport = spec.viewport || { width: 1280, height: 800 };

  const stepRecords = [];
  const taskResults = [];
  let stepIndex = 0;
  let videoPath = null;
  let fatalError = null;

  const writeTrace = () => {
    const trace = {
      url: spec.url,
      mode: "participant_run",
      stop_on_stuck: stopOnStuck,
      video: videoPath,
      tasks: taskResults,
      steps: stepRecords,
      ...(fatalError ? { error: fatalError } : {}),
    };
    fs.writeFileSync(path.join(outDir, "trace.json"), JSON.stringify(trace, null, 2) + "\n", "utf8");
  };

  let browser = null;
  try {
    const pw = await loadPlaywright();
    browser = await launchBrowser(pw, headless);
    const contextOpts = { viewport };
    if (recordVideo) {
      contextOpts.recordVideo = { dir: outDir, size: viewport };
    }
    const context = await browser.newContext(contextOpts);
    const page = await context.newPage();

    for (const task of spec.tasks || []) {
      const taskUrl = task.url || spec.url;
      try {
        await gotoWithFallback(page, taskUrl, navTimeout);
        await page.waitForTimeout(350);
      } catch (err) {
        const reason = `Page did not load: ${String(err.message || err).split("\n")[0]}`;
        taskResults.push({ id: task.id, title: task.title, status: "ERROR", stuck_reason: reason, stuck_reasons: [reason] });
        writeTrace();
        continue;
      }

      stepIndex++;
      stepRecords.push(
        await saveStepArtifacts(page, outDir, stepIndex, {
          step: stepIndex,
          task_id: task.id,
          goal: `Start task: ${task.title}`,
          status: "PASS",
          detail: "Initial page loaded",
        })
      );

      const stuckReasons = [];
      for (const s of task.steps || []) {
        let res;
        try {
          res = await executeParticipantStep(page, s);
        } catch (err) {
          res = { status: "STUCK", reason: String(err.message || err).split("\n")[0] };
        }
        await page.waitForTimeout(Number(s.settleMs || 250));
        stepIndex++;
        const goalText = s.note || `${s.action} ${s.label || s.name || s.key || ""}`.trim();
        const rec = await saveStepArtifacts(page, outDir, stepIndex, {
          step: stepIndex,
          task_id: task.id,
          goal: goalText,
          action: s.action,
          status: res.status,
          detail: res.detail || res.reason || "",
          ...(stuckReasons.length && res.status !== "PASS" ? { after_stuck: true } : {}),
        });
        stepRecords.push(rec);

        if (res.status !== "PASS") {
          stuckReasons.push(res.reason);
          if (stopOnStuck) break;
        }
      }

      await page.waitForTimeout(650);
      taskResults.push({
        id: task.id,
        title: task.title,
        status: stuckReasons.length ? "STUCK" : "PASS",
        stuck_reason: stuckReasons[0] || null,
        stuck_reasons: stuckReasons,
      });
      writeTrace();
    }

    if (recordVideo) {
      const vid = page.video();
      await context.close();
      if (vid) {
        const rawVideo = await vid.path();
        const targetVideo = path.join(outDir, "video.webm");
        if (rawVideo && fs.existsSync(rawVideo)) {
          fs.renameSync(rawVideo, targetVideo);
          videoPath = "video.webm";
        }
      }
    } else {
      await context.close();
    }
  } catch (err) {
    fatalError = String(err?.message || err).split("\n")[0];
  } finally {
    if (browser) {
      try { await browser.close(); } catch {}
    }
    writeTrace();
  }

  console.log(JSON.stringify({ ok: !fatalError, out: outDir, tasks: taskResults, ...(fatalError ? { error: fatalError } : {}) }, null, 2));
  if (fatalError) process.exitCode = 1;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts._ === "capture") {
    await cmdCapture(opts);
  } else if (opts._ === "run") {
    await cmdRun(opts);
  } else {
    console.error("Usage: node probe_step.mjs <capture|run> [--url URL | --tasks FILE] --out DIR [--record-video] [--stop-on-stuck] [--timeout-ms 30000]");
    process.exit(2);
  }
}

main().catch((err) => {
  console.error(err?.stack || String(err));
  process.exit(1);
});
