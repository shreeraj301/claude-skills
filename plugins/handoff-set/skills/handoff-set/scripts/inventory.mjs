import { readFile,writeFile } from 'node:fs/promises';
import { join,resolve } from 'node:path';
import { createRequire } from 'node:module';
import { capture } from './runtime.mjs';
const [url,manifest,out='handoff']=process.argv.slice(2);
if(!url||!manifest){console.error('Usage: node inventory.mjs LOOPBACK_ORIGIN manifest.json [handoff]');process.exit(2);}
const require=createRequire(resolve('package.json'));
const {chromium}=require(process.env.HANDOFF_PW_PACKAGE||'playwright');
const browser=await chromium.launch({executablePath:process.env.HANDOFF_CHROMIUM||undefined});
try{
 const config=JSON.parse(await readFile(manifest,'utf8'));
 const baseline=await capture(browser,url,config,{out,controls:config.auditControls===true});
 await writeFile(join(out,'manifest.json'),JSON.stringify(config,null,2)+'\n');
 await writeFile(join(out,'baseline.json'),JSON.stringify(baseline,null,2)+'\n');
 console.log('Captured '+baseline.records.length+' state/viewport records and '+baseline.interactions.length+' approved interactions.');
}finally{await browser.close();}
