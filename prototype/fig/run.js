// Prints the use_figma code for one screen: loader + scene. Usage: node fig/run.js fig/scenes/R4_en.json "Proto/Screens EN" "R4 · ID details (Personal)" 0 0 [nocomponents]
const fs = require('fs'); const [file, page, name, x, y, flag] = process.argv.slice(2);
const S = JSON.parse(fs.readFileSync(file, 'utf8'));
// compact: drop meta, round numbers
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const compact = (n) => {
  for (const k of ['x', 'y', 'w', 'h']) if (typeof n[k] === 'number') n[k] = Math.round(n[k] * 100) / 100;
  const slim = (ts) => { if (!ts) return ts; const o = Object.assign({}, ts); delete o.family; if (!o.italic) delete o.italic; if (o.transform === 'none') delete o.transform; if (o.deco === 'NONE') delete o.deco; if (!o.ls) delete o.ls; return o; };
  if (n.text) n.text = slim(n.text);
  if (n.runs) n.runs = n.runs.map(r => { const st = slim(r.st); return same(st, n.text) ? { text: r.text } : { text: r.text, st }; });
  for (const k of ['padL', 'padR', 'padT', 'padB']) if (!n[k]) delete n[k];
  if (n.hjust == null) delete n.hjust; if (n.valign === 'MIN') delete n.valign; if (!n.clip) delete n.clip; if (n.tag === 'div' && n.name === 'div') delete n.name;
  if (n.layout && !n.layout.wrap) delete n.layout.wrap; if (n.checked === false) delete n.checked; if (n.disabled === false) delete n.disabled; if (n.focused === false) delete n.focused; if (n.empty === false) delete n.empty;
  if (n.children && !n.children.length && n.kind === 'frame') delete n.children;
  (n.children || []).forEach(compact);
}; compact(S); delete S.meta;
const opts = { page, name, x: +x || 0, y: +y || 0, components: flag !== 'nocomponents' };
const code = `const S=${JSON.stringify(S)};\nconst OPTS=${JSON.stringify(opts)};\nconst sys=figma.root.children.find(p=>p.name==='Proto/_system (do not edit)'); await sys.loadAsync(); const src=sys.findOne(n=>n.name==='__builder__').characters;\nconst AF=Object.getPrototypeOf(async function(){}).constructor; const build=new AF('figma','S','OPTS',src); return await build(figma,S,OPTS);`;
const out = file.replace('.json', '.code.js'); fs.writeFileSync(out, code); console.log(out, 'bytes', code.length);
