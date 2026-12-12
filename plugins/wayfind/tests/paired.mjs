import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {mkdtemp,writeFile,readFile} from 'node:fs/promises';
import path from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';
import {server,repairFixture,filler} from './fixtures.mjs';

const out=await mkdtemp(path.join(tmpdir(),'wayfind-paired-'));
const script=name=>process.env.WAYFIND_PACKAGED_ROOT?path.join(process.env.WAYFIND_PACKAGED_ROOT,'scripts',name):fileURLToPath(new URL('../skills/wayfind/scripts/'+name,import.meta.url));
const execute=async(command,args,expected=0)=>{const [status]=await once(spawn(command,args,{stdio:'inherit'}),'exit');assert.equal(status,expected);};
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const origin='http://127.0.0.1:'+server.address().port;
const src=path.join(out,'flow.json'),before=path.join(out,'before'),after=path.join(out,'after');
const baseline={name:'Fixture: Projects',url:origin+'/paired/projects',safeDummyFields:true,start:{path:'/paired/projects',heading:'Projects'},
  steps:[{click:{role:'button',name:'Open Harbour',safe:true},expect:{path:'/paired/harbour',heading:'Harbour'},fields:[{role:'textbox',name:'Search',value:'Harbour'}],focus:{role:'textbox',name:'Search'},back:{role:'button',name:'Back',safe:true}},
  {click:{role:'button',name:'Open Summary',safe:true},expect:{path:'/paired/summary',heading:'Summary'},back:{role:'button',name:'Back',safe:true}}]};
let posts=0;
server.prependListener('request',req=>{if(req.method!=='GET')posts++;});
try{
 await writeFile(src,JSON.stringify(baseline));
 await execute(process.execPath,[script('probe_flow.mjs'),src,before]);
 repairFixture();
 await execute(process.execPath,[script('probe_flow.mjs'),src,after]);
 const evidence=(dir)=>path.join(dir,'wayfind-evidence.json');
 const b=JSON.parse(await readFile(evidence(before))),a=JSON.parse(await readFile(evidence(after)));
 for(let i=0;i<4;i++){
   const observed=b.runs[i],fixed=a.runs[i];
   assert.equal(observed.transitions[0].rules['W3.2'].code,'STATE_LOST');
   assert.equal(fixed.transitions[0].rules['W3.2'].status,'Pass');
   assert.equal(observed.transitions[0].rules['W3.2'].evidence.focus.matched,false);
   assert.equal(fixed.transitions[0].rules['W3.2'].evidence.focus.matched,true);
   assert.equal(fixed.transitions[0].rules['W3.4'].evidence.state.focus.matched,true);
   assert.deepEqual(observed.transitions[0].rules['W3.4'].evidence.state.codes,['STATE_LOST','SCROLL_LOST','FOCUS_LOST']);
   assert.deepEqual(new Set(observed.screens[0].candidates.map(c=>c.line)),new Set(filler));
   assert.equal(fixed.screens[0].candidates.length,0);
   assert.deepEqual(observed.screens.map(s=>s.controls),fixed.screens.map(s=>s.controls));
 }
 const decisions=path.join(out,'decisions.json'),report=path.join(out,'report');
 const review={complete:true,afterComplete:true,lines:filler.map((line,i)=>({line,status:'deleted',type:'supporting',rule:['W4.1','W4.1','W4.3','W4.3','W4.2','W4.2','W4.4','W4.3'][i],why:'Expected redundant line in the synthetic fixture.'}))};
 await writeFile(decisions,JSON.stringify({start:review,'step-1':{complete:true,afterComplete:true},'step-2':{complete:true,afterComplete:true}}));
 await execute('python3',[script('build_report.py'),evidence(before),'--after',evidence(after),'--judgments',decisions,'--out',report]);
 const md=await readFile(path.join(report,'wayfind-report.md'),'utf8'),html=await readFile(path.join(report,'wayfind-before-after.html'),'utf8');
 assert.match(md,/Lines deleted: 8/);
 assert.equal((md.match(/W5\.2 inventory Pass/g)||[]).length,12);
 assert.equal((md.match(/W5\.3 Pass/g)||[]).length,12);
 assert.equal((html.match(/data:image\/png;base64,/g)||[]).length,24);
 const guard=path.join(out,'guard.json'),base='/guard';
 await writeFile(guard,JSON.stringify({url:origin+base,start:{path:base,heading:'Control'},steps:[{click:{role:'button',name:'Continue',safe:true},expect:{path:base+'/next',heading:'Next'}}]}));
 await execute(process.execPath,[script('probe_flow.mjs'),guard,path.join(out,'guard')],2);
 assert.equal(posts,0,'No form requests may be submitted');
 const staticPath=path.join(out,'static.html'),staticReport=path.join(out,'static.md');
 await writeFile(staticPath,'<title>Projects</title><nav><a class="active" href="/projects">Projects</a></nav><h1>Projects</h1>');
 await execute('python3',[script('static_audit.py'),staticPath,'--url',origin+'/projects','--out',staticReport]);
 const staticText=await readFile(staticReport,'utf8');
 assert.match(staticText,/W1\.2 Fail/);
 assert.match(staticText,/W3: Not tested, needs a browser/);
 console.log('Paired evidence checks, 8 fixture deletions, 12 matching before/after pairs, and zero form submissions:',out);
}finally{server.close();}
