// Prototype → Figma, step 1: render a screen with the test harness and walk its DOM into a compact scene.
// Usage: CHIVO_SRC=/home/claude/b793/out node fig/export.js <id> <en|es> [stateName]   → fig/scenes/<id>_<lang>[_state].json
// Flex containers become auto-layout frames; everything else keeps measured positions. Text keeps runs (bold, underline, colour).
const fs = require('fs'); const path = require('path'); const { chromium } = require('playwright');
const L = require('../rlib.js'); const ex = require('/home/claude/suite/ex.js');
const SVGDIR = '/home/claude/figdesign/svg';
const ASSETS = { // blob id → file (svg string or png)
  'dba2d46a80c6c54bbecd336d65111c4b': SVGDIR + '/logotype_white.svg', '1f18c26276d643b5bdffeb27dfb67688': SVGDIR + '/pattern_topright.svg', '6c03ff43e622ec0d674b7aa0e916436c': SVGDIR + '/pattern_bottomleft.svg',
};
const open = (id, es, steps) => { const w = ex.start(); if (es) w.click('ES'); if (id !== 'W') { w.click(es ? 'IR A' : 'JUMP'); const row = w.clickables().map(w.label).find(x => x.split(' ')[0] === id); if (!row) throw new Error('no row ' + id); w.click(row); } w.advance(300); if (/verifying|netki/.test(w.where())) w.advance(7000); for (const st of (steps || [])) { if (typeof st === 'number') w.advance(st); else if (typeof st === 'string') w.click(st); else if (st[0] === 't') w.type(st[1], st[2]); } return w; };

const WALK = () => {
  const root = [...document.querySelectorAll('div')].find(d => d.getBoundingClientRect().width === 390 && d.getBoundingClientRect().height === 844 && d.getAttribute('data-lang'));
  const R = root.getBoundingClientRect();
  const hex = (c) => { const m = c && c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(s => parseFloat(s)); return { hex: '#' + p.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase(), a: p.length > 3 ? p[3] : 1 }; };
  const num = v => parseFloat(v) || 0;
  const vis = e => { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return false; const r = e.getBoundingClientRect(); if ((r.width <= 1 || r.height <= 1) && /hidden|clip/.test(cs.overflow)) return false; return r.width > 0 && r.height > 0 && r.right > R.left && r.left < R.right && r.bottom > R.top && r.top < R.bottom; };
  const splitTop = (s) => { const out = []; let depth = 0, cur = ''; for (const ch of s) { if (ch === '(') depth++; if (ch === ')') depth--; if (ch === ',' && depth === 0) { out.push(cur); cur = ''; } else cur += ch; } if (cur.trim()) out.push(cur); return out; };
  const parseShadows = (s) => { if (!s || s === 'none') return []; const out = []; for (const p of splitTop(s)) { const inset = /inset/.test(p); const col = hex(p); const nums = p.replace(/rgba?\([^)]*\)/, '').replace('inset', '').trim().split(/\s+/).map(num); out.push({ inset, x: nums[0] || 0, y: nums[1] || 0, blur: nums[2] || 0, spread: nums[3] || 0, hex: col ? col.hex : '#000000', a: col ? col.a : 1 }); } return out; };
  const parseGradient = (bg) => { let m = bg.match(/linear-gradient\((\d+)deg,\s*(.*)\)$/); if (!m) { const m2 = bg.match(/^linear-gradient\((rgb.*)\)$/); if (!m2) return null; m = [null, '180', m2[1]]; } const stops = []; const re = /(rgba?\([^)]+\)|#[0-9a-fA-F]{3,8})\s*(\d+)%/g; let k; while ((k = re.exec(m[2]))) { const c = k[1].startsWith('#') ? { hex: k[1].toUpperCase(), a: 1 } : hex(k[1]); stops.push({ pos: num(k[2]) / 100, hex: c.hex, a: c.a }); } return { deg: num(m[1]), stops }; };
  const radii = (cs, w, h) => ['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomRightRadius', 'borderBottomLeftRadius'].map(k => Math.min(num(cs[k]), Math.min(w, h) / 2));
  const weight = cs => { const w = num(cs.fontWeight); return w >= 700 ? 700 : w >= 600 ? 600 : w >= 500 ? 500 : 400; };
  const textStyleOf = (cs) => ({ size: num(cs.fontSize), weight: weight(cs), lh: cs.lineHeight === 'normal' ? Math.round(num(cs.fontSize) * 1.2) : num(cs.lineHeight), ls: cs.letterSpacing === 'normal' ? 0 : num(cs.letterSpacing), color: hex(cs.color), deco: /underline/.test(cs.textDecorationLine) ? 'UNDERLINE' : 'NONE', italic: cs.fontStyle === 'italic', transform: cs.textTransform, family: cs.fontFamily.split(',')[0].replace(/['"]/g, '').trim() });
  const alignMap = { 'flex-start': 'MIN', start: 'MIN', 'flex-end': 'MAX', end: 'MAX', center: 'CENTER', 'space-between': 'SPACE_BETWEEN', stretch: 'STRETCH', normal: 'MIN', baseline: 'MIN', 'space-around': 'CENTER', 'space-evenly': 'CENTER' };
  // text runs: inline descendants flattened with their style
  const runs = (e, base) => { const out = []; const walk = (n, cs) => { for (const c of n.childNodes) { if (c.nodeType === 3) { const s = c.textContent.replace(/\s+/g, ' '); if (s) out.push({ text: s, st: cs }); } else if (c.nodeType === 1) { const ccs = getComputedStyle(c); if (ccs.display === 'none') continue; if (c.tagName === 'BR') { out.push({ text: '\n', st: cs }); continue; } walk(c, textStyleOf(ccs)); } } }; walk(e, base); // trim
    if (out.length) { out[0].text = out[0].text.replace(/^\s+/, ''); out[out.length - 1].text = out[out.length - 1].text.replace(/\s+$/, ''); } return out.filter(r => r.text.length); };
  const isTextBlock = e => { // element whose children are only text / inline elements
    if (!e.childNodes.length) return false; for (const c of e.childNodes) { if (c.nodeType === 3) continue; if (c.nodeType !== 1) return false; const d = getComputedStyle(c).display; if (!(d.startsWith('inline') || c.tagName === 'BR')) return false; if (c.tagName === 'SVG' || c.tagName === 'IMG' || c.tagName === 'INPUT' || c.tagName === 'BUTTON' || c.tagName === 'SELECT') return false; if (c.children.length && !isTextBlock(c)) return false; } return [...e.childNodes].some(c => (c.nodeType === 3 && c.textContent.trim()) || (c.nodeType === 1 && c.textContent.trim())); };
  const nameOf = (e) => { const a = e.getAttribute('aria-label') || e.getAttribute('data-role') || ''; const id = e.id ? '#' + e.id : ''; return (e.tagName.toLowerCase() + id + (a ? ' ' + a.slice(0, 40) : '')).trim(); };
  // Margins have no Figma equivalent: derive the auto-layout spacing from the measured child positions.
  //  - item spacing = the gap value that needs the fewest spacers (gaps next to a growing child are absorbed by it);
  //  - a larger gap before a child becomes child.before = extra (the builder inserts a transparent spacer);
  //  - a first-child offset folds into the leading padding, trailing space into the trailing padding when a child grows;
  //  - cross-axis offsets become self = CENTER | MAX when they match, else child.crossPad (the builder wraps the child).
  const fitLayout = (o) => {
    const l = o.layout; const V = l.dir === 'V'; const kids = o.children.filter(c => !c.abs); if (!kids.length) return;
    const main = c => V ? c.y : c.x, size = c => V ? c.h : c.w, cross = c => V ? c.x : c.y, csize = c => V ? c.w : c.h;
    kids.sort((a, b) => main(a) - main(b));
    // overlapping neighbours (a negative margin): put the pair in a tight group with a negative item spacing
    for (let i = 0; i + 1 < kids.length; i++) { const a = kids[i], b = kids[i + 1]; const g = main(b) - (main(a) + size(a)); if (g < -0.25 && g > -24) {
      const x = Math.min(a.x, b.x), y = Math.min(a.y, b.y), w = Math.max(a.x + a.w, b.x + b.w) - x, h = Math.max(a.y + a.h, b.y + b.h) - y;
      const grp = { name: 'group', tag: 'div', kind: 'frame', x, y, w, h, layout: { dir: l.dir, gap: Math.round(g * 2) / 2, pad: [0, 0, 0, 0], just: 'MIN', items: 'MIN', wrap: false, hugMain: true }, children: [a, b] };
      for (const c of [a, b]) { c.x -= x; c.y -= y; }
      if (a.self === 'STRETCH' || b.self === 'STRETCH') grp.self = 'STRETCH';
      kids.splice(i, 2, grp); const at = o.children.indexOf(a); o.children.splice(at, 1); const bt = o.children.indexOf(b); o.children.splice(bt, 1, grp); } }
    const padLead = V ? l.pad[0] : l.pad[3], padTrail = V ? l.pad[2] : l.pad[1], padCross = V ? l.pad[3] : l.pad[0], padCross2 = V ? l.pad[1] : l.pad[2];
    const total = V ? o.h : o.w, inner = (V ? o.w : o.h) - padCross - padCross2;
    const r1 = v => Math.round(v * 2) / 2;
    const gaps = []; for (let i = 1; i < kids.length; i++) gaps.push(r1(main(kids[i]) - (main(kids[i - 1]) + size(kids[i - 1]))));
    const grow = kids.map(c => !!c.grow);
    // only an invisible growing child (a flex spacer) can absorb the gaps around it; a visible one keeps its edges
    const blank = c => c.kind === 'frame' && !c.fills && !c.stroke && !c.shadows && !(c.children && c.children.length) && !c.bgsvg;
    const absorb = kids.map(c => !!c.grow && blank(c));
    if (gaps.length && l.just !== 'SPACE_BETWEEN') {
      const cands = [...new Set(gaps.concat([l.gap]))].filter(g => g >= 0);
      let best = null;
      for (const b of cands) {
        let spacers = 0, ok = true; const slack = kids.map(c => size(c));
        // a larger gap g becomes a spacer (needs g >= 2b, since the spacer sits between two item gaps) or a margin wrapper
        for (let i = 0; i < gaps.length; i++) { const g = gaps[i]; const adj = absorb[i] ? i : absorb[i + 1] ? i + 1 : -1;
          if (adj >= 0) { slack[adj] += g - b; } else if (Math.abs(g - b) <= 0.25) {} else if (g > b) spacers++; else ok = false; }
        if (!ok || slack.some((v, i) => absorb[i] && v < -0.5)) continue;
        const score = spacers * 10 + (b === l.gap ? 0 : 1) - b / 1000; if (!best || score < best.score) best = { b, score };
      }
      if (best) { l.gap = best.b; for (let i = 0; i < gaps.length; i++) { const g = gaps[i]; if (absorb[i] || absorb[i + 1]) continue; if (g > best.b + 0.25) { if (g >= 2 * best.b - 0.25) kids[i + 1].before = Math.max(0.01, r1(g - 2 * best.b)); else kids[i + 1].mt = r1(g - best.b); } } }
      else o.layoutNote = 'gaps ' + gaps.join(',') + ' not reproducible';
    }
    const lead = r1(main(kids[0]) - padLead); if (l.just === 'MIN' && Math.abs(lead) > 0.25) { if (V) l.pad[0] += lead; else l.pad[3] += lead; }
    const trail = r1(total - padTrail - (main(kids[kids.length - 1]) + size(kids[kids.length - 1])));
    const growBeforeLast = grow.slice(0, -1).some(x => x);
    // a column without a growing child hugs its content in Figma; its free space at the end becomes bottom padding
    const hugMain = V && !grow.some(x => x) && l.just === 'MIN' && !(o.w === 390 && o.h === 844) && !(o.grow && o.growAxis === 'V');
    if (Math.abs(trail) > 0.25 && (growBeforeLast || l.just === 'MAX' || hugMain)) { if (V) l.pad[2] += Math.max(0, trail); else l.pad[1] += trail; }
    if (hugMain) l.hugMain = true;
    for (const c of kids) {
      if (V && !c.self && Math.abs(csize(c) - inner) <= 1 && (c.kind === 'frame' || c.kind === 'text') && !c.hug) c.self = 'STRETCH';
      const off = r1(cross(c) - padCross); const free = inner - csize(c);
      if (c.self === 'STRETCH' || (l.items === 'STRETCH' && !c.self)) continue;
      const base = l.items === 'CENTER' ? free / 2 : l.items === 'MAX' ? free : 0; const d = r1(off - base);
      if (Math.abs(d) <= 1) continue;
      if (l.items === 'MIN' && Math.abs(off - free / 2) <= 1) c.self = 'CENTER'; else if (l.items === 'MIN' && Math.abs(off - free) <= 1) c.self = 'MAX'; else if (d > 0 && l.items === 'MIN') c.crossPad = d; else c.crossOff = d;
    }
  };
  const node = (e, parentRect, parentIsFlex, parentDir) => {
    if (!vis(e)) return null;
    const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
    const o = { name: nameOf(e), tag: e.tagName.toLowerCase(), x: +(r.left - parentRect.left).toFixed(2), y: +(r.top - parentRect.top).toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2) };
    if (cs.position === 'absolute' || cs.position === 'fixed') o.abs = true;
    if (parentIsFlex) { if (num(cs.flexGrow) > 0) { o.grow = 1; o.growAxis = parentDir; } if (cs.alignSelf && cs.alignSelf !== 'auto') o.self = alignMap[cs.alignSelf] || 'MIN'; }
    const op = num(cs.opacity); if (op < 1) o.opacity = op;
    // fills
    const bg = hex(cs.backgroundColor); const fills = []; if (bg && bg.a > 0) fills.push({ type: 'S', hex: bg.hex, a: bg.a });
    const img = cs.backgroundImage; if (img && img !== 'none') { const g = parseGradient(img); if (g) fills.push({ type: 'G', ...g }); else if (/url\("data:image\/svg\+xml/.test(img)) { o.bgsvg = decodeURIComponent(img.replace(/^url\("data:image\/svg\+xml[^,]*,/, '').replace(/"\)$/, '')); o.bgsize = cs.backgroundSize; o.bgpos = cs.backgroundPosition; } }
    if (fills.length) o.fills = fills;
    // stroke (uniform)
    const bw = num(cs.borderTopWidth); const bc = hex(cs.borderTopColor); if (bw > 0 && bc && bc.a > 0 && cs.borderTopStyle !== 'none') o.stroke = { hex: bc.hex, a: bc.a, w: bw };
    const rad = radii(cs, r.width, r.height); if (rad.some(v => v > 0)) o.radius = rad;
    const sh = parseShadows(cs.boxShadow); if (sh.length) o.shadows = sh;
    if (/hidden|auto|scroll|clip/.test(cs.overflow)) o.clip = true;
    const tag = e.tagName;
    // leaf kinds
    if (tag === 'IMG') { const src = e.getAttribute('src') || ''; const m = src.match(/_blob\/([a-f0-9]{32})/); o.kind = 'img'; o.blob = m ? m[1] : null; o.alt = e.alt || '';
      if (src.startsWith('data:')) { const mm = src.match(/^data:([^;,]+)(;base64)?,(.*)$/s); if (mm) { const b64 = !!mm[2]; const body = mm[3]; if (mm[1] === 'image/svg+xml') o.svg = b64 ? atob(body) : decodeURIComponent(body); else if (b64) o.png = body; } }
      return o; }
    if (tag === 'svg') { o.kind = 'svg'; o.svg = e.outerHTML; if (/chivoBadge/.test(o.svg)) o.role = 'badge'; return o; }
    if (tag === 'INPUT') { const type = e.type; o.kind = 'input'; o.itype = type; o.role = type === 'checkbox' ? 'checkbox' : type === 'radio' ? 'radio' : 'textfield'; o.focused = document.activeElement === e; if (type === 'checkbox' || type === 'radio') { o.checked = !!e.checked; o.disabled = e.disabled; return o; } o.checked = !!e.checked; o.disabled = e.disabled; o.value = e.value || ''; o.placeholder = e.placeholder || ''; o.text = textStyleOf(cs); o.ph = hex(getComputedStyle(e, '::placeholder').color); o.padL = num(cs.paddingLeft); o.padR = num(cs.paddingRight); o.align = cs.textAlign; if (!o.fills && !o.stroke) delete o.role; return o; }
    if (tag === 'SELECT') { o.kind = 'select'; const opt = e.options[e.selectedIndex]; o.value = opt ? opt.textContent.trim() : ''; o.empty = !e.value; o.disabled = e.disabled; o.text = textStyleOf(cs); o.padL = num(cs.paddingLeft); o.padR = num(cs.paddingRight); return o; }
    if (tag === 'TEXTAREA') { o.kind = 'input'; o.itype = 'textarea'; o.value = e.value || ''; o.placeholder = e.placeholder || ''; o.text = textStyleOf(cs); o.ph = hex(getComputedStyle(e, '::placeholder').color); o.padL = num(cs.paddingLeft); o.padT = num(cs.paddingTop); return o; }
    if (isTextBlock(e)) { o.kind = 'text'; o.text = textStyleOf(cs); o.runs = runs(e, o.text);
      if (cs.display === 'inline' && o.text.lh > 0) { const lines = Math.max(1, Math.round(r.height / o.text.lh)); const content = r.height - (lines - 1) * o.text.lh; o.y = +(o.y - (o.text.lh - content) / 2).toFixed(2); o.h = lines * o.text.lh; } if ((tag === 'H1' || tag === 'H2') && o.text.size === 24) o.role = 'title'; else if (tag === 'P' && o.text.size === 14 && o.text.lh === 18) o.role = 'intro'; else if (tag === 'LABEL' && o.text.size === 16) o.role = 'label'; else if (e.getAttribute('data-btn') === 'primary') o.role = 'button-primary'; else if (tag === 'BUTTON' && o.fills && o.fills[0] && o.fills[0].hex === '#FFFFFF' && o.h >= 56 && o.w >= 300) o.role = 'button-secondary'; else if (tag === 'BUTTON') o.role = 'button'; else if (tag === 'A') o.role = 'link'; o.align = cs.textAlign === 'start' ? 'LEFT' : cs.textAlign === 'end' ? 'RIGHT' : cs.textAlign.toUpperCase(); o.padL = num(cs.paddingLeft); o.padR = num(cs.paddingRight); o.padT = num(cs.paddingTop); o.padB = num(cs.paddingBottom); o.valign = tag === 'BUTTON' ? 'CENTER' : cs.display.includes('flex') ? (alignMap[cs.alignItems] || 'MIN') : 'MIN'; o.hjust = cs.display.includes('flex') ? (alignMap[cs.justifyContent] || 'MIN') : null; if (cs.textShadow && cs.textShadow !== 'none') o.textShadow = parseShadows(cs.textShadow);
      // shrink-wrapped text (width follows the content) hugs in Figma; a last text item in a row fills the remaining width
      const rg = document.createRange(); rg.selectNodeContents(e); const rr = rg.getBoundingClientRect(); const cw = rr.width; const oneLine = rr.height <= o.text.lh * 1.5;
      const pcs = e.parentElement ? getComputedStyle(e.parentElement) : null; const pr = e.parentElement ? e.parentElement.getBoundingClientRect() : null;
      const pInner = pr ? pr.width - (pcs ? num(pcs.paddingLeft) + num(pcs.paddingRight) + num(pcs.borderLeftWidth) + num(pcs.borderRightWidth) : 0) : 0;
      const shrink = oneLine && Math.abs(cw + (o.padL || 0) + (o.padR || 0) - r.width) <= 1.5 && r.width < pInner - 1;
      const rowItem = parentIsFlex && pcs && !pcs.flexDirection.startsWith('column') && cs.position !== 'absolute';
      const lastInRow = rowItem && [...e.parentElement.children].filter(x => getComputedStyle(x).display !== 'none' && getComputedStyle(x).position !== 'absolute').pop() === e;
      const sibGrow = rowItem && [...e.parentElement.children].some(x => x !== e && num(getComputedStyle(x).flexGrow) > 0);
      if (rowItem && lastInRow && !sibGrow && (alignMap[pcs.justifyContent] || 'MIN') === 'MIN' && o.align === 'LEFT' && !o.fills && !o.stroke && !(o.role === 'button' || o.role === 'button-primary' || o.role === 'button-secondary')) { o.grow = 1; o.fill = 1; }
      else if (shrink) o.hug = 1;
      return o; }
    // container
    o.kind = 'frame';
    const flex = cs.display === 'flex' || cs.display === 'inline-flex';
    const bws = [num(cs.borderTopWidth), num(cs.borderRightWidth), num(cs.borderBottomWidth), num(cs.borderLeftWidth)].map(v => cs.borderTopStyle === 'none' ? 0 : v);
    const pads = [num(cs.paddingTop) + bws[0], num(cs.paddingRight) + bws[1], num(cs.paddingBottom) + bws[2], num(cs.paddingLeft) + bws[3]];
    if (flex) { o.layout = { dir: cs.flexDirection.startsWith('column') ? 'V' : 'H', gap: num(cs.columnGap) || num(cs.rowGap) || num(cs.gap) || 0, pad: pads, just: alignMap[cs.justifyContent] || 'MIN', items: alignMap[cs.alignItems] || 'MIN', wrap: cs.flexWrap === 'wrap' }; }
    else { if (pads.some(v => v)) o.pad = pads; }
    o.children = [];
    const kids = (el) => { const out = []; for (const c of el.children) { if (getComputedStyle(c).display === 'contents') out.push(...kids(c)); else out.push(c); } return out; };
    for (const c of kids(e)) { const cn = node(c, r, flex, flex ? o.layout.dir : null); if (cn) o.children.push(cn); }
    if (!flex && o.children.length && cs.display !== 'grid') { // block flow: stacked, non-overlapping children become a vertical auto layout
      const ks = o.children.filter(c => !c.abs); const pad = o.pad || [0, 0, 0, 0];
      const stacked = ks.length && ks.every((c, i) => i === 0 || c.y >= ks[i - 1].y + ks[i - 1].h - 0.5) && ks.every(c => c.x >= pad[3] - 0.5);
      if (stacked) { o.layout = { dir: 'V', gap: 0, pad: pad.slice(), just: 'MIN', items: 'MIN', wrap: false, fromBlock: true }; delete o.pad; const inner = o.w - pad[1] - pad[3]; for (const c of ks) if (Math.abs(c.w - inner) <= 1) c.self = 'STRETCH'; }
    }
    if (o.layout && !o.layout.wrap) fitLayout(o);
    if (e.getAttribute('data-btn') === 'primary') o.role = 'button-primary';
    else if (tag === 'BUTTON' && o.fills && o.fills[0] && o.fills[0].hex === '#FFFFFF' && o.h >= 56 && o.h <= 64 && o.w >= 300 && o.children.every(c => c.kind === 'text')) o.role = 'button-secondary';
    if (o.y === 0 && o.w === 390 && o.h >= 84 && o.h <= 130 && o.fills && o.fills[0] && o.fills[0].hex === '#121A3A' && o.children.some(c => c.role === 'steps' || c.kind === 'text' || (c.children || []).some(k => k.kind === 'text' || k.role === 'back'))) { o.role = 'header';
      // one canonical header structure: the back button (if any) pinned left, the title hugging its text and centred in the row
      for (const row of o.children) { if (!row.layout || !row.children) continue; const back = row.children.find(c => c.role === 'back'); const title = row.children.find(c => c.kind === 'text'); if (!title || (back && back.abs)) continue;
        if (back) { back.abs = true; delete back.grow; } delete title.grow; delete title.growAxis; delete title.padR; delete title.padL; delete title.fill; title.hug = 1; title.align = 'CENTER'; delete title.self; delete title.before; delete title.mt;
        row.layout.just = 'CENTER'; row.layout.items = 'CENTER'; row.layout.gap = 0; } }
    if (o.abs && o.radius && o.radius[0] === 30 && o.fills && o.fills[0] && o.fills[0].hex === '#FFFFFF') o.role = 'panel';
    if (o.children.length === 2 && o.children[0].kind === 'select' && o.children[1].kind === 'svg') o.role = 'dropdown';
    if (o.children.length >= 3 && o.children.every(c => c.kind === 'frame' && c.h === 5)) o.role = 'steps';
    if (e.getAttribute('aria-label') === 'Back' || e.getAttribute('aria-label') === 'Atrás') o.role = 'back';
    if (e.getAttribute('role') === 'radio') o.role = 'option';
    if (e.hasAttribute('data-check-card')) o.role = 'check-card';
    if (e.hasAttribute('data-card')) o.role = 'select-card';
    if (tag === 'BUTTON') o.role = o.role || 'button'; if (tag === 'LABEL') o.role = o.role || 'label'; if (tag === 'A') o.role = 'link'; if (tag === 'H1' || tag === 'H2' || tag === 'H3') o.role = 'heading';
    return o;
  };
  const scene = node(root, R, false); scene.x = 0; scene.y = 0;
  return scene;
};

(async () => {
  const [id, lang, state] = process.argv.slice(2); const es = lang === 'es';
  const steps = state && fs.existsSync('fig/states.json') ? (JSON.parse(fs.readFileSync('fig/states.json', 'utf8'))[state] || []) : [];
  const w = open(id, es, steps);
  const html = w.tree.map(v => L.ser(v, false)).join(''); const board = L.boardOf(w);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  await p.setContent(L.page_html(html, board === 'Main' ? ['Main'] : ['Main', board]), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  const scene = await p.evaluate(WALK);
  scene.meta = { id, lang, state: state || 'default', screen: w.where(), board };
  // resolve asset blobs; big vector images become library assets (uploaded once, instanced by name)
  const crypto = require('crypto'); const KNOWN = {}; for (const f of fs.readdirSync(SVGDIR)) if (f.endsWith('.svg')) KNOWN[crypto.createHash('sha1').update(fs.readFileSync(path.join(SVGDIR, f), 'utf8')).digest('hex').slice(0, 10)] = f.replace('.svg', '');
  fs.mkdirSync('fig/assets', { recursive: true });
  const fill = n => { if (n.kind === 'img' && n.blob && ASSETS[n.blob]) { const f = ASSETS[n.blob]; if (f.endsWith('.svg')) n.svg = fs.readFileSync(f, 'utf8'); else n.png = fs.readFileSync(f).toString('base64'); }
    if (n.kind === 'img' && n.svg && n.svg.length > 20000) { const h = crypto.createHash('sha1').update(n.svg).digest('hex').slice(0, 10); const name = KNOWN[h] || ('asset-' + h); fs.writeFileSync('fig/assets/' + name + '.svg', n.svg); n.kind = 'asset'; n.asset = name; delete n.svg; }
    if (n.kind === 'img' && n.svg) { const h = crypto.createHash('sha1').update(n.svg).digest('hex').slice(0, 10); if (KNOWN[h]) { fs.writeFileSync('fig/assets/' + KNOWN[h] + '.svg', n.svg); n.kind = 'asset'; n.asset = KNOWN[h]; delete n.svg; } }
    (n.children || []).forEach(fill); }; fill(scene);
  fs.mkdirSync('fig/scenes', { recursive: true });
  const file = `fig/scenes/${id}_${lang}${state ? '_' + state : ''}.json`; fs.writeFileSync(file, JSON.stringify(scene));
  const count = (n) => 1 + (n.children || []).reduce((a, c) => a + count(c), 0);
  console.log('wrote', file, 'nodes', count(scene), 'bytes', fs.statSync(file).size, 'screen', w.where());
  await b.close();
})();
