import { createServer } from 'node:http';
export function fixture(variant, target){
 const stats={writes:0,reads:0};
 const drift=variant==='drift';
 const demoSources=[{title:'Field survey'},{title:'Site plan'},{title:'Building notes'}];
 const styles='<style>*{box-sizing:border-box}body{background:#f5f3ee;color:#121826;font:16px Arial,sans-serif;margin:0}main{margin:48px auto;max-width:720px;padding:0 24px}section{margin-top:24px}h1{height:42px;margin:0;font-size:32px;line-height:42px;font-weight:'+(drift?600:500)+'}p{height:26px;margin:0;line-height:26px}button{width:164px;height:40px;padding:0;border:1px solid #8a93a6;background:#fff;color:inherit;text-align:center;font:inherit}#accent{color:'+(drift?'#842347':'#1f4fd8')+'}#spacing{margin-top:'+(drift?'18px':'12px')+'}#opened{margin-top:8px}</style>';
 const top='<html lang="en"><head><title>Synthetic drawing desk</title>'+styles+'</head><body><main>';
 const end='</main></body></html>';
 let markup=top+'<div data-handoff="ready">Prototype flow</div><section><h1 data-handoff="title">Drawing desk</h1></section>'
 +'<section><p data-handoff="accent" id="accent">Ready for review</p></section>'
 +'<section><p data-handoff="copy">'+(drift?'Review the drawing.':'Review the drawings.')+'</p></section>'
 +'<section><p>Project</p><p data-handoff="spacing" id="spacing">'+demoSources[0].title+'</p></section>'
 +(drift?'':'<section><button data-handoff="details" type="button" onclick="document.getElementById(\'opened\').hidden=false">Open details</button><p id="opened" hidden>Detail panel is open.</p></section>')
 +'<section><button data-handoff="send" type="button" onclick="fetch(\'/api/send\',{method:\'POST\'}).catch(()=>{})">Stub send</button></section>'+end;
 if(variant==='role')markup=markup.replace(' data-handoff="details"','');
 if(variant==='hostile')markup=markup.replace('</main>', '<script>fetch("/jump").catch(()=>{}); fetch("'+target+'/outbound").catch(()=>{});</script></main>');
 const error=top+(drift?'<h1>Drawing desk</h1>':'<div data-handoff="error-ready">Error state</div><section><h1 data-handoff="error-title">Can’t load drawings</h1></section>')+end;
 const server=createServer((req,res)=>{
   if(req.method!=='GET'){stats.writes++;res.writeHead(405);res.end();return;}
   stats.reads++;
   const u=new URL(req.url,'http://127.0.0.1');
   if(variant==='hostile'&&u.pathname==='/jump'){res.writeHead(302,{Location:target+'/redirected'});res.end();return;}
   if(u.pathname!=='/'){res.writeHead(404);res.end();return;}
   res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(u.searchParams.get('view')==='error'?error:markup);
 });
 return {server,stats};
}
