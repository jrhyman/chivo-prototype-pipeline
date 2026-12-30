// What each JUMP row shows as it opens, in both languages: { "R6": { "en": ["Create Your PIN", …], "es": […] }, … }
// For the copy review sheet (prototype/copy/sheet_tab.py): a text that is in this list is in view when its row opens.
// Usage: node opening_texts.js > <opening.json>   (CHIVO_SRC=<folder> for another build)
const ex = require('./ex.js');
const texts = W => { const a = []; (function walk(l) { for (const v of l) { if (v.text != null) { const t = v.text.replace(/\s+/g, ' ').trim(); if (t) a.push(t); } else if (v.tag !== 'option') walk(v.children || []); } })(W.tree); return a; };
const rowRe = /^(W|[RLAPC]\d+) [·↳] ?/;
const out = {}; const order = [];
for (const lang of ['en', 'es']) {
  const Wm = ex.start(); if (lang === 'es') Wm.click('ES'); const J = lang === 'es' ? 'IR A' : 'JUMP'; ex.go(Wm, [J]);
  const labels = Wm.clickables().map(Wm.label).filter(l => rowRe.test(l));
  labels.forEach(label => {
    const code = rowRe.exec(label)[1]; const W = ex.start();
    if (lang === 'es') W.click('ES'); W.click(J); W.click(label); W.advance(200);
    if (!out[code]) { out[code] = { label: label.replace(rowRe, '').replace(/ · (NEW|NUEVO)$/, '') }; order.push(code); }
    out[code][lang] = texts(W);
  });
}
console.log(JSON.stringify({ order, rows: out }));
