// Part A: every board on its own, both languages, every enum prop value.
const fs = require('fs'); const { makeWorld, SRC } = require('./rt.js');
const names = fs.readdirSync(SRC).filter(f => f.endsWith('.dc.html')).map(f => f.replace('.dc.html', ''));
const out = { checks: 0, fails: [] }; const ok = (c, msg) => { out.checks++; if (!c) out.fails.push(msg); };
const BAD = /\bundefined\b|\bNaN\b|\[object Object\]|\{\{|\}\}/;
const keysDeep = (o, pre) => Object.keys(o || {}).reduce((a, k) => a.concat(o[k] && typeof o[k] === 'object' && !Array.isArray(o[k]) ? keysDeep(o[k], pre + k + '.') : [pre + k]), []);
let variants = 0;
for (const name of names) {
  const probe = makeWorld().board(name);
  // STR parity
  if (probe.STR && probe.STR.en && probe.STR.es) {
    const en = keysDeep(probe.STR.en, ''), es = keysDeep(probe.STR.es, '');
    ok(en.filter(k => !es.includes(k)).length === 0, name + ': STR keys missing in es: ' + en.filter(k => !es.includes(k)).join(', '));
    ok(es.filter(k => !en.includes(k)).length === 0, name + ': STR keys missing in en: ' + es.filter(k => !en.includes(k)).join(', '));
    for (const k of en) { const get = (o) => k.split('.').reduce((x, p) => x == null ? x : x[p], o); const a = get(probe.STR.en), b = get(probe.STR.es); ok(!(typeof a === 'string' && a.trim() === '') === !(typeof b === 'string' && b.trim() === ''), name + ': STR ' + k + ' empty in one language only'); }
  }
  const enums = Object.keys(probe.propDefs).filter(k => probe.propDefs[k] && Array.isArray(probe.propDefs[k].options) && k !== 'lang' && k !== 'navy');
  const sets = [{}]; enums.forEach(k => probe.propDefs[k].options.forEach(v => sets.push({ [k]: v })));
  for (const defaults of [true, false]) for (const lang of ['en', 'es']) for (const set of sets) {
    variants++;
    const W = makeWorld({ defaults }); let rows = null; const tag = name + ' [' + lang + (defaults ? '' : ', no defaults') + ' ' + JSON.stringify(set) + ']';
    try { W.mount(name, Object.assign({ lang, report: r => { rows = r; } }, set)); W.advance(4000); } catch (e) { ok(false, tag + ': mount threw ' + e.message); continue; }
    ok(W.errors.length === 0, tag + ': ' + W.errors.join(' ; ').slice(0, 300));
    ok(W.missing.size === 0, tag + ': template names with no value: ' + [...W.missing].join(', ').slice(0, 300));
    const text = W.pageText(); ok(!BAD.test(text), tag + ': bad token in screen text: ' + (BAD.exec(text) || [''])[0] + ' …' + text.slice(Math.max(0, (BAD.exec(text) || { index: 0 }).index - 60), (BAD.exec(text) || { index: 0 }).index + 40));
    ok(text.length > 20, tag + ': screen is empty');
    if (name !== 'Main' && !/^Privacy|^AbroadWeb/.test(name)) {
      ok(Array.isArray(rows) && rows.length >= 2, tag + ': no DEV rows');
      (rows || []).forEach((r, i) => { ok(r && typeof r.k === 'string' && r.k.trim() && typeof r.v === 'string' && r.v.trim(), tag + ': DEV row ' + i + ' empty'); ok(!BAD.test(r.k + ' ' + r.v), tag + ': DEV row "' + r.k + '" has bad token: ' + (BAD.exec(r.k + ' ' + r.v) || [''])[0]); ok(!/\n\s*\n|^\s*\n|\n\s*$/.test(r.v), tag + ': DEV row "' + r.k + '" has a blank line'); });
      const ks = (rows || []).map(r => r.k); const dup = ks.filter((k, i) => ks.indexOf(k) !== i); ok(dup.length === 0, tag + ': duplicate DEV row names: ' + [...new Set(dup)].join(', '));
    }
    // every clickable has a label; every button has a handler
    W.all(v => v.tag === 'button').forEach(b => { ok(typeof b.attrs.onClick === 'function' || b.attrs.disabled === true || b.attrs.type === 'submit', tag + ': button "' + W.label(b) + '" has no handler'); ok(W.label(b) !== '<button>', tag + ': a button has no text or aria-label'); });
    W.inputs().forEach(i => ok(i.attrs['aria-label'] || i.attrs.id || i.attrs.placeholder || i.attrs['aria-labelledby'] || i.attrs.name, tag + ': an input has no label'));
  }
}
const uniq = [...new Set(out.fails)];
console.log('STATIC: ' + names.length + ' boards, ' + variants + ' variants, ' + out.checks + ' checks, ' + uniq.length + ' distinct failures');
const agg = {}; uniq.forEach(f => { const k = f.replace(/ \[[^\]]*\]( \{[^}]*\}\])?/, ''); const kk = f.replace(/^(\w+) \[.*?\]: /, '$1: '); agg[kk] = (agg[kk] || 0) + 1; }); Object.keys(agg).forEach(k => console.log(' ✗ (' + agg[k] + ' variants) ' + k.slice(0, 500)));
