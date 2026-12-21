import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { setTimeout as wait } from 'node:timers/promises';
const pkg='in.khakata.game.stabilitypreview', port=9229;
const adb=(...args)=>execFileSync('adb',args,{encoding:'utf8',timeout:12000}).trim();
async function connect(){
  adb('shell','am','start','-W','-n',pkg+'/in.khakata.game.GameActivity');
  for(let i=0;i<100;i++){
    try {
      const pid=adb('shell','pidof',pkg).split(/\s+/)[0];
      adb('forward','tcp:'+port,'localabstract:webview_devtools_remote_'+pid);
      const response=await fetch('http://127.0.0.1:'+port+'/json/list',{signal:AbortSignal.timeout(3000)});
      const target=(await response.json()).find(t=>t.type==='page'&&t.url.includes('appassets.androidplatform.net'));
      if(target){
        const ws=new WebSocket(target.webSocketDebuggerUrl);
        await new Promise((ok,no)=>{
          ws.addEventListener('open',ok,{once:true});ws.addEventListener('error',no,{once:true});
        });
        let serial=0;
        const pending=new Map();
        ws.addEventListener('message',event=>{
          const msg=JSON.parse(event.data), p=pending.get(msg.id);
          if(p){pending.delete(msg.id);p(msg);}
        });
        return {
          close:()=>ws.close(),
          async evaluate(expression){
            const id=++serial;
            const out=await Promise.race([
              new Promise(ok=>{
                pending.set(id,ok);
                ws.send(JSON.stringify({id,method:'Runtime.evaluate',params:{expression,returnByValue:true}}));
              }),
              wait(12000,undefined,{ref:false}).then(()=>{throw Error('Runtime.evaluate timeout');}),
            ]);
            assert(!out.error&&!out.result?.exceptionDetails,JSON.stringify(out));
            return out.result.result.value;
          },
        };
      }
    } catch {}
    await wait(1000);
  }
  throw Error('No Android WebView DevTools target');
}
const snapshot=()=>({
  ready:!!window.ready,
  profile:window.kh24Graphics?.profile,
  render:window.kh24Graphics?.renderSize,
  scene:window.kh24Graphics?.sceneRenderSize,
  hdr:window.kh24Graphics?.hdr,
  options:[...(document.querySelector('#v7Quality')?.options||[])].map(o=>o.value),
  error:document.querySelector('.kh20RuntimeError')?.textContent,
});
async function ready(ctx){
  for(let i=0;i<140;i++){
    let s;
    try{s=await ctx.evaluate('('+snapshot+')()');}catch(e){if(i===139)throw e;}
    if(s?.ready&&s.render?.[0]&&s.scene?.[0])return s;
    if(s?.error)throw Error(s.error);
    await wait(1000);
  }
  throw Error('No playable first frame');
}
function budget(s,label,bound){
  assert(s.profile.startsWith(label),JSON.stringify(s));
  for(const [w,h] of [s.render,s.scene])assert(w>2&&h>2&&w*h<=bound,JSON.stringify(s));
  assert.equal(s.hdr,false); assert.deepEqual(s.options,['0','1','2']);
  console.log(label+' '+JSON.stringify(s));
}
let c=await connect();
try{
  budget(await ready(c),'Balanced',118000);
  for(const [value,label,cap] of [['1','High',160000],['2','Low',90000]]){
    await c.evaluate("(()=>{const s=document.querySelector('#v7Quality');s.value="+JSON.stringify(value)+";s.dispatchEvent(new Event('change',{bubbles:true}));})()");
    await wait(2000);
    budget(await ready(c),label,cap);
  }
  await c.evaluate("localStorage.setItem('kh50Quality','1');localStorage.setItem('khAndroidFhd','1');true");
} finally { c.close(); }
adb('shell','am','force-stop',pkg);
c=await connect();
try { budget(await ready(c),'Balanced',118000); }
finally { c.close(); }
console.log('PASS: playable Balanced, session High, Low, and cold launch with stale Full HD settings');
