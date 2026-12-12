import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { mkdtemp, mkdir, readFile } from 'node:fs/promises';
import { once } from 'node:events';
import { tmpdir } from 'node:os';
import { resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const fixture = name=>fileURLToPath(new URL('fixtures/'+name,import.meta.url));
const sweep=fileURLToPath(new URL('../skills/squeeze/scripts/sweep.mjs',import.meta.url));
const output=process.env.SQUEEZE_EVAL_OUT ? resolve(process.env.SQUEEZE_EVAL_OUT) : await mkdtemp(join(tmpdir(),'squeeze-eval-'));
await mkdir(output,{recursive:true});
let submitted=0;
const server=createServer(async(req,res)=>{
 try{
   const path=new URL(req.url,'http://localhost').pathname;
   if(req.method!=='GET'){submitted++;res.writeHead(405);res.end();return;}
   if(!/^\/e[1-7]-[a-z-]+\.html$/.test(path)){res.writeHead(404);res.end();return;}
   const data=await readFile(fixture(path.slice(1)));
   res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(data);
 }catch{res.writeHead(404);res.end();}
});
server.listen(0,'127.0.0.1');await once(server,'listening');
const url='http://127.0.0.1:'+server.address().port;
const paths={
  broken:'e1-broken.html', repaired:'e1-broken.html?repaired', clean:'e2-clean.html',
  hidden:'e3-hidden-overflow.html', carousel:'e4-carousel.html', debounce:'e5-debounced.html', island:'e6-one-pixel.html', spacing:'e7-spacing.html'
};
async function run(key,name,args=[]){
  const dir=join(output,name);
  const p=spawn(process.execPath,[sweep,url+'/'+paths[key],'--out',dir,...args],{stdio:'inherit'});
  const [exit]=await once(p,'exit');assert.equal(exit,0,name);
  const d=JSON.parse(await readFile(join(dir,'squeeze.json'),'utf8'));
  assert.equal(d.safety.formAttempts,0,name);
  assert.equal(d.safety.attemptedNavigations,0,name);
  assert.equal(d.safety.unchangedUrl,true,name);
  return d;
}
const key=r=>[r.code,r.selector,r.from,r.to].join(' ');
const hard=d=>d.ranges.filter(r=>r.severity==='hard').map(key).sort();
const media=process.argv.includes('--media');
try{
 const broken=await run('broken','e1',media?['--capture-frames']:[]);
 assert.deepEqual(hard(broken),[
   'SIDEWAYS #hero-image 320 439','OVERLAP #nav-label 860 1000','SPILL #spill 320 399',
   'SMALL_TARGET #tiny 390 390','COVERED #covered 620 680',
 ].sort());
 assert.equal(broken.sampledWidths.length,202);
 const repaired=await run('repaired','repair',['--compare',join(output,'e1','squeeze.json'),...(media?['--capture-frames']:[])]);
 assert.deepEqual(hard(repaired),[]);
 for(const w of [1440,768,390]) {
   const ids=d=>d.inventory[w].filter(x=>x.reachable).map(x=>x.kind+':'+x.key).sort();
   assert.deepEqual(ids(repaired),ids(broken),'preserved inventory at '+w);
 }
 for(const f of broken.ranges.filter(r=>r.severity==='hard')){
   assert.ok(repaired.evidence[f.worst],'same-width after evidence: '+f.worst);
 }
 const narrow=['--range','320-768','--no-evidence'];
 for(const [k,want] of Object.entries({
   clean:[], hidden:['HIDDEN_OVERFLOW #clipped 320 499'], carousel:[], debounce:['SIDEWAYS #debounced 540 560'],
 })){
   const d=await run(k,k,narrow);
   assert.deepEqual(hard(d),want,k);
 }
 const fast=await run('island','island-fast',['--range','704-720','--no-evidence']);
 assert.deepEqual(hard(fast),[]);
 const exact=await run('island','island-exact',['--range','704-720','--exhaustive','--no-evidence']);
 assert.deepEqual(hard(exact),['SIDEWAYS #island 713 713']);
 assert.equal(exact.widths.length,17);
 const spacing=await run('spacing','spacing',['--range','390-1440','--step','128','--no-evidence']);
 assert.deepEqual(hard(spacing),[390,768,1440].map(w=>'SPACING_BREAKS #spacing-clip '+w+' '+w).sort());
 assert.equal(submitted,0);
 console.log('All 7 fixture scenarios passed; 5 → 0 hard ranges; verified matched screens and preserved reachable inventory.');
 console.log('Evidence: '+output);
}finally{server.close();}
