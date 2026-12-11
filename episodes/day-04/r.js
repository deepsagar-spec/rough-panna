const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const mode=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.error('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'reel.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForFunction(()=>window.ready);
const info=await p.evaluate(()=>({D:DUR,SENT,REPLY,CAP,KEYS}));fs.writeFileSync(path.join(__dirname,'info.json'),JSON.stringify(info));console.error(info.D,info.SENT,info.REPLY,info.CAP);
if(mode==='test'){for(const t of process.argv.slice(3).map(Number)){await p.evaluate(t=>render(t),t);await p.screenshot({path:path.join(__dirname,`t_${t}.jpg`),type:'jpeg',quality:70});}}
else{const n=Math.round(info.D*30);for(let i=0;i<n;i++){await p.evaluate(t=>render(t),i/30);const buf=await p.screenshot({type:'jpeg',quality:92});if(!process.stdout.write(buf))await new Promise(r=>process.stdout.once('drain',r));}}
await b.close();})();
