/** Runs in the page. These are candidates, not decisions. */
export function textCandidates() {
  const norm = s => s?.replace(/\s+/g, ' ').trim() ?? '';
  const visible = e => e.getClientRects().length && getComputedStyle(e).visibility === 'visible' && Number(getComputedStyle(e).opacity) > 0;
  const protectedRegion = 'nav,table,form label,h1,h2,h3,h4,h5,h6,button,a,[role=button],[role=alert],[role=status],[role=log],[aria-live],select,textarea,[aria-describedby]';
  const words = /\b(click|tap|press|here you can|use this|welcome|great job)\b/i;
  const found = [];
  for (const e of document.querySelectorAll('p,small,span,div,aside,footer')) {
    if (!visible(e) || e.closest(protectedRegion) || e.querySelector('p,small,span,div,aside,footer,button,a,input')) continue;
    const line = norm(e.innerText);
    if (!line || line.length > 400) continue;
    const preceding = e.previousElementSibling, following = e.nextElementSibling;
    const around = [preceding, following].find(n => n?.matches('h1,h2,button,[role=button],input,select,textarea,label'));
    const style = getComputedStyle(e);
    const smaller = around && parseFloat(style.fontSize) <= parseFloat(getComputedStyle(around).fontSize) * 0.85;
    const quiet = around && style.color !== getComputedStyle(around).color;
    const eyebrow = following?.matches('h1,h2') && (/^[A-Z\d\s-]+$/.test(line) || parseFloat(style.letterSpacing) > 1 || smaller);
    const inBanner = !!e.closest('aside,footer,[role=banner]');
    if (!(words.test(line) || eyebrow || smaller || quiet || inBanner)) continue;
    found.push({line, nearby: norm(around?.innerText || around?.getAttribute('aria-label')), reason: eyebrow ? 'eyebrow' : inBanner ? 'banner/footer' : words.test(line) ? 'instruction/filler marker' : 'supporting style', fontSize: style.fontSize, color: style.color, letterSpacing: style.letterSpacing});
  }
  return found;
}
