const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(const s of [1,2,3]){await p.goto('file://'+path.join(__dirname,'c.html#'+s));await p.reload();await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:path.join(__dirname,`Rough Panna How to use ${s}.png`)});}
await b.close();})();
