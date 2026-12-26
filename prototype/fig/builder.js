// Prototype → Figma builder. Stored once in the file (text layer "__builder__" on the Proto/_system page) and run per screen:
//   const AF = Object.getPrototypeOf(async function(){}).constructor; const build = new AF('figma','S','OPTS', src); return await build(figma, S, OPTS);
// S = scene from fig/export.js. OPTS = { page, name, x, y, lib, mode:'screen'|'probe' }.
const FONT = 'Figtree'; const WS = { 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold' };
const LOG = [];
const rgb = h => ({ r: parseInt(h.slice(1, 3), 16) / 255, g: parseInt(h.slice(3, 5), 16) / 255, b: parseInt(h.slice(5, 7), 16) / 255 });
const solid = (hex, a) => ({ type: 'SOLID', color: rgb(hex), opacity: a == null ? 1 : a });
const paintOf = f => f.type === 'S' ? solid(f.hex, f.a) : { type: 'GRADIENT_LINEAR', gradientTransform: f.deg === 180 ? [[0, 1, 0], [-1, 0, 1]] : f.deg === 0 ? [[0, -1, 1], [1, 0, 0]] : [[1, 0, 0], [0, 1, 0]], gradientStops: f.stops.map(s => ({ position: s.pos, color: Object.assign(rgb(s.hex), { a: s.a }) })) };
const effectOf = s => ({ type: s.inset ? 'INNER_SHADOW' : 'DROP_SHADOW', color: Object.assign(rgb(s.hex), { a: s.a }), offset: { x: s.x, y: s.y }, radius: s.blur, spread: s.spread || 0, visible: true, blendMode: 'NORMAL' });
const fontsLoaded = {}; async function font(w) { const style = WS[w] || 'Regular'; if (!fontsLoaded[style]) { await figma.loadFontAsync({ family: FONT, style }); fontsLoaded[style] = 1; } return { family: FONT, style }; }
// pages
async function page(name) { let p = figma.root.children.find(x => x.name === name); if (!p) { p = figma.createPage(); p.name = name; } await p.loadAsync(); return p; }
// paint styles: the file's own (Blue 100 …) plus the prototype's extra colours
const NAMED = { '#5C6279': 'Proto/Secondary text', '#EDEEF4': 'Proto/Field fill', '#11BB6F': 'Proto/Green', '#D98E00': 'Proto/Amber', '#FCE2B4': 'Proto/Gold disabled', '#717689': 'Proto/Text disabled', '#B3261E': 'Proto/Error', '#1B2757': 'Blue 90' };
let paintIdx = null;
async function paintStyle(hex) {
  if (!paintIdx) { paintIdx = {}; for (const s of await figma.getLocalPaintStylesAsync()) { const p = s.paints[0]; if (p && p.type === 'SOLID' && (p.opacity == null || p.opacity === 1)) { const h = '#' + [p.color.r, p.color.g, p.color.b].map(c => Math.round(c * 255).toString(16).padStart(2, '0')).join('').toUpperCase(); if (!paintIdx[h]) paintIdx[h] = s.id; } } }
  if (paintIdx[hex]) return paintIdx[hex];
  if (NAMED[hex]) { const s = figma.createPaintStyle(); s.name = NAMED[hex]; s.paints = [solid(hex, 1)]; paintIdx[hex] = s.id; return s.id; }
  return null;
}
async function setFills(node, fills) {
  node.fills = fills.map(paintOf);
  if (fills.length === 1 && fills[0].type === 'S' && fills[0].a === 1) { const id = await paintStyle(fills[0].hex); if (id) { try { await node.setFillStyleIdAsync(id); } catch (e) { node.fillStyleId = id; } } }
}
// text styles: one per size/weight/line-height/letter-spacing seen
let textIdx = null;
async function textStyle(ts) {
  const lh = ts.lh || Math.round(ts.size * 1.2), ls = ts.ls || 0; const key = ts.size + '|' + ts.weight + '|' + lh + '|' + ls;
  if (!textIdx) { textIdx = {}; for (const s of await figma.getLocalTextStylesAsync()) if (s.name.startsWith('Proto/')) textIdx[s.description] = s.id; }
  if (textIdx[key]) return textIdx[key];
  const fn = await font(ts.weight); const s = figma.createTextStyle(); s.name = 'Proto/' + ts.size + ' ' + fn.style + ' · ' + lh; s.description = key; s.fontName = fn; s.fontSize = ts.size; s.lineHeight = { unit: 'PIXELS', value: lh }; s.letterSpacing = { unit: 'PIXELS', value: ls }; textIdx[key] = s.id; return s.id;
}
async function applyBox(node, n) {
  if (n.fills) await setFills(node, n.fills); else node.fills = [];
  if (n.stroke) { node.strokes = [solid(n.stroke.hex, n.stroke.a)]; node.strokeWeight = n.stroke.w; node.strokeAlign = 'INSIDE'; }
  if (n.radius) { node.topLeftRadius = n.radius[0]; node.topRightRadius = n.radius[1]; node.bottomRightRadius = n.radius[2]; node.bottomLeftRadius = n.radius[3]; }
  if (n.shadows) node.effects = n.shadows.map(effectOf);
  if (n.opacity != null) node.opacity = n.opacity;
  node.clipsContent = !!n.clip;
}
function applyLayout(node, l) {
  node.layoutMode = l.dir === 'V' ? 'VERTICAL' : 'HORIZONTAL'; node.itemSpacing = l.gap; const P = v => Math.max(0, v || 0); node.paddingTop = P(l.pad[0]); node.paddingRight = P(l.pad[1]); node.paddingBottom = P(l.pad[2]); node.paddingLeft = P(l.pad[3]);
  node.primaryAxisAlignItems = l.just === 'STRETCH' ? 'MIN' : l.just; node.counterAxisAlignItems = (l.items === 'STRETCH' || l.items === 'SPACE_BETWEEN') ? 'MIN' : l.items;
  node.primaryAxisSizingMode = l.hugMain ? 'AUTO' : 'FIXED'; node.counterAxisSizingMode = 'FIXED'; if (l.wrap) node.layoutWrap = 'WRAP';
}
async function textNode(runs, ts, align, w, h, autoResize, extra) {
  const t = figma.createText(); const base = await font(ts.weight); t.fontName = base;
  const chars = runs.map(r => r.text).join(''); t.characters = chars || ' ';
  const sid = await textStyle(ts); try { await t.setTextStyleIdAsync(sid); } catch (e) { t.textStyleId = sid; }
  t.fills = [solid(ts.color ? ts.color.hex : '#121A3A', ts.color ? ts.color.a : 1)];
  if (ts.color && ts.color.a === 1) { const pid = await paintStyle(ts.color.hex); if (pid) { try { await t.setFillStyleIdAsync(pid); } catch (e) { t.fillStyleId = pid; } } }
  if (ts.deco === 'UNDERLINE') t.textDecoration = 'UNDERLINE';
  if (ts.transform === 'uppercase') t.textCase = 'UPPER';
  // runs that differ from the block style
  let pos = 0; for (const r of runs) { const e = pos + r.text.length; if (r.st && e > pos) { if (r.st.weight !== ts.weight) t.setRangeFontName(pos, e, await font(r.st.weight)); if ((r.st.deco || 'NONE') !== (ts.deco || 'NONE')) t.setRangeTextDecoration(pos, e, r.st.deco || 'NONE'); if (r.st.color && ts.color && r.st.color.hex !== ts.color.hex) t.setRangeFills(pos, e, [solid(r.st.color.hex, r.st.color.a)]); } pos = e; }
  t.textAlignHorizontal = align || 'LEFT'; t.textAlignVertical = (extra && extra.valign) || 'TOP';
  if (autoResize === 'NONE') { t.textAutoResize = 'NONE'; t.resize(w, h); } else if (autoResize === 'HEIGHT') { t.textAutoResize = 'HEIGHT'; t.resize(w, t.height); } else { t.textAutoResize = 'WIDTH_AND_HEIGHT'; }
  if (extra && extra.shadow) t.effects = extra.shadow.map(effectOf);
  return t;
}
// a text block: plain text, or a box (button / tag) with centered text
async function makeText(n) {
  const boxed = n.fills || n.stroke || n.shadows || n.role === 'button-primary' || n.role === 'button-secondary' || n.role === 'button';
  const valign = n.valign === 'CENTER' ? 'CENTER' : n.valign === 'MAX' ? 'BOTTOM' : 'TOP';
  if (!boxed && !n.padL && !n.padR && !n.padT && !n.padB) { const t = await textNode(n.runs, n.text, n.align, n.w, n.h, n.hug ? 'WH' : 'HEIGHT', { valign, shadow: n.textShadow }); t.name = n.name || n.tag; return t; }
  const f = figma.createFrame(); f.name = n.name || n.tag; await applyBox(f, n); f.resize(n.w, n.h);
  f.layoutMode = 'HORIZONTAL'; f.primaryAxisSizingMode = n.hug ? 'AUTO' : 'FIXED'; f.counterAxisSizingMode = 'FIXED'; f.paddingLeft = n.padL || 0; f.paddingRight = n.padR || 0; f.paddingTop = n.padT || 0; f.paddingBottom = n.padB || 0;
  f.primaryAxisAlignItems = n.hjust && n.hjust !== 'STRETCH' ? n.hjust : (n.align === 'CENTER' ? 'CENTER' : n.align === 'RIGHT' ? 'MAX' : 'MIN'); f.counterAxisAlignItems = n.valign === 'CENTER' ? 'CENTER' : n.valign === 'MAX' ? 'MAX' : 'MIN';
  const t = await textNode(n.runs, n.text, n.align, n.w - (n.padL || 0) - (n.padR || 0), n.h, 'WIDTH_AND_HEIGHT', { valign: 'CENTER', shadow: n.textShadow }); t.name = 'label'; f.appendChild(t);
  if (!n.hug && t.width > (n.w - (n.padL || 0) - (n.padR || 0)) * 1.05) { t.textAutoResize = 'HEIGHT'; t.resize(n.w - (n.padL || 0) - (n.padR || 0), t.height); } // only a label that really wrapped in the browser wraps here (5% tolerance for the substitute font)
  return f;
}
async function makeInput(n) {
  const f = figma.createFrame(); f.name = n.name || 'input'; await applyBox(f, n); f.resize(n.w, n.h);
  if (n.itype === 'checkbox' || n.itype === 'radio') { if (n.bgsvg && n.checked) { const s = figma.createNodeFromSvg(n.bgsvg); const sz = parseFloat((n.bgsize || '15px').split(' ')[0]) || 15; s.rescale(sz / s.width); f.appendChild(s); s.x = (n.w - s.width) / 2; s.y = (n.h - s.height) / 2; s.name = 'check'; } return f; }
  f.layoutMode = 'HORIZONTAL'; f.primaryAxisSizingMode = 'FIXED'; f.counterAxisSizingMode = 'FIXED'; f.paddingLeft = n.padL || 0; f.paddingRight = n.padR || 0; f.counterAxisAlignItems = n.itype === 'textarea' ? 'MIN' : 'CENTER'; if (n.itype === 'textarea') f.paddingTop = n.padT || 0;
  const isPh = !n.value; const ts = Object.assign({}, n.text, isPh && n.ph ? { color: n.ph } : {});
  const single = n.itype !== 'textarea'; if (single) f.primaryAxisAlignItems = n.align === 'center' ? 'CENTER' : 'MIN'; // a single-line input never wraps: hug the text, the field clips it
  const t = await textNode([{ text: n.value || n.placeholder || ' ' }], ts, n.align === 'center' ? 'CENTER' : 'LEFT', n.w - (n.padL || 0) - (n.padR || 0), n.h, single ? 'WH' : 'HEIGHT', { valign: 'CENTER' }); t.name = isPh ? 'placeholder' : 'value'; f.appendChild(t); if (!single) t.layoutGrow = 1;
  return f;
}
async function makeSelect(n) {
  const f = figma.createFrame(); f.name = n.name || 'select'; await applyBox(f, n); f.resize(n.w, n.h);
  f.layoutMode = 'HORIZONTAL'; f.primaryAxisSizingMode = 'FIXED'; f.counterAxisSizingMode = 'FIXED'; f.paddingLeft = n.padL || 0; f.paddingRight = n.padR || 0; f.counterAxisAlignItems = 'CENTER';
  const t = await textNode([{ text: n.value || ' ' }], n.text, 'LEFT', n.w - (n.padL || 0) - (n.padR || 0), n.h, 'WH', { valign: 'CENTER' }); t.name = n.empty ? 'placeholder' : 'value'; f.appendChild(t); // single line, like a browser select
  return f;
}
async function makeSvg(n) { const s = figma.createNodeFromSvg(n.svg); if (n.kind === 'img' && n.w && s.width) s.rescale(n.w / s.width); s.name = n.name || 'svg'; return s; }
async function makePng(n) { const r = figma.createRectangle(); r.resize(n.w, n.h); const img = figma.createImage(figma.base64Decode(n.png)); r.fills = [{ type: 'IMAGE', scaleMode: 'FILL', imageHash: img.hash }]; r.name = n.name || 'image'; return r; }
// components -------------------------------------------------------------------------------------
const COMP_ROLES = { header: 1, dropdown: 1, textfield: 1, 'button-primary': 1, 'button-secondary': 1, 'check-card': 1, option: 1, 'select-card': 1, checkbox: 1, radio: 1, back: 1, badge: 1 };
const HUG = { 'check-card': 1, 'select-card': 1 }; // height follows the text
function texts(n, out) { out = out || []; if (n.kind === 'text') out.push({ text: n.runs.map(r => r.text).join(''), ts: n.text }); else if (n.kind === 'input' && n.itype !== 'checkbox' && n.itype !== 'radio') out.push({ text: n.value || n.placeholder || '', ts: Object.assign({}, n.text, !n.value && n.ph ? { color: n.ph } : {}) }); else if (n.kind === 'select') out.push({ text: n.value || '', ts: n.text }); (n.children || []).forEach(c => texts(c, out)); return out; }
function sig(n) { const s = [n.kind === 'frame' ? 'f' : n.kind[0]]; (n.children || []).forEach(c => s.push(sig(c))); return s.join(''); }
function variantOf(n) {
  const red = n.stroke && n.stroke.hex === '#B3261E'; const dis = n.fills && n.fills[0] && n.fills[0].hex === '#FCE2B4';
  switch (n.role) {
    case 'header': { const strip = (n.children || []).find(c => c.role === 'steps'); const lit = strip ? strip.children.filter(c => c.fills && c.fills[0] && c.fills[0].hex === '#F7AD29').length : 0; const back = (n.children || []).some(c => c.role === 'back' || (c.children || []).some(k => k.role === 'back')); return 'back=' + (back ? 'yes' : 'no') + ', steps=' + (strip ? strip.children.length : 0) + ', lit=' + lit; }
    case 'dropdown': { const sel = n.children[0]; return 'state=' + (red ? 'error' : sel.empty ? 'empty' : 'filled'); }
    case 'textfield': return 'state=' + (n.disabled ? 'disabled' : red || (n.stroke && n.stroke.hex === '#B3261E') ? 'error' : n.focused ? 'focused' : n.value ? 'filled' : 'empty');
    case 'button-primary': return 'state=' + (dis ? 'disabled' : 'enabled') + ', size=' + Math.round(n.h);
    case 'button-secondary': return 'size=' + Math.round(n.h) + ', border=' + (n.stroke ? 'yes' : 'no');
    case 'check-card': { const cb = (n.children || []).find(c => c.kind === 'input'); return 'state=' + (cb && cb.checked ? 'on' : 'off'); }
    case 'option': { const on = (n.children || []).some(c => c.kind === 'frame' && c.fills && c.fills[0] && c.fills[0].hex === '#243374'); return 'state=' + (on ? 'on' : 'off'); }
    case 'select-card': { const r = (n.children || []).find(c => c.kind === 'input'); return 'state=' + (r && r.checked ? 'on' : 'off'); }
    case 'checkbox': case 'radio': return 'state=' + (n.checked ? 'on' : 'off');
    case 'back': return 'on=' + (n.fills && n.fills[0] && n.fills[0].hex === '#FFFFFF' && n.fills[0].a < 0.5 ? 'navy' : 'light');
    case 'badge': return 'size=' + Math.round(n.w) + ', colour=' + (/#11BB6F/i.test(n.svg) ? 'green' : /#D98E00/i.test(n.svg) ? 'amber' : 'other');
    default: return 'default';
  }
}
const ROLE_NAME = { header: 'Header bar', dropdown: 'Dropdown', textfield: 'Text field', 'button-primary': 'Button primary', 'button-secondary': 'Button secondary', 'check-card': 'Consent card', option: 'Option button', 'select-card': 'Selection card', checkbox: 'Checkbox', radio: 'Radio', back: 'Back button', badge: 'Badge' };
async function makeAsset(n) { await findComp('x', 'x'); const comp = libKids.find(c => c.name === 'Proto/Asset/' + n.asset); if (!comp) { LOG.push('asset missing: ' + n.asset); const r = figma.createRectangle(); r.resize(n.w, n.h); r.fills = [solid('#D3D6E3', 0.4)]; r.name = n.asset + ' (asset missing)'; return r; } const inst = comp.createInstance(); inst.name = n.asset; if (Math.abs(inst.width - n.w) > 0.5) inst.rescale(n.w / inst.width); return inst; }
let lib = null, libKids = null;
async function findComp(role, variant) {
  if (!libKids) { lib = await page(OPTS.lib || 'Proto/Library'); libKids = lib.findAll(x => x.type === 'COMPONENT'); }
  const name = 'Proto/' + ROLE_NAME[role]; return libKids.find(c => (c.parent.type === 'COMPONENT_SET' ? c.parent.name === name && c.name === variant : c.name === name + ' / ' + variant));
}
async function makeComponent(n, role, variant) {
  const name = 'Proto/' + ROLE_NAME[role];
  // build the occurrence as a plain node (leaf kinds included), then turn that node into the component
  const tmp = figma.createFrame(); tmp.name = 'tmp'; const plain = await make(n, tmp, false, null, true);
  const comp = figma.createComponentFromNode(plain); lib.appendChild(comp); tmp.remove();
  if (HUG[role] && n.layout) { comp.primaryAxisSizingMode = n.layout.dir === 'V' ? 'AUTO' : 'FIXED'; if (n.layout.dir === 'H') comp.counterAxisSizingMode = 'AUTO'; }
  comp.description = 'sig:' + sig(n);
  // place in the library: existing set for the role → add as a variant; one existing lone component → combine; else lone
  const existing = libKids.filter(c => (c.parent.type === 'COMPONENT_SET' && c.parent.name === name) || c.name.startsWith(name + ' / '));
  if (existing.length && existing[0].parent.type === 'COMPONENT_SET') { comp.name = variant; existing[0].parent.appendChild(comp); }
  else if (existing.length) { const other = existing[0]; const ov = other.name.split(' / ')[1] || 'default'; other.name = ov; comp.name = variant; const set = figma.combineAsVariants([other, comp], lib); set.name = name; set.layoutMode = 'VERTICAL'; set.itemSpacing = 24; set.paddingTop = set.paddingBottom = set.paddingLeft = set.paddingRight = 24; set.primaryAxisSizingMode = 'AUTO'; set.counterAxisSizingMode = 'AUTO'; }
  else { comp.name = name + ' / ' + variant; const bottom = lib.children.reduce((m, c) => Math.max(m, c.y + c.height), 0); comp.x = 0; comp.y = bottom + 60; }
  libKids.push(comp); return comp;
}
async function makeInstance(n, role) {
  const variant = variantOf(n); let comp = await findComp(role, variant);
  if (!comp) { comp = await makeComponent(n, role, variant); LOG.push('component ' + ROLE_NAME[role] + ' ' + variant); }
  else if (comp.description !== 'sig:' + sig(n)) { const tw = texts(n).length, th = comp.findAll(x => x.type === 'TEXT').length; if (tw !== th) { LOG.push('structure differs from component: ' + ROLE_NAME[role] + ' ' + variant + ' on ' + n.name); return null; } LOG.push('note: ' + ROLE_NAME[role] + ' ' + variant + ' built from another markup; same texts, instance used'); }
  const inst = comp.createInstance(); inst.name = (ROLE_NAME[role]) + ' · ' + variant.replace(/state=|, size=\d+/g, '');
  const want = texts(n), have = inst.findAll(x => x.type === 'TEXT');
  if (want.length === have.length) { for (let i = 0; i < want.length; i++) { const w = want[i], h = have[i]; const fn = h.fontName; if (fn !== figma.mixed) await figma.loadFontAsync(fn); else await font(400);
      if (w.ts) { const sid = await textStyle(w.ts); if (h.textStyleId !== sid) { await font(w.ts.weight); try { await h.setTextStyleIdAsync(sid); } catch (e) { h.textStyleId = sid; } } }
      if (h.characters !== w.text) h.characters = w.text || ' ';
      if (w.ts && w.ts.color) { const cur = h.fills; const same = cur !== figma.mixed && cur.length === 1 && cur[0].type === 'SOLID' && Math.abs(cur[0].color.r - rgb(w.ts.color.hex).r) < 0.004 && Math.abs(cur[0].color.g - rgb(w.ts.color.hex).g) < 0.004 && Math.abs(cur[0].color.b - rgb(w.ts.color.hex).b) < 0.004 && Math.abs((cur[0].opacity == null ? 1 : cur[0].opacity) - w.ts.color.a) < 0.01; if (!same) { h.fills = [solid(w.ts.color.hex, w.ts.color.a)]; if (w.ts.color.a === 1) { const pid = await paintStyle(w.ts.color.hex); if (pid) { try { await h.setFillStyleIdAsync(pid); } catch (e) { h.fillStyleId = pid; } } } } } } }
  else LOG.push('text count differs: ' + ROLE_NAME[role] + ' ' + want.length + ' vs ' + have.length + ' on ' + n.name);
  if (HUG[role]) inst.resize(n.w, inst.height); else if (Math.abs(inst.width - n.w) > 0.5 || Math.abs(inst.height - n.h) > 0.5) inst.resize(n.w, n.h);
  return inst;
}
// generic --------------------------------------------------------------------------------------------
async function make(n, parent, pAuto, pLayout, noInst) {
  let node = null;
  if (!noInst && n.role && COMP_ROLES[n.role] && OPTS.components !== false) node = await makeInstance(n, n.role);
  if (!node) {
    if (n.kind === 'asset') node = await makeAsset(n);
    else if (n.kind === 'svg' || (n.kind === 'img' && n.svg)) node = await makeSvg(n);
    else if (n.kind === 'img' && n.png) node = await makePng(n);
    else if (n.kind === 'img') { node = figma.createRectangle(); node.resize(n.w, n.h); node.fills = [solid('#D3D6E3', 1)]; node.name = (n.name || 'img') + ' (missing image)'; }
    else if (n.kind === 'text') node = await makeText(n);
    else if (n.kind === 'input') node = await makeInput(n);
    else if (n.kind === 'select') node = await makeSelect(n);
    else { node = figma.createFrame(); const blank = !n.fills && !n.stroke && !n.shadows && !(n.children && n.children.length); node.name = (blank && n.grow) ? 'spacer (flex)' : (n.name || n.tag || 'frame'); await applyBox(node, n); if (n.layout) applyLayout(node, n.layout); node.resize(n.w, n.h); for (const c of n.children || []) await make(c, node, !!n.layout, n.layout); }
  }
  if (pAuto && !n.abs && n.before) { const sp = figma.createFrame(); sp.name = 'spacer ' + n.before; sp.fills = []; const V = pLayout && pLayout.dir === 'V'; sp.resize(V ? 1 : n.before, V ? n.before : 1); parent.appendChild(sp); }
  let outer = node;
  if (pAuto && !n.abs && (n.crossPad || n.mt) && !n.fill) { // margin wrapper: a transparent frame whose padding is the child's margin
    const V = pLayout && pLayout.dir === 'V'; const wrap = figma.createFrame(); wrap.name = node.name + ' (margin)'; wrap.fills = []; wrap.clipsContent = false; wrap.layoutMode = V ? 'VERTICAL' : 'HORIZONTAL'; wrap.primaryAxisSizingMode = 'AUTO'; wrap.counterAxisSizingMode = 'AUTO';
    if (V) { wrap.paddingTop = n.mt || 0; wrap.paddingLeft = n.crossPad || 0; } else { wrap.paddingLeft = n.mt || 0; wrap.paddingTop = n.crossPad || 0; }
    wrap.appendChild(node); if (n.self === 'STRETCH' || (pLayout && pLayout.items === 'STRETCH' && !n.self)) { wrap.counterAxisSizingMode = 'FIXED'; node.layoutAlign = 'STRETCH'; } outer = wrap; }
  parent.appendChild(outer);
  if (pAuto) {
    if (n.abs) { outer.layoutPositioning = 'ABSOLUTE'; outer.x = n.x; outer.y = n.y;
      // pin to the nearest edges so the child follows when the designer resizes the parent
      const pw = parent.width, ph = parent.height; const h = n.w > pw * 0.8 ? 'STRETCH' : (n.x + n.w / 2 > pw / 2 ? 'MAX' : 'MIN'); const v = n.h > ph * 0.8 ? 'STRETCH' : (n.y + n.h / 2 > ph / 2 ? 'MAX' : 'MIN');
      try { outer.constraints = { horizontal: h, vertical: v }; } catch (e) {} }
    else { if (n.grow) outer.layoutGrow = 1; const stretch = n.self === 'STRETCH' || (pLayout && pLayout.items === 'STRETCH' && !n.self); if (stretch) outer.layoutAlign = 'STRETCH'; else if (n.self === 'CENTER' || n.self === 'MAX') outer.layoutAlign = n.self; }
  } else { outer.x = n.x; outer.y = n.y; if (n.hug && n.kind === 'text') { const k = n.align === 'CENTER' ? 0.5 : n.align === 'RIGHT' ? 1 : 0; outer.x = n.x + (n.w - outer.width) * k; } }
  return outer;
}
// main ---------------------------------------------------------------------------------------------
for (const w of [400, 500, 600, 700]) await font(w);
const pg = await page(OPTS.page);
await findComp('x', 'x'); // loads the library index
const old = pg.children.find(c => c.name === OPTS.name); if (old) old.remove();
const root = figma.createFrame(); root.name = OPTS.name; await applyBox(root, S); root.resize(390, 844); root.clipsContent = true;
for (const c of S.children || []) await make(c, root, false, null);
pg.appendChild(root); root.x = OPTS.x || 0; root.y = OPTS.y || 0;
return JSON.stringify({ ok: true, id: root.id, log: LOG.slice(0, 40), logCount: LOG.length });
