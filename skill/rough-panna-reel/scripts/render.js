// Renders the page template frame by frame.
// node render.js WORKDIR full            -> JPEG frames to stdout (pipe into ffmpeg)
// node render.js WORKDIR test t1 t2 ...  -> WORKDIR/check_<t>.jpg stills
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [dir, mode, ...times] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await p.goto('file://' + path.join(path.resolve(dir), 'template.html'));
  await p.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
  if (mode === 'test') {
    for (const t of times.map(Number)) {
      await p.evaluate(t => render(t), t);
      await p.screenshot({ path: path.join(dir, `check_${t}.jpg`), type: 'jpeg', quality: 80 });
    }
  } else {
    const dur = await p.evaluate(() => window.DATA.duration);
    const n = Math.round(dur * 30);
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => render(t), i / 30);
      const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
      if (!process.stdout.write(buf)) await new Promise(r => process.stdout.once('drain', r));
    }
  }
  await b.close();
})();
