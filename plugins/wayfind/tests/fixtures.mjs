import http from 'node:http';

export const filler = [
  'PROJECTS','Manage your projects here','Welcome back! Let’s get things done today.',
  'Great job staying organised!','Type a name to filter the list below',
  'Clicking this button opens Harbour','Click a column heading to sort','Here you can see your projects.'
];
let repaired=false;
export const repairFixture=()=>{repaired=true;};
const head = '<meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:16px;font:16px system-ui;height:2300px}button{background:#2448ac;color:white;padding:8px}button[aria-label=Back]{background:transparent;color:#192633}footer{color:#555}#controls{position:fixed;bottom:12px;left:16px;background:white;padding:8px}a[role=button]{background:#2448ac;color:white;padding:8px}</style>';
const screen = (which, link, current) => `<nav aria-label="Sections"><a href="/${current}/projects" ${which==='Projects'?'aria-current="page"':''}>Projects</a></nav><main><h1>${which}</h1><div id="controls">${link}</div></main>`;
export const server = http.createServer((req,res)=>{
  const [_, variant, route]=new URL(req.url,'http://example.invalid').pathname.split('/');
  if(req.method!=='GET'){res.writeHead(405);res.end();return;}
  res.setHeader('content-type','text/html; charset=utf-8');
  if(variant==='guard'){
    res.end('<!doctype html>'+head+'<title>Control</title><h1>Control</h1><form method=post action=/should-not-submit><button>Continue</button></form>');return;
  }
  if(variant==='cross') {
    const title=route==='projects'?'Projects':route==='harbour'?'Harbour':'Summary';
    const link=route==='projects'?'<label>Search <input autocomplete="on" name="q"></label> <a role=button data-primary href="/cross/harbour">Open Harbour</a>':route==='harbour'?'<button type=button aria-label="Back" onclick="history.back()">←</button> <a data-primary href="/cross/summary">Open Summary</a>':'<button type=button aria-label="Back" onclick="history.back()">←</button>';
    res.end('<!doctype html>'+head+'<title>'+title+'</title>'+screen(title,link,variant));return;
  }
  const mode=JSON.stringify(variant==='paired'?(repaired?'fixed':'broken'):['broken','fixed','trap','apptrap','skip','mismatch','left','noentry'].includes(variant)?variant:'fixed');
  res.end(`<!doctype html>${head}<title>Projects</title><div id="app"></div><script>
let mode=${mode}, draft='', savedY=0, traversed=false, appBack=false;
const base='/'+${JSON.stringify(variant)}, broken=mode==='broken', path=()=>location.pathname.split('/').at(-1);
history.scrollRestoration='manual';
function render(){
 const route=path(), title=route==='projects'?'Projects':route==='harbour'?'Harbour':'Summary';
 document.title=title;
 app.innerHTML='<nav aria-label="Sections"><a href="'+base+'/projects" '+(route==='projects'?'aria-current=page':'aria-current=location')+'>Projects</a></nav><main>'+(broken&&route==='projects'?'<p>${filler[0]}</p>':'')+'<h1>'+title+'</h1>'+(broken&&route==='projects'?'<aside>${filler.slice(1).map(x=>'<p>'+x+'</p>').join('')}</aside>':'')+'<div id=controls>'+
 (route==='projects'?'<label>Search <input type=text></label> <span>Max 40 characters</span> <button data-primary data-go=harbour>Open Harbour</button>':route==='harbour'?'<button type=button aria-label=Back onclick="history.back()">←</button> <button data-primary data-go=summary>Open Summary</button>':'<button type=button aria-label=Back onclick="history.back()">←</button> <button data-primary type=button>Review</button>')+'</div></main>';
 const input=app.querySelector('input');if(input){input.value=broken?'':draft;input.oninput=()=>{draft=input.value;};}
 for(const button of app.querySelectorAll('[data-go]'))button.onclick=()=>go(button.dataset.go);
 if(mode==='apptrap'&&route==='harbour')app.querySelector('[aria-label=Back]').onclick=()=>{appBack=true;history.back();};
 if(mode==='mismatch'&&route==='harbour')app.querySelector('[aria-label=Back]').onclick=()=>go('summary');
 if((mode==='trap'||mode==='apptrap'&&appBack) && traversed && route==='projects')setTimeout(()=>go('harbour'),300);
}
function go(route){
 if(path()==='projects')savedY=scrollY;
 if(mode==='noentry'&&route==='harbour')history.replaceState({},'',base+'/'+route);
 else if(mode==='skip'&&route==='summary')history.replaceState({},'',base+'/'+route);
 else history.pushState({},'',base+'/'+route);
 render();scrollTo(0,0);
}
onpopstate=()=>{traversed=true;render();scrollTo(0,!broken&&path()==='projects'?savedY:0);if(!broken&&path()==='projects')app.querySelector('input')?.focus({preventScroll:true});};
render();
</script>`);
});
if(process.argv[1]?.endsWith('fixtures.mjs'))server.listen(0,'127.0.0.1',()=>console.log(server.address().port));
