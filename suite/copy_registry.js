// Copy registry: every user-facing string of the prototype, keyed, in both languages.
// Usage: CHIVO_SRC=/home/claude/b793/out node copy_registry.js > registry.json
// Sources, per board:
//   1. the STR table (en/es), flattened: "Board.key", "Board.key.sub", "Board.key[3]"
//   2. static text in the template (text nodes without {{…}} that contain a letter), language from the nearest
//      <sc-if value="{{isEn}}"/{{isEs}}"/{{en}}/{{es}}" block, else neutral ("xx"); key "Board.text:<text>"
//      (the Privacy boards are one board per language: PrivacyLogin = en, PrivacyLoginEs = es)
//   3. Main only: the L('en', 'es') pairs of its own screens that are not DEV-note rows, the testing guide,
//      the JUMP menu or the test pills (see MAIN_L_SKIP); key "Main.L:<en>"
// Not copy: DEV notes, the testing guide, the change log, JUMP labels, pill labels and tooltips, aria-labels.
const fs = require('fs'), path = require('path');
const { makeWorld, SRC } = require('./rt.js');
const W = makeWorld();
const boards = fs.readdirSync(SRC).filter(f => f.endsWith('.dc.html')).map(f => f.slice(0, -8)).sort();
const reg = {};
const put = (key, lang, text) => { if (!reg[key]) reg[key] = {}; reg[key][lang] = text; };

function flatten(o, pre, lang, board) {
  for (const k in o) {
    const v = o[k];
    if (typeof v === 'string') put(board + '.' + pre + k, lang, v);
    else if (Array.isArray(v)) v.forEach((x, i) => { if (typeof x === 'string') put(board + '.' + pre + k + '[' + i + ']', lang, x); else if (x && typeof x === 'object') flatten(x, pre + k + '[' + i + '].', lang, board); });
    else if (v && typeof v === 'object') flatten(v, pre + k + '.', lang, board);
  }
}

const LANG_IF = { isEn: 'en', en: 'en', isEs: 'es', es: 'es' };
function staticText(tpl, board, forced) {
  (function walk(n, lang, skip) {
    if (!n) return;
    if (n.type === 'text') {
      const t = n.data.replace(/\s+/g, ' ').trim();
      if (!t || /\{\{/.test(t) || !/[A-Za-zÁÉÍÓÚÑáéíóúñü]/.test(t) || skip) return;
      if (board === 'Main' && /^(DEV|EN|ES)$/.test(t)) return; // prototype chrome: the DEV pill and the language switch
      put(board + '.text:' + t, forced || lang, t);
      return;
    }
    if (n.type !== 'tag') return;
    if (n.name === 'helmet' || n.name === 'style' || n.name === 'script') return;
    let l = lang, sk = skip;
    if (n.name === 'sc-if') { const m = /\{\{\s*(\w+)\s*\}\}/.exec(n.attribs.value || ''); if (m && LANG_IF[m[1]]) l = LANG_IF[m[1]]; }
    // prototype-only controls: test pills and their tooltips, the JUMP/DEV/CHANGE LOG chrome
    const a = n.attribs || {};
    if (a['data-tip'] !== undefined || /^(Demo|Prototype only|Test pills)/.test(a['aria-label'] || '')) sk = true;
    (n.children || []).forEach(c => walk(c, l, sk));
  })(tpl, forced || 'xx', false);
}

// Main: bilingual L() pairs that are screen copy. Everything in a DEV row ({ k: L(…), v: L(…) }), the guide, the
// JUMP menu and the pills is skipped by the key the pair is bound to.
// footerLine (build 872): Welcome's footer line, whose word for build follows the language.
const MAIN_L_KEEP = /^(du\w+|footerLine)$/;
function mainL(code) {
  const pat = /(\w+):\s*(?:[^,;{}]*\?\s*)?L\('((?:[^'\\]|\\.)*)',\s*'((?:[^'\\]|\\.)*)'\)/g;
  let m;
  while ((m = pat.exec(code))) {
    const key = m[1]; if (!MAIN_L_KEEP.test(key)) continue;
    const en = m[2].replace(/\\'/g, "'"), es = m[3].replace(/\\'/g, "'");
    put('Main.L:' + key + ':' + en, 'en', en); put('Main.L:' + key + ':' + en, 'es', es);
  }
  // pcFailBody (build 866): the texts of the could-not-verify screen of Reset Your PIN and Change Number. One expression holds
  // several L() pairs, and every pair on that line is copy. Until 866 they were written inline, where no list saw them.
  for (const line of code.split('\n')) {
    const k = /^\s*(pcFailBody):/.exec(line); if (!k) continue;
    const pp = /L\('((?:[^'\\]|\\.)*)',\s*'((?:[^'\\]|\\.)*)'\)/g; let q;
    while ((q = pp.exec(line))) { const en = q[1].replace(/\\'/g, "'"), es = q[2].replace(/\\'/g, "'"); put('Main.L:' + k[1] + ':' + en, 'en', en); put('Main.L:' + k[1] + ':' + en, 'es', es); }
  }
  // account labels: L('your Personal account', 'tu cuenta Personal') and the Business one, bound inside a function
  for (const pair of [['your Personal account', 'tu cuenta Personal'], ['your Business account', 'tu cuenta de Negocio']]) {
    if (code.indexOf("L('" + pair[0] + "', '" + pair[1] + "')") >= 0) { put('Main.L:acct:' + pair[0], 'en', pair[0]); put('Main.L:acct:' + pair[0], 'es', pair[1]); }
  }
}

for (const b of boards) {
  const B = W.board(b);
  if (B.STR) { if (B.STR.en) flatten(B.STR.en, '', 'en', b); if (B.STR.es) flatten(B.STR.es, '', 'es', b); }
  const forced = /^Privacy\w+Es$/.test(b) ? 'es' : (/^Privacy/.test(b) ? 'en' : null);
  staticText(B.tpl, b, forced);
  if (b === 'Main') {
    const html = fs.readFileSync(path.join(SRC, b + '.dc.html'), 'utf8');
    const m = /<script type="text\/x-dc"[^>]*>([\s\S]*?)<\/script>/.exec(html);
    if (m) mainL(m[1]);
  }
}
const out = {}; Object.keys(reg).sort().forEach(k => { out[k] = reg[k]; });
process.stdout.write(JSON.stringify(out, null, 1) + '\n');
