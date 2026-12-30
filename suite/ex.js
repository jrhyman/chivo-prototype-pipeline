// explorer: run steps; on 'C' print only screen + clickables + inputs briefly
const { makeWorld, SRC } = require('./rt.js'); const TOUR = require('fs').readFileSync(SRC + '/Main.dc.html', 'utf8').match(/TOUR_KEY = '([^']*)'/)[1];
exports.start = function (o) { o = o || {}; const W = makeWorld(o.world || (process.env.NODEF ? { defaults: false } : undefined)); if (!o.tour) W.store[TOUR] = '1'; W.mount('Main', o.props || {}); return W; };
exports.go = function (W, steps) {
  for (const s of steps) {
    if (s === 'C') { console.log('[' + W.where() + '] ' + W.clickables().map(v => W.label(v) + (v.attrs.disabled === true ? '(off)' : '')).filter(x => !/^(JUMP|SCREEN NAME|PILLS: ON|DEV|CHANGE LOG(?: •)?|SIZE: .*)$/.test(x)).join(' | ').slice(0, 700)); const i = W.inputs(); if (i.length) console.log('     in: ' + i.map((x, n) => n + ':' + (x.attrs['aria-label'] || x.attrs.placeholder || x.attrs.id || x.attrs.type || '?') + '=' + JSON.stringify(x.attrs.value ?? x.attrs.checked)).join(' | ').slice(0, 500)); }
    else if (s === 'T') console.log('   text: ' + W.pageText().replace(/Day 1234.*?1926/g, '[dob]').slice(0, 900));
    else if (typeof s === 'number') W.advance(s);
    else if (typeof s === 'string') W.click(s);
    else if (typeof s === 'function') s(W);
    else if (s[0] === 't') W.type(s[1], s[2]); else if (s[0] === 'c') W.click(s[1], s[2]); else if (s[0] === 'k') W.key(s[1]);
    if (W.errors.length) { console.log('   ERRORS: ' + W.errors.join('\n')); W.errors = []; }
  }
  return W;
};
exports.run = (steps, o) => { const W = exports.start(o); try { exports.go(W, steps); } catch (e) { console.log('!! ' + e.message.slice(0, 1500)); } return W; };
// press the first available action from prefs until done(W) or stuck; returns trace
exports.until = function (W, done, prefs, max) {
  const trace = [];
  for (let i = 0; i < (max || 40) && !done(W); i++) {
    const a = prefs.find(l => W.has(l) && !W.isDisabled(l));
    if (a) { trace.push(a); W.click(a); } else { trace.push('~'); }
    W.advance(1500);
  }
  if (!done(W)) throw new Error('until: stuck on ' + W.where() + ' after ' + trace.join(' > ') + ' · have: ' + W.clickables().map(W.label).join(' | ').slice(0, 600));
  return trace;
};
// choose the nth real option on every empty select of the screen, and (since build 859) on every empty field that opens a list sheet
exports.fillSelects = function (W, nth) {
  for (let guard = 0; guard < 30; guard++) {
    const sel = W.inputs().find(v => v.tag === 'select' && (v.attrs.value === '' || v.attrs.value == null) && v.attrs.disabled !== true && !v.__tried);
    if (!sel) break;
    const opts = W.all(o => o.tag === 'option' && o.attrs.value !== '' && o.attrs.value != null && o.attrs.disabled !== true, sel.children);
    if (!opts.length) { sel.__tried = true; continue; }
    const idx = W.inputs().indexOf(sel);
    W.type(idx, String(opts[Math.min(nth || 0, opts.length - 1)].attrs.value));
  }
  exports.fillLists(W, nth);
};
// a field that opens a list sheet (data-list-field, with its answer in data-value): open it and tap the nth row
exports.listFields = W => W.clickables().filter(v => v.attrs['data-list-field'] && v.attrs['data-list-field'] !== 'country');
exports.pickList = function (W, id, nth) {
  const f = exports.listFields(W).find(v => v.attrs['data-list-field'] === id);
  if (!f) throw new Error('no list field "' + id + '" on ' + W.where() + ' · have: ' + exports.listFields(W).map(v => v.attrs['data-list-field']).join(' | '));
  W.click(f);
  const rows = W.all(o => o.attrs.role === 'option' && typeof o.attrs.onClick === 'function');
  if (!rows.length) throw new Error('the list of "' + id + '" opened with no rows on ' + W.where());
  W.click(rows[Math.min(nth || 0, rows.length - 1)]);
  return W;
};
exports.fillLists = function (W, nth) {
  for (let guard = 0; guard < 10; guard++) {
    const f = exports.listFields(W).find(v => !v.attrs['data-value']);
    if (!f) break;
    exports.pickList(W, f.attrs['data-list-field'], nth);
  }
};
exports.fillTexts = function (W, val) {
  W.inputs().forEach((v, i) => { if ((v.tag === 'input' || v.tag === 'textarea') && (!v.attrs.type || v.attrs.type === 'text') && (v.attrs.value === '' || v.attrs.value == null) && v.attrs.disabled !== true) W.type(i, val || 'Prueba'); });
};
const P = require('./paths.js');
exports.P = P;
// Register (Personal) from Welcome to the first Source & Use of Funds screen
exports.regToFunds = function (W) { exports.go(W, [...P.toScan, 'Scan Document', 'I Agree', 'Allow']); exports.until(W, w => w.where() !== 'netki', ['Continue', 'Allow']); };
exports.fundsP = function (W) { exports.fillSelects(W, 1); exports.fillTexts(W); exports.go(W, ['For myself', 'Continue', 1500]); };
exports.pepNo = W => exports.go(W, ['No', ['c', 'No', 1], 'Continue', 1500]);
exports.declare = W => exports.go(W, [['t', 0, true], 'Continue', 3000]);
exports.regToOutcome = W => { exports.regToFunds(W); exports.fundsP(W); exports.pepNo(W); exports.declare(W); };
// Auto-pilot: drives any language by structure. Returns the list of screens passed.
const PRIMARY = ['I Agree', 'Acepto', 'Allow', 'Permitir', 'Next', 'Siguiente', 'Continue', 'Continuar', 'Scan Document', 'Escanear documento', 'Not Now', 'Ahora no'];
exports.autopilot = function (W, done, max) {
  const path = [W.where()]; let filled = null;
  for (let i = 0; i < (max || 120) && !done(W); i++) {
    const scr = W.where(); if (path[path.length - 1] !== scr) path.push(scr);
    const labels = W.clickables().map(W.label);
    if (labels.includes('2ABC')) { exports.go(W, [...P.code, 3000]); continue; }
    if (['pinCreate', 'pinNew'].includes(scr)) { exports.go(W, [...P.pin, 2000, ...P.pin, 3000]); continue; }
    if (['pinEnter', 'pinLegacy', 'unlock'].includes(scr)) { exports.go(W, [...P.pin, 3000]); continue; }
    if (scr === 'address' && W.inputs()[0].attrs.value === '') { W.type(0, 'SV-SS'); W.type(1, 'San'); W.advance(300); const o = W.all(v => v.attrs.role === 'option' && typeof v.attrs.onMouseDown === 'function'); W.fire(o[0], 'onMouseDown'); W.type(2, 'Col. Escalón, Calle 3, casa 12'); W.advance(200); }
    const ph = W.inputs().findIndex(v => v.attrs.type === 'tel' && /Phone number|celular|teléfono/i.test(v.attrs['aria-label'] || '') && !v.attrs.value);
    if (ph >= 0) W.type(ph, '70001234');
    const primaryOn = PRIMARY.some(l => W.has(l) && !W.isDisabled(l));
    if (!primaryOn || filled !== scr) {
      W.inputs().forEach((v, n) => { if (v.attrs.type === 'checkbox' && v.attrs.checked !== true && v.attrs.disabled !== true) W.type(n, true); });
      if (filled !== scr) { const f = W.clickables().find(v => /^(FILL|LLENAR):/.test(W.label(v))); if (f && PRIMARY.some(l => W.has(l) && W.isDisabled(l))) W.click(f); filled = scr; }
      if (scr === 'pep') { const no = W.clickables().filter(v => W.label(v) === 'No'); if (no[0]) W.click(no[0]); const no2 = W.clickables().filter(v => W.label(v) === 'No'); if (no2[1]) W.click(no2[1]); }
      if (/^funds/.test(scr)) { exports.fillSelects(W, 1); exports.fillTexts(W); const me = W.clickables().find(v => /^(For myself|Para mí)$/.test(W.label(v))); if (me) W.click(me); }
    }
    const a = PRIMARY.find(l => W.has(l) && !W.isDisabled(l));
    if (a) W.click(a);
    W.advance(1500);
  }
  if (path[path.length - 1] !== W.where()) path.push(W.where());
  if (!done(W)) throw new Error('autopilot stuck on ' + W.where() + ' via ' + path.join('>') + ' · have: ' + W.clickables().map(v => W.label(v) + (v.attrs.disabled === true ? '(off)' : '')).join(' | ').slice(0, 500));
  return path;
};
