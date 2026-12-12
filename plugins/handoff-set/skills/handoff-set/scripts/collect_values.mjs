// Serialized by Playwright. Do not close over module scope.
export function collect(element) {
  const style=getComputedStyle(element), box=element.getBoundingClientRect();
  const previous=element.previousElementSibling;
  const p=previous?.getBoundingClientRect();
  const normalize=s=>String(s??'').replace(/\s+/gu,' ').trim();
  const css=Object.fromEntries(['color','backgroundColor','borderTopColor','fontFamily','fontSize','fontWeight','lineHeight','letterSpacing','paddingTop','paddingRight','paddingBottom','paddingLeft','marginTop','marginBottom','gap','borderRadius','boxShadow','zIndex','transitionProperty','transitionDuration','transitionDelay','transitionTimingFunction','animationName','animationDuration','animationTimingFunction','animationDelay'].map(k=>[k,style[k]]));
  if(['none','hidden'].includes(style.borderTopStyle)||parseFloat(style.borderTopWidth)===0)css.borderTopColor=null;
  return {text:normalize(element.innerText??element.textContent), css, width:box.width,height:box.height, gap:p&&p.width>0&&p.height>0 ? (p.right<=box.left+1 && Math.abs(p.top-box.top)<=2 ? {axis:'inline',value:box.left-p.right}:{axis:'block',value:box.top-p.bottom}) : null};
}
