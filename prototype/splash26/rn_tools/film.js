// node film.js <outdir> art|en|es <scale> : every frame of the opening at 60 fps, from the built board (build 824), without the prototype's own pills, label and build line
const fs = require('fs'), path = require('path'), { chromium } = require('playwright'); const [,, outdir, mode, scale] = process.argv, SRC = '/home/claude/chivo-prototype-pipeline/prototype/out';
process.env.CHIVO_SRC = SRC; const ex = require('/home/claude/suite/ex.js'), R = require('/home/claude/b793/rlib.js');
(async () => { fs.mkdirSync(outdir, { recursive: true }); const w = ex.start(); if (mode === 'es') w.click('ES'); w.advance(300);
  let html = w.tree.map(v => R.ser(v, true)).join(''); const src = fs.readFileSync(SRC + '/Main.dc.html', 'utf8');
  if (!/<canvas/.test(html)) html = html.replace('<div aria-hidden="true" data-splash="tray"', '<canvas style="position:absolute;left:0;top:0;width:390px;height:844px;pointer-events:none"></canvas><div aria-hidden="true" data-splash="tray"');
  const js = src.slice(src.indexOf('// Opening animation, from the designer'), src.indexOf('class Component extends DCLogic {')), m = src.slice(src.indexOf('  splashStart(cv) {'), src.indexOf('  splashStop() {'));
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: +scale }); await p.setContent(R.page_html(html, ['Main']), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  const info = await p.evaluate(mode => { const cv = document.querySelector('canvas'), root = cv.parentNode, out = [];
    document.querySelectorAll('button[style*="rgba(8, 6, 40, 0.9)"]').forEach(x => x.style.display = 'none');
    root.querySelectorAll('p[data-splash="fade"]').forEach(x => x.style.display = 'none'); root.querySelectorAll('p[data-splash="btn"]').forEach(x => x.style.top = '800px');
    if (mode === 'art') [...root.children].forEach(x => { if (x !== cv && x.dataset.splash !== 'art') x.style.display = 'none'; });
    // square corners: the phone's own, not the board's
    for (let x = root; x && x !== document.documentElement; x = x.parentNode) { const s = getComputedStyle(x); out.push(s.backgroundColor + ' r' + s.borderRadius); x.style.borderRadius = '0'; } return [...root.children].filter(x => getComputedStyle(x).display !== 'none').map(x => x.tagName + ':' + (x.dataset.splash || '') + ':' + x.textContent.trim().slice(0, 30)).concat(out); }, mode); console.log(info.join('\n'));
  await p.evaluate(() => { document.querySelector('canvas').style.display = 'none'; }); await p.screenshot({ path: path.join(outdir, 'rest.png') }); await p.evaluate(() => { document.querySelector('canvas').style.display = 'block'; });
  await p.addScriptTag({ content: js + '\nclass T { setState() {}\n' + m + '}\nvar tt = new T(); tt.splashStart(document.querySelector("canvas")); document.getAnimations().forEach(a => a.pause());' });
  const N = mode === 'art' ? 150 : 210; // art: 2.5 s; reference: 3.5 s
  for (let i = 0; i < N; i++) { await p.evaluate(t => new Promise(r => { document.getAnimations().forEach(a => { a.currentTime = t; }); tt.splashDraw(document.querySelector('canvas').getContext('2d'), document.querySelector('canvas').width / 390, t / 1000); requestAnimationFrame(() => requestAnimationFrame(r)); }), Math.min(2699, i * 1000 / 60)); await p.screenshot({ path: path.join(outdir, 'f_' + String(i + 1).padStart(4, '0') + '.png') }); }
  await b.close(); })();
