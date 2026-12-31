// Checks the gallery page (the folder site/ that make.py writes) in a local Chromium: every picture loads, the two groups, the bar's buttons,
// the film in the card and in the large view, the language switch, paging through all screens, the links to a screen, no word broken after
// the hyphen of pre-KYC, and no sideways scroll at phone width. It serves the folder on port 8098 and saves its pictures in <outdir>.
// NODE_PATH=$(npm root -g) node check.js <folder> <outdir>     (ends "0 failed of 31")
// The numbers in it (19 cards, 13 and 6, the captions) are the page's of Dec 31, 2026: change them with the page.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const ROOT = process.argv[2] || 'site', OUT = process.argv[3] || 'look'; fs.mkdirSync(OUT, { recursive: true });
const T = { html: 'text/html', webp: 'image/webp', mp4: 'video/mp4' }, miss = [];
const srv = http.createServer((q, r) => { const f = ROOT + decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'); if (!fs.existsSync(f)) { miss.push(q.url); r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); r.end(fs.readFileSync(f)); }).listen(8098);
const res = []; const ok = (c, m) => { res.push((c ? 'ok   ' : 'FAIL ') + m); };
(async () => {
  const b = await chromium.launch(), errs = [];
  const go = async (w, h, o = {}, hash = '') => { const p = await b.newPage({ viewport: { width: w, height: h }, ...o }); p.on('pageerror', x => errs.push(String(x))); p.on('console', m => m.type() === 'error' && !/fonts\.googleapis|ERR_/.test(m.text()) && errs.push('console: ' + m.text())); await p.goto('http://localhost:8098/' + hash); await p.waitForTimeout(700); return p; };
  const st = (p, s) => p.evaluate(s => { const v = document.querySelector(s + ' video'); return [document.querySelector(s).className, +v.currentTime.toFixed(2), v.paused, v.videoWidth]; }, s);
  // desktop, light
  let p = await go(1280, 900);
  await p.evaluate(() => [...document.images].forEach(i => i.loading = 'eager')); await p.waitForTimeout(1200);
  const info = await p.evaluate(() => ({ cards: document.querySelectorAll('.card').length, secs: [...document.querySelectorAll('section')].map(s => [s.querySelector('h2').textContent, s.querySelector('.sub').textContent, s.querySelectorAll('.card').length]),
    imgs: [...document.querySelectorAll('.card img')].map(i => i.naturalWidth + 'x' + i.naturalHeight), names: [...document.querySelectorAll('.card')].map(c => c.children[1].textContent + ' | ' + c.children[2].textContent),
    jump: [...document.querySelectorAll('#jump button')].map(x => x.textContent + ' [' + x.getAttribute('aria-label') + ']'), intro: document.querySelector('header p').textContent, foot: document.querySelector('footer').textContent, over: document.documentElement.scrollWidth - innerWidth, lang: document.documentElement.lang, title: document.title }));
  console.log(JSON.stringify(info, null, 1));
  ok(info.cards === 19, '19 cards: ' + info.cards); ok(info.imgs.every(x => x === '780x1688'), 'every picture is 780 x 1688'); ok(info.secs.length === 2 && info.secs[0][2] === 13 && info.secs[1][2] === 6, 'two groups of 13 and 6'); ok(info.over <= 0, 'no sideways scroll at 1280');
  await p.screenshot({ path: OUT + '/desk_top.png' });
  await p.screenshot({ path: OUT + '/desk_full.png', fullPage: true });
  // the bar's second button brings the second group under the bar
  await p.click('[data-go="1"]'); await p.waitForTimeout(400);
  const y1 = await p.evaluate(() => [Math.round(document.getElementById('g1').getBoundingClientRect().top), Math.round(document.querySelector('nav').getBoundingClientRect().bottom), location.hash]);
  ok(y1[0] >= y1[1] && y1[0] < y1[1] + 40, 'Post-KYC button: the group starts just under the bar (group top ' + y1[0] + ', bar bottom ' + y1[1] + '), hash "' + y1[2] + '"');
  await p.screenshot({ path: OUT + '/desk_group2.png' });
  await p.click('[data-go="0"]'); await p.waitForTimeout(400);
  const y0 = await p.evaluate(() => [Math.round(document.getElementById('g0').getBoundingClientRect().top), Math.round(document.querySelector('nav').getBoundingClientRect().bottom)]);
  ok(y0[0] >= y0[1] && y0[0] < y0[1] + 40, 'Pre-KYC button: the group starts just under the bar (' + y0 + ')');
  // the film in the card
  await p.click('#cfilm .play'); await p.waitForTimeout(1000); let s = await st(p, '#cfilm'); ok(/on/.test(s[0]) && s[1] > 0.3 && !s[2] && s[3] === 780, 'film plays in the card: ' + s); await p.screenshot({ path: OUT + '/desk_playing.png' });
  await p.waitForTimeout(2800); s = await st(p, '#cfilm'); ok(!/on/.test(s[0]) && s[2], 'film ends and the still is back: ' + s);
  await p.locator('#cseek').scrollIntoViewIfNeeded(); const bx = await p.locator('#cseek').boundingBox(); await p.mouse.move(bx.x + 10, bx.y + 22); await p.mouse.down(); await p.mouse.move(bx.x + bx.width * .4, bx.y + 22, { steps: 5 }); await p.mouse.up(); await p.waitForTimeout(300); s = await st(p, '#cfilm'); ok(Math.abs(s[1] - 1.2) < 0.25, 'playhead dragged to 40%: ' + s);
  // Spanish
  await p.click('#lang-es'); await p.waitForTimeout(500);
  const es = await p.evaluate(() => ({ secs: [...document.querySelectorAll('section')].map(s => [s.querySelector('h2').textContent, s.querySelector('.sub').textContent]), names: [...document.querySelectorAll('.card')].map(c => c.children[1].textContent + ' | ' + c.children[2].textContent), src: [...document.querySelectorAll('.card img')].map(i => i.getAttribute('src')), jump: [...document.querySelectorAll('#jump button')].map(x => x.getAttribute('aria-label')), intro: document.querySelector('header p').textContent, foot: document.querySelector('footer').textContent, hash: location.hash, lang: document.documentElement.lang }));
  console.log(JSON.stringify(es, null, 1)); ok(es.src.every(x => /_es\.webp$/.test(x)) && es.lang === 'es' && es.hash === '#es', 'Spanish: every picture is the Spanish one, hash ' + es.hash);
  await p.evaluate(() => [...document.images].forEach(i => i.loading = 'eager')); await p.waitForTimeout(1200);
  ok(await p.evaluate(() => [...document.querySelectorAll('.card img')].every(i => i.naturalWidth === 780)), 'Spanish: every picture loads');
  await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: OUT + '/desk_es_full.png', fullPage: true });
  // the large view: open the first card, play, then page through all 19 and back to the first
  await p.click('.card[data-i="0"]', { position: { x: 60, y: 60 } }); await p.waitForTimeout(500); await p.click('#vfilm .play'); await p.waitForTimeout(1200); s = await st(p, '#vfilm'); ok(/on/.test(s[0]) && s[1] > 0.3, 'film plays in the large view: ' + s); await p.screenshot({ path: OUT + '/view_film_es.png' });
  const seen = [];
  for (let i = 0; i < 19; i++) { await p.waitForTimeout(250); seen.push(await p.evaluate(() => [location.hash, document.getElementById('capname').textContent, document.getElementById('capnote').textContent, document.getElementById('big').naturalWidth, document.getElementById('vfilm').hidden, document.getElementById('big').getAttribute('src')].join(' | '))); if (i === 14) await p.screenshot({ path: OUT + '/view_settings_es.png' }); await p.click('#next'); }
  await p.waitForTimeout(250); const back = await p.evaluate(() => location.hash); console.log(seen.join('\n')); ok(new Set(seen.map(x => x.split(' | ')[0])).size === 19 && back === '#es-welcome', 'Next goes through 19 different screens and returns to the first (' + back + ')');
  ok(seen.every((x, i) => (x.split(' | ')[4] === 'false') === (i === 0)), 'the film shows on the first screen only'); ok(seen.every(x => x.split(' | ')[3] === '780'), 'every large picture loads');
  await p.keyboard.press('Escape'); await p.waitForTimeout(300); ok(await p.evaluate(() => !document.getElementById('view').open && location.hash === '#es'), 'Escape closes the large view');
  // a link to one screen of the second group, in English
  p = await go(1280, 900, {}, '#en-pk-a2'); const d = await p.evaluate(() => [document.getElementById('view').open, document.getElementById('capname').textContent, document.getElementById('capnote').textContent, document.getElementById('big').getAttribute('src')]); ok(d[0] && d[1] === 'Settings' && d[2].replace(/\u2060/g, '').replace(/\u00a0/g, ' ') === 'Post-KYC prototype · A2' && d[3] === 'img/pk-a2_en.webp', 'link #en-pk-a2 opens Settings large: ' + d.join(' | ')); await p.screenshot({ path: OUT + '/view_settings_en.png' });
  p = await go(1280, 900, {}, '#en-pk-l7'); const d2 = await p.evaluate(() => [document.getElementById('capname').textContent, document.getElementById('capnote').textContent]); ok(d2[0] === 'Home' && d2[1].replace(/\u2060/g, '').replace(/\u00a0/g, ' ') === 'Post-KYC prototype · L7 · No transactions', 'Home caption: ' + d2.join(' | '));
  p = await go(1280, 900, {}, '#es-l15'); const d3 = await p.evaluate(() => [document.getElementById('capname').textContent, document.getElementById('capnote').textContent, document.getElementById('big').getAttribute('src')]); ok(d3[0] === 'Actualizamos nuestros términos' && d3[2] === 'img/l15_es.webp', 'link #es-l15: ' + d3.join(' | '));
  // phone widths, dark
  for (const [w, h] of [[390, 800], [360, 780], [320, 569]]) { p = await go(w, h, { colorScheme: 'dark', hasTouch: true }); const m = await p.evaluate(() => ({ over: document.documentElement.scrollWidth - innerWidth, nav: Math.round(document.querySelector('nav').getBoundingClientRect().height), jump: [...document.querySelectorAll('#jump button')].map(x => { const r = x.getBoundingClientRect(); return Math.round(r.left) + '-' + Math.round(r.right) + ' "' + x.innerText.replace(/\s+/g, ' ') + '"'; }), lang: (() => { const r = document.querySelector('nav .lang').getBoundingClientRect(); return Math.round(r.left) + '-' + Math.round(r.right); })(), cols: getComputedStyle(document.querySelector('.grid')).gridTemplateColumns }));
    ok(m.over <= 0 && m.nav === 67, w + ' wide: no sideways scroll, bar ' + m.nav + 'px high, buttons ' + m.jump.join(' ') + ', switch ' + m.lang + ', columns ' + m.cols); await p.screenshot({ path: OUT + '/phone_' + w + '.png' });
    for (const l of ['en', 'es']) { await p.evaluate(l => document.getElementById('lang-' + l).click(), l); await p.waitForTimeout(200); const br = await p.evaluate(() => { const out = []; for (const e of document.querySelectorAll('header p, h2')) { const tn = e.firstChild, s = tn.data, re = /(pre|post)-\u2060KYC/gi; let m; while ((m = re.exec(s))) { const r = document.createRange(); r.setStart(tn, m.index); r.setEnd(tn, m.index + m[0].length); const tops = new Set([...r.getClientRects()].filter(c => c.width > 0.5).map(c => Math.round(c.top))); out.push(m[0].replace('\u2060', '') + ':' + tops.size); } } return out; });
      ok(br.length === 4 && br.every(x => x.endsWith(':1')), w + ' wide, ' + l + ': pre-KYC and post-KYC each stay on one line (' + br.join(' ') + ')'); }
    await p.evaluate(() => document.getElementById('lang-en').click()); await p.waitForTimeout(200);
    if (w === 390) { await p.tap('[data-go="1"]'); await p.waitForTimeout(400); await p.screenshot({ path: OUT + '/phone_390_group2.png' }); await p.tap('.card[data-i="13"]'); await p.waitForTimeout(500); await p.screenshot({ path: OUT + '/phone_390_view.png' });
      const cap = await p.evaluate(() => { const tn = document.getElementById('capnote').firstChild, re = /[^ ]+/g, lines = {}; let m; while ((m = re.exec(tn.data))) { const r = document.createRange(); r.setStart(tn, m.index); r.setEnd(tn, m.index + m[0].length); const y = Math.round(r.getClientRects()[0].top); (lines[y] = lines[y] || []).push(m[0]); } return Object.values(lines).map(x => x.join(' ')); });
      ok((cap.length === 1 || cap[cap.length - 1].split(' ').length > 1) && cap.every(x => !x.startsWith('·')), 'caption of Home on a phone: lines "' + cap.join('" / "') + '"'); } }
  ok(errs.length === 0, 'no script errors: ' + errs.join(' ; ')); ok(miss.length === 0, 'no missing file: ' + miss.join(' '));
  console.log('\n' + res.join('\n')); console.log(res.filter(x => x.startsWith('FAIL')).length + ' failed of ' + res.length);
  await b.close(); srv.close(); process.exit(0);
})();
