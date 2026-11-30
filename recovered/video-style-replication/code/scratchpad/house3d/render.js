// usage: node render.js preview  |  node render.js shot <name> <seconds> <out.mp4>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const server = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.jpg') ? 'image/jpeg' : 'application/octet-stream' }); r.end(d); });
}).listen(0);
(async () => {
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => console.log('page:', m.text()));
  page.on('pageerror', e => console.log('pageerror:', e.message));
  await page.goto(`http://127.0.0.1:${port}/${process.env.SCENE || 'scene.html'}?w=1920&h=1080`);
  await page.waitForFunction('window.ready === true', null, { timeout: 60000 });
  await page.waitForTimeout(1500);
  if (process.env.NOAO) await page.evaluate('window.NOAO = true');                       // let the stone texture load
  const grab = async () => Buffer.from((await page.evaluate('window.frameData()')).split(',')[1], 'base64');
  const [mode, name, secs, out] = process.argv.slice(2);
  if (mode === 'preview') {
    const shots = process.env.PREVIEW ? JSON.parse(process.env.PREVIEW) : [['spin360', 0], ['spin360', 0.3], ['spin360', 0.55], ['spin360', 0.8], ['front', 0.5], ['back', 0.5], ['roof', 0.5], ['aerial', 0.4]];
    for (const [s, t] of shots) { const t0 = Date.now(); await page.evaluate(`window.renderShot('${s}', ${t})`); fs.writeFileSync(path.join(root, `prev_${s}_${t}.jpg`), await grab()); console.log(s, t, (Date.now() - t0) + 'ms'); }
  } else if (mode === 'frames') {
    // resumable: one JPEG per frame in <out>/, existing frames are skipped
    const fps = 30, n = Math.round(+secs * fps); fs.mkdirSync(out, { recursive: true });
    const t0 = Date.now(); let done = 0;
    for (let i = 0; i < n; i++) {
      const f = path.join(out, `f_${String(i).padStart(4, '0')}.jpg`);
      if (fs.existsSync(f) && fs.statSync(f).size > 10000) continue;
      await page.evaluate(`window.renderShot('${name}', ${i / (n - 1)})`);
      fs.writeFileSync(f + '.tmp', await grab()); fs.renameSync(f + '.tmp', f); done++;
      if (done % 30 === 0) console.log(`${name} ${i + 1}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    console.log(`${name} complete`);
  } else {
    const fps = 30, n = Math.round(+secs * fps);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
      '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow',
      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      await page.evaluate(`window.renderShot('${name}', ${i / (n - 1)})`);
      const buf = await grab();
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 60 === 0) console.log(`${name} ${i}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close(); server.close();
})();
