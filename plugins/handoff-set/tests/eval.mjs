import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, readFile, writeFile, readdir, symlink } from 'node:fs/promises';
import { join,resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { fixture } from './fixture_server.mjs';
import { states } from '../skills/handoff-set/scripts/runtime.mjs';
import { deltaELab } from '../skills/handoff-set/scripts/color.mjs';
const root=fileURLToPath(new URL('../../../',import.meta.url)), tools=process.env.HANDOFF_TEST_TOOLS||join(root,'.test-tools');
const code=process.env.HANDOFF_SHIPPED_SCRIPTS||fileURLToPath(new URL('../skills/handoff-set/scripts/',import.meta.url));
const out=resolve(process.argv[2]||'.results/handoff-fixture');
await mkdir(out,{recursive:true});
const config={
 name:'Synthetic drawing desk · evaluation fixture',synthetic:true,devCommand:'node plugins/handoff-set/tests/eval.mjs',
 safeGetPatterns:['/'],auditControls:true,sourceCoverageConfirmed:true,dataCoverageConfirmed:true,
 tokenReviewConfirmed:true,motionReviewConfirmed:true,tokenOneOffReview:'No unsupported values used as production tokens.',
 screens:[{id:'desk',path:'/',purpose:'Review drawings',entry:'Start route',states:states.map(name=>name==='default'?{
 name,status:'BUILT',path:'/',ready:'ready',keys:[
 {id:'title',role:'heading',name:'Drawing desk'},{id:'accent'},{id:'copy'},{id:'spacing'},{id:'details',role:'button',name:'Open details'}
 ]}:name==='full error'?{name,status:'BUILT',path:'/?view=error',ready:'error-ready',keys:[{id:'error-title',role:'heading',name:'Can’t load drawings'}]}:
 {name,status:'NOT NEEDED',evidence:'Out of scope for this two-state synthetic acceptance fixture.'}),
 actions:[{id:'details',state:'default',action:'click',safe:true},{id:'send',state:'default',action:'click',safe:true}]
 }],
 data:[
 {id:'drawing-rows',kind:'MOCK',type:'{ title: string }[]',sample:{title:'Field survey'},screens:['desk'],source:'to decide'},
 {id:'send-flow',kind:'STUB',type:'POST request, response TBD',sample:{fixture:true},screens:['desk'],source:'to decide'}
 ],
 notBuilt:[{screen:'desk',id:'send',reason:'A write is explicitly blocked by the test sandbox.'}],
 motion:[]
};
const prototype=fixture('prototype'), drift=fixture('drift');
const urls=[];
for(const x of [prototype,drift]){
 x.server.listen(0,'127.0.0.1');await once(x.server,'listening');urls.push('http://127.0.0.1:'+x.server.address().port);
}
const handoff=join(out,'handoff');
const cfg=join(out,'config.json');await writeFile(cfg,JSON.stringify(config,null,2));
const run=async(command,args,env={})=>{
 const p=spawn(command,args,{cwd:tools,stdio:'inherit',env:{...process.env,...env}});
 const [status]=await once(p,'exit');assert.equal(status,0,args.join(' '));
};
const script=(name,...args)=>run(process.execPath,[join(code,name),...args]);
const python=(name,...args)=>run('python3',[join(code,name),...args]);
const read=async path=>JSON.parse(await readFile(path,'utf8'));
try{
 const a=deltaELab([50,2.6772,-79.7751],[50,0,-82.7485]);
 assert.ok(Math.abs(a-2.0425)<0.0001,'Published CIEDE2000 vector');
 await script('inventory.mjs',urls[0],cfg,handoff);
 await python('gen_spec.py',handoff);
 await symlink(join(tools,'node_modules'),join(handoff,'node_modules'),'dir').catch(e=>{if(e.code!=='EEXIST')throw e});
 // Run the actual portable generated test (not just its helper).
 const project=join(out,'test.config.cjs');
 await writeFile(project,'module.exports = { testDir:'+JSON.stringify(handoff)+',testMatch:/\\bhandoff\\.spec\\.ts$/,workers:1,outputDir:'+JSON.stringify(join(out,'pw-results'))+' };\n');
 await run(join(tools,'node_modules/.bin/playwright'),['test','--config',project],{HANDOFF_BASE_URL:urls[0],HANDOFF_DIR:handoff,HANDOFF_RECORD_SELF_TEST:'1'});
 await script('match_check.mjs',urls[0],handoff,join(handoff,'self-test'),'--fail-on-snags');
 await script('match_check.mjs',urls[1],handoff,join(handoff,'drift'));
 const baseline=await read(join(handoff,'baseline.json'));
 const actual=await read(join(handoff,'drift/match.json'));
 const self=await read(join(handoff,'self-test/match.json'));
 assert.equal(baseline.records.length,4);assert.equal(baseline.records.filter(x=>x.present).length,4);
 assert.equal(self.snags.length,0);assert.ok(self.checks>80);
 assert.deepEqual(actual.snags.map(s=>[s.key,s.property].join(':')).sort(),
  ['(state):state-visible','accent:color','copy:text','details:visible','spacing:sibling-gap','title:fontWeight'].sort());
 for(const row of actual.snags){
  assert.deepEqual(row.widths,[1440,390]);
  assert.ok(row.values.every(v=>v.before&&v.after));
 }
 assert.equal(prototype.stats.writes+drift.stats.writes,0);
 assert.deepEqual(baseline.interactions.map(x=>[x.id,x.outcome]),[['details','CHANGED'],['send','BLOCKED']]);
 await python('build_handoff.py',handoff);
 assert.ok((await readFile(join(handoff,'HANDOFF.md'),'utf8')).includes('Synthetic evaluation only; not issued.'));
 assert.match(await readFile(join(handoff,'handoff-report.md'),'utf8'),/H7 \| Pass in stated scope/);
 const evidence=await read(join(handoff,'spec-proof.json'));
 await writeFile(join(handoff,'spec-proof.json'),JSON.stringify({...evidence,baseline:'stale'}));
 await python('build_handoff.py',handoff);
 assert.match(await readFile(join(handoff,'handoff-report.md'),'utf8'),/SPEC_SELF_TEST_FAILED/);
 await writeFile(join(handoff,'spec-proof.json'),JSON.stringify(evidence));
 await python('build_handoff.py',handoff);
 assert.equal((await readdir(join(handoff,'drift/shots'))).length>0,true);
 console.log('Core pass: '+self.checks+' self-assertions, '+actual.snags.length+' paired snags, '+prototype.stats.writes+' writes.');
}finally{await Promise.all([prototype,drift].map(x=>new Promise(r=>x.server.close(r))));}
