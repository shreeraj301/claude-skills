#!/usr/bin/env node
// Read-only live sweep. See SWEEP-NOTES.md for coverage and browser limitations.
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve, join } from 'node:path';
import { parseArgs } from 'node:util';
import { performance } from 'node:perf_hooks';
import { pathToFileURL } from 'node:url';
import { boundaryProbes, discoverMedia, mediaThresholds } from './breakpoints.mjs';

export const REPORT_FORMAT = 2;

const CHECKPOINTS=[1440,768,390];
export function widthsFor(min,max,step){
  const a=[min,...[390,768,1024,1440].filter(w=>w>=min&&w<=max)];
  for(let w=max;w>=min;w-=step)a.push(w);
  return [...new Set(a)].sort((a,b)=>b-a);
}
export const findingKey=f=>JSON.stringify([f.rule,f.code,f.selector,f.other||'',f.severity]);

export function groupRanges(samples){
  const active=new Map(),ranges=[];
  for(const [width,findings] of [...samples].sort((a,b)=>b[0]-a[0])){
    const seen=new Set();
    for(const f of findings){
      const k=findingKey(f); seen.add(k);
      if(!active.has(k))active.set(k,{...f,from:width,to:width,worst:width,widths:[]});
      const range=active.get(k); range.from=width;
      range.widths.push(width);
      if((f.px??0)>(range.px??0)) Object.assign(range,{...f,worst:width});
    }
    for(const [key,range] of active)if(!seen.has(key)){
      ranges.push(range); active.delete(key);
    }
  }
  return ranges.concat([...active.values()]).map(r=>({...r,fullyMeasured:r.widths.length===r.to-r.from+1}))
    .sort((a,b)=>a.rule.localeCompare(b.rule)||b.to-a.to||a.selector.localeCompare(b.selector));
}

const help = 'Usage: node sweep.mjs URL [--range 320-1920] [--step 8 | --exhaustive] [--height 900] [--out squeeze-output] [--settle-ms 120] [--browser chromium|webkit] [--breakpoint-aware] [--breakpoint PX] [--page /path] [--evidence-width W] [--capture-frames] [--compare BEFORE_JSON] [--no-evidence] [--check-menus] [--hide SELECTOR]';
const options={
 range:{type:'string',default:'320-1920'}, step:{type:'string',default:'8'},exhaustive:{type:'boolean'},
 height:{type:'string',default:'900'}, out:{type:'string',default:'squeeze-output'},
 'settle-ms':{type:'string',default:'120'},page:{type:'string',multiple:true},
 'evidence-width':{type:'string',multiple:true},'capture-frames':{type:'boolean'},compare:{type:'string'},
 'no-evidence':{type:'boolean'},'check-menus':{type:'boolean'},hide:{type:'string',multiple:true},
 'browser':{type:'string',default:'chromium'}, 'breakpoint-aware':{type:'boolean'},
 breakpoint:{type:'string',multiple:true}, help:{type:'boolean',short:'h'},
};
function settings(argv){
 const {values:v,positionals:p}=parseArgs({args:argv,options,allowPositionals:true});
 if(v.help){console.log(help);return null;}
 if(p.length!==1 || !/^\d+-\d+$/.test(v.range))throw Error(help);
 const [min,max]=v.range.split('-').map(Number), step=v.exhaustive?1:Number(v.step), height=Number(v.height), settle=Number(v['settle-ms']);
 const widths=(v['evidence-width']||[]).map(Number);
 const rawThresholds=v.breakpoint||[];
 if(!['chromium','webkit'].includes(v.browser)||rawThresholds.some(n=>!/^\d+(?:\.\d+)?$/.test(n)||+n<1||+n>10000))
   throw Error('Use --browser chromium or webkit, and numeric CSS pixels for --breakpoint.');
 const thresholds=[...new Set(rawThresholds.map(Number))].sort((a,b)=>a-b);
 const numeric=(n,a,b)=>Number.isInteger(n)&&n>=a&&n<=b;
 if(!numeric(min,200,3840)||!numeric(max,min,3840)||!numeric(step,1,512)||!numeric(height,250,2400)||
   !numeric(settle,100,3000)||widths.some(w=>!numeric(w,min,max))|| (v.page||[]).length>5)throw Error('Invalid range, step, height, wait, evidence width, or more than five extra pages.');
 if(v['no-evidence']&&(v['capture-frames']||widths.length))throw Error('Evidence options conflict with --no-evidence.');
 const primary=new URL(p[0]), urls=[primary,...(v.page||[]).map(x=>new URL(x,primary))];
 if(urls.some(u=>!['http:','https:'].includes(u.protocol)||u.username||u.password||u.origin!==primary.origin))
   throw Error('Use HTTP(S) without credentials; extra pages must match the primary origin.');
 const runConfig={min,max,settle,hide:[...new Set(v.hide||[])].sort(),checkMenus:!!v['check-menus'],
   breakpointAware:!!v['breakpoint-aware'],thresholds};
 return {v,min,max,step,height,settle,widths,urls,runConfig,output:resolve(v.out)};
}

const evaluator = await readFile(new URL('./checks.js',import.meta.url),'utf8');
const scanner = createHash('sha256').update(JSON.stringify((await Promise.all(
  ['./checks.js','./sweep.mjs','./breakpoints.mjs'].map(name=>readFile(new URL(name,import.meta.url),'utf8'))
)).map(source=>source.replaceAll('\r\n','\n')))).digest('hex');
const freeze = '*,:before,:after{animation-play-state:paused!important;transition:none!important;scroll-behavior:auto!important}';
const spacing = '*,:before,:after{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-block-end:2em!important}';
const menuSelector='button[type=button][aria-expanded][aria-controls],[role=button][aria-expanded][aria-controls]:not(a):not([href])';
async function waitForLayout(page,ms){
 await page.waitForTimeout(ms);
 await page.evaluate(()=>Promise.race([
   new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))),new Promise(ok=>setTimeout(ok,300))
 ]));
}

async function audit(browser,url,cfg,index){
 const {v,min,max,step,height,settle}=cfg, started=performance.now();
 const directory=index===0?cfg.output:join(cfg.output,'page-'+(index+1));
 await mkdir(directory,{recursive:true});
 const timeout=15000;
 const context=await browser.newContext({viewport:{width:max,height},deviceScaleFactor:1,reducedMotion:'reduce',serviceWorkers:'block',acceptDownloads:false});
 const page=await context.newPage();
 page.setDefaultTimeout(timeout);
 let initial=true, blockedRequests=0, attemptedNavigations=0, formAttempts=0;
 let rootAllowed=url.origin;
 await context.exposeBinding('__squeezeFormAttempt',()=>{formAttempts++;});
 await context.addInitScript(()=>{
   window.addEventListener('submit',e=>{e.preventDefault();window.__squeezeFormAttempt();},true);
 });
 await context.route('**/*',route=>{
   const req=route.request(), dest=new URL(req.url());
   if(!['GET','HEAD','OPTIONS'].includes(req.method())){blockedRequests++;return route.abort();}
   if(req.isNavigationRequest()){
     let isMain=false;
     try {isMain=req.frame()===page.mainFrame();}catch{}
     if(isMain){
       const allowed=initial&&(dest.origin===rootAllowed ||
         (url.protocol==='http:'&&dest.protocol==='https:'&&dest.hostname===url.hostname) ||
         (dest.protocol===url.protocol&&dest.hostname.replace(/^www\./,'')===url.hostname.replace(/^www\./,'')&&dest.port===url.port));
       if(!allowed){attemptedNavigations++;return route.abort();}
     }
   }
   return route.continue();
 });
 context.on('page',other=>{if(other!==page)void other.close().catch(()=>{});});
 let result;
 try {
 const notes=new Set(), notTested=[
   'Real devices, touch hardware, pinch zoom and keyboard-focus conformance.',
   'Browser engines other than '+v.browser+', alternate heights and sessions behind login.',
   'Contents of canvas, WebGL, video, embedded frames and shadow roots; only their host boxes are eligible.',
   'Generic click listeners without a semantic role/tab stop, full accessibility name computation and author intent.',
 ];
 const res=await page.goto(url.href,{waitUntil:'commit',timeout:30000});
 initial=false;
 if(!res||!res.ok())throw Error('Navigation did not return a usable page: HTTP '+(res?.status()??'unknown'));
 const landed=page.url();

 await page.locator('body').waitFor({state:'attached',timeout});
 let domReady=true;
 try{await page.waitForLoadState('domcontentloaded',{timeout:timeout});}
 catch{domReady=false;notes.add('DOMContentLoaded did not settle on time. A delayed resource may affect this run; verify before treating it as release evidence.');}
 const resources=await page.evaluate(()=>({
   animations:[...document.querySelectorAll('*')].filter(e=>{
     const s=getComputedStyle(e);
     return s.animationName!=='none' || s.transitionDuration.split(',').some(x=>parseFloat(x)>0);
   }).slice(0,15).map(e=>e.id?'#'+e.id:e.localName)
 }));
 notes.add('Motion frozen: reduced motion requested, CSS animations paused and transitions disabled.'+(resources.animations.length?' Example affected elements: '+resources.animations.join(', ')+'.':''));
 await page.addStyleTag({content:freeze});
 for(const selector of v.hide||[]){
   await page.evaluate(s=>{document.querySelectorAll(s).forEach(e=>e.style.setProperty('display','none','important'));},selector);
   notes.add('Hidden by explicit request during this run: '+selector);
 }
 const fonts=await page.evaluate(async()=>{
   let ready=false;
   await Promise.race([document.fonts.ready.then(()=>{ready=true;}),new Promise(ok=>setTimeout(ok,4000))]);
   return {ready,errors:[...document.fonts].filter(x=>x.status==='error').map(x=>x.family)};
 });
 if(!fonts.ready||fonts.errors.length)notes.add('Web fonts did not fully settle or failed: '+fonts.errors.join(', ')+'; line metrics may use fallback.');
 for(let i=0;i<20;i++){
   const ended=await page.evaluate(()=>{
     const doc=document.scrollingElement;
     if(scrollY+innerHeight>=doc.scrollHeight-2)return true;
     window.scrollBy(0,innerHeight);return false;
   });
   if(ended)break;
   await page.waitForTimeout(40);
 }
 await page.evaluate(()=>window.scrollTo(0,0));
 await waitForLayout(page,settle);
 notes.add('Loaded lazy content using one vertical pass capped at 20 screens. More content may remain.');
 let queried={queries:[],unreadable:0};
 if(v['breakpoint-aware']&&step>1) queried=await discoverMedia(page);
 const discovered=mediaThresholds(queried.queries);
 const breakpointWidths=boundaryProbes([...cfg.runConfig.thresholds,...discovered],min,max);
 if(v['breakpoint-aware']&&step>1){
   notes.add('Breakpoint-aware probes use supported viewport px thresholds from readable CSSOM after page setup. Relative units, later CSS, container queries and JS breakpoints are not inferred.');
   if(queried.unreadable) notes.add(queried.unreadable+' stylesheets could not be read through CSSOM; supply known thresholds explicitly.');
 }
 const reviewedBaseline=(cfg.before?.widths||cfg.before?.sampledWidths||[]).filter(w=>Number.isInteger(w)&&w>=min&&w<=max);
 const initialGrid=[...widthsFor(min,max,step),...breakpointWidths];
 const baseline=[...new Set([...initialGrid,...reviewedBaseline])].sort((a,b)=>b-a);
 const replayed=baseline.length-new Set(initialGrid).size;
 if(replayed) notes.add('Replayed '+replayed+' previously measured widths outside the current initial grid.');
 const measurements=new Map(), inventories={}, evidence={}, frames=[];
 const resize=async width=>{
   const before=page.viewportSize().width;
   if(before!==width)await page.setViewportSize({width,height});
   await page.evaluate(()=>window.scrollTo(0,0));
   await waitForLayout(page,settle);
   if(page.url()!==landed)throw Error('Page changed URL; stopped before reporting: '+page.url());
 };
 const evaluate=opts=>page.evaluate('('+evaluator+'\n)('+JSON.stringify(opts)+')');
 const capture=async(width,file,findings,anchor)=>{
   const rules=findings.filter(f=>f.severity==='hard');
   const scroll=(rules[0]||anchor)?.scrollY;
   const first=(rules[0]||anchor)?.rect;
   await page.evaluate(({scroll,top})=>window.scrollTo(0,Math.max(0,scroll??((top||0)-innerHeight/2))),{scroll,top:first?.top});
   const positions=await evaluate({checks:[],identify:[...new Set(rules.flatMap(f=>[f.selector,f.other]).filter(Boolean))]});
   const overlay=await page.evaluateHandle(({width,positions,bakeLabel})=>{
     const host=document.createElement('div');host.setAttribute('aria-hidden','true');
     host.style.cssText='position:fixed;inset:0;z-index:2147483647;pointer-events:none';
     for(const p of positions){
       const b=document.createElement('div');
       b.style.cssText='box-sizing:border-box;position:absolute;outline:2px solid #1f4fd8;outline-offset:-2px;left:'+p.rect.left+'px;top:'+p.rect.top+'px;width:'+p.rect.width+'px;height:'+p.rect.height+'px';
       host.append(b);
     }
     const label=document.createElement('span');
     label.style.cssText='position:absolute;right:8px;top:8px;background:#f5f3ee;color:#121826;padding:6px 10px;border:1px solid #121826;font:14px monospace';
     if(bakeLabel){label.textContent=width+' px';host.append(label);}
     document.documentElement.append(host); return host;
   },{width,positions:positions.positions,bakeLabel:!file.startsWith('frame-')});
   try {await page.screenshot({path:join(directory,file),timeout});}
   finally{await overlay.evaluate(e=>e.remove());await overlay.dispose();await page.evaluate(()=>scrollTo(0,0));}
 };
 const measure=async(w,{frame=false}={})=>{
   if(measurements.has(w))return measurements.get(w);
   await resize(w);
   const facts=await evaluate({inventory:CHECKPOINTS.includes(w)});
   for(const note of facts.notes)notes.add(note);
   measurements.set(w,facts);
   if(frame){const file='frame-'+w+'.png';await capture(w,file,facts.findings);frames.push({width:w,file});}
   return facts;
 };
 for(const width of baseline)await measure(width,{frame:v['capture-frames']});
 // With 8 px steps, checking each pixel in observed transition brackets is
 // cheaper and less assumption-heavy than binary search through a mixed interval.
 if(step>1){
   const keys=x=>JSON.stringify(x.findings.filter(f=>f.severity==='hard').map(findingKey).sort());
   for(let i=1;i<baseline.length;i++){
     const a=baseline[i-1],b=baseline[i];
     if(a-b>1&&keys(measurements.get(a))!==keys(measurements.get(b)))
       for(let w=a-1;w>b;w--)await measure(w);
   }
   notes.add('Fast sweep is sampled. Measured hard-failure transitions were refined in their adjacent brackets. Isolated failures and gaps can be missed between samples; use --exhaustive for every integer width.');
 }
 const prior=(cfg.before?.ranges||[]).filter(r=>r.severity==='hard'&&r.worst>=min&&r.worst<=max);
 for(const width of [...cfg.widths,...prior.map(r=>r.worst)])await measure(width);
 const spacingFacts=new Map(), menuReach=new Map();
 for(const width of CHECKPOINTS.filter(w=>w>=min&&w<=max)){
   const normal=await measure(width);
   await resize(width);
   const base=normal.findings;
   const injected=await page.addStyleTag({content:spacing});
   try {
    await waitForLayout(page,settle);
    const current=await evaluate({checks:['S2','S3']});
    const old=new Set(base.map(findingKey));
    spacingFacts.set(width,current.findings.filter(f=>['OVERLAP','CLIPPED','SPILL'].includes(f.code)&&f.severity==='hard'&&!old.has(findingKey(f))).map(f=>({...f,rule:'S6',code:'SPACING_BREAKS',cause:f.code+' after text spacing override. '+f.cause})));
   }finally{await injected.evaluate(e=>e.remove());}
   inventories[width]=normal.inventory;
   if(width===390){
     const menus=await page.locator(menuSelector).evaluateAll(es=>es.map(e=>({target:e.getAttribute('aria-controls'),selector:e.id?'#'+CSS.escape(e.id):null,expanded:e.getAttribute('aria-expanded'),visible:!!e.getClientRects().length})).filter(x=>x.visible));
     const hiddenKeys=new Set();
     for(const menu of menus){
       const prefixes=await page.evaluate(target=>{
         const e=document.getElementById(target);
         if(!e)return[];
         return ['#'+CSS.escape(target),...[...e.querySelectorAll('[id]')].map(n=>'#'+CSS.escape(n.id))];
       },menu.target);
       for(const x of normal.inventory)if(prefixes.some(p=>x.selector===p||x.selector.startsWith(p+' > ')))hiddenKeys.add(x.kind+'|'+x.key);
       if(!v['check-menus']||!menu.selector||menu.expanded!=='false')continue;
       const btn=page.locator(menu.selector);
       if(await btn.count()!==1)continue;
       try{
         await btn.click({timeout:1500});
         await waitForLayout(page,settle);
         const opened=(await evaluate({checks:[],inventory:true})).inventory;
         for(const x of opened)if(x.reachable&&prefixes.some(p=>x.selector===p||x.selector.startsWith(p+' > ')))menuReach.set(x.kind+'|'+x.key,x);
         if(await btn.getAttribute('aria-expanded')==='true')await btn.click({timeout:1500});
       }catch{notes.add('Menu could not be verified: '+menu.selector);}
     }
     if(menus.length&&!v['check-menus'])notes.add('Declared mobile menus were not clicked; unresolved items are listed for human review.');
     const desktop=measurements.get(1440)?.inventory.filter(x=>x.reachable&&['link','control'].includes(x.kind))||[];
     const mobile=normal.inventory.filter(x=>x.reachable);
     for(const d of desktop){
       const k=d.kind+'|'+d.key;
       if(mobile.some(x=>x.kind===d.kind&&x.key===d.key)||menuReach.has(k))continue;
       const other=normal.inventory.find(x=>x.kind===d.kind&&x.key===d.key);
       if(!other) {
         normal.findings.push({rule:'S4.3',code:'REACHABILITY_UNVERIFIED',selector:d.selector,name:d.name,other:'',severity:'review',cause:'Desktop item not matched at 390 px. A responsive replacement may use a different name or structure.'});
       }else {
         const review=hiddenKeys.has(k);
         normal.findings.push({rule:'S4.3',code:review?'REACHABILITY_UNVERIFIED':'LOST_CONTROL',selector:other.selector,name:other.name,other:'',severity:review?'review':'hard',cause:review?'A declared mobile menu could contain this item; no verified access path.':'A reachable desktop item is present but hidden at 390 px, with no matched visible equivalent or declared menu path.'});
       }
     }
     if(menuReach.size)inventories[width]=normal.inventory.map(x=>menuReach.has(x.kind+'|'+x.key)?{...x,reachable:true}:x);
   }
 }
 if(!spacingFacts.size)notTested.push('S6 text-spacing checkpoints are outside the requested range.');
 if(![1440,390].every(w=>measurements.has(w)))notTested.push('S4.3 reachability comparison requires both 1440 and 390 px.');
 const map=new Map([...measurements].map(([w,f])=>[w,f.findings.filter(x=>x.rule!=='S4.3')]));
 const ranges=groupRanges(map);
 for(const f of measurements.get(390)?.findings.filter(f=>f.rule==='S4.3')||[])ranges.push({...f,from:390,to:390,worst:390,widths:[390],fullyMeasured:true});
 for(const [w,fs] of spacingFacts)for(const f of fs)ranges.push({...f,from:w,to:w,worst:w,widths:[w],fullyMeasured:true});
 if(!v['no-evidence']){
   const wanted=new Set([...cfg.widths,...prior.map(r=>r.worst),...ranges.filter(r=>r.severity==='hard').map(r=>r.worst)]);
   for(const width of wanted){
     await resize(width);
     const fs=ranges.filter(r=>r.worst===width&&r.severity==='hard');
     const onlySpacing=fs.length>0&&fs.every(f=>f.rule==='S6');
     const extra=onlySpacing?await page.addStyleTag({content:spacing}):null;
     try{
       if(extra)await waitForLayout(page,settle);
       const file='evidence-'+width+'.png';await capture(width,file,onlySpacing?fs:fs.filter(f=>f.rule!=='S6'),prior.find(r=>r.worst===width));evidence[width]=file;
     }finally{if(extra)await extra.evaluate(e=>e.remove());}
     if(fs.some(f=>f.rule==='S6')||prior.some(f=>f.worst===width&&f.rule==='S6')){
       const css=await page.addStyleTag({content:spacing});
       try{
         await waitForLayout(page,settle);
         const f='evidence-spacing-'+width+'.png';
         await capture(width,f,fs.filter(x=>x.rule==='S6'),prior.find(r=>r.worst===width&&r.rule==='S6'));
         evidence['spacing-'+width]=f;
       }finally{await css.evaluate(e=>e.remove());}
     }
   }
   for(const r of ranges)if(r.severity==='hard')r.screenshot=evidence[(r.rule==='S6'?'spacing-':'')+r.worst];
 }
 result={format:REPORT_FORMAT,scanner,requestedUrl:url.href,url:landed,browser:{engine:v.browser,version:browser.version()},height,step,
   exhaustive:step===1,runConfig:cfg.runConfig,breakpoints:{discovered,unreadable:queried.unreadable,widths:breakpointWidths},
   readiness:{domReady,fontsReady:fonts.ready&&!fonts.errors.length,sampledLargePage:[...notes].some(n=>n.startsWith('Large page:'))},
   stress:[...spacingFacts].map(([width,findings])=>({width,findings})),widths:[...measurements.keys()].sort((a,b)=>b-a),sampledWidths:baseline,seconds:Number(((performance.now()-started)/1000).toFixed(2)),notes:[...notes],ranges,inventory:inventories,notTested,frames,evidence,
   layout:[...measurements].sort((a,b)=>b[0]-a[0]).map(([width,d])=>({width,viewportWidth:d.viewportWidth,rootScroll:d.rootScroll,findings:d.findings})),
   safety:{blockedRequests,attemptedNavigations,formAttempts,unchangedUrl:page.url()===landed}};
 if(result.safety.formAttempts||!result.safety.unchangedUrl)throw Error('A form submission or page navigation was attempted. No result accepted.');
 if(blockedRequests||attemptedNavigations)notes.add('Blocked '+blockedRequests+' write requests and '+attemptedNavigations+' top-level navigation requests during the scan.');
 result.notes=[...notes];
 await writeFile(join(directory,'squeeze.json'),JSON.stringify(result,null,2)+'\n');
 return result;
 }finally{await context.close();}
}
async function main(){
 const cfg=settings(process.argv.slice(2));
 if(!cfg)return;
 if(cfg.v.compare){
   if(cfg.urls.length>1)throw Error('--compare applies only to one page.');
   cfg.before=JSON.parse(await readFile(cfg.v.compare,'utf8'));
   const before=cfg.before;
   const priorCfg=before.runConfig;
   if(before.format===REPORT_FORMAT&&before.scanner!==scanner)throw Error('Compare baseline uses a different detector build. Re-run it with the same skill version.');
   const same=before.format===REPORT_FORMAT
     ? JSON.stringify(priorCfg)===JSON.stringify(cfg.runConfig)&&before.browser?.engine===cfg.v.browser
     : (!priorCfg||['settle','hide','checkMenus'].every(k=>JSON.stringify(priorCfg[k])===JSON.stringify(cfg.runConfig[k]))) &&
       JSON.stringify(before.sampledWidths)===JSON.stringify(widthsFor(cfg.min,cfg.max,cfg.step));
   if(before.height!==cfg.height||before.step!==cfg.step||!same)
     throw Error('Compare needs the same browser engine, height, range, sampling, wait, hide and menu settings.');
 }
 const packageName=process.env.SQUEEZE_PLAYWRIGHT_MODULE || 'playwright';
 let playwright;
 try{playwright=await import(packageName);}
 catch(e){
   // A skill may be installed outside the project that supplies its dependency.
   if(process.env.SQUEEZE_PLAYWRIGHT_MODULE)throw e;
   const {createRequire}=await import('node:module');
   try{playwright=createRequire(join(process.cwd(),'package.json'))('playwright');}
   catch{throw Error('Playwright not found. Run npm i -D playwright and npx playwright install '+cfg.v.browser+' from your current project.');}
 }
 const executablePath=process.env['SQUEEZE_'+cfg.v.browser.toUpperCase()+'_EXECUTABLE'];
 const browser=await playwright[cfg.v.browser].launch(executablePath?{executablePath}:{});
 if(cfg.before?.format===REPORT_FORMAT&&cfg.before.browser.version!==browser.version()){
   await browser.close();
   throw Error('Compare needs the same browser build as its baseline.');
 }
 let failures=0;
 try {
   for (const [i,url] of cfg.urls.entries()) {
     try{
       const r=await audit(browser,url,cfg,i);
       console.log(r.url+': '+r.ranges.filter(x=>x.severity==='hard').length+' hard ranges; '+r.widths.length+' measured widths in '+r.seconds+' s.');
     }catch(err){failures++;console.error(url.href+': '+err.message);}
   }
 }finally{await browser.close();}
 if(failures)process.exitCode=1;
}
if(process.argv[1]&&import.meta.url===pathToFileURL(resolve(process.argv[1])).href)main().catch(e=>{console.error(e.message);process.exitCode=1;});
