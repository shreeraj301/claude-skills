// Media-query width thresholds only: never guess a container or device width.
const DIRECT = /^\s*(?:min-width|max-width|width)\s*:\s*(\d+(?:\.\d+)?)\s*px\s*$/i;
const WIDTH_SIDE = /^\s*width\s*(?:[<>]=?|=)\s*(\d+(?:\.\d+)?)\s*px\s*$/i;
const LEFT = /^\s*(\d+(?:\.\d+)?)\s*px\s*(?:[<>]=?|=)\s*width\s*(?:(?:[<>]=?|=)\s*(\d+(?:\.\d+)?)\s*px)?\s*$/i;

export function mediaThresholds(queries) {
  const out = new Set();
  for (const query of queries) for (const [, clause] of query.matchAll(/\(([^()]*)\)/g)) {
    const match = DIRECT.exec(clause) || WIDTH_SIDE.exec(clause) || LEFT.exec(clause);
    if (match) for (const num of match.slice(1).filter(Boolean)) out.add(Number(num));
  }
  return [...out].sort((a, b) => a - b);
}

export function boundaryProbes(thresholds, min, max) {
  const probes = new Set();
  for (const n of thresholds) for (let w = Math.floor(n) - 1; w <= Math.ceil(n) + 1; w++) {
    if (w >= min && w <= max) probes.add(w);
  }
  return [...probes].sort((a, b) => b - a);
}

export async function discoverMedia(page) {
  return page.evaluate(() => {
    const queries = new Set(), seen = new Set();
    let unreadable = 0;
    const remember = media => { if (media?.mediaText) queries.add(media.mediaText); };
    const walk = rules => {
      for (const rule of rules) {
        // CSSMediaRule and CSSImportRule expose MediaList. @container does not.
        remember(rule.media);
        if (rule.type === CSSRule.IMPORT_RULE) {
          if (rule.styleSheet) visit(rule.styleSheet);
        } else if (rule.cssRules) walk(rule.cssRules);
      }
    };
    const visit = sheet => {
      if (seen.has(sheet)) return;
      seen.add(sheet);
      remember(sheet.media);
      try { walk(sheet.cssRules); } catch { unreadable++; }
    };
    for (const sheet of [...document.styleSheets, ...(document.adoptedStyleSheets || [])]) visit(sheet);
    return { queries: [...queries], unreadable };
  });
}
