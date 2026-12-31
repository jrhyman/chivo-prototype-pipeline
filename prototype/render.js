// Render prototype screens from the build 793 boards with the real Articulat CF fonts and the uploaded SVG assets.
// Usage: CHIVO_SRC=/home/claude/b793/out node render.js shots.json outdir
//   CHIVO_ENGINE=webkit draws the same pages in Safari's engine (WebKit, installed once per workspace with
//   `python3 -m playwright install webkit`; the two download hosts must be allowed for the workspace). Default: Chromium.
//   CHIVO_RECTS=1 also records in index.json, for every shot, the box of every element that holds text of its own or is an
//   image, a drawing or a control, with the number of lines its text takes, where each line starts and how many words the
//   last line holds: what `engines.py` compares between two engines.
//   CHIVO_CSS='<rules>' adds style rules after the page's own, to try a screen under another rule (for example without
//   text-wrap: pretty, as a browser that does not know it draws the page).
//   CHIVO_WIDOWS=1 runs Main's no-widows helper (build 873) in the page before the picture: the very block of Main.dc.html
//   between its markers /* widows:start */ and /* widows:end */, forced on as window.__chivoWidowsForce does. The pictures
//   are made from the rig's tree, where no board code runs, so without this they never show what the helper does.
//   index.json then holds `widows`: how many texts it joined and how many it left because the two words did not fit.
//   shots.json: [{id:'W', lang:'en', pills:['RESULT: SUCCESS'], wait:7000, name:'W_en', keepChrome:false, steps:[...]}]
const fs = require('fs'); const path = require('path'); const { chromium, webkit } = require('playwright');
const ENGINE = process.env.CHIVO_ENGINE === 'webkit' ? webkit : chromium; // build 872: Safari's engine on request
const ex = require('/home/claude/suite/ex.js'); const { makeWorld } = require('/home/claude/suite/rt.js');
const SRC = process.env.CHIVO_SRC || '/home/claude/b793/out';
const VOID = new Set(['img', 'br', 'input', 'hr', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'stop', 'use']);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const escA = s => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
function txt(v) { return v.text != null ? v.text : (v.children || []).map(txt).join(' '); }
function ser(v, keepChrome) {
  if (v.text != null) return esc(v.text);
  const a = v.attrs || {};
  if (!keepChrome && a['data-tip'] !== undefined) return '';
  if (!keepChrome && v.tag === 'p' && /^(Master Prototype|Prototipo maestro|build \d+|compilación \d+|Copied|Master build)/.test(txt(v).trim())) return '';
  let tag = v.tag === 'dc-import' ? 'div' : v.tag;
  let at = '';
  if (v.tag === 'dc-import') at = ' style="display:contents"';
  else for (const k in a) { const val = a[k]; if (typeof val === 'function' || val === false || val == null) continue; if (/^on[A-Z]/.test(k) || k === 'ref' || k === 'key') continue; at += ' ' + k + (val === true ? '' : '="' + escA(val) + '"'); }
  const kids = (v.children || []).map(c => ser(c, keepChrome)).join('');
  if (tag === 'div' && !kids.trim() && v.tag !== 'dc-import' && (v.children || []).length && (v.children || []).every(c => c.text == null && (c.attrs || {})['data-tip'] !== undefined)) return '';
  if (VOID.has(tag) && !kids) return '<' + tag + at + '>' + (['path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'stop', 'use'].includes(tag) ? '</' + tag + '>' : '');
  return '<' + tag + at + '>' + kids + '</' + tag + '>';
}
const boardOf = W => { let n = null; (function w(l) { for (const v of l) { if (v.text != null) continue; if (v.tag === 'dc-import' && !n) n = v.attrs.name; w(v.children || []); } })(W.tree); return n || 'Main'; };
// assets: fonts and svgs by blob id
const B64 = (p, mime) => 'data:' + mime + ';base64,' + fs.readFileSync(p).toString('base64');
const BLOBS = {
  '48a41a07ef6e241a6cf12266f386ed9a': B64('/home/claude/b793/splash26/welcome_dots.svg', 'image/svg+xml'),
  'eadd4342fbcc5a0f52847ac8069b27a9': B64('/home/claude/fonts_in/woff2/ArticulatCF-Regular.woff2', 'font/woff2'),
  '328bbdf7e3073f672966f9cd6d0c9be0': B64('/home/claude/fonts_in/woff2/ArticulatCF-Medium.woff2', 'font/woff2'),
  'f5f6552d327d9b6a3561fd185958db83': B64('/home/claude/fonts_in/woff2/ArticulatCF-DemiBold.woff2', 'font/woff2'),
  'b35c0b504106c56e922ca006f87dd9be': B64('/home/claude/fonts_in/woff2/ArticulatCF-Bold.woff2', 'font/woff2'),
  'dba2d46a80c6c54bbecd336d65111c4b': B64('/home/claude/figdesign/svg/logotype_white.svg', 'image/svg+xml'),
  '1f18c26276d643b5bdffeb27dfb67688': B64('/home/claude/figdesign/svg/pattern_topright.svg', 'image/svg+xml'),
  '6c03ff43e622ec0d674b7aa0e916436c': B64('/home/claude/figdesign/svg/pattern_bottomleft.svg', 'image/svg+xml'),
  '8eb02897db1b04e33a7bc31e8db489b7': B64('/home/claude/halftone/prod/accounts_illus_alpha_tight@3x.png', 'image/png'),
  '5d40c2f9f1116303b80fa2caa7c16059': B64('/home/claude/halftone/prod/phone_illus_alpha_tight@3x.png', 'image/png'),
  '1e76fd4b3b7c51d5d3e0ffcf780b675b': B64('/home/claude/halftone/prod/biometric_illus_alpha_tight@3x.png', 'image/png'),
  '7e0cf371f4b4ee771771802a898dc5b5': B64('/home/claude/halftone/prod/submitting_illus_alpha_tight@3x.png', 'image/png'),
  'c932375c14ae3a277bc77f21bed61fd5': B64('/home/claude/halftone/prod/pinreset_illus_alpha_tight@3x.png', 'image/png'),
  'fbf93d40747b0df14d3d7971741c485e': B64('/home/claude/halftone/prod/newnumber_illus_alpha_tight@3x.png', 'image/png'),
  '2c6288655c210692e13328f10802ffd0': B64('/home/claude/halftone/prod/idcheck_illus_centred_alpha_tight@3x.png', 'image/png'),
  '2fe8d38ea9242dfb2c01557612c2fb30': B64('/home/claude/halftone/prod/verified_businessman_illus_alpha_tight@3x.png', 'image/png'),
  '6bcb523a0357f3a4870eb81b43f9b316': B64('/home/claude/halftone/prod/izote_illus_alpha_tight@3x.png', 'image/png'),
  '73f25fbb5bd66a849c7d2b260cf9bf3d': B64('/home/claude/halftone/prod/izote_mirror_illus_alpha_tight@3x.png', 'image/png'),
  '323b964d9fc68488eca16bdda38702b3': B64('/home/claude/halftone/prod/centro_historico_illus_alpha_tight@3x.png', 'image/png'),
  '6d28eb9ef10b440bbcbd095072dc6d22': B64('/home/claude/halftone/prod/submitting_mirror_illus_alpha_tight@3x.png', 'image/png'),
  'cd37e0207ba5b87b93b6ac28aed560b3': B64('/home/claude/halftone/prod/fisherman_illus_alpha_tight@3x.png', 'image/png'),
  '9ecedd055e109e498b9ce24d95e0e8c5': B64('/home/claude/halftone/prod/verified_pocket_illus_alpha_tight@3x.png', 'image/png'),
  '9704200e7c8aa20e4639ab3a96d1cb24': B64('/home/claude/halftone/prod/verified_illus_alpha_tight@3x.png', 'image/png'),
  '35095e9bd484924c46de3b2288965fae': B64('/home/claude/halftone/prod/idcheck_illus_alpha_tight@3x.png', 'image/png'),
  '8bec8892c87a4b19f01db5ac3ec2e1a2': B64('/home/claude/halftone/prod/ready_illus_alpha_tight@3x.png', 'image/png'),
  '04400cb4052d49a621e3937443e6e06b': B64('/home/claude/halftone/prod/error_illus_cloud_behind_alpha@3x.png', 'image/png'),
  '88267c5336f5df165145e5dfae4c03a6': B64('/home/claude/halftone/prod/error_illus_alpha_tight@3x.png', 'image/png'),
  'c42500cfed54a086c9c38caf28f42a4e': B64('/home/claude/halftone/prod/coast_illus_alpha_tight@3x.png', 'image/png'),
};
const blobs = s => s.replace(/\/_blob\/([a-f0-9]{32})/g, (m, id) => BLOBS[id] || m);
const helmetCss = b => { const t = fs.readFileSync(SRC + '/' + b + '.dc.html', 'utf8'); const h = t.match(/<helmet>([\s\S]*?)<\/helmet>/); if (!h) return ''; return [...h[1].matchAll(/<style>([\s\S]*?)<\/style>/g)].map(m => m[1]).join('\n'); };
const page_html = (h, boards) => '<!doctype html><html><head><meta charset="utf-8"><style>' + blobs(boards.map(helmetCss).join('\n')) + '</style></head><body>' + blobs(h) + '</body></html>';
const open = (id, es) => { const w = ex.start(); if (es) w.click('ES'); if (id === 'W') return w; w.click(es ? 'IR A' : 'JUMP'); const row = w.clickables().map(w.label).find(x => x.split(' ')[0] === id); if (!row) throw new Error('no JUMP row ' + id); w.click(row); return w; };
(async () => {
  const shots = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const outdir = process.argv[3]; fs.mkdirSync(outdir, { recursive: true });
  const b = await ENGINE.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const index = [];
  for (const s of shots) {
    // build 850: a shot may name a board instead of a JUMP row, {board: 'FundsPersonal', props: {...}}: the board is mounted on its own with those props, as the static suite does, so every state a prop can set is one shot away
    const w = s.board ? (() => { const W = makeWorld(); W.mount(s.board, Object.assign({ lang: s.lang || 'en' }, s.props || {})); return W; })() : open(s.id, s.lang === 'es'); w.advance(300);
    for (const pill of (s.pills || [])) { // set a pill to a value: click until its label matches
      const name = pill.split(':')[0]; let ok = false;
      for (let i = 0; i < 8; i++) { const cur = w.clickables().map(w.label).find(l => l.startsWith(name + ':')); if (!cur) break; if (cur.replace(/\s+/g, ' ') === pill) { ok = true; break; } w.click(cur); w.advance(300); }
      if (!ok) console.log('pill not reached:', s.name, pill, '| have:', w.clickables().map(w.label).filter(l => l.startsWith(name + ':')).join(' / '));
    }
    for (const st of (s.steps || [])) { if (typeof st === 'number') w.advance(st); else if (typeof st === 'string') w.click(st); else if (st[0] === 't') w.type(st[1], st[2]); else if (st[0] === 'c') w.click(st[1], st[2]); }
    if (s.wait) w.advance(s.wait);
    // build 842: optional s.state = {board: {key: value}}; sets a board's own state before the picture, to open a tray without playing its way there
    if (s.state) for (const bn in s.state) { const inst = [...w.instances].find(i => i.__board && i.__board.name === bn); if (!inst) { console.log('board not on screen:', s.name, bn); continue; } inst.setState(s.state[bn]); w.advance(50); }
    let html = w.tree.map(v => ser(v, !!s.keepChrome)).join(''); const board = s.board || boardOf(w);
    // build 803: the emulator drops <style> nodes, so the Welcome splash styles (inside sc-if blocks in the real viewer) are re-added here from the board source according to the emulated state.
    { const inst = [...w.instances][0]; const st = inst && inst.state; if (st && board === 'Main' && st.screen === 'welcome' && st.splashOn && (st.splash === 'armed' || st.splash === 'playing')) { const src = fs.readFileSync(SRC + '/Main.dc.html', 'utf8'); const m = src.match(new RegExp('<sc-if value="\\{\\{' + (st.splash === 'armed' ? 'splashArmed' : 'splashPlaying') + '\\}\\}"[^>]*>\\s*<style>([\\s\\S]*?)</style>')); if (m) html = '<style>' + m[1] + '</style>' + html; } }
    const boards = board === 'Main' ? ['Main'] : ['Main', board];
    if (process.env.CHIVO_WIDOWS) await p.goto('about:blank'); // a fresh window for every shot: the helper of the shot before must not do this shot's work
    await p.setContent(page_html(html, boards) + (process.env.CHIVO_CSS ? '<style>' + process.env.CHIVO_CSS + '</style>' : ''), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    // build 872: Safari's engine decodes a large picture after the load event, and a screenshot taken at once leaves the illustrations out: wait until every picture is decoded and a frame has been drawn
    await p.evaluate(() => Promise.all([...document.images].map(i => (i.decode ? i.decode() : Promise.resolve()).catch(() => {}))).then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))));
    // build 873: with CHIVO_WIDOWS=1, Main's own no-widows helper, cut out of the board between its two markers and forced on
    let widows; if (process.env.CHIVO_WIDOWS) { const src = fs.readFileSync(SRC + '/Main.dc.html', 'utf8'), m = /\/\* widows:start \*\/([\s\S]*?)\/\* widows:end \*\//.exec(src); if (!m) throw new Error('no widows helper in ' + SRC + '/Main.dc.html');
      widows = await p.evaluate(code => { window.__chivoWidows = undefined; window.__chivoWidowsCount = { joined: 0, left: 0 }; window.__chivoWidowsForce = true; (0, eval)(code);
        return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(Object.assign({ state: window.__chivoWidows }, window.__chivoWidowsCount))))); }, m[1]); }
    const fonts = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight));
    if (s.anim != null) await p.evaluate(t => { document.getAnimations().forEach(a => { a.pause(); a.currentTime = t; }); }, s.anim); // build 803: freeze the CSS animations at t ms
    // build 840: optional s.scroll = px; scrolls the screen's own scrolling area (the form above the buttons) before the picture, to see what is below the fold
    if (s.scroll != null) await p.evaluate(y => { const el = [...document.querySelectorAll('div')].find(d => /scroll-timeline-name: --body/.test(d.getAttribute('style') || '')); if (el) el.scrollTop = y;
      return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }, s.scroll); // build 872: two frames, so that what follows the scroll (the edge of the button bar) is drawn before the picture
    // build 864: optional s.devRow = 'Keypad'; with keepChrome and a step that opens the DEV panel, scrolls the panel so that the row with that name is at its top (the panel scrolls, and a new row is often below what a picture shows)
    if (s.devRow) await p.evaluate(k => { const sp = [...document.querySelectorAll('[role=region] span')].find(e => e.textContent.trim() === k); if (sp) sp.parentElement.scrollIntoView({ block: 'start' }); }, s.devRow);
    const file = path.join(outdir, s.name + '.png'); await p.screenshot({ path: file });
    const illus = await p.evaluate(() => [...document.querySelectorAll('img[data-illus]')].map(i => { const r = i.getBoundingClientRect(); return { illus: i.dataset.illus, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), scrollable: i.closest('[style*="overflow-y: auto"]') ? (i.closest('[style*="overflow-y: auto"]').scrollHeight > i.closest('[style*="overflow-y: auto"]').clientHeight) : null }; }));
    // build 822: optional s.measure = [css selectors]; the boxes of every match are recorded in index.json (x, y, w, h in CSS px, first 40 characters of text; since build 850 also o, the computed opacity)
    const meas = s.measure ? await p.evaluate(sels => Object.fromEntries(sels.map(q => [q, [...document.querySelectorAll(q)].map(e => { const r = e.getBoundingClientRect(); const f = n => Math.round(n * 10) / 10; return { x: f(r.left), y: f(r.top), w: f(r.width), h: f(r.height), o: Math.round(parseFloat(getComputedStyle(e).opacity) * 100) / 100, t: (e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40) }; })])), s.measure) : undefined;
    // build 850: every scrolling area on the screen and how far it can scroll (sh = scrollHeight, ch = clientHeight, top = scrollTop; body = the form above the pinned buttons), so a page that is longer than the phone shows in index.json
    const scrollers = await p.evaluate(() => [...document.querySelectorAll('div')].filter(d => /overflow-y: auto/.test(d.getAttribute('style') || '')).map(d => { const r = d.getBoundingClientRect(); return { body: /scroll-timeline-name: --body/.test(d.getAttribute('style')), y: Math.round(r.top), h: Math.round(r.height), sh: d.scrollHeight, ch: d.clientHeight, top: Math.round(d.scrollTop) }; }));
    // build 872: with CHIVO_RECTS=1, the box of every element that holds text of its own, and of every image, drawing and control, in document order
    // (k: t = text, b = box; g: tag; n: the lines its own text takes; s: its first words; z: 1 = takes no room). The page is the same HTML in every
    // engine, so two engines give two lists of the same length, and where a box or a line count differs the engines lay the screen out differently.
    const rects = process.env.CHIVO_RECTS ? await p.evaluate(() => { const f = n => Math.round(n * 10) / 10, out = [];
      for (const e of document.body.querySelectorAll('*')) { const g = e.tagName.toLowerCase(); if (e.closest('svg') && g !== 'svg') continue;
        const own = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()); const k = own.length ? 't' : (['img', 'svg', 'button', 'input', 'select', 'textarea', 'canvas'].includes(g) ? 'b' : null); if (!k) continue;
        const r = e.getBoundingClientRect(); const s = own.map(n => n.textContent.trim()).join(' ').slice(0, 28); if (!r.width && !r.height) { out.push({ k, g, z: 1, s }); continue; }
        let n = 0, br, l, mx; if (own.length) { const fs = parseFloat(getComputedStyle(e).fontSize) || 14, tops = []; for (const tn of own) { const rg = document.createRange(); rg.selectNodeContents(tn); for (const c of rg.getClientRects()) if (c.width > 0.5) tops.push(c.top); }
          tops.sort((a, b) => a - b); let last = -1e9; for (const y of tops) if (y > last + fs * 0.5) { n++; last = y; }
          // more than one line and one text node of its own: the word that starts each line (b), and how many words the last line holds (l)
          if (n > 1 && own.length === 1 && e.children.length === 0) { const tn = own[0], re = /\S+/g; let m, y0 = -1e9, cnt = 0; br = [];
            while ((m = re.exec(tn.textContent))) { const rg = document.createRange(); rg.setStart(tn, m.index); rg.setEnd(tn, m.index + m[0].length); const c = rg.getClientRects()[0]; if (!c) continue;
              if (c.top > y0 + fs * 0.5) { br.push(m[0].slice(0, 14)); cnt = 0; y0 = c.top; } cnt++; }
            l = cnt; }
          // a text with other elements inside (a link, a spacer, a bold word): each part of its own that ends a line, because nothing, a line break or a block follows it,
          // and whether that part ends on a line with one word (mx: how many such parts; l: 1 when one of them ends on a lone word)
          else if (n > 1) { mx = 0; l = 0; br = []; for (const tn of own) { let x = tn.nextSibling, ends = true; for (; x; x = x.nextSibling) { if (x.nodeType === 3) { if (/\S/.test(x.data)) { ends = false; break; } continue; } if (x.nodeType !== 1) continue;
                const d = x.tagName === 'BR' ? 'block' : getComputedStyle(x).display; if (d === 'none') continue; if (/^inline|contents/.test(d)) ends = false; break; }
              if (!ends) continue; const re = /\S+/g; let m, tops = [], words = []; while ((m = re.exec(tn.textContent))) { const rg = document.createRange(); rg.setStart(tn, m.index); rg.setEnd(tn, m.index + m[0].length); const c = rg.getClientRects()[0]; if (c) { tops.push(c.top); words.push(m[0]); } }
              if (tops.length < 3) continue; mx++; if (tops[tops.length - 1] > tops[tops.length - 2] + fs * 0.5) { l = 1; br.push(words[words.length - 1].slice(0, 14)); } } } }
        out.push({ k, g, x: f(r.left), y: f(r.top), w: f(r.width), h: f(r.height), n, s, br, l, mx }); }
      return out; }) : undefined;
    index.push({ name: s.name, board, where: w.where(), fonts: fonts.length, errors: w.errors.slice(0, 3), illus, meas, scrollers, rects, widows });
    if (w.errors.length) console.log('errors on', s.name, w.errors.slice(0, 3));
  }
  fs.writeFileSync(path.join(outdir, 'index.json'), JSON.stringify(index, null, 1));
  console.log(index.map(i => i.name + ' ' + i.board + '/' + i.where + ' fonts:' + i.fonts).join('\n'));
  await b.close();
})();
