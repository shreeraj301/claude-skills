import { mkdir } from 'node:fs/promises';
import { join } from 'node:path';
import { localBase, localPath, slug, sandbox } from './safety.mjs';
import { collect } from './collect_values.mjs';
import { deltaE } from './color.mjs';

export const states=['default','loading','refreshing','first-use empty','no results','full error','partial error','offline','no permission','missing data','missing images','long text','1 vs 1,000+ items','translated text','success with undo'];
export const widths=[1440,390];

export async function settle(page) {
  await page.evaluate(()=>Promise.race([document.fonts.ready,new Promise(resolve=>setTimeout(resolve,2500))]));
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  await page.waitForTimeout(120);
}
// Resolve attributes first, and reject ambiguity rather than silently using first().
async function unique(page,key){
  const primary=page.locator('[data-handoff="'+key.id+'"]');
  const count=await primary.count();
  if(count===1)return primary;
  if(count>1||!key.role||!key.name)return null;
  const fallback=page.getByRole(key.role,{name:key.name,exact:true});
  return (await fallback.count())===1?fallback:null;
}
function validate(screen){
  if(!slug(screen.id)||!screen.states||!Array.isArray(screen.states))throw Error('Each screen needs a unique slug and a state list.');
  localPath(screen.path);
  for(const s of screen.states){
    if(!states.includes(s.name)||!['BUILT','DESIGNED ELSEWHERE','NOT NEEDED','MISSING'].includes(s.status))throw Error('Invalid state name or status: '+s.name);
    if(s.status==='BUILT'){
      localPath(s.path||screen.path);
      if(!slug(s.ready)||!Array.isArray(s.keys)||!s.keys.length||s.keys.some(k=>!slug(k.id))||new Set(s.keys.map(k=>k.id)).size!==s.keys.length)
        throw Error('Each built state needs a readiness ID and unique measured key IDs.');
    }
  }
}

export async function capture(browser,origin,config,{out=null,controls=false}={}){
  const base=localBase(origin);
  if(!Array.isArray(config.screens)||!config.screens.length||new Set(config.screens.map(s=>s.id)).size!==config.screens.length)throw Error('Supply a scoped screen inventory with unique IDs.');
  config.screens.forEach(validate);
  if(!Array.isArray(config.safeGetPatterns)||!config.safeGetPatterns.length)throw Error('An explicit local GET allowlist is required.');
  for(const pattern of config.safeGetPatterns){
    const p=pattern.endsWith('*')?pattern.slice(0,-1):pattern;
    if(!p||pattern.includes('?')||pattern.includes('#')||p.includes('*')||localPath(p)!==p||pattern==='/*')
      throw Error('GET entries must be concrete same-origin paths or narrowly scoped asset prefixes.');
  }
  const records=[], interactions=[];
  if(out)await mkdir(join(out,'shots'),{recursive:true});
  for(const width of widths) for(const screen of config.screens) for(const state of screen.states.filter(s=>s.status==='BUILT')){
    const {context,page,blocked,dialogs}=await sandbox(browser,base,width,config);
    const k=screen.id+'-'+states.indexOf(state.name)+'-'+width, path=localPath(state.path||screen.path);
    const captureKey=async(local,name)=>{if(!out)return null;const file='shots/'+k+'-'+name+'.png'; if(local)await local.screenshot({path:join(out,file),animations:'disabled',timeout:5000});else await page.screenshot({path:join(out,file),animations:'disabled',timeout:5000}); return file;};
    try{
      let http=null;
      try{http=(await page.goto(new URL(path,base).href,{waitUntil:'domcontentloaded',timeout:6000}))?.status()??null;await settle(page);}catch{ /* Record missing route; do not skip state. */ }
      const ready=await unique(page,{id:state.ready});
      const present=http!==null&&http>=200&&http<300&&await ready?.isVisible()===true;
      const record={screen:screen.id,state:state.name,path,width,present,status:http,shot:await captureKey(null,'page'),keys:{},blocked,links:[],motion:[],controls:[]};
      if(present){
        for(const key of state.keys){
          const e=await unique(page,key), visible=!!e&&await e.isVisible();
          record.keys[key.id]=visible?{...await e.evaluate(collect),visible:true,shot:await captureKey(e,key.id)}:{visible:false};
        }
        record.links=await page.locator('a[href]').evaluateAll(es=>[...new Set(es.map(e=>e.href))]);
        record.links=record.links.flatMap(x=>{try{const l=new URL(x);return l.origin===base.origin?[l.pathname+l.search+l.hash]:[];}catch{return [];}});
        record.controls=await page.locator('button,a[href],input,select,textarea,[role=button],[role=link],[role=switch],summary').evaluateAll(es=>es.filter(e=>!!e.getClientRects().length&&!e.disabled&&getComputedStyle(e).visibility==='visible').map(e=>({id:e.getAttribute('data-handoff'),tag:e.localName,name:(e.getAttribute('aria-label')||e.textContent||e.getAttribute('name')||'').replace(/\s+/g,' ').trim().slice(0,80)})));
        record.motion=await page.evaluate(()=>document.getAnimations().map(a=>({
          target:a.effect?.target?.getAttribute('data-handoff'), type:a.constructor.name,
          timing:a.effect?.getTiming(), property:a.transitionProperty||a.animationName||null,
          keyframes:a.effect?.getKeyframes()||[]
        })));
      }
      records.push(record);
      if(controls&&present&&width===1440){
        for(const item of screen.actions||[]){
          if(item.state!==state.name)continue;
          if(!slug(item.id)||item.action!=='click'||item.safe!==true)continue;
          const e=await unique(page,item);
          if(!e||!await e.isVisible()){interactions.push({screen:screen.id,id:item.id,outcome:'NOT TESTED',reason:'missing or ambiguous control'});continue;}
          const before=await page.locator('body').ariaSnapshot(), url=page.url(), b=blocked.length, d=dialogs.length;
          let failure=null;
          try{await e.click({timeout:1700});await settle(page);}catch(err){failure=err.message.split('\n')[0];}
          const after=await page.locator('body').ariaSnapshot();
          const blockedNow=blocked.slice(b), changed=page.url()!==url||after!==before||dialogs.length>d;
          interactions.push({screen:screen.id,id:item.id,outcome:blockedNow.length?'BLOCKED':failure?'NOT TESTED':changed?'CHANGED':'NO CHANGE',reason:failure,blocked:blockedNow});
          // Restore starting state; the allowlist must cover this exact local path.
          await page.goto(new URL(path,base).href,{waitUntil:'domcontentloaded',timeout:6000});
          await settle(page);
        }
      }
    }finally{await context.close();}
  }
  return {widths,records,interactions};
}
const px=n=>Math.round(n*100)/100;
export function compare(expected,actual){
  if(JSON.stringify(expected.widths)!==JSON.stringify(actual.widths))throw Error('Mismatched viewport set');
  const map=new Map(), observed=new Map(actual.records.map(r=>[[r.screen,r.state,r.width].join('|'),r]));
  let checks=0;
  const add=(r,key,prop,want,got,tolerance,before,after)=>{
    const id=[r.screen,r.state,key,prop].join('|');
    if(!map.has(id))map.set(id,{screen:r.screen,state:r.state,key,property:prop,widths:[],values:[]});
    const row=map.get(id);
    row.widths.push(r.width);row.values.push({width:r.width,expected:want,found:got,tolerance,before,after});
  };
  for(const r of expected.records){
    const a=observed.get([r.screen,r.state,r.width].join('|'));
    checks++;
    if(!r.present){add(r,'(state)','baseline-state-unavailable',true,false,'reference must exist',r.shot,a?.shot);continue;}
    if(!a?.present){add(r,'(state)','state-visible',true,false,'exact',r.shot,a?.shot);continue;}
    for(const [key,e] of Object.entries(r.keys)){
      const f=a.keys[key];
      const test=(prop,want,got,tol,ok)=>{checks++;if(!ok)add(r,key,prop,want,got,tol,e.shot||r.shot,f?.shot||a.shot);};
      test(e.visible?'visible':'baseline-key-unavailable',true,e.visible?!!f?.visible:false,e.visible?'exact':'reference must exist',e.visible&&f?.visible);
      if(!e.visible||!f?.visible)continue;
      test('text',e.text,f.text,'normalized whitespace',e.text===f.text);
      for(const prop of ['fontSize','fontWeight','lineHeight','fontFamily'])test(prop,e.css[prop],f.css[prop],'exact',e.css[prop]===f.css[prop]);
      for(const prop of ['color','backgroundColor','borderTopColor']){
        const dist=e.css[prop]===f.css[prop]?0:deltaE(e.css[prop],f.css[prop]);
        test(prop,e.css[prop],f.css[prop],'ΔE00 ≤ 2; alpha exact',dist<=2);
      }
      for(const prop of ['width','height'])test(prop,px(e[prop]),px(f[prop]),'±2 CSS px',Math.abs(e[prop]-f[prop])<=2);
      const g=e.gap,h=f.gap;
      test('sibling-gap',g&&{axis:g.axis,value:px(g.value)},h&&{axis:h.axis,value:px(h.value)},'same axis, ±2 CSS px',g===h||!!g&&!!h&&g.axis===h.axis&&Math.abs(g.value-h.value)<=2);
    }
  }
  return {checks,snags:[...map.values()].map((v,i)=>({id:'S-'+String(i+1).padStart(2,'0'),...v}))};
}
