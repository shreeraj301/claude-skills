import { createHash } from 'node:crypto';
import { readFile,mkdir,writeFile } from 'node:fs/promises';
import { join,resolve,relative,dirname } from 'node:path';
import { createRequire } from 'node:module';
import { capture,compare } from './runtime.mjs';
const [url,baselineDir='handoff',out='handoff/match',...args]=process.argv.slice(2);
if(!url){console.error('Usage: node match_check.mjs LOOPBACK_ORIGIN [handoff] [out] [--fail-on-snags]');process.exit(2);}
const require=createRequire(resolve('package.json'));
const {chromium}=require(process.env.HANDOFF_PW_PACKAGE||'playwright');
const browser=await chromium.launch({executablePath:process.env.HANDOFF_CHROMIUM||undefined});
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cell=s=>esc(typeof s==='string'?s:JSON.stringify(s)).replace(/\|/g,'&#124;').replace(/\n/g,' ');
const shot=(p,root)=>p?encodeURI(relative(resolve(out),resolve(root,p))):null;
const hint={
 'state-visible':'Implement the documented trigger and render the missing state.',
 visible:'Restore this key element or agree on a different element ID.',
 text:'Use the approved prototype copy.',
 fontWeight:'Match the approved font-weight token.',
 color:'Use the approved foreground token.',
 'sibling-gap':'Match the spacing from the previous visible sibling.'
};
try{
 const [manifestText,baselineText]=await Promise.all(['manifest.json','baseline.json'].map(f=>readFile(join(baselineDir,f),'utf8')));
 const config=JSON.parse(manifestText),baseline=JSON.parse(baselineText);
 const actual=await capture(browser,url,config,{out});
 const result=compare(baseline,actual);
 const hash=s=>createHash('sha256').update(s).digest('hex');
 result.proof={manifest:hash(manifestText),baseline:hash(baselineText)};
 const prevPath=join(out,'match.json');
 try{
  const prev=JSON.parse(await readFile(prevPath,'utf8'));
  if(prev.proof?.manifest!==result.proof.manifest||prev.proof?.baseline!==result.proof.baseline)throw Error('Cannot reuse snag history against a different baseline. Use a new output directory.');
  const sig=s=>JSON.stringify([s.screen,s.state,s.key,s.property]);
  const all=[...(prev.snags||[]),...(prev.closedSnags||[])];
  let next=Math.max(0,...all.map(s=>parseInt(s.id.slice(2),10)||0))+1;
  const existing=new Map(all.map(s=>[sig(s),s.id]));
  for(const s of result.snags)s.id=existing.get(sig(s))||'S-'+String(next++).padStart(2,'0');
  const current=new Set(result.snags.map(sig));
  result.closedSnags=all.filter(s=>!current.has(sig(s))).map(s=>({...s,closed:s.closed||new Date().toISOString().slice(0,10)}));
 }catch(err){if(err.code!=='ENOENT')throw err;}
 await mkdir(out,{recursive:true});
 await writeFile(prevPath,JSON.stringify(result,null,2)+'\n');
 const lines=['# Snag list','','Measured assertions: '+result.checks+'. Open snags: '+result.snags.length+'.',''];
 const html=['<!doctype html><meta charset="utf-8"><title>Handoff snag evidence</title><style>body{font:16px system-ui;margin:32px;background:#f5f3ee;color:#121826}section{margin-block:32px;border-block-start:1px solid #8a93a6}figure{margin:8px 0;display:grid;grid-template-columns:1fr 1fr;gap:12px}img{max-width:100%;max-height:480px;background:white}code{overflow-wrap:anywhere}</style><h1>Snag evidence</h1>'];
 for(const s of result.snags){
  lines.push('## '+s.id+' · '+cell(s.screen)+' / '+cell(s.state)+' / '+cell(s.key)+' / '+cell(s.property),'',hint[s.property]||'Inspect the corresponding prototype value and align the build.','','| Width | Expected | Found | Tolerance | Proof |','| --- | --- | --- | --- | --- |');
  html.push('<section><h2>'+esc(s.id+' '+s.key+' · '+s.property)+'</h2>');
  for(const v of s.values){
   const b=shot(v.before,baselineDir), a=shot(v.after,out);
   lines.push('| '+v.width+' px | '+cell(v.expected)+' | '+cell(v.found)+' | '+cell(v.tolerance)+' | '+((b||a)?'[Compare](snag-list.html#'+s.id+'-'+v.width+')':'No screenshot')+' |');
   html.push('<div id="'+s.id+'-'+v.width+'"><h3>'+v.width+' px</h3><p>Expected <code>'+cell(v.expected)+'</code>; found <code>'+cell(v.found)+'</code></p><figure>'+[b,a].map((src,i)=>'<div><strong>'+(i?'Build':'Prototype')+'</strong><br>'+(src?'<img src="'+esc(src)+'" alt="'+(i?'Build':'Prototype')+' crop">':'Screenshot unavailable')+'</div>').join('')+'</figure></div>');
  }
  lines.push('');html.push('</section>');
 }
 for(const s of result.closedSnags||[])lines.push('- ~~'+cell(s.id+' '+s.key+' '+s.property)+'~~ closed '+cell(s.closed));
 await writeFile(join(out,'snag-list.md'),lines.join('\n')+'\n');
 await writeFile(join(out,'snag-list.html'),html.join('\n')+'\n');
 console.log(result.checks+' comparisons; '+result.snags.length+' open snags.');
 if(args.includes('--fail-on-snags')&&result.snags.length)process.exitCode=1;
}finally{await browser.close();}
