const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const [,, key, what] = process.argv;
const spec = JSON.parse(fs.readFileSync(path.join(__dirname, 'out', key + '.spec.json'), 'utf8'));
const txt = JSON.stringify(spec.ep) + spec.typing.map(s => s.text).join('') + '남은시간CASE잠깐정답뭐야?0123456789.몇초걸렸나댓글로';
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await page.goto('file://' + path.join(__dirname, 'template.html'));
  await page.evaluate(async ([spec, txt]) => {
    init(spec);
    await Promise.all(['800 80px "Nanum Myeongjo"', '400 40px "Nanum Gothic Coding"', '700 40px "Nanum Gothic Coding"', '500 30px P', '700 30px P'].map(f => document.fonts.load(f, txt)));
    await document.fonts.ready;
  }, [spec, txt]);
  const FPS = 30;
  if (what === 'preview') {
    const dir = path.join(__dirname, 'out', 'preview_' + key); fs.mkdirSync(dir, { recursive: true });
    const R = spec.reveal, ts = [0.3, 1.5, spec.think - 0.3, spec.think + spec.T * 0.5, R - 0.6, spec.hit + 0.5, spec.hit + 1.2, spec.dur - 0.3];
    for (const [i, t] of ts.entries()) { await page.evaluate(([t, f]) => setTime(t, f), [t, Math.round(t * FPS)]); await page.screenshot({ path: `${dir}/${i}.png` }); }
  } else {
    const out = path.join(__dirname, 'out', `${key}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-i', path.join(__dirname, 'out', key + '.wav'),
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const n = Math.round(FPS * spec.dur);
    for (let i = 0; i < n; i++) {
      await page.evaluate(([t, f]) => setTime(t, f), [i / FPS, i]);
      const buf = await page.screenshot({ type: 'jpeg', quality: 94 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
