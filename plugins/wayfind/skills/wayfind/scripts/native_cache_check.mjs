/** Observe an isolated, real WebKit history restore without attaching an inspector. */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';

const [browser, output] = process.argv.slice(2);
if (!browser || basename(browser) !== 'MiniBrowser' || !output)
  throw new Error('Usage: node native_cache_check.mjs /path/to/WPE/MiniBrowser evidence.json');

const home = await mkdtemp(join(tmpdir(), 'wayfind-native-cache-'));
const runs = [];
let active;
const server = createServer((request, response)=>{
  const url = new URL(request.url, 'http://localhost');
  if(request.method!=='GET' || !active || url.searchParams.get('test')!==active.test) {
    response.writeHead(404).end(); return;
  }
  if(url.pathname==='/trace'){
    try { active.events.push(JSON.parse(url.searchParams.get('event'))); }
    catch { response.writeHead(400).end(); return; }
    response.writeHead(204).end(); return;
  }
  const isFirst=url.pathname==='/first';
  if(!isFirst && url.pathname!=='/second'){response.writeHead(404).end();return;}
  const token=JSON.stringify(active.test), variant=JSON.stringify(active.mode);
  response.setHeader('Content-Type','text/html; charset=utf-8');
  response.end('<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><title>Local Wayfind transient test</title>'+
  '<h1>'+(isFirst?'First document':'Second document')+'</h1><script>'+
  'const token='+token+',mode='+variant+',first='+isFirst+';'+
  'const documentToken=crypto.randomUUID();'+
  'addEventListener("pageshow",async e=>{'+
  'const event={document:first?"first":"second",persisted:e.persisted,documentToken,userAgent:navigator.userAgent,viewport:{width:innerWidth,height:innerHeight}};'+
  'await fetch("/trace?test="+token+"&event="+encodeURIComponent(JSON.stringify(event)));'+
  'if(!first){setTimeout(()=>history.back(),150);return;}'+
  'if(sessionStorage.getItem(token))return;sessionStorage.setItem(token,"1");'+
  'setTimeout(()=>mode==="history"?location.assign("/second?test="+token):location.reload(),150);'+
  '});</script>');
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
try{
  for (const viewport of [{width:1440,height:900},{width:390,height:844}]){
    for(const mode of ['history','reload']){
      const test=viewport.width+'-'+mode, profile=join(home,test);
      active={test,mode,requestedViewport:viewport,events:[]};
      const child=spawn(browser,['--headless','--profile-dir='+profile,'--size='+viewport.width+'x'+viewport.height,'http://127.0.0.1:'+server.address().port+'/first?test='+test],{
        stdio:['ignore','ignore','ignore'], env:{...process.env,HOME:home,XDG_CACHE_HOME:join(home,'.cache'),XDG_CONFIG_HOME:join(home,'.config')}
      });
      let exited=false, failure=null;
      child.once('exit',()=>{exited=true;});
      child.once('error',error=>{failure=error;});
      try{
        const count=mode==='history'?3:2;
        const deadline=Date.now()+9000;
        while(active.events.length<count&&!exited&&!failure&&Date.now()<deadline)await delay(50);
        const [initial,middle,last]=active.events;
        const observed=mode==='history'?last:middle;
        active.error=failure?.message||(active.events.length<count?'Insufficient lifecycle evidence':null);
        active.pass=!active.error&&active.events.every(e=>e.viewport.width===viewport.width&&e.viewport.height===viewport.height)&&initial?.document==='first'&&initial.persisted===false&&observed?.document==='first'&&
          (mode==='history'?middle?.document==='second'&&observed.persisted===true&&observed.documentToken===initial.documentToken:
            observed.persisted===false&&observed.documentToken!==initial.documentToken);
        runs.push(active);
      }finally {
        if(!exited&&!failure){const closed=once(child,'exit').catch(()=>{});child.kill();await Promise.race([closed,delay(1000)]);}
      }
    }
  }
  await writeFile(output,JSON.stringify({scope:'Independent isolated browser lifecycle fixture; no inspector and no production data or site behavior',browser:'WPE WebKit MiniBrowser',runs},null,2)+'\n');
  assert.ok(runs.every(r=>r.pass),'Native history and reload did not produce distinct, proven lifecycle events at both requested sizes. See evidence.');
}finally{
  server.close();
  await rm(home,{recursive:true,force:true});
}
