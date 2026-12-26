// Which board each JUMP row shows, in both languages: { "Phone": ["R2", "L2", ...], "Main": ["W"], ... }
// Usage: CHIVO_SRC=/home/claude/b793/out node jump_boards.js > jump_boards.json
// The row numbers are the JUMP menu's own (JNUM), so the panel can resolve them at runtime.
const ex = require('./ex.js');
const out = {};
const add = (b, n) => { if (!out[b]) out[b] = []; if (out[b].indexOf(n) < 0) out[b].push(n); };
for (const es of [false, true]) {
  const W = ex.start(); if (es) W.click('ES');
  W.click(es ? 'IR A' : 'JUMP'); W.advance(200);
  const rows = W.clickables().map(W.label).filter(l => /^[A-Z]\d*\s[·↳]\s/.test(l));
  for (const row of rows) {
    const W2 = ex.start(); if (es) W2.click('ES');
    W2.click(es ? 'IR A' : 'JUMP'); W2.advance(200); W2.click(row); W2.advance(500);
    let b = null; (function w(l) { for (const v of l) { if (v.text != null) continue; if (v.tag === 'dc-import' && !b) b = v.attrs.name; w(v.children || []); } })(W2.tree);
    add(b || 'Main', row.split(' ')[0]);
  }
}
const sorted = {}; Object.keys(out).sort().forEach(k => { sorted[k] = out[k]; });
process.stdout.write(JSON.stringify(sorted, null, 1) + '\n');
