// Mini stand-in for the canvas runtime: enough to mount the boards, render their templates to a virtual tree,
// click and type, and run timers. NOT the real viewer: no layout, no CSS, no real DOM.
const fs = require('fs'), path = require('path');
const { parseDocument } = require('htmlparser2');
// The boards under test. Default: what build.py just wrote (../prototype/out). CHIVO_SRC=<folder> tests another folder.
// This is the only place the default is set; ex.js, the suites and copy_registry.js take SRC from here.
const SRC = process.env.CHIVO_SRC || path.join(__dirname, '..', 'prototype', 'out');
// A test suite (s_*.js) says which build it is testing. On stderr, so the suites' stdout is unchanged.
if (require.main && /[\\/]s_\w+\.js$/.test(require.main.filename)) {
  let line = 'unknown build';
  try { line = (/var BUILD_LINE = '([^']*)'/.exec(fs.readFileSync(path.join(SRC, 'Main.dc.html'), 'utf8')) || [])[1] || line; } catch (e) {}
  process.stderr.write('rig: testing ' + line + ' (' + path.resolve(SRC) + ')\n');
}

function makeWorld(opts) {
  opts = opts || {};
  const W = { timers: [], now: 0, tid: 1, errors: [], missing: new Set(), store: {}, listeners: [], clipboard: null, instances: new Set(), pending: [], renders: 0 };
  const setTimeoutF = (fn, ms) => { const id = W.tid++; W.timers.push({ id, at: W.now + (ms || 0), fn }); return id; };
  const setIntervalF = (fn, ms) => { const id = W.tid++; W.timers.push({ id, at: W.now + (ms || 0), fn, every: ms || 1 }); return id; };
  const clearF = id => { W.timers = W.timers.filter(t => t.id !== id); };
  const elStub = () => ({ focus() {}, blur() {}, select() {}, scrollIntoView() {}, style: { setProperty() {} }, setAttribute() {}, appendChild() {}, removeChild() {}, value: '', scrollTop: 0, querySelectorAll: () => [], closest: () => null, offsetWidth: 0 });
  const document = { addEventListener: (t, f) => W.listeners.push({ on: 'document', t, f }), removeEventListener: (t, f) => { W.listeners = W.listeners.filter(l => l.f !== f); }, getElementById: () => null, querySelector: () => null, querySelectorAll: () => [], documentElement: elStub(), body: elStub(), createElement: elStub, execCommand: () => true, activeElement: null };
  const localStorage = { getItem: k => (k in W.store ? W.store[k] : null), setItem: (k, v) => { W.store[k] = String(v); }, removeItem: k => { delete W.store[k]; } };
  const window = { addEventListener: (t, f) => W.listeners.push({ on: 'window', t, f }), removeEventListener: (t, f) => { W.listeners = W.listeners.filter(l => l.f !== f); }, localStorage, document, innerWidth: 1280, innerHeight: 800, setTimeout: setTimeoutF, clearTimeout: clearF, matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }) };
  const navigator = { clipboard: { writeText: t => { W.clipboard = t; return Promise.resolve(); } }, userAgent: 'node' };

  class DCLogic {
    constructor(props) { this.props = props || {}; this.state = {}; }
    setState(p, cb) { W.pending.push({ inst: this, p, cb }); if (!W.inEvent) W.flush(); }
    forceUpdate() { W.pending.push({ inst: this, p: {} }); if (!W.inEvent) W.flush(); }
  }

  const cache = {};
  function board(name) {
    if (cache[name]) return cache[name];
    const html = fs.readFileSync(path.join(SRC, name + '.dc.html'), 'utf8');
    const doc = parseDocument(html, { lowerCaseAttributeNames: false, lowerCaseTags: true, recognizeSelfClosing: false, decodeEntities: true });
    let xdc = null, script = null;
    (function walk(n) { if (n.type === 'tag' && n.name === 'x-dc' && !xdc) xdc = n; if (n.type === 'script' && n.attribs && n.attribs.type === 'text/x-dc') script = n; (n.children || []).forEach(walk); })(doc);
    const code = script.children.map(c => c.data).join('');
    const defaults = {};
    try { const dp = JSON.parse(script.attribs['data-props'] || '{}'); for (const k in dp) if (dp[k] && 'default' in dp[k]) defaults[k] = dp[k].default; } catch (e) { W.errors.push(name + ': data-props JSON: ' + e.message); }
    const Component = new Function('DCLogic', 'window', 'document', 'navigator', 'localStorage', 'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', code + '\nreturn { Component: Component, STR: (typeof STR !== "undefined" ? STR : null) };')(DCLogic, window, document, navigator, localStorage, setTimeoutF, clearF, setIntervalF, clearF);
    let propDefs = {}; try { propDefs = JSON.parse(script.attribs['data-props'] || '{}'); } catch (e) {}
    return (cache[name] = { name, tpl: xdc, Component: Component.Component, STR: Component.STR, defaults, propDefs });
  }

  function lookup(expr, scope, vals, where) {
    const parts = expr.trim().split('.');
    if (expr.trim() === 'false') return false; if (expr.trim() === 'true') return true;
    let v, root = parts[0];
    if (scope && root in scope) v = scope[root]; else if (vals && root in vals) v = vals[root]; else { W.missing.add(where + ': {{' + expr.trim() + '}}'); return undefined; }
    for (let i = 1; i < parts.length; i++) { if (v == null) return undefined; v = v[parts[i]]; }
    return v;
  }
  const HOLE = /\{\{([^}]*)\}\}/g;
  function interp(str, scope, vals, where) {
    const m = /^\s*\{\{([^}]*)\}\}\s*$/.exec(str);
    if (m) return lookup(m[1], scope, vals, where);
    return str.replace(HOLE, (_, e) => { const v = lookup(e, scope, vals, where); return v == null || v === false ? '' : String(v); });
  }

  function renderInst(inst, slot) {
    const b = inst.__board; let vals;
    W.renders++;
    try { vals = inst.renderVals ? inst.renderVals() : {}; } catch (e) { W.errors.push(b.name + ' renderVals: ' + (e.stack || e).toString().split('\n').slice(0, 3).join(' | ')); vals = {}; }
    inst.__vals = vals;
    const used = new Set(), kids = inst.__kids || (inst.__kids = {});
    function node(n, scope, key) {
      if (n.type === 'text') { const t = interp(n.data, scope, vals, b.name); return t === '' ? [] : [{ text: String(t == null || t === false ? '' : t) }]; }
      if (n.type === 'comment' || n.type === 'script' || n.type === 'style' || n.type === 'directive') return [];
      if (n.type !== 'tag') return [];
      if (n.name === 'link' || n.name === 'helmet' || n.name === 'meta') return [];
      if (n.name === 'sc-if') { return lookup(/\{\{([^}]*)\}\}/.exec(n.attribs.value || '{{false}}')[1], scope, vals, b.name) ? kidsOf(n, scope, key) : []; }
      if (n.name === 'sc-for') {
        const list = lookup(/\{\{([^}]*)\}\}/.exec(n.attribs.list)[1], scope, vals, b.name) || [];
        if (!Array.isArray(list)) { W.errors.push(b.name + ': sc-for list is not an array: ' + n.attribs.list); return []; }
        let out = []; list.forEach((it, i) => { const sc = Object.assign({}, scope); sc[n.attribs.as || 'item'] = it; sc.index = i; out = out.concat(kidsOf(n, sc, key + '#' + i)); }); return out;
      }
      const attrs = {};
      for (const a in n.attribs) attrs[a] = interp(n.attribs[a], scope, vals, b.name);
      if (n.name === 'dc-import') {
        const cb = board(attrs.name), props = Object.assign({}, opts.defaults === false ? {} : cb.defaults);
        for (const a in attrs) if (a !== 'name' && a.indexOf('hint-') !== 0 && attrs[a] !== undefined) props[a] = attrs[a];
        let child = kids[key];
        used.add(key);
        if (!child || child.__board !== cb) {
          if (child) unmount(child);
          child = new cb.Component(props); child.props = props; child.__board = cb; kids[key] = child; W.instances.add(child);
          const v = renderInst(child); child.__new = true;
          return [{ tag: 'dc-import', attrs: { name: attrs.name }, children: v, inst: child }];
        }
        child.__prevProps = child.props; child.props = props;
        return [{ tag: 'dc-import', attrs: { name: attrs.name }, children: renderInst(child), inst: child }];
      }
      return [{ tag: n.name, attrs, children: kidsOf(n, scope, key) }];
    }
    function kidsOf(n, scope, key) { let out = []; (n.children || []).forEach((c, i) => { out = out.concat(node(c, scope, key + '/' + i)); }); return out; }
    const tree = kidsOf(b.tpl, {}, '');
    for (const k in kids) if (!used.has(k)) { unmount(kids[k]); delete kids[k]; }
    inst.__tree = tree;
    W.after.push(inst);
    return tree;
  }
  function unmount(inst) { for (const k in (inst.__kids || {})) unmount(inst.__kids[k]); W.instances.delete(inst); inst.__dead = true; try { inst.componentWillUnmount && inst.componentWillUnmount(); } catch (e) { W.errors.push(inst.__board.name + ' unmount: ' + e.message); } }

  W.after = [];
  function renderRoot() {
    W.after = [];
    W.tree = renderInst(W.root);
    const list = W.after; W.after = [];
    const was = W.inEvent; W.inEvent = true;
    for (const inst of list) {
      try {
        if (!inst.__mounted) { inst.__mounted = true; inst.componentDidMount && inst.componentDidMount(); }
        else inst.componentDidUpdate && inst.componentDidUpdate(inst.__prevProps || inst.props, inst.__prevState || inst.state);
      } catch (e) { W.errors.push(inst.__board.name + ' lifecycle: ' + (e.stack || e).toString().split('\n').slice(0, 3).join(' | ')); }
    }
    W.inEvent = was;
  }
  W.flush = function () {
    let n = 0;
    while (W.pending.length) {
      if (++n > 60) { W.errors.push('render loop did not settle after 60 passes (screen ' + (W.root.state && W.root.state.screen) + ')'); W.pending = []; break; }
      const q = W.pending; W.pending = []; const cbs = [];
      for (const { inst, p, cb } of q) {
        if (inst.__dead) continue;
        inst.__prevState = inst.state;
        let patch; try { patch = typeof p === 'function' ? p(inst.state, inst.props) : p; } catch (e) { W.errors.push('setState fn: ' + e.message); patch = null; }
        if (patch) inst.state = Object.assign({}, inst.state, patch);
        if (cb) cbs.push(cb);
      }
      renderRoot();
      const was = W.inEvent; W.inEvent = true; cbs.forEach(cb => { try { cb(); } catch (e) { W.errors.push('setState cb: ' + e.message); } }); W.inEvent = was;
    }
  };
  W.event = function (fn, label) {
    W.inEvent = true;
    try { fn(); } catch (e) { W.errors.push((label || 'event') + ': ' + (e.stack || e).toString().split('\n').slice(0, 4).join(' | ')); }
    W.inEvent = false; W.flush();
  };
  W.mount = function (name, props) {
    const b = board(name); const p = Object.assign({}, opts.defaults === false ? {} : b.defaults, props || {});
    try { W.root = new b.Component(p); } catch (e) { W.errors.push(name + ' constructor: ' + e.message); throw e; }
    W.root.props = p; W.root.__board = b; W.instances.add(W.root);
    W.inEvent = true; renderRoot(); W.inEvent = false; W.flush();
    return W;
  };
  W.setProps = function (props) { W.root.__prevProps = W.root.props; W.root.props = Object.assign({}, W.root.props, props); W.pending.push({ inst: W.root, p: {} }); W.flush(); };
  // timers
  W.advance = function (ms) {
    const end = W.now + ms; let guard = 0;
    for (;;) {
      const due = W.timers.filter(t => t.at <= end).sort((a, b) => a.at - b.at)[0];
      if (!due || ++guard > 5000) break;
      W.now = Math.max(W.now, due.at);
      if (due.every) due.at += due.every; else W.timers = W.timers.filter(t => t !== due);
      W.event(due.fn, 'timer');
    }
    W.now = end;
  };
  // queries
  const txt = v => v.text != null ? v.text : (v.children || []).map(txt).join('');
  const norm = s => String(s).replace(/\s+/g, ' ').trim();
  W.text = v => norm(txt(v));
  W.all = function (pred, from) { const out = []; (function walk(list) { for (const v of list) { if (v.text == null) { if (!pred || pred(v)) out.push(v); walk(v.children || []); } } })(from || W.tree); return out; };
  W.pageText = () => norm(W.tree.map(txt).join(' '));
  W.clickables = () => W.all(v => typeof v.attrs.onClick === 'function');
  W.label = v => norm(txt(v)) || norm(v.attrs['aria-label'] || '') || ('<' + v.tag + '>');
  const ev = (v, extra) => Object.assign({ target: Object.assign({ value: '', checked: false, closest: () => null, getAttribute: k => v.attrs[k], dataset: {}, blur() {}, focus() {}, select() {} }, (extra && extra.target) || {}), preventDefault() {}, stopPropagation() {}, key: extra && extra.key, type: 'click' }, { currentTarget: { getAttribute: k => v.attrs[k], dataset: {}, blur() {}, focus() {}, value: extra && extra.target ? extra.target.value : '' } });
  const isOff = v => v.attrs.disabled === true || v.attrs.disabled === 'true' || v.attrs.disabled === '' || v.attrs.disabled === 'disabled';
  W.find = function (label, nth) {
    const want = norm(label);
    let hits = W.clickables().filter(v => W.label(v) === want || norm(v.attrs['aria-label'] || '') === want);
    if (!hits.length && /\*$/.test(want)) hits = W.clickables().filter(v => W.label(v).indexOf(want.slice(0, -1)) === 0);
    return hits[nth || 0] || null;
  };
  W.has = label => !!W.find(label);
  W.click = function (label, nth) {
    const v = typeof label === 'string' ? W.find(label, nth) : label;
    if (!v) throw new Error('no clickable "' + label + '" on ' + W.where() + ' · have: ' + W.clickables().map(W.label).filter((x, i, a) => a.indexOf(x) === i).slice(0, 60).join(' | '));
    if (isOff(v)) throw new Error('"' + W.label(v) + '" is disabled on ' + W.where());
    W.event(() => v.attrs.onClick(ev(v)), 'click ' + W.label(v));
    return W;
  };
  W.fire = function (v, name, extra) { W.event(() => v.attrs[name](ev(v, extra)), name + ' ' + W.label(v)); return W; };
  W.isDisabled = label => { const v = W.find(label); return !v || isOff(v); };
  W.inputs = () => W.all(v => typeof v.attrs.onChange === 'function');
  W.type = function (sel, value) {
    const ins = W.inputs();
    const v = typeof sel === 'number' ? ins[sel] : ins.find(i => norm(i.attrs.placeholder || '') === sel || norm(i.attrs['aria-label'] || '') === sel || i.attrs.id === sel || i.attrs.name === sel);
    if (!v) throw new Error('no input "' + sel + '" on ' + W.where() + ' · have: ' + ins.map(i => i.tag + ':' + (i.attrs['aria-label'] || i.attrs.placeholder || i.attrs.id || i.attrs.type || '?')).join(' | '));
    if (isOff(v)) throw new Error('input "' + sel + '" is disabled');
    W.event(() => v.attrs.onChange(ev(v, { target: { value, checked: value === true } })), 'type ' + sel);
    return W;
  };
  W.key = function (key) { W.listeners.filter(l => l.t === 'keydown').forEach(l => W.event(() => l.f({ key, preventDefault() {}, stopPropagation() {}, target: { tagName: 'BODY', closest: () => null } }), 'key ' + key)); };
  W.where = () => (W.root.state && W.root.state.screen) || W.root.__board.name;
  W.board = board;
  return W;
}
module.exports = { makeWorld, SRC };
