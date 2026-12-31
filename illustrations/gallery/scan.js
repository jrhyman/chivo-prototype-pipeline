// Walks every JUMP row, waits, and every value of the test pills, and reports which drawing (data-illus) is on screen where.
// node scan.js <boards> <suite folder>, for example: node scan.js /home/claude/chivo-prototype-pipeline/prototype/out /home/claude/chivo-prototype-pipeline/suite
// It does not reach every state: Identity Check Unavailable (R11 to R13, after SDK: OK) is not in its output, and make.py lists it by hand.
process.env.CHIVO_SRC = process.argv[2]; const ex = require(process.argv[3] + '/ex.js');
const open = id => { const w = ex.start(); if (id === 'W') return w; w.click('JUMP'); const r = w.clickables().map(w.label).find(x => x.split(' ')[0] === id); w.click(r); w.advance(800); return w; };
const ill = w => { const o = []; (function f(l) { for (const v of l) { if (v.text != null) continue; if ((v.attrs || {})['data-illus']) o.push(v.attrs['data-illus']); f(v.children || []); } })(w.tree); return o.join('+'); };
const h1 = w => { const o = []; const t = v => v.text != null ? v.text : (v.children || []).map(t).join(''); (function f(l) { for (const v of l) { if (v.text != null) continue; if (/^h[12]$/.test(v.tag)) o.push(t(v).trim()); f(v.children || []); } })(w.tree); return o.join(' / '); };
const ids = ['W']; const w0 = ex.start(); w0.click('JUMP'); for (const l of w0.clickables().map(w0.label)) { const m = l.match(/^([A-Z]\d+)\s/); if (m) ids.push(m[1]); }
const found = {};
for (const id of ids) { let w = open(id); const seen = new Set(); const rep = k => { const i = ill(w); if (!i) return; const s = i + ' | ' + h1(w); (found[i] = found[i] || new Set()).add(id); if (!seen.has(s)) { seen.add(s); console.log(id.padEnd(4), i.padEnd(24), h1(w).slice(0, 70), k ? '  <' + k + '>' : ''); } };
  rep(''); if (/^(R14|R15)$/.test(id)) { try { w.click('Not Now'); w.advance(500); } catch (e) {} } w.advance(9000); rep('wait');
  const pills = w.clickables().map(w.label).filter(l => /^[A-ZÁÉÍÓÚ’' ]+: /.test(l)).map(l => l.split(':')[0]).filter(p => !/^(PILLS|SPLASH|SIZE|BACK)$/.test(p));
  for (const pill of pills) { for (let i = 0; i < 6; i++) { const l = w.clickables().map(w.label).find(l => l.startsWith(pill + ':')); if (!l) break; try { w.click(l); } catch (e) { break; } w.advance(9000); const n = w.clickables().map(w.label).find(l => l.startsWith(pill + ':')); rep(n); } } }
console.log('\nBY DRAWING'); for (const k of Object.keys(found).sort()) console.log(' ', k.padEnd(24), [...found[k]].join(' '));
