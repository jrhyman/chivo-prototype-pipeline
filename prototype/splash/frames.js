// Render the prototype's Welcome splash as a frame sequence (30 fps, 0–3.5 s) in one language, at 2x, by freezing the CSS animations at each t.
const fs = require('fs'); const path = require('path'); const { chromium } = require('playwright');
const ex = require('/home/claude/suite/ex.js');
const SRC = process.env.CHIVO_SRC || '/home/claude/b793/out';
const R = require('/home/claude/b793/rlib.js');
(async () => {
  const lang = process.argv[2] || 'en', outdir = process.argv[3]; fs.mkdirSync(outdir, { recursive: true });
  const w = ex.start(); if (lang === 'es') w.click('ES'); w.advance(300);
  let html = w.tree.map(v => R.ser(v, true)).join(''); // keepChrome: the pills are part of the sequence (they fade in at 3.05 s)
  const src = fs.readFileSync(SRC + '/Main.dc.html', 'utf8'); const m = src.match(/<sc-if value="\{\{splashPlaying\}\}"[^>]*>\s*<style>([\s\S]*?)<\/style>/); html = '<style>' + m[1] + '</style>' + html;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  await p.setContent(R.page_html(html, ['Main']), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => document.getAnimations().forEach(a => a.pause()));
  const fps = 30, frames = Math.round(3.5 * fps) + 1;
  for (let i = 0; i < frames; i++) { const t = Math.round(i * 1000 / fps); await p.evaluate(t => document.getAnimations().forEach(a => { a.currentTime = t; }), t); await p.screenshot({ path: path.join(outdir, 'f' + String(i).padStart(4, '0') + '.png') }); }
  await b.close(); console.log('frames', frames, 'in', outdir);
})();
