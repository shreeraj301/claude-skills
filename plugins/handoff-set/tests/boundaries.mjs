import assert from 'node:assert/strict';
import { once } from 'node:events';
import { createRequire } from 'node:module';
import { join,resolve } from 'node:path';
import { readFile } from 'node:fs/promises';
import { capture,compare } from '../skills/handoff-set/scripts/runtime.mjs';
import { localBase } from '../skills/handoff-set/scripts/safety.mjs';
import { fixture } from './fixture_server.mjs';

const path=resolve(process.argv[2]);
const config=JSON.parse(await readFile(join(path,'manifest.json'),'utf8'));
const baseline=JSON.parse(await readFile(join(path,'baseline.json'),'utf8'));
const app=[];
const serve=async x=>{
 app.push(x);
 x.server.listen(0,'127.0.0.1'); await once(x.server,'listening');
 return 'http://127.0.0.1:'+x.server.address().port;
};
const require=createRequire(join(resolve(process.env.HANDOFF_TEST_TOOLS||'.test-tools'),'package.json'));
const {chromium}=require('playwright');
const browser=await chromium.launch({executablePath:process.env.HANDOFF_CHROMIUM||undefined});
try{
 const safeRole=await serve(fixture('role'));
 assert.equal(compare(baseline,await capture(browser,safeRole,config)).snags.length,0,'exact-role fallback holds across DOM rebuild');
 const outsider=fixture('observed outsider'), target=await serve(outsider), hostile=await serve(fixture('hostile',target));
 const locks={...config,safeGetPatterns:['/','/jump']};
 const out=await capture(browser,hostile,locks);
 assert.equal(outsider.stats.reads,0,'the foreign origin observed no GET or redirects');
 assert.equal(outsider.stats.writes,0);
 assert.ok(out.records.flatMap(r=>r.blocked).some(x=>x.kind==='redirect'));
 assert.ok(out.records.flatMap(r=>r.blocked).some(x=>x.path==='[external]'));
 assert.throws(()=>localBase('https://example.com'));
 console.log('Held-out: role fallback, external GET/redirect prevention, and remote-origin rejection passed.');
}finally{
 await browser.close();
 await Promise.all(app.map(x=>new Promise(r=>x.server.close(r))));
}
