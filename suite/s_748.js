const ex = require('./ex.js'), p = ex.P; const go = ex.go;
let checks = 0; const fails = []; const ok = (c, m) => { checks++; if (!c) fails.push(m); };
const t = (name, fn, lang) => { const W = ex.start(); try { fn(W); } catch (e) { fails.push(name + ' stopped: ' + e.message.slice(0, 400)); } ok(W.errors.length === 0, name + ' errors: ' + W.errors.join(';').slice(0, 300)); ok(W.missing.size === 0, name + ' missing: ' + [...W.missing].join(',')); };
const dev = W => { W.click('DEV'); const r = (W.root.__vals.devRows || []); W.click('×'); return r; };
const toSheet = (W, n3) => { go(W, ['RE-KYC’D: FALSE']); if (n3) go(W, ['ACCOUNTS: 1']); go(W, ['Register', ...p.ack, 'PHONE IN USE: NO', ...p.phone, ...p.code, 3000]); };
t('one account', W => {
  toSheet(W); ok(W.has('Open Another Account'), 'sheet offers Open another account'); go(W, ['Open Another Account', 300]);
  ok(W.where() === 'pinEnter', 'goes to Enter PIN, got ' + W.where()); const tx = W.pageText(); ok(tx.indexOf('Create Account') === 0, 'bar says Create Account: ' + tx.slice(0, 40)); ok(tx.indexOf('Enter the 6-digit PIN of your Chivo account to open another account.') > 0, 'intro copy');
  const d = dev(W); ok(d.some(r => /purpose add/.test(r.v)), 'Screen row names purpose add'); ok(d.some(r => r.k === 'Why'), 'Why row'); const ks = d.map(r => r.k); ok(new Set(ks).size === ks.length, 'no duplicate row names on PIN: ' + ks.join(','));
  W.click('SCREEN NAME'); ok(/^Register: PIN of an existing account · build \d+$/.test(W.clipboard), 'screen tag: ' + W.clipboard); W.advance(4000);
  go(W, ['0', '0', '0', '0', '0', '0', 3000]); ok(W.where() === 'pinEnter' && /Incorrect PIN/.test(W.pageText()), 'wrong PIN refused');
  go(W, [...p.pin, 3000]); ok(W.where() === 'account', 'correct PIN → Registration type, got ' + W.where()); ok(/HAS PERSONAL: YES/.test(W.pageText()), 'HAS PERSONAL pill shows'); ok(W.root.state.addFlow === 'register' && !W.root.state.addGate, 'state after gate');
  const d2 = dev(W); const k2 = d2.map(r => r.k); ok(new Set(k2).size === k2.length, 'no duplicate row names on Registration type: ' + k2.join(',')); const an = d2.find(r => r.k === 'Another account'); ok(an && /security alert/.test(an.v) && /confirmed address/.test(an.v) && /same person/.test(an.v) && !/is not asked/.test(an.v), 'Another account row wording');
  go(W, ['Back', 300]); ok(W.where() === 'phone', 'Back from Registration type → phone');
});
t('one account: Back, lock, Forgot', W => {
  toSheet(W); go(W, ['Open Another Account', 300, 'Back', 300]); ok(W.where() === 'phone' && !W.root.state.addGate, 'Back from PIN → phone, gate cleared');
  const W2 = ex.start(); toSheet(W2); go(W2, ['Open Another Account', 300]); for (let i = 0; i < 5; i++) go(W2, ['0', '0', '0', '0', '0', '0', 3000]); ok(/Too many attempts/.test(W2.pageText()), 'locks on 5th'); ok(W2.where() === 'pinEnter' && !W2.clickables().map(W2.label).includes('1'), 'locked: stays on the PIN screen and the keypad is not drawn'); go(W2, ['Reset Your PIN', 500]); ok(W2.where() === 'pcIntro' && !W2.root.state.addGate, 'Reset Your PIN → reset, gate cleared'); ok(W2.errors.length === 0, 'errors');
});
t('three accounts', W => {
  toSheet(W, true); ok(W.root.state.acctCount === 3, 'ACCOUNTS: 3 set'); go(W, ['Open Another Account', 300]); ok(W.where() === 'accounts', 'goes to the account list, got ' + W.where());
  const d = dev(W); ok(d.some(r => r.k === 'Another account' && /any one is enough/.test(r.v)), 'list has the Another account row');
  const row = W.clickables().find(v => /Pupusería/.test(W.label(v))); W.click(row); W.advance(300); ok(W.where() === 'pinEnter', 'pick → PIN'); ok(/Enter the 6-digit PIN for .*Pupusería.* to open another account\./.test(W.pageText()), 'intro names the account: ' + W.pageText().slice(0, 160));
  go(W, ['Back', 300]); ok(W.where() === 'accounts', 'Back from PIN → list'); go(W, ['Back', 300]); ok(W.where() === 'phone' && !W.root.state.addGate, 'Back from list → phone');
});
t('three accounts through to the result (a Business account: under review)', W => {
  toSheet(W, true); go(W, ['Open Another Account', 300]); W.click(W.clickables().find(v => /Personal account/.test(W.label(v)))); W.advance(300); go(W, [...p.pin, 3000]); ok(W.where() === 'account', 'at Registration type');
  const path = ex.autopilot(W, w => w.where() === 'outcome' && /Your Application Is Under Review/.test(w.pageText())).join('>'); ok(/^account>idDetailsB>pinCreate>contact/.test(path), 'new registration creates its own PIN: ' + path); ok(/Your Application Is Under Review/.test(W.pageText()), 'a new Business account ends under review (build 777): ' + W.pageText().slice(0, 120));
});
t('ID details same-person stop still works', W => {
  toSheet(W); go(W, ['Open Another Account', 300, ...p.pin, 3000, 'Next', 300]); ok(/OWNER: SAME PERSON/.test(W.pageText()), 'OWNER pill on ID details (' + W.where() + ')'); const k = dev(W).map(r => r.k); ok(new Set(k).size === k.length, 'no duplicate row names on ID details: ' + k.join(','));
  go(W, ['OWNER: SAME PERSON', 'FILL: VALID', 'Continue', 3000]); ok(/This Phone Number Belongs to Someone Else/.test(W.pageText()), 'mismatch stops the registration');
});
t('Spanish', W => { go(W, ['ES', 'RE-KYC: NO', 'Registrarse', ['t', 0, true], ['t', 1, true], 'Continuar']); const pill = W.clickables().map(W.label).find(l => /^NÚMERO EN USO/.test(l)); go(W, [pill, ['t', 0 + W.inputs().findIndex(i => i.attrs.type === 'tel' && !i.attrs.value), '70001234'], 'Siguiente', ...p.code, 3000, 'Abrir otra cuenta', 300]); ok(/^Crear cuenta/.test(W.pageText()) && /para abrir otra cuenta\./.test(W.pageText()), 'Spanish copy: ' + W.pageText().slice(0, 120)); W.click('PANTALLA'); ok(/^Registro: PIN de una cuenta existente · compilación \d+$/.test(W.clipboard), 'Spanish tag: ' + W.clipboard); });
t('not-yet-verified number is unchanged', W => { go(W, ['Register', ...p.ack, 'PHONE IN USE: NO', ...p.phone, ...p.code, 3000]); ok(!W.has('Open Another Account'), 'no Open another account for an unverified account'); });
t('plain log in unchanged', W => { go(W, ['RE-KYC’D: FALSE', 'Log In', ...p.ack, ...p.phone, ...p.code, 3000]); ok(W.where() === 'pinEnter' && /^Log In/.test(W.pageText()) && /Enter the 6-digit PIN you use to open Chivo\./.test(W.pageText()), 'log-in PIN copy unchanged'); go(W, [...p.pin, 3000]); ok(W.where() === 'bioOffer', 'log in → biometric offer'); });
console.log('BUILD 748: ' + checks + ' checks, ' + fails.length + ' failures'); fails.forEach(f => console.log(' ✗ ' + f.slice(0, 500)));
