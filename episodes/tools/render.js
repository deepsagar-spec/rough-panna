// Render a Rough Panna episode page to video frames.
// node render.js <reel.html> test <t1> <t2> ...   -> stills <outdir>/still_<t>.jpg
// node render.js <reel.html> full > frames.mjpeg  -> JPEG frames on stdout; writes info.json + activity.json beside the html
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [html, mode, ...ts] = process.argv.slice(2); const dir = path.dirname(path.resolve(html));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('ERR', e.message));
  await p.goto('file://' + path.resolve(html)); await p.waitForFunction(() => window.ready);
  const info = await p.evaluate(() => ({ t: window.SCT, D: window.DUR }));
  fs.writeFileSync(path.join(dir, 'info.json'), JSON.stringify(info)); console.error(JSON.stringify(info));
  if (mode === 'test') {
    for (const t of ts.map(Number)) { await p.evaluate(t => render(t), t); await p.screenshot({ path: path.join(dir, `still_${t}.jpg`), type: 'jpeg', quality: 80 }); }
  } else {
    const n = Math.round(info.D * 30); const act = [];
    for (let i = 0; i < n; i++) {
      act.push(await p.evaluate(t => { render(t); return window.ACT }, i / 30));
      const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
      if (!process.stdout.write(buf)) await new Promise(r => process.stdout.once('drain', r));
    }
    fs.writeFileSync(path.join(dir, 'activity.json'), JSON.stringify(act));
  }
  await b.close();
})();
