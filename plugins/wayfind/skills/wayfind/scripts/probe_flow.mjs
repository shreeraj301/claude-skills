import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {textCandidates} from './classify_text.mjs';

const delay = ms => new Promise(r => setTimeout(r, ms));
const result = (status, evidence, code) => ({status, evidence, ...(code ? {code} : {})});
const norm = s => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const urlKey = url => new URL(url).pathname + new URL(url).search + new URL(url).hash;
const same = (seen, exp) => seen?.path === exp.path && seen.heading === exp.heading;
const loopback = u => ['localhost', '127.0.0.1', '[::1]'].includes(u.hostname);

export function classifyRestore(before, after) {
  if(!before?.documentId || !after?.documentId) return 'not-observed';
  if(before.documentId !== after.documentId) return 'new-document';
  if(after.pageShow?.count > before.pageShow?.count && after.pageShow?.persisted === true) return 'bfcache';
  if(after.pageShow?.count === before.pageShow?.count) return 'same-document';
  return 'not-observed';
}

function domFacts() {
  const clean = s => s?.replace(/\s+/g, ' ').trim() ?? '';
  const shown = e => e.getClientRects().length > 0 && e.checkVisibility({opacityProperty:true,visibilityProperty:true});
  const inView = e => { const b=e.getBoundingClientRect();return b.bottom>0&&b.top<innerHeight&&b.right>0&&b.left<innerWidth; };
  const name = e => clean((e.getAttribute('aria-labelledby') ?? '').split(/\s+/).map(id => document.getElementById(id)?.innerText).filter(Boolean).join(' ') || e.getAttribute('aria-label') || [...(e.labels || [])].map(l=>l.innerText).join(' ') || e.innerText || e.getAttribute('alt') || e.getAttribute('title') || (e.matches('input[type=submit],input[type=button]') ? (e.value || 'Submit') : ''));
  const headings = [...document.querySelectorAll('h1,[role=heading][aria-level="1"]')].filter(shown);
  const navs = [...document.querySelectorAll('nav,[role=navigation]')].filter(shown).map(nav => [...nav.querySelectorAll('a[href],[role=link],[aria-current]')].filter(shown).map(e=>({name:name(e),href:e.href||'',current:e.getAttribute('aria-current')||''})));
  const controls = [...document.querySelectorAll('a[href],button,input,select,textarea,[role=button],[role=link],[role=textbox],[role=combobox],[role=checkbox],[role=radio],h1,h2,h3,h4,h5,h6,[role=heading]')].filter(e=>!e.matches('input[type=hidden]')).map(e=>[e.getAttribute('role')||e.tagName.toLowerCase(),e.getAttribute('type')||'',name(e),e.getAttribute('href')||'',e.getAttribute('name')||'',e.getAttribute('aria-level')||'']);
  const primary = [...document.querySelectorAll('button,[role=button],input[type=submit],[data-primary]')].filter(e=>shown(e)&&inView(e)&&!e.closest('header,nav,[role=navigation],[role=banner]')).map(e=>{
    const fill=getComputedStyle(e).backgroundColor;
    let parent=e.parentElement;
    while(parent && /^(transparent|rgba\(0, 0, 0, 0\))$/.test(getComputedStyle(parent).backgroundColor)) parent=parent.parentElement;
    const submit=e.matches('input[type=submit],button[type=submit],button:not([type])')&&!!e.form;
    return {name:name(e),target:e.getAttribute('href')||e.getAttribute('formaction')||'',fill,explicit:submit||e.hasAttribute('data-primary'),filled:!/^(transparent|rgba\(0, 0, 0, 0\))$/.test(fill)&&fill!==(parent?getComputedStyle(parent).backgroundColor:'rgb(255, 255, 255)')};
  }).filter(e=>e.explicit||e.filled);
  return {heading:clean(headings[0]?.innerText), firstHeadings:headings.filter(inView).map(name).filter(Boolean),
    title:document.title, navs, primary, controls, scrollY, height:document.documentElement.scrollHeight, viewport:{width:innerWidth,height:innerHeight}, ariaModal:[...document.querySelectorAll('dialog[open],[aria-modal="true"]')].some(shown)};
}

function screenRules(facts, url) {
  const here = new URL(url);
  const path = u => u.pathname.replace(/\/$/,'') || '/';
  const relevant = href => {if(!href)return false;const u=new URL(href);return u.origin===here.origin&&(path(u)===path(here)||(path(u)!=='/'&&path(here).startsWith(path(u)+'/')));};
  const landmarks=facts.navs.filter(n=>n.some(e=>relevant(e.href)));
  const counts=landmarks.map(n=>n.filter(e=>['page','location','step'].includes(e.current)));
  const head=norm(facts.heading), title=norm(facts.title), lead=norm(facts.title.split(/\s[|:-]\s/)[0]);
  const match=!!(head&&title&&(title.includes(head)||(lead&&head.includes(lead))));
  const choices=new Map(facts.primary.map(p=>[p.name+'|'+p.target,p]));
  const exactlyOne=choices.size===1; const explicit=[...choices.values()].filter(p=>p.explicit).length;
  const competing=explicit>1 || (choices.size>1 && new Set([...choices.values()].map(p=>p.fill)).size===1);
  return {
    'W1.1':result(facts.firstHeadings.length===1?'Pass':'Fail', {visibleHeadings:facts.firstHeadings}),
    'W1.2':result(!counts.length?'N/A':counts.every(n=>n.length===1&&relevant(n[0].href))?'Pass':'Fail',{currentItems:counts}),
    'W1.3':result(facts.title&&facts.heading&&match?'Pass':'Fail',{title:facts.title,heading:facts.heading}),
    'W2.1':result(exactlyOne?'Pass':competing?'Fail':'Needs human check',{choices:[...choices.values()]}),
    'W2.A':result(!exactlyOne?'N/A':/^(submit|click here|continue)$/i.test([...choices.values()][0].name)?'Needs human check':'Pass','Advisory: check whether the primary label predicts what happens.'),
    'W4':result('Needs human check','Review supporting copy against the rubric.')
  };
}

function nameRx(name) { return new RegExp('^\\s*'+name.trim().replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/\s+/g,'\\s+')+'\\s*$','i'); }
function locator(page,target) { return page.getByRole(target.role,{name:nameRx(target.name)}); }
// Responsive layouts often carry two copies of a control (desktop bar and a closed mobile drawer).
// Pick the first copy a person could actually see and reach at this viewport.
async function reachable(page,target) {
  const all=await locator(page,target).all();
  for (const e of all) {
    const ok=await e.evaluate(el=>{const r=el.getBoundingClientRect();
      return r.width>0&&r.height>0&&el.checkVisibility({opacityProperty:true,visibilityProperty:true})&&r.right>0&&r.left<innerWidth;},undefined,{timeout:1000}).catch(()=>false);
    if(ok) return e;
  }
  throw Error(all.length?'"'+target.name+'" ('+target.role+') exists but no copy is visible at this viewport. It may sit behind a menu: add a step that opens the menu, or report this transition Not tested.':'No '+target.role+' named "'+target.name+'" was found.');
}

async function safeClick(page,target,origin,beforeClick) {
  if(!target?.safe || !['button','link','tab'].includes(target.role) || typeof target.name!=='string') throw Error('An agreed non-mutating role/name click is required.');
  if (/\b(delete|remove|pay|purchase|buy|send|publish|submit|confirm order|log ?out|sign ?out|unsubscribe)\b/i.test(target.name)) throw Error('Stopped before a potentially mutating click.');
  const e=await reachable(page,target);
  const allowed=await e.evaluate((e,origin)=>{
    const anchor=e.closest('a[href]');
    if(anchor){ const u=new URL(anchor.href);return u.origin===origin&&!anchor.hasAttribute('download')&&(!anchor.target||anchor.target==='_self');}
    return ['localhost','127.0.0.1','[::1]'].includes(new URL(origin).hostname) && !e.closest('form') && !e.matches('input[type=submit],button[type=submit]');
  },origin,{timeout:1800});
  if(!allowed)throw Error('Stopped before a form, download, new tab, external destination, or public non-link control.');
  if(beforeClick){await e.scrollIntoViewIfNeeded({timeout:1500});await beforeClick();}
  try { await e.click({timeout:2500}); }
  catch(err) {
    // Smooth-scroll libraries can pull the page back while Playwright scrolls, so the
    // control never settles in view. Bring it to the centre instantly and retry once.
    if(err.name!=='TimeoutError') throw err;
    await e.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
    await page.waitForTimeout(400);
    if(beforeClick) await beforeClick();
    try { await e.click({timeout:2500}); }
    catch(err2) { if(err2.name!=='TimeoutError') throw err2; await e.evaluate(el=>el.click()); }
  }
}

async function observed(page) {
  try { return await page.evaluate(()=>({url:location.href,path:location.pathname+location.search+location.hash,
    heading:[...document.querySelectorAll('h1,[role=heading][aria-level="1"]')].find(e=>e.getClientRects().length&&getComputedStyle(e).visibility==='visible')?.innerText.replace(/\s+/g,' ').trim()||'',
    key:window.navigation?.currentEntry?.key||null,
    documentId:window.__wayfindLifecycle?.id||null, pageShow:window.__wayfindLifecycle?.pageShow||null,
    type:performance.getEntriesByType('navigation')[0]?.type||null,
    notRestored:performance.getEntriesByType('navigation')[0]?.notRestoredReasons?.reasons?.map(r=>r.reason)||null})); }
  catch { return null; }
}

async function waitFor(page,expected,timeout=2000) {
  const end=Date.now()+timeout;
  let latest=null;
  do { latest=await observed(page) || latest; if(same(latest,expected))return latest; await delay(55); } while(Date.now()<end);
  return latest;
}

async function stableReturn(page, accepts, departed, {wait=2000,dwell=1500}={}) {
  let terminal=null, entered=false, bounced=false;
  const deadline=Date.now()+wait;
  do{
    terminal=await observed(page)||terminal;
    if(accepts(terminal)){entered=true;break;}
    await delay(55);
  }while(Date.now()<deadline);
  if(entered){
    const end=Date.now()+dwell;
    while(Date.now()<end){
      terminal=await observed(page)||terminal;
      if(same(terminal,departed)&&!accepts(terminal)){bounced=true;break;}
      await delay(65);
    }
  }
  return {terminal,returned:entered&&accepts(terminal),bounced};
}

async function back(page) {
  // The observed URL, visible frame and lifecycle decide the outcome, not
  // whether Playwright receives a fresh navigation response for history Back.
  try { await page.goBack({waitUntil:'commit',timeout:1200}); }
  catch(e){if(e.name!=='TimeoutError'&&!/ERR_ABORTED|Execution context was destroyed|Navigation interrupted/.test(e.message))throw e;}
}

export function classifyLanding(landing,returned,from,to,prior,origin,trapped) {
  if(trapped)return 'BACK_TRAP';
  if(landing?.url&&new URL(landing.url).origin!==origin)return 'LEFT_APP';
  if(returned)return null;
  if(prior&&same(landing,prior))return 'SKIPPED';
  if(same(landing,to))return 'NO_ENTRY';
  if(landing?.path===from.path)return 'HEADING_NOT_RESTORED';
  return landing?'WRONG_DESTINATION':'LEFT_APP';
}

async function fieldValue(e, role) {
  if(['checkbox','radio'].includes(role))return e.isChecked({timeout:1000});
  return e.inputValue({timeout:1000});
}
async function seed(page,fields,enabled,focus) {
  if((fields.length||focus)&&(!enabled||!loopback(new URL(page.url())))) throw Error('Safe dummy fields and focus probes require an explicitly confirmed loopback fixture.');
  const data=[];
  for(const f of fields) {
    if(!['textbox','searchbox','combobox','checkbox','radio'].includes(f.role))throw Error('Unsupported dummy field role.');
    const e=locator(page,f);
    const type=await e.evaluate(e=>({tag:e.tagName,type:e.type||''}),undefined,{timeout:1000});
    if(!['INPUT','SELECT','TEXTAREA'].includes(type.tag)||!['','text','search','number','tel','url','checkbox','radio','textarea','select-one','select-multiple'].includes(type.type))throw Error('Stopped before an unsupported or sensitive input.');
    if(f.role==='checkbox') await e.setChecked(f.value===true,{timeout:1500});
    else if(f.role==='radio') {if(f.value!==true)throw Error('Specify true to select a dummy radio.');await e.check({timeout:1500});}
    else if(type.tag==='SELECT') await e.selectOption(String(f.value),{timeout:1500});
    else await e.fill(String(f.value),{timeout:1500});
    data.push({f,value:await fieldValue(e,f.role)});
  }
  const position = await page.evaluate(async ()=>{
    const height=document.documentElement.scrollHeight;
    window.scrollTo({top:(height-innerHeight)*.6,behavior:'instant'});
    await new Promise(requestAnimationFrame);
    return {y:scrollY,height,scrollable:height>innerHeight};
  });
  if (focus) {
    if (!fields.some(f=>f.role===focus.role&&f.name===focus.name))
      throw Error('Focus must refer to a declared dummy field by exact role and name.');
    const focused=await locator(page,focus).evaluate(e=>{e.focus({preventScroll:true});return e===document.activeElement;},undefined,{timeout:1500});
    if(!focused)throw Error('Could not focus the declared dummy field before navigation.');
  }
  return {data,position,focus};
}

async function returnState(page,seeded){
  const fields=[];
  for(const {f,value} of seeded.data){
    let got;
    try{got=await fieldValue(locator(page,f),f.role);}catch{got=null;}
    fields.push({field:f.name,expected:value,actual:got});
  }
  const actual=await page.evaluate(()=>({y:scrollY,focus:document.activeElement?.tagName||'none'}));
  const expected=seeded.focus?.name??null;
  let matches=null;
  if(seeded.focus){try{matches=await locator(page,seeded.focus).evaluate(e=>e===document.activeElement,undefined,{timeout:1000});}catch{matches=false;}}
  const scroll={expected:seeded.position.y,actual:actual.y,tolerance:Math.round(seeded.position.height*.05),applicable:seeded.position.scrollable};
  const focus={expected,matched:matches,actualTag:actual.focus};
  const codes=[...(fields.some(f=>f.expected!==f.actual)?['STATE_LOST']:[]),...(scroll.applicable&&Math.abs(scroll.actual-scroll.expected)>scroll.tolerance?['SCROLL_LOST']:[]),...(matches===false?['FOCUS_LOST']:[])];
  return {fields,scroll,focus,codes};
}

async function backControl(page, override) {
  const names=/^(?:go )?back$|^(?:←|‹|<)(?:\s|$)/i;
  const choices=override?[locator(page,override)] : (await Promise.all(['button','link'].map(r=>page.getByRole(r,{name:names}).all()))).flat();
  const prev=await page.getByRole('link').all();
  if(!override)for(const e of prev)if((await e.getAttribute('rel'))?.split(/\s+/).includes('prev')&&!(await e.ariaSnapshot()).match(/(?:Go )?Back|"[←‹<]/i))choices.push(e);
  const visible=[];
  for(const e of choices)if(await e.isVisible())visible.push(e);
  if(visible.length!==1)return {count:visible.length};
  const e=visible[0];
  const details=await e.evaluate(el=>{
    const b=el.getBoundingClientRect(),s=getComputedStyle(el);
    const name=el.getAttribute('aria-label')||el.innerText.trim()||el.getAttribute('title')||'';
    return {name,family:s.fontFamily,size:s.fontSize,color:s.color,x:Math.round(b.left),y:Math.round(b.top),role:el.tagName==='A'?'link':'button'};
  });
  return {count:1,...details, ...(override?{target:override}:details.name&&['button','link'].includes(details.role)?{target:{role:details.role,name:details.name,safe:true}}:{})};
}

async function capture(page, id, expected, dir, screens, override){
  if(screens.has(id))return screens.get(id);
  await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));
  const facts=await page.evaluate(domFacts);
  const shot=id+'.png';
  await page.screenshot({path:path.join(dir,shot),animations:'disabled',timeout:4500});
  const seen={id,url:page.url(),path:urlKey(page.url()),heading:facts.heading,modal:expected.modal||facts.ariaModal,
    back:await backControl(page,override),shot:path.basename(dir)+'/'+shot,viewport:facts.viewport,scrollY:facts.scrollY,
    title:facts.title,controls:facts.controls,ax:await page.locator('body').ariaSnapshot({timeout:2500}), candidates:await page.evaluate(textCandidates),rules:screenRules(facts,page.url())};
  const prior=screens.get(id); if(!prior)screens.set(id,seen);
  return prior||seen;
}

async function runMode(browser,flow,viewport,mode,dir,engine) {
  const origin=new URL(flow.url).origin;
  const local=loopback(new URL(origin));
  const context=await browser.newContext({viewport,isMobile:viewport.width===390,hasTouch:viewport.width===390,serviceWorkers:local?'allow':'block'});
  if(!local) await context.route('**/*',route=>{
    const request=route.request();
    if(!['GET','HEAD','OPTIONS'].includes(request.method()))return route.abort();
    if(request.isNavigationRequest()&&new URL(request.url()).origin!==origin)return route.abort();
    return route.continue();
  });
  const screens=new Map(), transitions=[];
  try {
    const page=await context.newPage();
    await page.addInitScript(()=>{
      window.__wayfindLifecycle={id:String(performance.timeOrigin)+':'+Math.random(),pageShow:{count:0,persisted:null}};
      window.addEventListener('pageshow',e=>{
        const state=window.__wayfindLifecycle;
        state.pageShow={count:state.pageShow.count+1,persisted:e.persisted};
      });
    });
    const cacheReasons=[];
    if(engine==='chromium'){
      const session=await context.newCDPSession(page);
      await session.send('Page.enable');
      session.on('Page.backForwardCacheNotUsed',event=>cacheReasons.push(...event.notRestoredExplanations.map(r=>r.reason)));
    }
    const setup=async upto=>{
      await page.goto(flow.url,{waitUntil:local?'domcontentloaded':'commit',timeout:local?10000:30000});
      if(!same(await waitFor(page,flow.start,local?2000:12000),flow.start)||new URL(page.url()).origin!==origin) throw Error('Start screen did not match the confirmed flow.');
      for(let i=0;i<upto;i++){
        await seed(page,flow.steps[i].fields||[],flow.safeDummyFields===true);
        await safeClick(page,flow.steps[i].click,origin);
        if(!same(await waitFor(page,flow.steps[i].expect),flow.steps[i].expect)||new URL(page.url()).origin!==origin)throw Error('Replay did not reach the confirmed screen at step '+(i+1));
      }
    };
    for(let i=0;i<flow.steps.length;i++){
      const step=flow.steps[i], from=i?flow.steps[i-1].expect:flow.start, to=step.expect, prior=i>1?flow.steps[i-2].expect:i===1?flow.start:null;
      const fromId=i?'step-'+i:'start',toId='step-'+(i+1);
      await setup(i);
      await capture(page,fromId,from,dir,screens,i?flow.steps[i-1].back:undefined);
      const seeded=await seed(page,step.fields||[],flow.safeDummyFields===true,step.focus);
      const initial=await observed(page);
      await safeClick(page,step.click,origin,async()=>{seeded.position.y=await page.evaluate(()=>scrollY);});
      const forward=await waitFor(page,to);
      if(!same(forward,to)||new URL(page.url()).origin!==origin)throw Error('Step '+(i+1)+' did not reach the agreed screen.');
      const destination=await capture(page,toId,to,dir,screens,step.back);
      const rules={};
      if(step.history===false||(same(initial,to)&&initial.key===forward.key)){
        rules['W3.1']=result('Not tested','No distinguishable history transition was declared or observed.');
        rules['W3.2']=result('Not tested','No distinguishable history transition.');
        rules['W3.4']=result('Not tested','No distinguishable history transition.');
      }else{
        cacheReasons.length=0;
        await back(page);
        const {terminal,returned,bounced}=await stableReturn(page,seen=>same(seen,from),to);
        const code=classifyLanding(terminal,returned,from,to,prior,origin,bounced);
        const restore=code?'not-observed':classifyRestore(initial,terminal);
        const cache={policy:mode,observed:restore,reasons:[...new Set(cacheReasons)],pageTimingReasons:terminal?.notRestored};
        rules['W3.1']=result(code?'Fail':'Pass',{expected:from,observed:terminal,cache},code);
        if(code){
          try{
            const file='failed-return-'+toId+'.png';
            await page.screenshot({path:path.join(dir,file),timeout:4500});
            rules['W3.1'].evidence.screenshot=path.basename(dir)+'/'+file;
          }catch{}
          rules['W3.2']=result('Not tested','The expected previous screen did not stay open.');
        }
        else {
          const report=await returnState(page,seeded);
          const applicable=report.fields.length||report.scroll.applicable||report.focus.expected;
          rules['W3.2']=result(report.codes.length?'Fail':applicable?'Pass':'N/A',{...report,cacheMode:mode,restored:restore==='bfcache',cache},report.codes[0]);
          await page.screenshot({path:path.join(dir,'return-'+toId+'.png'),timeout:4500});
        }
        rules['W3.4']=result('Not tested','No single safe in-app Back control to compare.');
        if(destination.back.target && terminal?.url && step.back?.safe===true && !code){
          await setup(i);
          const appSeed=await seed(page,step.fields||[],flow.safeDummyFields===true,step.focus);
          const appInitial=await observed(page);
          await safeClick(page,step.click,origin,async()=>{appSeed.position.y=await page.evaluate(()=>scrollY);});
          if(!same(await waitFor(page,to),to))throw Error('Replay did not reach the app Back control.');
          try{
            await safeClick(page,destination.back.target,origin);
            const expected={path:terminal.path,heading:terminal.heading};
            const matches=seen=>same(seen,expected)||(!!step.parentPath&&seen?.path===step.parentPath&&!!seen.heading);
            const {terminal:app,returned,bounced}=await stableReturn(page,matches,to);
            const agreedParent=returned&&step.parentPath&&app?.path===step.parentPath;
            const sameLanding=returned&&app?.url===terminal.url&&app?.heading===terminal.heading;
            const state=sameLanding?await returnState(page,appSeed):null;
            const issue=bounced?'BACK_TRAP':sameLanding?state.codes[0]:agreedParent?null:'BACK_MISMATCH';
            rules['W3.4']=result(issue?'Fail':'Pass',{browser:terminal.url,inApp:app?.url,intendedParent:step.parentPath||null,cache:classifyRestore(appInitial,app),state,stateNotTested:!sameLanding},issue);
            if(sameLanding)await page.screenshot({path:path.join(dir,'app-return-'+toId+'.png'),timeout:4500});
          }catch(e){rules['W3.4']=result('Not tested', e.message);}
        }
      }
      transitions.push({from:fromId,to:toId,rules});
    }
    if(!screens.size){await setup(0);await capture(page,'start',flow.start,dir,screens);}
    const list=[...screens.values()];
    const baseline=list.find(s=>s.back.count===1)?.back;
    const backPattern=name=>/^(?:go )?back$/i.test(name)?'back':/^[←‹<]/.test(name)?'arrow':norm(name);
    for(const [i,s] of list.entries()){
      const titleClash=list.some(o=>o.path!==s.path&&norm(o.title)===norm(s.title));
      if(titleClash)s.rules['W1.3']=result('Fail',{title:s.title,reason:'Duplicated across distinct routes.'});
      const b=s.back;
      const parentPath=s.path.split('?')[0].replace(/\/$/,'').split('/').slice(0,-1).join('/')||'/';
      const parent=s.controls.some(c=>c[0]==='a'&&c[3]&&(new URL(c[3],s.url).pathname.replace(/\/$/,'')||'/')===parentPath);
      const expected=i>0&&!s.modal&&!parent;
      const breadcrumb=s.ax.split('\n').some(l=>/navigation.*breadcrumb/i.test(l));
      const depth=new URL(s.url).pathname.split('/').filter(Boolean).length;
      s.rules['W1.A']=result(depth<2?'N/A':parent||breadcrumb?'Pass':'Needs human check',{depth,parent,breadcrumb,advisory:true});
      const inconsistent=b.count>1||(b.count===1&&baseline&&(['family','size','color'].some(k=>b[k]!==baseline[k])||backPattern(b.name)!==backPattern(baseline.name)||Math.abs(b.x-baseline.x)>24||Math.abs(b.y-baseline.y)>24));
      const code=inconsistent?'BACK_INCONSISTENT':!b.count&&expected?'NO_BACK_CONTROL':null;
      s.rules['W3.3']=result(code?'Fail':b.count?'Pass':'N/A',{observed:b,hasParentLink:parent},code);
    }
    return {viewport,mode,screens:list,transitions};
  }catch(e){return {viewport,mode,screens:[...screens.values()],transitions,error:e.message};}
  finally{await context.close();}
}

async function main() {
  const [flowPath,output]=process.argv.slice(2);
  if(!flowPath||!output)throw Error('Usage: node probe_flow.mjs flow.json evidence/ [--fail-on-regression] [--require-bfcache]');
  const flow=JSON.parse(await fs.readFile(flowPath,'utf8'));
  if(!/^https?:$/.test(new URL(flow.url).protocol)||!flow.start||!Array.isArray(flow.steps))throw Error('Supply a confirmed HTTP(S) flow with start and steps.');
  const requireProject=createRequire(path.join(process.cwd(),'package.json'));
  const playwright=process.env.WAYFIND_PLAYWRIGHT_MODULE?await import(process.env.WAYFIND_PLAYWRIGHT_MODULE):requireProject('playwright');
  const engine=process.env.WAYFIND_ENGINE||'chromium';
  if(!['chromium','webkit'].includes(engine))throw Error('WAYFIND_ENGINE must be chromium or webkit.');
  const requireCache=process.argv.includes('--require-bfcache');
  if(requireCache&&!loopback(new URL(flow.url)))throw Error('Cache proof requires an isolated loopback server. Public observations use request interception.');
  const modes=engine==='chromium'?['off','available']:['available'];
  const runs=[];
  for(const mode of modes){
    const browser=await playwright[engine].launch({
      ...(engine==='chromium'&&process.env.WAYFIND_CHROMIUM_EXECUTABLE?{executablePath:process.env.WAYFIND_CHROMIUM_EXECUTABLE}:{}),
      ...(engine==='chromium'&&mode==='available'?{ignoreDefaultArgs:['--disable-back-forward-cache']}:{}),
      ...(process.env.WAYFIND_PROXY_SERVER?{proxy:{server:process.env.WAYFIND_PROXY_SERVER}}:{})
    });
    try{
      for(const viewport of [{width:1440,height:900},{width:390,height:844}]){
        const dir=path.join(output,viewport.width+'-'+mode);await fs.mkdir(dir,{recursive:true});
        const run=await runMode(browser,flow,viewport,mode,dir,engine);run.engine=engine;run.browserVersion=browser.version();runs.push(run);
      }
    }finally{await browser.close();}
  }
  const evidence=path.join(output,'wayfind-evidence.json');
  await fs.writeFile(evidence,JSON.stringify({schema:1,name:flow.name||'Wayfind audit',flow:flow.name||null,source:flow.url,date:new Date().toISOString().slice(0,10),runs},null,2)+'\n');
  console.log(evidence);
  if(requireCache){
    const missing=runs.filter(r=>r.mode==='available'&&!r.transitions.some(t=>t.rules['W3.1'].evidence?.cache?.observed==='bfcache'));
    if(missing.length){console.error('No independently observed BFCache restoration for '+missing.map(x=>x.viewport.width+'px').join(', ')+'.');process.exitCode=3;}
  }
  if(process.argv.includes('--fail-on-regression')&&runs.some(r=>r.transitions.some((t,i)=>{
    const rule=t.rules, step=flow.steps[i];
    return Object.values(rule).some(q=>q.status==='Fail') ||
      (step.history!==false&&rule['W3.1'].status!=='Pass') ||
      (step.history!==false&&step.back?.safe===true&&rule['W3.4'].status!=='Pass');
  })))process.exitCode ||= 4;
  if(runs.some(r=>r.error)){for(const r of runs.filter(r=>r.error))console.error(r.viewport.width,r.mode,r.error);process.exitCode=2;}
}

if(process.argv[1]&&import.meta.url===pathToFileURL(path.resolve(process.argv[1])).href) await main();
