import { readFile,writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { capture } from './runtime.mjs';
const [origin,path,out='interactions.json']=process.argv.slice(2);
if(!origin||!path)throw Error('Usage: node clickthrough.mjs LOOPBACK_ORIGIN manifest.json [interactions.json]');
const config=JSON.parse(await readFile(path,'utf8'));
if(config.auditControls!==true)throw Error('Control actions require explicit opt-in and reviewed entries in the manifest.');
const require=createRequire(resolve('package.json'));
const {chromium}=require(process.env.HANDOFF_PW_PACKAGE||'playwright');
const browser=await chromium.launch({executablePath:process.env.HANDOFF_CHROMIUM||undefined});
try{
 const result=await capture(browser,origin,config,{controls:true});
 await writeFile(out,JSON.stringify({interactions:result.interactions,blocked:result.records.flatMap(x=>x.blocked)},null,2)+'\n');
}finally{await browser.close();}
