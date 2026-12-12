import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {mkdtemp,writeFile,readFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {classifyLanding,classifyRestore} from '../skills/wayfind/scripts/probe_flow.mjs';

const origin='http://localhost:3000';
const screen = (p,h)=>({url:origin+p,path:p,heading:h});
const p=screen('/projects','Projects'), q=screen('/harbour','Harbour'), old=screen('/home','Home');
assert.equal(classifyLanding(p,true,p,q,old,origin,false),null);
assert.equal(classifyLanding(old,false,p,q,old,origin,false),'SKIPPED');
assert.equal(classifyLanding(q,false,p,q,old,origin,false),'NO_ENTRY');
assert.equal(classifyLanding(q,true,p,q,old,origin,true),'BACK_TRAP');
assert.equal(classifyLanding({...p,url:'https://example.org/'},false,p,q,old,origin,false),'LEFT_APP');
assert.equal(classifyLanding(screen('/draft','Draft'),false,p,q,old,origin,false),'WRONG_DESTINATION');
assert.equal(classifyLanding(screen('/projects',''),false,p,q,old,origin,false),'HEADING_NOT_RESTORED');
const snap=(documentId,count,persisted)=>({documentId,pageShow:{count,persisted}});
assert.equal(classifyRestore(snap('one',1,false),snap('one',2,true)),'bfcache');
assert.equal(classifyRestore(snap('one',1,true),snap('one',1,true)),'same-document');
assert.equal(classifyRestore(snap('one',1,false),snap('two',1,true)),'new-document');
assert.equal(classifyRestore(snap('one',1,false),snap('one',2,false)),'not-observed');
if(process.argv.includes('--unit')){console.log('Back landing and lifecycle classifications passed.');process.exit(0);}

const dir=await mkdtemp(path.join(tmpdir(),'wayfind-eval-'));
const here=new URL('.',import.meta.url);
const fixture=spawn(process.execPath,[fileURLToPath(new URL('fixtures.mjs',here))],{stdio:['ignore','pipe','inherit']});
const [data]=await once(fixture.stdout,'data');const url='http://127.0.0.1:'+String(data).trim();
try{
 const gate=process.argv.includes('--ci-gate');
 const selected=process.argv.slice(2).filter(x=>x!=='--ci-gate');
 const variants=selected.length?selected:['broken','fixed','trap','cross','apptrap'];
 const verify=async v=>{
  const file=path.join(dir,v+'.json'),out=path.join(dir,v),p='/'+v;
  const role='button';
  const fields=v==='cross'?[]:[{role:'textbox',name:'Search',value:'Harbour'}];
  const steps=[{click:{role,name:'Open Harbour',safe:true},expect:{path:p+'/harbour',heading:'Harbour'},fields,back:{role:'button',name:'Back',safe:true}}];
  if(['broken','fixed','cross','skip'].includes(v))steps.push({click:{role:v==='cross'?'link':role,name:'Open Summary',safe:true},expect:{path:p+'/summary',heading:'Summary'},back:{role:'button',name:'Back',safe:true}});
  await writeFile(file,JSON.stringify({url:url+p+'/projects',name:v,safeDummyFields:true,start:{path:p+'/projects',heading:'Projects'},steps}));
  const probe=process.env.WAYFIND_PACKAGED_ROOT?path.join(process.env.WAYFIND_PACKAGED_ROOT,'scripts/probe_flow.mjs'):fileURLToPath(new URL('../skills/wayfind/scripts/probe_flow.mjs',here));
  const child=spawn(process.execPath,[probe,file,out,...(gate?['--fail-on-regression']:[])],{stdio:'inherit',env:process.env});
  const [status]=await once(child,'exit');assert.equal(status,gate&&!['fixed','cross'].includes(v)?4:0,v);
  const evidence=JSON.parse(await readFile(path.join(out,'wayfind-evidence.json')));
  assert.equal(evidence.runs.length,(process.env.WAYFIND_ENGINE||'chromium')==='chromium'?4:2);
  for(const run of evidence.runs){
   const first=run.transitions[0].rules;
   if(v==='trap'){assert.equal(first['W3.1'].code,'BACK_TRAP');continue;}
   if(v==='noentry'){assert.ok(['NO_ENTRY','LEFT_APP'].includes(first['W3.1'].code),JSON.stringify(first['W3.1']));continue;}
   if(v==='skip'){assert.equal(run.transitions[1].rules['W3.1'].code,'SKIPPED');continue;}
   assert.equal(first['W3.1'].status,'Pass');
   if(v==='broken'){
    assert.equal(first['W3.2'].code,'STATE_LOST',JSON.stringify(first['W3.2']));
    assert.ok(first['W3.2'].evidence.codes.includes('SCROLL_LOST'));
    assert.equal(run.screens[0].candidates.length,8,JSON.stringify(run.screens[0].candidates));
   }
   if(v==='fixed'){assert.equal(first['W3.2'].status,'Pass',JSON.stringify(first['W3.2']));assert.equal(run.screens[0].candidates.length,0);assert.equal(first['W3.4'].status,'Pass',JSON.stringify(first['W3.4']));}
   if(v==='apptrap')assert.equal(first['W3.4'].code,'BACK_TRAP',JSON.stringify(first['W3.4']));
   if(v==='mismatch')assert.equal(first['W3.4'].code,'BACK_MISMATCH',JSON.stringify(first['W3.4']));
   if(v==='cross') console.log('cross-document',run.viewport.width,run.mode,'restored:',first['W3.2'].evidence.restored);
   assert.ok(run.screens[1].back.count===1);
  }
  console.log(v+': browser run expectations passed');
 };
 for(let i=0;i<variants.length;i+=3)await Promise.all(variants.slice(i,i+3).map(verify));
 console.log('Evidence directory:',dir);
}finally{fixture.kill();}
