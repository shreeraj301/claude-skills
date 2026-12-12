import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { mkdtemp, mkdir, readFile } from 'node:fs/promises';
import { once } from 'node:events';
import { tmpdir } from 'node:os';
import { resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { mediaThresholds, boundaryProbes } from '../skills/squeeze/scripts/breakpoints.mjs';
import { compareRuns } from '../skills/squeeze/scripts/gate.mjs';

const opts = process.argv.slice(2);
const engine = opts.includes('--webkit') ? 'webkit' : 'chromium';
const tools = name => fileURLToPath(new URL('../skills/squeeze/scripts/'+name,import.meta.url));
const fixture = name => new URL('fixtures/'+name,import.meta.url);
const root = process.env.SQUEEZE_VNEXT_OUT ? resolve(process.env.SQUEEZE_VNEXT_OUT) : await mkdtemp(join(tmpdir(),'squeeze-v-next-'));
await mkdir(root, {recursive:true});
const raw = await readFile(fixture('e8-action-row.html'),'utf8');
let broken = false, writes = 0;
const server = createServer(async (req,res)=>{
  try {
    if(req.method!=='GET') {writes++;res.writeHead(405).end();return;}
    res.setHeader('Content-Type','text/html; charset=utf-8');
    if(req.url==='/actions') res.end(broken?raw.replace('<html lang="en">','<html lang="en" class="regression">'):raw);
    else if(req.url==='/island') res.end(await readFile(fixture('e6-one-pixel.html')));
    else if(req.url==='/protrusion') res.end(await readFile(fixture('e9-protrusion.html')));
    else res.writeHead(404).end();
  } catch {res.writeHead(500).end();}
});
server.listen(0,'127.0.0.1'); await once(server,'listening');
const host = 'http://127.0.0.1:'+server.address().port;
const files = name => join(root,name,'squeeze.json');
async function exec(command,args,exit=0){
  const p=spawn(command,args,{stdio:['ignore','pipe','pipe']});
  let stdout='',stderr='';
  p.stdout.setEncoding('utf8').on('data',text=>stdout+=text);
  p.stderr.setEncoding('utf8').on('data',text=>stderr+=text);
  const [status] = await once(p,'close');
  assert.equal(status,exit,stdout+stderr);
  return stdout+stderr;
}
async function run(path,name,args=[]){
  const line=await exec(process.execPath,[tools('sweep.mjs'),host+path,'--browser',engine,'--out',join(root,name),...args]);
  console.log(line.trim());
  return JSON.parse(await readFile(files(name),'utf8'));
}
const hard = d => d.ranges.filter(r=>r.severity==='hard');
const range = d => hard(d).map(x=>[x.code,x.selector,x.from,x.to]);
try{
  assert.deepEqual(mediaThresholds(['(min-width: 440px) and (max-width: 600px)','(600.5px < width <= 850px)','(width >= 1000px)','(min-width: 40em)','(device-width: 410px)']),[440,600,600.5,850,1000]);
  assert.deepEqual(boundaryProbes([400,401.2],399,404),[403,402,401,400,399]);
  const narrow=['--range','704-720','--no-evidence'];
  const ordinary=await run('/island','ordinary',narrow);
  assert.deepEqual(hard(ordinary),[]);
  const media=await run('/island','media',[...narrow,'--breakpoint-aware']);
  assert.deepEqual(media.breakpoints.discovered,[713]);
  assert.deepEqual(range(media),[['SIDEWAYS','#island',713,713]]);
  const explicit=await run('/island','explicit',[...narrow,'--breakpoint','713']);
  assert.deepEqual(range(explicit),[['SIDEWAYS','#island',713,713]]);
  const held=await run('/protrusion','protrusion',[...narrow,'--breakpoint-aware']);
  assert.ok(held.breakpoints.discovered.some(w=>Math.abs(w-715.5)<0.01));
  assert.deepEqual(range(held),[['SIDEWAYS','#independent',716,716]]);
  const args=['--range','320-1440','--step','32','--breakpoint-aware'];
  const baseline=await run('/actions','baseline',[...args,'--no-evidence']);
  assert.deepEqual(hard(baseline),[]);
  broken=true;
  const regression=await run('/actions','regression',[...args,'--compare',files('baseline')]);
  assert.deepEqual(range(regression),[['SIDEWAYS','#actions',640,862]]);
  const gate=[tools('gate.mjs'),files('baseline'),files('regression')];
  assert.match(await exec(process.execPath,gate,1),/New hard finding: S1 SIDEWAYS #actions/);
  broken=false;
  const repaired=await run('/actions','repaired',[...args,'--compare',files('regression')]);
  assert.deepEqual(hard(repaired),[]);
  assert.match(await exec(process.execPath,[tools('gate.mjs'),files('regression'),files('repaired')]),/No newly verified hard findings/);
  for(const row of hard(regression)){
    assert.ok(row.screenshot);
    assert.ok(repaired.evidence[row.worst]);
    assert.ok((await readFile(join(root,'regression',row.screenshot))).length>1000);
    assert.ok((await readFile(join(root,'repaired',repaired.evidence[row.worst]))).length>1000);
  }
  for(const width of [390,768,1440]) {
    assert.equal(repaired.inventory[width].filter(i=>i.kind==='control'&&i.reachable).length,4);
    assert.deepEqual(repaired.inventory[width],regression.inventory[width]);
  }
  assert.throws(()=>compareRuns({...baseline,browser:{...baseline.browser,version:'other'}},regression),/browser differs/);
  assert.throws(()=>compareRuns({...baseline,runConfig:{...baseline.runConfig,settle:601}},regression),/runConfig differs/);
  assert.throws(()=>compareRuns({...baseline,scanner:'0'.repeat(64)},regression),/scanner differs/);
  assert.throws(()=>compareRuns({...baseline,stress:[]},regression),/checkpoints are missing/);
  assert.throws(()=>compareRuns({...baseline,url:host+'/different'},regression),/url differs/);
  assert.throws(()=>compareRuns({...baseline,readiness:{...baseline.readiness,fontsReady:false}},regression),/did not settle/);
  const manual=await run('/island','manual-evidence',['--range','704-720','--evidence-width','713']);
  assert.equal(manual.sampledWidths.includes(713),false);
  assert.deepEqual(range(manual),[['SIDEWAYS','#island',713,713]]);
  assert.deepEqual(compareRuns(manual,ordinary).missingWidths,[713]);
  const inconclusive=compareRuns(ordinary,manual);
  assert.equal(inconclusive.newHard.length,0);
  assert.equal(inconclusive.unverified.length,1);
  assert.match(await exec(process.execPath,[tools('gate.mjs'),files('ordinary'),files('manual-evidence')],2),/No matching baseline measurement/);
  const replay=await run('/island','manual-replay',[...narrow,'--compare',files('manual-evidence')]);
  assert.ok(replay.widths.includes(713),'compare repeated a previously measured off-grid width');
  assert.equal(compareRuns(manual,replay).missingWidths.length,0);
  const noChange=compareRuns(regression,regression);
  assert.equal(noChange.newHard.length,0,'known hard findings do not count as new');
  await exec('python3',[tools('build_report.py'),files('regression'),'--after',files('repaired'),'--out',root]);
  assert.match(await readFile(join(root,'squeeze-report.md'),'utf8'),/Matched proof images: 1 of 1 changed hard ranges/);
  assert.equal(writes,0);
  console.log(engine+' breakpoint/gate/paired evidence integration passed. Evidence: '+root);
} finally { server.close(); }
