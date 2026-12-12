export function localBase(input) {
  const u=new URL(input);
  if(!['http:','https:'].includes(u.protocol)||!['localhost','127.0.0.1','[::1]'].includes(u.hostname)||u.username||u.password||u.pathname!=='/'||u.search||u.hash) throw Error('Use a loopback HTTP(S) origin with dummy data; no remote URLs or credentials.');
  return u;
}
export function localPath(value) {
  if(typeof value!=='string'||!value.startsWith('/')||value.startsWith('//')||/[\\\u0000-\u001f]/u.test(value)) throw Error('Use an explicit same-origin path.');
  const u=new URL(value,'http://paths.invalid');
  if(u.origin!=='http://paths.invalid') throw Error('Path leaves the configured origin');
  return u.pathname+u.search+u.hash;
}
export const slug=s=>typeof s==='string'&&/^[a-z][a-z0-9-]{0,60}$/.test(s);
export async function sandbox(browser,base,width,spec) {
  const blocked=[];
  const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce',serviceWorkers:'block',acceptDownloads:false});
  try{
    await context.addInitScript(()=>document.addEventListener('submit',e=>e.preventDefault(),true));
    await context.route('**/*',async route=>{
      const req=route.request(),u=new URL(req.url()), method=req.method();
      const safePaths=spec.safeGetPatterns||[];
      const safeGet=safePaths.some(p=>p.endsWith('*')?u.pathname.startsWith(p.slice(0,-1)):u.pathname===p);
      if(u.origin!==base.origin || !['GET','HEAD'].includes(method) || !safeGet){
        blocked.push({method, path:u.origin===base.origin?u.pathname:'[external]', kind:req.resourceType()});
        return route.abort('blockedbyclient');
      }
      // Fulfill rather than continue: encrypted upstream redirects must be rechecked
      // and Playwright's route handling normally only sees the first redirect.
      try{
        const response=await route.fetch({maxRedirects:0,timeout:5000});
        if(response.status()>=300&&response.status()<400&&response.headers().location){
          const next=new URL(response.headers().location,u);
          blocked.push({method,path:next.origin===base.origin?next.pathname:'[external redirect]',kind:'redirect'});
          return route.abort('blockedbyclient');
        }
        // Remove redirect-triggering Refresh and cookies; no credential reuse.
        const headers=response.headers(); delete headers.refresh; delete headers['set-cookie'];
        return route.fulfill({response,headers});
      }catch{try{await route.abort('failed');}catch{}}
    });
    await context.routeWebSocket('**/*',socket=>{blocked.push({method:'WEBSOCKET',path:'[blocked]',kind:'socket'});socket.close();});
    const page=await context.newPage();
    const dialogs=[];
    page.on('dialog',d=>{dialogs.push(d.type());void d.dismiss().catch(()=>{});});
    context.on('page',p=>{if(p!==page)void p.close().catch(()=>{});});
    return {context,page,blocked,dialogs};
  }catch(e){await context.close();throw e;}
}
