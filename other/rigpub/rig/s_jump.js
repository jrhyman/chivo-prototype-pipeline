// Part B: every JUMP row in both languages, with its DEV notes, plus an English-left-in-Spanish scan.
const ex = require('./ex.js'); const fs = require('fs');
const code = fs.readFileSync((process.env.CHIVO_SRC || __dirname + '/src') + '/Main.dc.html', 'utf8');
const JUMPS = new Function(code.slice(code.indexOf('var JUMPS = {'), code.indexOf('var JUMPS_ES')) + '; return JUMPS;')();
const out = { checks: 0, fails: [] }; const ok = (c, msg) => { out.checks++; if (!c) out.fails.push(msg); return c; };
const BAD = /\bundefined\b|\bNaN\b|\[object Object\]|\{\{|\}\}/;
const texts = W => { const a = []; (function walk(l) { for (const v of l) { if (v.text != null) { const t = v.text.replace(/\s+/g, ' ').trim(); if (t) a.push(t); } else if (v.tag !== 'option') walk(v.children || []); } })(W.tree); return a; };
const rowRe = /^(W|[RLAPC]\d+) [·↳] ?/;
const W0 = ex.start(); ex.go(W0, ['JUMP']);
const rows = W0.clickables().map(W0.label).filter(l => rowRe.test(l));
ok(rows.length === Object.keys(JUMPS).length, 'JUMP menu shows ' + rows.length + ' rows but JUMPS has ' + Object.keys(JUMPS).length);
const per = {}; const leftovers = {};
for (const lang of ['en', 'es']) {
  const Wm = ex.start(); if (lang === 'es') Wm.click('ES'); const J = lang === 'es' ? 'IR A' : 'JUMP'; ex.go(Wm, [J]);
  const labels = Wm.clickables().map(Wm.label).filter(l => rowRe.test(l));
  ok(labels.length === rows.length, lang + ': JUMP menu has ' + labels.length + ' rows');
  labels.forEach((label, i) => {
    const tag = lang + ' ' + rows[i].replace(/ · NEW$/, '');
    const W = ex.start(); try {
      if (lang === 'es') W.click('ES'); W.click(J); W.click(label); W.advance(200);
      const clean = rows[i].replace(rowRe, '').replace(/ · NEW$/, ''); const key = Object.keys(JUMPS).filter(k => JUMPS[k].row === clean);
      ok(key.length >= 1, tag + ': row not found in JUMPS');
      ok(key.some(k => JUMPS[k].st.screen === W.where()), tag + ': landed on ' + W.where() + ', expected ' + key.map(k => JUMPS[k].st.screen).join('/'));
      ok(!W.root.state.jumpOpen, tag + ': menu still open');
      ok(W.errors.length === 0, tag + ': ' + W.errors.join(' ; ').slice(0, 300)); ok(W.missing.size === 0, tag + ': no value for ' + [...W.missing].join(', '));
      const t = W.pageText(); ok(!BAD.test(t), tag + ': bad token on screen: ' + (BAD.exec(t) || [])[0]);
      W.click('DEV'); const dr = W.root.__vals.devRows || [];
      ok(dr.length >= 3, tag + ': DEV panel has ' + dr.length + ' rows');
      const ks = dr.map(r => r.k); const dup = [...new Set(ks.filter((k, j) => ks.indexOf(k) !== j))]; ok(dup.length === 0, tag + ': DEV rows share a name: ' + dup.join(', '));
      dr.forEach(r => ok(!BAD.test(JSON.stringify(r)), tag + ': DEV row ' + r.k + ' has a bad token'));
      ok(W.errors.length === 0, tag + ' DEV: ' + W.errors.join(' ; ').slice(0, 300));
      W.click('×');
      per[i] = per[i] || {}; per[i][lang] = { texts: texts(W), dev: dr.map(r => (r.k + ': ' + (r.v || r.text || ''))) };
      // NEW tag clears once seen
      W.click(J); const again = W.clickables().map(W.label).filter(l => rowRe.test(l))[i]; ok(!/· (NEW|NUEVO)$/.test(again), tag + ': NEW tag did not clear after viewing');
    } catch (e) { ok(false, tag + ': ' + e.message.slice(0, 300)); }
  });
}
// Spanish scan: strings that are identical in both languages and look like English prose
const ENG = /\b(the|and|your|you|with|this|that|for|not|are|is|to|of|will|can|have|from|please|enter|account)\b/i;
Object.keys(per).forEach(i => { const p = per[i]; if (!p.en || !p.es) return; const en = new Set(p.en.texts); p.es.texts.forEach(t => { if (en.has(t) && ENG.test(t) && t.split(' ').length >= 3) (leftovers[t] = leftovers[t] || []).push(rows[i].split(' ')[0]); }); const ed = new Set(p.en.dev); p.es.dev.forEach(t => { if (ed.has(t) && ENG.test(t) && t.split(' ').length >= 4) (leftovers['DEV ' + t.slice(0, 160)] = leftovers['DEV ' + t.slice(0, 160)] || []).push(rows[i].split(' ')[0]); }); });
const uniq = [...new Set(out.fails)];
console.log('JUMP: ' + rows.length + ' rows × 2 languages, ' + out.checks + ' checks, ' + uniq.length + ' failures');
uniq.forEach(f => console.log(' ✗ ' + f.slice(0, 400)));
const shared = new Set(); Object.keys(per).forEach(i => { const p = per[i]; if (!p.en || !p.es) return; const en = new Set(p.en.texts); p.es.texts.forEach(t => { if (en.has(t) && /[A-Za-z]{3}/.test(t)) shared.add(t); }); }); console.log('strings identical in both languages (' + shared.size + '): ' + [...shared].join(' | ').slice(0, 1500)); const lk = Object.keys(leftovers); console.log('English left on Spanish screens: ' + lk.length); lk.slice(0, 40).forEach(k => console.log('   · [' + [...new Set(leftovers[k])].slice(0, 6).join(',') + '] ' + k.slice(0, 200)));
