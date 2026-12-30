// Welcome with the opening animation, frame by frame (30 fps, 2x), from the built board: node frames.js <src> <outdir> [en|es]
const fs = require('fs'), path = require('path'), { chromium, webkit } = require('playwright'); const ENGINE = process.env.CHIVO_ENGINE === 'webkit' ? webkit : chromium; // CHIVO_ENGINE=webkit: Safari's engine
const [,, SRC, outdir, lang] = process.argv; process.env.CHIVO_SRC = SRC; const ex = require('/home/claude/suite/ex.js'), R = require('/home/claude/b793/rlib.js');
(async () => { fs.mkdirSync(outdir, { recursive: true }); const w = ex.start(); if (lang === 'es') w.click('ES'); w.advance(300);
  let html = w.tree.map(v => R.ser(v, true)).join(''); const src = fs.readFileSync(SRC + '/Main.dc.html', 'utf8');
  if (!/<canvas/.test(html)) html = html.replace('<div aria-hidden="true" data-splash="tray"', '<canvas style="position:absolute;left:0;top:0;width:390px;height:844px;pointer-events:none"></canvas><div aria-hidden="true" data-splash="tray"');
  const js = src.slice(src.indexOf('// Opening animation, from the designer'), src.indexOf('class Component extends DCLogic {')), m = src.slice(src.indexOf('  splashStart(cv) {'), src.indexOf('  splashStop() {'));
  const b = await ENGINE.launch(), p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 }); await p.setContent(R.page_html(html, ['Main']), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => { document.querySelector('canvas').style.display = 'none'; }); await p.screenshot({ path: path.join(outdir, 'rest.png') }); await p.evaluate(() => { document.querySelector('canvas').style.display = 'block'; });
  await p.addScriptTag({ content: js + '\nclass T { setState() {}\n' + m + '}\nvar tt = new T(); tt.splashStart(document.querySelector("canvas")); document.getAnimations().forEach(a => a.pause());' });
  for (let i = 0; i < 94; i++) { await p.evaluate(t => new Promise(r => { document.getAnimations().forEach(a => { a.currentTime = t; }); requestAnimationFrame(() => requestAnimationFrame(r)); }), Math.min(2700, i * 1000 / 30)); await p.screenshot({ path: path.join(outdir, 'f_' + String(i + 1).padStart(4, '0') + '.png') }); }
  await b.close(); })();
