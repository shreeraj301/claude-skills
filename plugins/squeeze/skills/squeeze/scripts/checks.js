// Self-contained Playwright evaluator. Receives only options, returns JSON-safe facts.
({ checks = ['S1','S2','S3','S4','S5'], inventory = false, identify = [] } = {}) => {
  const root = document.scrollingElement || document.documentElement;
  const W = document.documentElement.clientWidth, H = document.documentElement.clientHeight;
  const enabled = new Set(checks), data = [], selectors = new WeakMap(), styles = new WeakMap();
  const round = n => Math.round(n * 10) / 10;
  const cs = e => styles.get(e) || (styles.set(e,getComputedStyle(e)),styles.get(e));
  const chain = function*(e) { for(let p=e; p; p=p.parentElement) yield p; };
  const compact = s => String(s??'').replace(/\s+/g,' ').trim();
  const csID = s => CSS.escape(s);
  const sel = e => {
    if (!e) return '';
    if (selectors.has(e)) return selectors.get(e);
    let s, tag=e.localName;
    if (e.id && document.querySelectorAll('#'+csID(e.id)).length===1) s='#'+csID(e.id);
    else if (!e.parentElement || e===document.body) s=tag;
    else {
      const siblings=[...e.parentElement.children].filter(x=>x.localName===tag);
      s=sel(e.parentElement)+' > '+tag+(siblings.length>1?':nth-of-type('+(siblings.indexOf(e)+1)+')':'');
    }
    selectors.set(e,s);
    return s;
  };
  const name = e => {
    const refs=compact(e.getAttribute('aria-labelledby')).split(' ').filter(Boolean);
    const linked=compact(refs.map(x=>document.getElementById(x)?.textContent||'').join(' '));
    return (linked || compact(e.getAttribute('aria-label'))
      || compact([...(e.labels||[])].map(l=>l.textContent).join(' '))
      || compact(e.getAttribute('alt'))
      || compact(e.innerText || e.textContent) || compact(e.title)
      || (e.matches('input[type=button],input[type=submit],input[type=reset]')?compact(e.getAttribute('value')):'') || compact(e.getAttribute('placeholder'))).slice(0,180);
  };
  const R = r=>({left:round(r.left),right:round(r.right),top:round(r.top),bottom:round(r.bottom),width:round(r.width),height:round(r.height)});
  const box = e=>e.getBoundingClientRect();
  const edge = (r,b)=>Math.max(0,b.left-r.left,r.right-b.right);
  const clipping = v=>['hidden','clip','auto','scroll'].includes(v);
  const scrollable = v=>v==='auto'||v==='scroll';
  const shown = e => e.checkVisibility?.({opacityProperty:true,visibilityProperty:true,contentVisibilityAuto:true}) ??
      (e.getClientRects().length>0 && cs(e).visibility==='visible' && cs(e).opacity!=='0');
  const visible = e => shown(e) && box(e).width>0 && box(e).height>0;
  const visuallyHidden = e => {
    const r=box(e),s=cs(e);
    return s.clipPath==='inset(50%)' ||
      ((s.position==='absolute'||s.position==='fixed') && r.width<=2 && r.height<=2 && (clipping(s.overflowX)||s.clip!=='auto'));
  };
  const controlQuery='a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=switch],[role=checkbox],[role=radio],[role=tab],[role=slider],[tabindex],[onclick],[contenteditable=true]';
  const semantic = e => e.matches(controlQuery) && (!(e.hasAttribute('tabindex') && e.tabIndex<0) || e.matches(controlQuery.replace(',[tabindex]','')));
  const invKey = (e,kind) => kind==='link'? e.getAttribute('href')+'|'+name(e) : kind==='image' ? (e.getAttribute('alt')||e.getAttribute('src')||'image') : (kind==='heading'?'':(e.getAttribute('role')||e.tagName.toLowerCase())+'|')+name(e);
  const push=(rule,code,e,{other=null,severity='hard',px=null,cause='',rect=null,scrollY=null}={})=>{
    data.push({rule,code,selector:sel(e),name:name(e),other:sel(other),severity,px,cause,rect:rect?R(rect):R(box(e)),scrollY});
  };
  const all = [...document.querySelectorAll('body *')].filter(e=>!['SCRIPT','STYLE','NOSCRIPT','TEMPLATE'].includes(e.tagName) && (e.namespaceURI!=='http://www.w3.org/2000/svg'||e.localName==='svg'));
  const big=all.length>5000;
  const elems = all.filter(e=>{
    if (!visible(e)||visuallyHidden(e)) return false;
    return !big || box(e).top < H*3 || e.parentElement?.matches('section,main,article,[role=region]') && e.parentElement.firstElementChild===e;
  });
  const controls = elems.filter(e=>(semantic(e)||typeof e.onclick==='function') && !e.matches(':disabled,[aria-disabled=true]') && !e.closest('[inert],[aria-hidden=true]'));
  const controlSet = new Set(controls);
  const notes = [];
  if(big) notes.push('Large page: sampled visible items in the first three screens and the first child of each section, main, article or region.');
  const text = [];
  if (enabled.has('S1')||enabled.has('S2')||enabled.has('S3')||enabled.has('S5')){
    const selected = new Set(elems);
    const walk = document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
    for(let n=walk.nextNode();n;n=walk.nextNode()){
      const e=n.parentElement, str=compact(n.data);
      if(!str||!selected.has(e)||e.closest('svg,script,style,noscript,textarea,select,[aria-hidden=true]')) continue;
      const rng=document.createRange(); rng.selectNodeContents(n);
      for(const r of rng.getClientRects()) if(r.width>1&&r.height>1) text.push({e,r,str});
    }
  }
  const media = e => /^(IMG|VIDEO|CANVAS|IFRAME|SVG)$/i.test(e.tagName);
  const inner = e => {
    const r=box(e), s=cs(e), p=key=>parseFloat(s[key])||0;
    return {left:r.left+p('borderLeftWidth'),right:r.right-p('borderRightWidth'),top:r.top+p('borderTopWidth'),bottom:r.bottom-p('borderBottomWidth')};
  };
  const offscreen = (e,r)=> (r.right<=0 || r.left>=W) && [...chain(e)].some(a=>a.hasAttribute('inert') || cs(a).transform!=='none' && a.getAttribute('aria-hidden')==='true');
  const locallyClipped = (e,r)=>[...chain(e.parentElement)].some(a=>a!==document.body&&a!==document.documentElement &&
        (scrollable(cs(a).overflowX)||clipping(cs(a).overflowX) && edge(r,inner(a))>1) && edge(r,inner(a))>1);
  const sizingCause = e=>{
    const s=cs(e), parent=e.parentElement && cs(e.parentElement);
    if(s.whiteSpace.includes('nowrap'))return 'Likely: white-space '+s.whiteSpace;
    if(media(e)&&s.maxWidth==='none')return 'Likely: media width exceeds its container and computed max-width is none';
    if((parseFloat(s.minWidth)||0)>W)return 'Likely: computed min-width '+s.minWidth+' exceeds the viewport';
    if(parent?.display.includes('flex')&&s.minWidth==='auto')return 'Likely: flex item has an automatic minimum width';
    if(parent?.display.includes('grid'))return 'Likely: check grid track minimum versus intrinsic content width';
    if(['absolute','fixed'].includes(s.position)||s.transform!=='none')return 'Likely: '+s.position+' positioning or transform; inspect matched inset and containing block';
    return 'Likely: check authored width, wrapping, margin and padding; computed width '+s.width;
  };
  if(enabled.has('S1')){
    const rootLocked=[document.body, document.documentElement].some(e=>['clip','hidden'].includes(cs(e).overflowX));
    const edgeBox={left:0,right:W}, out=new Map();
    const keep=(e,r)=>{
      const delta=edge(r,edgeBox);
      if(delta<1 || (media(e)&&e.localName==='svg'&&e.parentElement?.closest(controlQuery)) || locallyClipped(e,r) || (root.scrollWidth<=W+1 && offscreen(e,r)))return;
      if(!out.has(e)||out.get(e).delta<delta)out.set(e,{r,delta});
    };
    for(const e of elems)keep(e,box(e));
    for(const {e,r} of text)keep(e,r);
    // An oversized ancestor can carry every child past the viewport. A child
    // that fits inside that box is evidence of the ancestor's issue, not a
    // second cause. Keep a child that actually protrudes past the ancestor.
    const inherited=new Set(), explained=new Set();
    for(const [e,{r}] of out)for(const p of chain(e.parentElement)){
      if(!out.has(p))continue;
      const parentBox=box(p);
      if(edge(parentBox,edgeBox)>1 && edge(r,parentBox)<=1){inherited.add(e);break;}
    }
    for(const [e,{delta}] of out)if(!inherited.has(e))for(const p of chain(e.parentElement)){
      if(out.has(p) && out.get(p).delta<=delta+1) explained.add(p);
    }
    const sideways=root.scrollWidth>root.clientWidth+1&&!rootLocked;
    for(const [e,{r,delta}] of out) {
      if(inherited.has(e)||explained.has(e))continue;
      if (sideways||rootLocked||root.scrollWidth>root.clientWidth) push('S1',rootLocked?'HIDDEN_OVERFLOW':'SIDEWAYS',e,{px:round(delta),rect:r,cause:sizingCause(e)});
      else push('S1','EDGE_OUTSIDE',e,{px:round(delta),rect:r,severity:'review',cause:'Outside viewport bounds without measured root scrolling; inspect whether it is intentionally off-canvas.'});
    }
    if(sideways&&!data.some(d=>d.rule==='S1'&&d.severity==='hard'))push('S1','SIDEWAYS',root,{px:root.scrollWidth-root.clientWidth,cause:'Document is wider than the viewport; culprit not isolated. Check generated content or layout outside the sample.'});
  }
  const block = e => {
    for(const p of chain(e)){
      if(p===document.body)return p;
      if(!/^(inline|contents|ruby)$/.test(cs(p).display))return p;
    }
    return document.body;
  };
  if(enabled.has('S3')){
    for(const {e,r} of text){
      const b=block(e), pb=inner(b), horizontal=edge(r,pb), s=cs(b);
      if(b===document.body||b===document.documentElement)continue;
      const outsideY = Math.max(0,pb.top-r.top,r.bottom-pb.bottom);
      const yOverflow=outsideY>1&&b.scrollHeight>b.clientHeight+1;
      for(const p of chain(b)){
        if(p===document.body||p===document.documentElement)break;
        const q=cs(p), boundary=inner(p), dx=edge(r,boundary);
        const dy=Math.max(0,boundary.top-r.top,r.bottom-boundary.bottom);
        const clipX=clipping(q.overflowX)&&dx>1&&p.scrollWidth>p.clientWidth+1;
        const clipY=clipping(q.overflowY)&&dy>1&&p.scrollHeight>p.clientHeight+1;
        if (!clipX&&!clipY) {
          if(p!==b)continue;
          if(horizontal>1||yOverflow){
            // Text set with tight leading (line-height under ~1.2) has glyph boxes taller than its
            // line boxes, so a few px of vertical overhang scale with font size and are not clipping.
            // text-box-trim (text-box: trim-both cap alphabetic) deliberately shrinks the box to the
            // cap height, so glyphs overhang it by design; allow more vertical room in that case.
            const trimmed=[s,cs(e)].some(x=>{const v=x.textBoxTrim||x.getPropertyValue('text-box-trim');return v&&v!=='none';});
            const fontEdge=horizontal<=1&&outsideY<=Math.max(4,(trimmed?0.6:0.35)*(parseFloat(cs(e).fontSize)||16));
            push('S3',fontEdge?'TEXT_EDGE_METRICS':'SPILL',b,{px:round(Math.max(horizontal,outsideY)),rect:r,severity:fontEdge?'review':'hard',cause:fontEdge?'Small vertical line-box overhang with no observed clipping; visually verify the ink.':sizingCause(b)});
          }
          continue;
        }
        if(clipX&&scrollable(q.overflowX)||clipY&&scrollable(q.overflowY))break;
        const ctl=[...chain(e)].find(a=>controlSet.has(a));
        if(q.textOverflow==='ellipsis'||parseFloat(q.webkitLineClamp)>0){
          if(ctl){
            const declared=compact(ctl.getAttribute('aria-label')) || compact((ctl.getAttribute('aria-labelledby')||'').split(/\s+/).map(id=>document.getElementById(id)?.textContent).join(' '));
            // CSS ellipsis does not remove the real DOM text from the accessibility name.
            if(!name(ctl)||declared&&!declared.includes(compact(e.textContent)))push('S3','LABEL_TRUNCATED',ctl,{px:round(Math.max(dx,dy)),rect:r,cause:'Likely: ellipsis/line clamp and the full label was not found in the accessible name.'});
          } else push('S3','TRUNCATED_DATA',b,{severity:'advisory',px:round(Math.max(dx,dy)),rect:r,cause:'Text intentionally ellipsized or line-clamped; review whether all content is reachable.'});
        }else push('S3','CLIPPED',p,{px:round(Math.max(dx,dy)),rect:r,cause:'Measured clipping from computed overflow and scroll dimensions.'});
        break;
      }
    }
    for(const e of controls.filter(e=>e.matches('input:not([type=button]):not([type=submit]),textarea,select'))){
      if(e.scrollWidth>e.clientWidth+1 && !scrollable(cs(e).overflowX))push('S3','NATIVE_CONTROL_TEXT',e,{severity:'review',px:e.scrollWidth-e.clientWidth,cause:'Native control internals cannot be measured with DOM text ranges.'});
    }
  }
  if(enabled.has('S2')){
    const boxes=text.map(x=>({...x,control:false})).concat(controls.map(e=>({e,r:box(e),control:true}))).sort((a,b)=>a.r.top-b.r.top);
    const decorative=e=>e.getAttribute('aria-hidden')==='true'&&cs(e).pointerEvents==='none'&&!compact(e.textContent);
    const badge=(a,b)=>a.control&&a.r.width<24&&a.r.height<24&&cs(a.e).position==='absolute'&&a.e.parentElement===b.e.parentElement;
    for(let i=0;i<boxes.length;i++){
      const a=boxes[i];
      for(let j=i+1;j<boxes.length&&boxes[j].r.top+2<a.r.bottom;j++){
        const b=boxes[j];
        if(a.e===b.e||a.e.contains(b.e)||b.e.contains(a.e))continue;
        if(locallyClipped(a.e,a.r)||locallyClipped(b.e,b.r))continue;
        const l=Math.max(a.r.left,b.r.left),t=Math.max(a.r.top,b.r.top),r=Math.min(a.r.right,b.r.right),d=Math.min(a.r.bottom,b.r.bottom);
        if(r-l<=2||d-t<=2)continue;
        const [p,q]=sel(a.e)<=sel(b.e)?[a,b]:[b,a];
        const leading=!a.control&&!b.control&&(d-t)<=Math.max(4,0.35*Math.max(parseFloat(cs(a.e).fontSize)||16,parseFloat(cs(b.e).fontSize)||16))&&(r-l)>(d-t);
        const review=leading||decorative(a.e)||decorative(b.e)||badge(a,b)||badge(b,a);
        push('S2',leading?'TEXT_LEADING_TOUCH':'OVERLAP',p.e,{other:q.e,severity:review?'review':'hard',px:round(Math.min(r-l,d-t)),rect:{left:l,top:t,right:r,bottom:d,width:r-l,height:d-t},cause:leading?'Glyph boxes of tightly set text touch by '+round(d-t)+' px with no clipping; visually check that letters do not collide.':'Measured intersection '+round(r-l)+' × '+round(d-t)+' px; inspect wrapping, row height and positioning.'});
      }
    }
    const mediaBoxes=elems.filter(media).map(e=>[e,box(e)]);
    for(const {e,r} of text)for(const [m,b] of mediaBoxes)
      if(Math.min(r.right,b.right)-Math.max(r.left,b.left)>2&&Math.min(r.bottom,b.bottom)-Math.max(r.top,b.top)>2)
        push('S2','TEXT_OVER_MEDIA',e,{other:m,severity:'advisory',rect:r,cause:'Review text contrast and intended layering visually.'});
  }
  if(enabled.has('S4')){
    const inlineLink=e=>e.matches('a[href]')&&cs(e).display==='inline'&&!!e.parentElement?.closest('p,li,[role=paragraph]')&&compact(e.parentElement.textContent)!==compact(e.textContent);
    if(W<=600){
      for(const e of controls){
        const r=box(e);
        if(inlineLink(e))continue;
        if(r.width<44||r.height<44)push('S4.1','BELOW_44',e,{severity:'advisory',px:round(Math.min(r.width,r.height)),cause:'Optional 44 px comfort check; not a WCAG failure.'});
        if(r.width>=24&&r.height>=24)continue;
        const x=(r.left+r.right)/2,y=(r.top+r.bottom)/2;
        const conflict=controls.find(k=>{
          if(k===e||inlineLink(k)||k.contains(e)||e.contains(k))return false;
          const b=box(k);
          if(b.width<24||b.height<24)return Math.hypot(x-(b.left+b.right)/2,y-(b.top+b.bottom)/2)<24;
          return Math.hypot(Math.max(0,b.left-x,x-b.right),Math.max(0,b.top-y,y-b.bottom))<12;
        });
        if(conflict)push('S4.1','SMALL_TARGET',e,{other:conflict,px:round(Math.min(r.width,r.height)),cause:'Measured '+round(r.width)+' × '+round(r.height)+' px; fails the geometric 24 px spacing check. Review WCAG exceptions.'});
      }
    }
    const sx=scrollX,sy=scrollY,blockedOverlays=elems.some(e=>['sticky','fixed'].includes(cs(e).position));
    const visibleControlRects=controls.flatMap(e=>[...e.getClientRects()].slice(0,1));
    if(controls.length && (blockedOverlays || visibleControlRects.some(r=>r.bottom>H)|| visibleControlRects.some(r=>r.top>=0))){
      try{
        for(const e of controls){
          if(cs(e).pointerEvents==='none'||offscreen(e,box(e)))continue;
          const isOverlay=['fixed','sticky'].includes(cs(e).position);
          for(const align of blockedOverlays?['center','start']:['center']){
            const before=box(e);
            // Scroll the document, not a carousel's own viewport.
            if(!isOverlay)window.scrollTo({left:sx,top:scrollY+before.top-(align==='center'?(H-before.height)/2:0),behavior:'instant'});
            const r=[...e.getClientRects()][0]||box(e), x=(r.left+r.right)/2, y=(r.top+r.bottom)/2;
            const hit=x>=0&&x<W&&y>=0&&y<H&&document.elementFromPoint(x,y);
            if(!hit||e===hit||e.contains(hit)||hit.contains(e))continue;
            if(locallyClipped(e,r))continue;
            push('S4.2',align==='start'?'COVERED_AT_TOP':'COVERED',e,{other:hit,rect:r,scrollY,severity:align==='start'?'review':'hard',px:round(Math.min(r.width,r.height)),cause:'Center hit-test returns '+sel(hit)+' after '+align+' alignment. This does not test keyboard focus coverage.'});
            break;
          }
        }
      }finally{window.scrollTo({left:sx,top:sy,behavior:'instant'});}
    }
  }
  if(enabled.has('S5')){
    const paragraphs=new Map();
    for(const {e,r} of text){
      const p=e.closest('p,li,[role=paragraph]')||block(e);
      if(p===document.body || semantic(p)|| (p.querySelector('p,li,[role=paragraph]')&&!p.matches('p,[role=paragraph]')))continue;
      if(!paragraphs.has(p))paragraphs.set(p,[]);
      const tops=paragraphs.get(p);
      if(!tops.some(top=>Math.abs(top-r.top)<=2))tops.push(r.top);
    }
    for(const [e,tops] of paragraphs){
      const length=[...compact(e.innerText)].length;
      // Count only prose, not nav or text-like UI.
      if(length<120||e.closest('nav,form,button,pre,code,[role=menu],h1,h2,h3,h4,h5,h6,[role=heading]'))continue;
      const n=round(length/tops.length), min=W>=600?30:20;
      if(n>90&&W>=600||n<min)push('S5',n>90?'LINE_TOO_LONG':'LINE_TOO_SHORT',e,{px:null,cause:'Measured '+n+' characters per line on '+tops.length+' lines (design threshold, not a WCAG verdict).'});
      else if(n<45||n>75)push('S5','LINE_MEASURE',e,{severity:'advisory',cause:'Measured '+n+' characters per line; compare against the 45 to 75 reading heuristic as appropriate.'});
    }
  }
  const reach=e=>{
    const r=box(e);
    return visible(e)&&!visuallyHidden(e)&&!e.closest('[inert],[aria-hidden=true]')&&!offscreen(e,r)&&r.right>0&&r.left<W&&!locallyClipped(e,r);
  };
  const items=inventory ? all.filter(e=>semantic(e)||e.matches('h1,h2,h3,h4,h5,h6,[role=heading],img,[role=img]')).map(e=>{
    const kind=e.matches('a[href]')?'link':e.matches('img,[role=img]')?'image':e.matches('h1,h2,h3,h4,h5,h6,[role=heading]')?'heading':'control';
    return {kind,key:invKey(e,kind),selector:sel(e),name:name(e),reachable:reach(e)};
  }) : [];
  const positions=identify.flatMap(s=>{try{const e=document.querySelector(s);return e&&visible(e)?[{selector:s,rect:R(box(e))}]:[];}catch{return [];}});
  const unique=new Map();
  for(const d of data){
    const id=[d.rule,d.code,d.selector,d.other,d.severity].join('|');
    if(!unique.has(id)||(d.px??0)>(unique.get(id).px??0))unique.set(id,d);
  }
  return {width:innerWidth, viewportWidth:W, rootScroll:root.scrollWidth, findings:[...unique.values()],inventory:items,positions,notes};
}
