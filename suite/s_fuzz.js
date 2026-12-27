// Part D: random walks. Random start (Welcome or a JUMP row), random language, random clicks, typing and waits.
const ex = require('./ex.js');
const RUNS = +process.argv[2] || 300, STEPS = +process.argv[3] || 80;
let seed = +process.env.SEED || 20261207; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; const pick = a => a[Math.floor(rnd() * a.length)];
const BAD = /\bundefined\b|\bNaN\b|\[object Object\]|\{\{|\}\}/; const FRAME = /^(JUMP|IR A|SCREEN NAME|PANTALLA|PILLS: ON|PÍLDORAS: SÍ|DEV|CHANGE LOG(?: •)?|CAMBIOS(?: •)?|COPIED|COPIADO)$/;
const fails = {}; let actions = 0, screens = new Set(), deadEnds = {};
const note = (k, trail) => { if (!fails[k]) fails[k] = { n: 0, trail }; fails[k].n++; };
const vals = ['70001234', '7', '', '11111111-1', 'a@b.co', 'no-es-correo', 'María', '123456', '000000', true, false, 'sv', 'otro'];
for (let r = 0; r < RUNS; r++) {
  const W = ex.start(); const trail = []; const es = rnd() < 0.4;
  try {
    if (es) { W.click('ES'); trail.push('ES'); }
    if (rnd() < 0.8) { W.click(es ? 'IR A' : 'JUMP'); const rows = W.clickables().filter(v => /^(W|[RLAPC]\d+) [·↳]/.test(W.label(v))); const row = pick(rows); trail.push(W.label(row).slice(0, 30)); W.click(row); }
    for (let s = 0; s < STEPS; s++) {
      const x = rnd(); actions++;
      if (x < 0.12) { const ms = pick([200, 1500, 4000, 31000]); W.advance(ms); trail.push('wait' + ms); }
      else if (x < 0.27 && W.inputs().length) { const ins = W.inputs().filter(i => i.attrs.disabled !== true); if (ins.length) { const i = pick(ins); let v = pick(vals); if (i.tag === 'select') { const o = W.all(o => o.tag === 'option', i.children); if (o.length) v = pick(o).attrs.value; } if (i.attrs.type === 'checkbox' || i.attrs.type === 'radio') v = true; else if (typeof v !== 'string') v = String(v === true ? 'x' : ''); trail.push('type[' + (i.attrs['aria-label'] || i.attrs.id || '?') + ']=' + v); W.type(W.inputs().indexOf(i), v); } }
      else { const c = W.clickables().filter(v => v.attrs.disabled !== true && !/^(ES|EN)$/.test(W.label(v)) && !(v.tag === 'a')); if (!c.length) { note('no clickable at all on ' + W.where(), trail.slice(-12).join(' > ')); break; } const frame = c.filter(v => FRAME.test(W.label(v)) || W.label(v) === '×'); const body = c.filter(v => !frame.includes(v)); const v = (body.length && rnd() < 0.93) ? pick(body) : pick(c); trail.push(W.label(v).slice(0, 28)); W.click(v); }
      screens.add(W.where());
      if (W.errors.length) { W.errors.forEach(e => note('error: ' + e.replace(/\s+/g, ' ').slice(0, 260), trail.slice(-14).join(' > '))); W.errors = []; }
      if (W.missing.size) { note('no value for ' + [...W.missing].join(', '), trail.slice(-14).join(' > ')); W.missing.clear(); }
      const t = W.pageText(); if (BAD.test(t)) note('bad token “' + BAD.exec(t)[0] + '” on ' + W.where() + ': …' + t.slice(Math.max(0, BAD.exec(t).index - 50), BAD.exec(t).index + 30), trail.slice(-14).join(' > '));
      if (t.length < (W.root.state.pillsOff ? 20 : 60)) note('near-empty screen on ' + W.where(), trail.slice(-14).join(' > '));
      const st = W.root.state; if (!st.jumpOpen && !st.devOpen && !st.logOpen) { const body = W.clickables().filter(v => v.attrs.disabled !== true && !FRAME.test(W.label(v)) && W.label(v) !== '×'); if (!body.length) { W.advance(8000); const b2 = W.clickables().filter(v => v.attrs.disabled !== true && !FRAME.test(W.label(v))); if (!b2.length) { deadEnds[W.where()] = (deadEnds[W.where()] || 0) + 1; note('dead end: nothing to press on ' + W.where() + ' even after 8 s: ' + W.pageText().slice(0, 120), trail.slice(-14).join(' > ')); break; } } }
    }
  } catch (e) { note('harness stop: ' + e.message.slice(0, 200), trail.slice(-14).join(' > ')); }
}
const ks = Object.keys(fails);
console.log('FUZZ: ' + RUNS + ' runs, ' + actions + ' actions, ' + screens.size + ' distinct screens reached, ' + ks.length + ' distinct problems');
ks.sort((a, b) => fails[b].n - fails[a].n).slice(0, 30).forEach(k => console.log(' ✗ ×' + fails[k].n + ' ' + k + '\n      via: ' + fails[k].trail.slice(0, 600)));
console.log('screens: ' + [...screens].sort().join(' '));
