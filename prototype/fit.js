// Fit check: every screen state laid out at other frame sizes than the prototype's 390 x 844, and measured.
// Written Dec 30, 2026 (animation chat) for Jeff's screen-size data (claude/chivo-screen-size-analysis-2026-12-30.md in the Project).
// It builds each state as render.js does and sets the frame through two CSS variables, --fw and --fh. Since build 873 the
// boards read them themselves (width: var(--fw, 390px); height: var(--fh, 844px)); what is left to replace is Main's own box
// and the phone's, which are 390 x 844 at the design size, and on boards older than 873 every fixed frame. Welcome's dots and
// its opening animation keep 390 x 844 (data-wclip) and are left alone. --sh, the screen height that Welcome is measured from,
// is set to the frame's height, so Welcome is held to the bottom edge as in the app (before 873 that was the option RULE8=1),
// and at every size records: text and controls outside a scrolling area that are cut off (cut), covered by something
// that is not theirs (covered), overlapping a control (overlap) or clipped sideways (clipx); how far each scrolling
// area scrolls (scroll) and whether its last control is clear at its end (ends); the box of every drawing (illus);
// the lines every text takes (lines); controls under 44px (small). The first size is the baseline: fit_report.py
// counts only what is new against it. Mock-ups of the phone's own alerts (role=alertdialog) are left out of the report.
// Usage (after sh setup_links.sh), from prototype/:
//   SIZES="$(cat fit_sizes.json)" NODE_PATH=$(npm root -g) node fit.js out.json shots_all_en.json shots_all_es.json shots_fit_extra.json shots_trays.json shots_pin_sms.json shots_results.json shots_scan_app.json
//   SIZES="$(cat fit_sizes.json)" NODE_PATH=$(npm root -g) node fit.js out2.json shots_survey.json      (the two runs side by side take about ten minutes)
//   python3 fit_report.py out.json out2.json
// Options (environment): CHIVO_SRC=<boards> (default: out/), ONLY=<regex on shot names>, SHOTDIR=<folder> with PICS="360x780,384x810" for pictures at those sizes,
// DPR=2 for sharp pictures, RULE8=1 (boards older than 873 only) to hold Welcome's tray, buttons and footer line to the bottom edge and centre the logo, as the app does; since build 873 the boards do that themselves.
// A size may carry a third number, [w, h, bar]: the px at the bottom of the frame that lie under the phone's own bar. Text and controls outside a scrolling area
// that show there are recorded as "bar". With the three-button bar it is 12: a button 20px above the frame's bottom is 8px above the bar, so the bar's top is 12px above the frame's bottom.
// fit_gate.py runs the check at the frames of the SIZE pill's phones and fails on anything new; it is part of the tests of every build.
// A frame height is not a screen height: with the header's top padding as the status bar (S) and the button bar max(20, bottom inset + 8) above the edge,
// a phone of height H behaves like a frame of H + 51 - S - (max(20, inset + 8) - 20). Android with the three-button bar (inset 48): H + 15 - S, with S between 24 and about 40.
const fs = require('fs'); const path = require('path'); const { chromium } = require('playwright');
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

// ---- fit check: one serialized screen, measured at many frame sizes ----
const SIZES = JSON.parse(process.env.SIZES);            // [[w,h],...]
const SHOTDIR = process.env.SHOTDIR || '';              // where pictures go
const PICS = new Set((process.env.PICS || '').split(',').filter(Boolean)); // "w x h" sizes to photograph
const RULE8 = process.env.RULE8 === '1';                // Welcome anchored to the bottom (rule 8 of the small-screen page)
function measure(W, H, B) {
  const root = document.querySelector('[data-lang]') || document.body.firstElementChild;
  const R = e => { const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height }; };
  const f1 = n => Math.round(n * 10) / 10;
  const shown = e => { for (let n = e; n && n.nodeType === 1; n = n.parentElement) { const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return false; } const r = e.getBoundingClientRect(); return r.width > 0.5 && r.height > 0.5; };
  const label = e => ((e.getAttribute('aria-label') || '') + ' ' + (e.textContent || '') + ' ' + (e.getAttribute('placeholder') || '')).trim().replace(/\s+/g, ' ').slice(0, 46) || ('<' + e.tagName.toLowerCase() + '>');
  // topmost layer: an open sheet or tray (role=dialog). Mock-ups of the phone's own alerts (role=alertdialog) are not the app's layout.
  const dialogs = [...root.querySelectorAll('[role=dialog]')].filter(shown);
  const alerts = [...root.querySelectorAll('[role=alertdialog]')].filter(shown);
  const scope = dialogs.length ? dialogs[dialogs.length - 1] : root;
  const inAlert = e => alerts.some(a => a.contains(e));
  const CTRL = 'button, a[href], input, select, textarea, [role=button], [role=radio], [role=checkbox], [role=switch], [role=option], [role=tab]';
  const isCtrl = e => e.matches(CTRL);
  const texts = [...scope.querySelectorAll('h1, h2, h3, p, span, label, li, div')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0));
  const ctrls = [...scope.querySelectorAll(CTRL)];
  const cand = [...new Set([...ctrls, ...texts])].filter(e => shown(e) && !inAlert(e));
  const out = { W, H, dialog: dialogs.length ? label(dialogs[dialogs.length - 1]).slice(0, 30) : null, alert: alerts.length, B: B || 0, cut: [], bar: [], covered: [], small: [], lines: [], clipx: [], illus: [], scroll: [], overlap: [], sheet: null, n: cand.length };
  const frame = R(root);
  out.frame = { w: f1(frame.w), h: f1(frame.h) };
  for (const e of cand) {
    const r = R(e); let clip = { l: -1e9, t: -1e9, r: 1e9, b: 1e9 }; let scY = null, scX = null, fixedOff = false;
    for (let a = e.parentElement; a && a.nodeType === 1; a = a.parentElement) {
      const cs = getComputedStyle(a); const ar = R(a);
      const oy = cs.overflowY, ox = cs.overflowX;
      if (!scY && (oy === 'auto' || oy === 'scroll')) scY = a;
      if (!scX && (ox === 'auto' || ox === 'scroll')) scX = a;
      if (oy !== 'visible') { if (!scY || a === scY || !scY.contains(a) || true) { clip.t = Math.max(clip.t, ar.t); clip.b = Math.min(clip.b, ar.b); } }
      if (ox !== 'visible') { clip.l = Math.max(clip.l, ar.l); clip.r = Math.min(clip.r, ar.r); }
      if (a === root) break;
    }
    // vertical: inside a scrolling area an element is reachable by scrolling; outside one it has to be inside every clipping box
    const kind = isCtrl(e) ? 'ctrl' : 'text';
    if (!scY) {
      const up = clip.t - r.t, down = r.b - clip.b;
      if (up > 1.5 || down > 1.5) out.cut.push({ k: kind, t: label(e), up: f1(Math.max(0, up)), down: f1(Math.max(0, down)), y: f1(r.t), h: f1(r.h) });
      // the phone's own bar: the last B px of the frame lie under it (12 with the three-button bar, see the header). What shows there and is not cut already is under the bar.
      // A control counts with its box only when the box shows (a fill or an edge), as a key or a button does; a bare one, such as a tab, counts through its text.
      else if (B > 0 && r.t < H && Math.min(r.b, clip.b, H) - (H - B) > 1.5) {
        const c0 = getComputedStyle(e); const boxed = kind === 'text' || !/^(rgba\(0, 0, 0, 0\)|transparent)$/.test(c0.backgroundColor) || c0.backgroundImage !== 'none' || parseFloat(c0.borderBottomWidth) > 0;
        if (boxed) out.bar.push({ k: kind, t: label(e), into: f1(Math.min(r.b, clip.b, H) - (H - B)), y: f1(r.t), h: f1(r.h) });
      }
    }
    if (!scX) {
      const lf = clip.l - r.l, rt = r.r - clip.r;
      if (lf > 1.5 || rt > 1.5) out.clipx.push({ k: kind, t: label(e), left: f1(Math.max(0, lf)), right: f1(Math.max(0, rt)), w: f1(r.w) });
    }
    // text that does not wrap and is wider than its own box
    const cs = getComputedStyle(e);
    if (kind === 'text' && cs.whiteSpace === 'nowrap' && e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0) out.clipx.push({ k: 'nowrap', t: label(e), over: e.scrollWidth - e.clientWidth, w: f1(r.w) });
    // covered by something that is neither itself, inside it, nor around it (sampled on a 3 x 3 grid of the part that shows; a strip under 8px is not sampled)
    const vr = { l: Math.max(r.l, clip.l, 0), t: Math.max(r.t, clip.t, 0), r: Math.min(r.r, clip.r, W), b: Math.min(r.b, clip.b, H) };
    if (vr.r - vr.l >= 8 && vr.b - vr.t >= 8) {
      let hits = 0, by = null, byEl = null;
      for (const fx of [0.2, 0.5, 0.8]) for (const fy of [0.25, 0.5, 0.75]) {
        const x = vr.l + (vr.r - vr.l) * fx, y = vr.t + (vr.b - vr.t) * fy; const h = document.elementFromPoint(x, y);
        if (h && h !== e && !e.contains(h) && !h.contains(e)) { hits++; by = by || label(h); byEl = byEl || h; }
      }
      if (hits) out.covered.push({ k: kind, t: label(e), pts: hits, by: (by || '').slice(0, 30), y: f1(r.t), sc: !!scY, same: !!(scY && byEl && scY.contains(byEl)) });
    }
    // lines of text: headings, paragraphs and the labels of buttons
    if (kind === 'text' || e.tagName === 'BUTTON') {
      const lh = parseFloat(cs.lineHeight); const direct = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
      if (direct && lh > 0) { const rg = document.createRange(); rg.selectNodeContents(e); const rects = [...rg.getClientRects()].filter(q => q.width > 0.5); const tops = [...new Set(rects.map(q => Math.round(q.top)))]; out.lines.push({ tag: e.tagName.toLowerCase(), inBtn: !!e.closest('button'), fs: parseFloat(cs.fontSize), n: tops.length, t: label(e), w: f1(r.w) }); }
    }
    // touch targets
    if (kind === 'ctrl' && (r.h < 43.5 || r.w < 43.5) && !e.closest('[data-keypad]')) out.small.push({ t: label(e), w: f1(r.w), h: f1(r.h) });
  }
  { // overlaps: a control and a piece of text (or two controls) whose boxes intersect although neither holds the other; only boxes that are not inside a scrolling area on both sides, or share one
    const box = cand.map(e => ({ e, r: R(e), c: isCtrl(e), sc: e.closest('[style*="overflow-y: auto"]') }));
    out.overlap = [];
    for (let i = 0; i < box.length; i++) for (let j = i + 1; j < box.length; j++) {
      const A = box[i], B = box[j]; if (!A.c && !B.c) continue; if (A.e.contains(B.e) || B.e.contains(A.e)) continue; if (A.sc !== B.sc) continue;
      const ix = Math.min(A.r.r, B.r.r) - Math.max(A.r.l, B.r.l), iy = Math.min(A.r.b, B.r.b) - Math.max(A.r.t, B.r.t);
      if (ix > 2 && iy > 2) out.overlap.push({ a: label(A.e).slice(0, 28), b: label(B.e).slice(0, 28), ix: f1(ix), iy: f1(iy) });
    }
  }
  for (const i of root.querySelectorAll('img[data-illus]')) { const r = R(i); out.illus.push({ id: i.dataset.illus, shown: shown(i), w: f1(r.w), h: f1(r.h), y: f1(r.t) }); }
  for (const d of scope.querySelectorAll('div')) { const cs = getComputedStyle(d); if (cs.overflowY !== 'auto' && cs.overflowY !== 'scroll') continue; if (!shown(d)) continue; const r = R(d); out.scroll.push({ body: /scroll-timeline-name: --body/.test(d.getAttribute('style') || ''), y: f1(r.t), h: f1(r.h), sh: d.scrollHeight, ch: d.clientHeight, more: d.scrollHeight - d.clientHeight }); }
  // the end of every scrolling area: scrolled to its end, is the last control in it clear of whatever is pinned below it?
  out.ends = [];
  for (const d of scope.querySelectorAll('div')) { const cs = getComputedStyle(d); if (cs.overflowY !== 'auto' && cs.overflowY !== 'scroll') continue; if (!shown(d) || d.scrollHeight - d.clientHeight < 1) continue;
    const cs2 = [...d.querySelectorAll(CTRL)].filter(shown); if (!cs2.length) continue; const keep = d.scrollTop; d.scrollTop = d.scrollHeight; const last = cs2[cs2.length - 1]; const lr = R(last), dr = R(d);
    const h = document.elementFromPoint(Math.min(Math.max(lr.l + lr.w / 2, 1), W - 1), Math.min(lr.b - 3, H - 1)); const ok = lr.b <= dr.b + 1 && !!h && (h === last || last.contains(h) || h.contains(last));
    out.ends.push({ last: label(last).slice(0, 30), ok, gap: f1(dr.b - lr.b) }); d.scrollTop = keep; }
  if (dialogs.length) { const r = R(dialogs[dialogs.length - 1]); out.sheet = { y: f1(r.t), h: f1(r.h), b: f1(r.b) }; }
  return out;
}
(async () => {
  const lists = process.argv.slice(3); const outfile = process.argv[2];
  const shots = [].concat(...lists.map(l => JSON.parse(fs.readFileSync(l, 'utf8')).map(s => Object.assign({ list: path.basename(l, '.json') }, s))));
  const only = process.env.ONLY ? new RegExp(process.env.ONLY) : null;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: +(process.env.DPR || 1) });
  const res = [];
  for (const s of shots) {
    if (only && !only.test(s.name)) continue;
    let w;
    try {
      w = s.board ? (() => { const Wd = makeWorld(); Wd.mount(s.board, Object.assign({ lang: s.lang || 'en' }, s.props || {})); return Wd; })() : open(s.id, s.lang === 'es'); w.advance(300);
      for (const pill of (s.pills || [])) { const name = pill.split(':')[0]; for (let i = 0; i < 8; i++) { const cur = w.clickables().map(w.label).find(l => l.startsWith(name + ':')); if (!cur) break; if (cur.replace(/\s+/g, ' ') === pill) break; w.click(cur); w.advance(300); } }
      for (const st of (s.steps || [])) { if (typeof st === 'number') w.advance(st); else if (typeof st === 'string') w.click(st); else if (st[0] === 't') w.type(st[1], st[2]); else if (st[0] === 'c') w.click(st[1], st[2]); }
      if (s.wait) w.advance(s.wait);
      if (s.state) for (const bn in s.state) { const inst = [...w.instances].find(i => i.__board && i.__board.name === bn); if (!inst) continue; inst.setState(s.state[bn]); w.advance(50); }
    } catch (e) { console.log('SKIP', s.name, String(e).slice(0, 120)); continue; }
    let html = w.tree.map(v => ser(v, false)).join(''); const board = s.board || boardOf(w);
    const KEEP = '\u0001keep\u0001';   // Welcome's dots and canvas: 390 x 844 about the centre of the screen, not the frame
    html = html.replace(/<(?:img|canvas)\b[^>]*data-wclip="1"[^>]*>/g, m => m.replace('width: 390px; height: 844px', KEEP));
    const n0 = (html.match(/width: 390px; height: 844px/g) || []).length + (html.match(/width: var\(--fw, 390px\); height: var\(--fh, 844px\)/g) || []).length;
    html = html.replace(/width: 390px; height: 844px/g, 'width: var(--fw); height: var(--fh)').split(KEEP).join('width: 390px; height: 844px');
    if (RULE8 && /data-splash="tray"/.test(html)) {
      // rule 8: the tray, its two buttons and the footer line hold their distance from the bottom edge; the logo keeps its place between the top and the tray and is centred
      html = html.replace(/top: 620px; height: 224px/g, 'top: calc(var(--fh) - 224px); height: 224px').replace(/top: 645px/g, 'top: calc(var(--fh) - 199px)').replace(/top: 718px/g, 'top: calc(var(--fh) - 126px)').replace(/top: 786px/g, 'top: calc(var(--fh) - 58px)')
        .replace(/left: 70px; top: 337px/g, 'left: calc((var(--fw) - 250px) / 2); top: calc((var(--fh) - 224px) * 0.5435)').replace(/top: 446px/g, 'top: calc((var(--fh) - 224px) * 0.5435 + 109px)').replace(/top: 468px/g, 'top: calc((var(--fh) - 224px) * 0.5435 + 131px)');
    }
    const boards = board === 'Main' ? ['Main'] : ['Main', board];
    await p.setViewportSize({ width: 390, height: 844 });
    await p.setContent(page_html('<style>:root{--fw:390px;--fh:844px;--sh:844px}html,body{margin:0;padding:0}</style>' + html, boards), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    const rec = { name: s.name, list: s.list, id: s.id || null, board, lang: s.lang || 'en', where: w.where(), frames: n0, sizes: [] };
    for (const [W, H, B = 0] of SIZES) {
      await p.setViewportSize({ width: W, height: H });
      await p.evaluate(([W, H]) => { document.documentElement.style.setProperty('--fw', W + 'px'); document.documentElement.style.setProperty('--fh', H + 'px'); document.documentElement.style.setProperty('--sh', H + 'px'); }, [W, H]);
      await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
      rec.sizes.push(await p.evaluate(`(${measure.toString()})(${W}, ${H}, ${B})`));
      if (SHOTDIR && PICS.has(W + 'x' + H)) { fs.mkdirSync(path.join(SHOTDIR, W + 'x' + H), { recursive: true }); await p.screenshot({ path: path.join(SHOTDIR, W + 'x' + H, s.name + '.png') }); }
    }
    res.push(rec);
  }
  fs.writeFileSync(outfile, JSON.stringify(res));
  console.log('shots', res.length, 'sizes', SIZES.length, '->', outfile);
  await b.close();
})();
