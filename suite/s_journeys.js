// Part C: scripted journeys through the flow player, clicking what a tester clicks.
const ex = require('./ex.js'), p = ex.P;
const __main = require('fs').readFileSync(require('./rt.js').SRC + '/Main.dc.html', 'utf8');
const BUILD_LINE = /var BUILD_LINE = '([^']*)'/.exec(__main)[1], BUILD_N = +/build (\d+)/.exec(BUILD_LINE)[1], BUILD_TAG = BUILD_LINE.split(' · ')[0];

const res = []; let cur;
const ok = (c, msg) => { cur.checks++; if (!c) cur.fails.push(msg); return c; };
const at = (W, scr, note) => ok(W.where() === scr, (note || 'expected screen') + ' ' + scr + ', got ' + W.where());
const sees = (W, t, note) => ok(W.pageText().indexOf(t) >= 0, (note || 'screen should say') + ' “' + t + '” on ' + W.where());
const notSees = (W, t) => ok(W.pageText().indexOf(t) < 0, 'screen should not say “' + t + '” on ' + W.where());
const j = (name, fn, o) => { cur = { name, checks: 0, fails: [] }; const W = ex.start(o); try { fn(W); } catch (e) { cur.fails.push('stopped: ' + e.message.slice(0, 500)); } ok(W.errors.length === 0, 'script errors: ' + W.errors.join(' ; ').slice(0, 400)); ok(W.missing.size === 0, 'template names with no value: ' + [...W.missing].join(', ')); ok(!/\bundefined\b|\bNaN\b|\[object Object\]/.test(W.pageText()), 'bad token on last screen'); res.push(cur); };
const go = ex.go, zeros = ['0', '0', '0', '0', '0', '0', 3000];
const dev = W => { if (!W.root.state.devOpen) W.click('DEV'); const r = (W.root.__vals.devRows || []); W.click('×'); return r; };
const devText = W => dev(W).map(r => r.k + ': ' + r.v).join('\n');
const jump = (W, row) => go(W, ['JUMP', ['c', row + ' ·*']]); const jumpSub = (W, row) => go(W, ['JUMP', ['c', row + ' ↳*']]);

// ── Register
j('Register Personal → Home', W => {
  go(W, ['Register']); at(W, 'register'); ok(W.isDisabled('Continue'), 'Continue should be off before both boxes');
  go(W, [...p.ack]); at(W, 'phone'); ok(W.isDisabled('Next'), 'Next off with no number');
  go(W, [...p.phone]); sees(W, '+503 7000-1234'); go(W, [...p.code, 3000]); at(W, 'account');
  go(W, ['Next']); at(W, 'idDetails'); ok(W.isDisabled('Continue'), 'ID details Continue off when empty');
  go(W, ['FILL: VALID', 'Continue', 3000]); at(W, 'pinCreate');
  go(W, [...p.pin, 2000]); sees(W, 'Confirm Your PIN'); go(W, [...p.pin, 3000]); at(W, 'contact');
  ok(W.root.state.device === 'known', 'device should be known once the PIN is created (state.device=' + W.root.state.device + ')');
  go(W, ['Continue', 500]); at(W, 'address'); go(W, [p.addr, 'Continue', 2000]); at(W, 'document');
  go(W, ['Scan Document', 'I Agree', 'Allow']); at(W, 'netki');
  ex.until(W, w => w.where() !== 'netki', ['Continue', 'Allow']); at(W, 'fundsPersonal');
  ex.fundsP(W); at(W, 'pep'); ex.pepNo(W); at(W, 'declaration');
  ok(W.isDisabled('Continue'), 'Declaration Continue off before the oath'); go(W, [['t', 0, true], 'Continue']); at(W, 'outcome'); sees(W, 'This takes just a moment.');
  go(W, [3000]); sees(W, 'Your Account Is Ready'); go(W, ['Continue', 1500]); at(W, 'bioOffer'); go(W, ['Not Now', 1500]); at(W, 'home');
  sees(W, 'Personal account'); ok(W.root.state.kyc === 'post', 'RE-KYC’D should be true at Home');
});
j('Register Business → under review; the RESULT pill flips it to approved → Home', W => {
  go(W, [...p.toAccount, ['t', 1, true], 'Next']); at(W, 'idDetailsB'); go(W, ['FILL: VALID', 'Continue', 3000]); at(W, 'pinCreate');
  go(W, [...p.pin, 2000, ...p.pin, 3000]); at(W, 'contact'); sees(W, 'ACCOUNT: BUSINESS');
  go(W, ['FILL: VALID', 'Continue', 2000]); at(W, 'documentBusiness'); go(W, ['Scan Document', 'I Agree', 'Allow']); at(W, 'netki');
  ex.until(W, w => w.where() !== 'netki', ['Continue', 'Allow']); at(W, 'fundsBusiness');
  ex.fillSelects(W, 1); ex.fillTexts(W); if (W.has('For myself') ) W.click('For myself'); go(W, ['Continue', 1500]); at(W, 'pep'); ex.pepNo(W); at(W, 'declaration');
  go(W, [['t', 0, true], 'Continue', 3000]); at(W, 'outcome'); sees(W, 'Your Application Is Under Review'); sees(W, 'RESULT: REVIEW');
  go(W, ['RESULT: REVIEW', 3000]); sees(W, 'Your Account Is Ready'); go(W, ['Continue', 1500]); ex.until(W, w => w.where() === 'home', ['Not Now']); sees(W, 'Business');
});
j('Register: Back walks the whole way to Welcome', W => {
  ex.regToFunds(W); ex.fundsP(W); ex.pepNo(W); at(W, 'declaration');
  const want = ['pep', 'fundsPersonal'];
  for (const s of want) { go(W, ['Back', 300]); at(W, s, 'Back should reach'); }
  ok(W.inputs().some(i => i.attrs.value === 'Prueba') && W.inputs()[0].attrs.value === 'empleado', 'Funds answers kept on Back');
  go(W, ['Back', 300]); ok(W.where() === 'address', 'Back from Funds for a resident should land on Address in El Salvador, landed on ' + W.where());
});
j('Register: Back before the PIN', W => {
  go(W, [...p.toPin]); at(W, 'pinCreate'); go(W, ['Back', 300]); at(W, 'idDetails'); go(W, ['Back', 300]); at(W, 'account'); go(W, ['Back', 300]); at(W, 'phone'); go(W, ['Back', 300]); ok(['register', 'phone'].includes(W.where()), 'Back from phone: ' + W.where());
});
j('Register: Save draft on Contact exits to Welcome and keeps the device known', W => {
  go(W, [...p.toContact, 'Save Draft', 500]); sees(W, 'Your Progress Is Saved'); go(W, ['Keep Going', 300]); at(W, 'contact'); notSees(W, 'Your Progress Is Saved'); go(W, ['Save Draft', 300, 'Exit for Now', 500]);
  at(W, 'welcome'); ok(W.root.state.device === 'known', 'device stays known after Save draft (state.device=' + W.root.state.device + ')');
});
j('Register: Verify later on Document scan', W => { go(W, [...p.toScan, 'Verify Later', 500]); sees(W, 'Your Progress Is Saved'); go(W, ['Exit for Now', 500]); at(W, 'welcome'); });
j('Register: PHONE IN USE: YES shows the in-use sheet after the code', W => {
  go(W, ['Register', ...p.ack, 'PHONE IN USE: NO']); sees(W, 'PHONE IN USE: YES'); go(W, [...p.phone, ...p.code, 3000]); at(W, 'phone');
  ok(W.has('Log In') || W.has('Add an account') || W.has('Close & Exit'), 'in-use sheet should offer actions; have: ' + W.clickables().map(W.label).join(' | ').slice(0, 300));
});
j('Register: PHONE IN USE: DRAFT → Log in → PIN → Contact and address', W => {
  go(W, ['Register', ...p.ack, 'PHONE IN USE: NO', 'PHONE IN USE: YES']); sees(W, 'PHONE IN USE: DRAFT'); go(W, [...p.phone, ...p.code, 3000]);
  sees(W, 'You Have a Registration in Progress'); sees(W, 'Log in with this number to continue where you left off.');
  go(W, ['Log In', 300]); at(W, 'pinEnter'); ok(/In progress/.test(devText(W)), 'DEV notes on Enter PIN should have the In progress row');
  go(W, [...p.pin, 3000]); at(W, 'contact'); sees(W, 'ACCOUNT: PERSONAL');
});
j('Register: DRAFT sheet → Close & Exit', W => { go(W, ['Register', ...p.ack, 'PHONE IN USE: NO', 'PHONE IN USE: YES', ...p.phone, ...p.code, 3000, 'Close & Exit', 300]); at(W, 'welcome'); });
// ── Log in
j('Log in, verified, new device → PIN → biometric offer → Home', W => {
  go(W, ['RE-KYC’D: FALSE']); sees(W, 'RE-KYC’D: TRUE'); go(W, ['Log In']); at(W, 'login'); go(W, [...p.ack]); at(W, 'authPhone'); go(W, [...p.phone, ...p.code, 3000]); at(W, 'pinEnter');
  go(W, [...p.pin, 3000]); at(W, 'bioOffer'); go(W, ['Enable Face ID', 500]); ex.until(W, w => w.where() === 'home', ['Allow', 'OK', 'Continue', 'Not Now']); at(W, 'home'); ok(W.root.state.device === 'known', 'device known after log in');
});
j('Log in: ACCOUNT FOUND: NO → sheet → Register', W => {
  go(W, ['RE-KYC’D: FALSE', 'Log In', ...p.ack, 'ACCOUNT FOUND: YES']); sees(W, 'ACCOUNT FOUND: NO'); go(W, [...p.phone, ...p.code, 3000]); sees(W, 'We Couldn’t Find a Chivo Account With This Number');
  go(W, ['Register', 500]); ok(W.where() !== 'authPhone', 'Register on the not-found sheet should leave Log in, on ' + W.where());
});
j('Log in: ACCOUNT FOUND: NO → Try another number', W => { go(W, ['RE-KYC’D: FALSE', 'Log In', ...p.ack, 'ACCOUNT FOUND: YES', ...p.phone, ...p.code, 3000, 'Try Another Number', 300]); at(W, 'authPhone'); ok(W.has('Next'), 'back on the number entry'); });
j('Log in: ACCOUNT FOUND: DRAFT → PIN → Contact and address', W => {
  go(W, ['RE-KYC’D: FALSE', 'Log In', ...p.ack, 'ACCOUNT FOUND: YES', 'ACCOUNT FOUND: NO']); sees(W, 'ACCOUNT FOUND: DRAFT'); go(W, [...p.phone, ...p.code, 3000]); at(W, 'pinEnter');
  go(W, [...p.pin, 3000]); at(W, 'contact');
});
j('Log in: DRAFT, Back from the PIN returns to the number', W => { go(W, ['RE-KYC’D: FALSE', 'Log In', ...p.ack, 'ACCOUNT FOUND: YES', 'ACCOUNT FOUND: NO', ...p.phone, ...p.code, 3000, 'Back', 300]); at(W, 'authPhone'); });
j('Log in: DRAFT, Forgot your PIN? starts the plain reset', W => { go(W, ['RE-KYC’D: FALSE', 'Log In', ...p.ack, 'ACCOUNT FOUND: YES', 'ACCOUNT FOUND: NO', ...p.phone, ...p.code, 3000, 'Forgot Your PIN?', 500]); ok(W.where() !== 'pinEnter', 'Forgot should leave the PIN screen'); ok(!W.root.state.draft, 'draft flag should clear on Forgot'); });
j('PIN reset entry has no DRAFT option on its phone screen', W => { jump(W, 'P1'); at(W, 'authPhone'); go(W, ['ACCOUNT FOUND: YES', 'ACCOUNT FOUND: NO']); notSees(W, 'ACCOUNT FOUND: DRAFT'); });
j('Enter PIN: locks on the 5th wrong PIN, not before', W => {
  jump(W, 'L4'); at(W, 'pinEnter');
  for (let i = 1; i <= 4; i++) { go(W, zeros); ok(W.pageText().indexOf('Too many attempts') < 0, 'locked too early, after ' + i); sees(W, i === 4 ? 'Incorrect PIN. 1 attempt left.' : 'Incorrect PIN. Try again.'); }
  go(W, zeros); sees(W, 'Too many attempts. Reset your PIN to continue.');
  go(W, [...p.pin, 3000]); at(W, 'pinEnter', 'locked keypad must not accept a PIN:'); go(W, ['Forgot Your PIN?', 500]); ok(W.where() !== 'pinEnter', 'Forgot works while locked');
});
j('Enter PIN: a correct PIN after 4 wrong ones still passes', W => { jump(W, 'L4'); for (let i = 0; i < 4; i++) go(W, zeros); go(W, [...p.pin, 3000]); ok(W.where() !== 'pinEnter', 'should pass'); });
j('Known device: locks on the 5th wrong PIN', W => { jump(W, 'L6'); at(W, 'unlock'); for (let i = 1; i <= 4; i++) { go(W, zeros); ok(W.pageText().indexOf('Too many attempts') < 0, 'locked too early, after ' + i); } go(W, zeros); sees(W, 'Too many attempts'); go(W, [...p.pin, 3000]); at(W, 'unlock'); });
j('First 4.0 log in PIN: locks on the 5th wrong PIN', W => { jumpSub(W, 'L10'); at(W, 'pinLegacy'); for (let i = 1; i <= 4; i++) { go(W, zeros); ok(W.pageText().indexOf('Too many attempts') < 0, 'locked too early, after ' + i); } go(W, zeros); sees(W, 'Too many attempts'); });
j('PIN notes say 5, never 3', W => { for (const r of ['L4', 'L6']) { const W2 = ex.start(); jump(W2, r); const t = devText(W2); ok(/5 wrong PINs/.test(t), r + ' notes should say 5 wrong PINs'); ok(!/locks after 3|3 wrong/.test(t), r + ' notes still mention 3'); ok(/does not expire/.test(t), r + ' notes should say the lock does not expire'); ok(/biometric/i.test(t), r + ' notes should cover biometrics'); } });
j('Known device → PIN → Home; Log out makes the device new', W => { jump(W, 'L6'); go(W, [...p.pin, 3000]); ex.until(W, w => w.where() === 'home', ['Not Now']); go(W, ['Profile', 300]); at(W, 'profile'); go(W, ['Log Out', 300]); ex.until(W, w => w.where() === 'welcome', ['Log Out', 'Yes, log out', 'Confirm']); ok(W.root.state.device === 'new', 'device should be new after Log out'); });
j('First 4.0 log in (not verified) → verification → Home', W => {
  go(W, ['Log In', ...p.ack, ...p.phone, ...p.code, 3000]); at(W, 'pinLegacy'); go(W, [...p.pin, 3000]); at(W, 'account');
  go(W, ['Next']); ok(/idDetails/.test(W.where()), 'after Registration type: ' + W.where()); go(W, ['FILL: VALID', 'Continue', 3000]); at(W, 'contact', 'no PIN creation on a first 4.0 log in:');
  go(W, ['Continue', 500, p.addr, 'Continue', 2000, 'Scan Document', 'I Agree', 'Allow']); ex.until(W, w => w.where() !== 'netki', ['Continue', 'Allow']); ex.fundsP(W); ex.pepNo(W); ex.declare(W); at(W, 'outcome'); sees(W, 'Your Account Is Ready'); go(W, ['Continue', 1500]); ex.until(W, w => w.where() === 'home', ['Not Now']);
});
// ── ID expiry (build 746)
j('Declaration: ID: EXPIRED → rescan → back on Declaration with boxes kept → submit', W => {
  ex.regToFunds(W); ex.fundsP(W); ex.pepNo(W); at(W, 'declaration'); go(W, [['t', 0, true], ['t', 1, true], 'ID: VALID']); sees(W, 'ID: EXPIRED');
  go(W, ['Continue', 500]); at(W, 'document'); ok(W.root.state.scanWhy === 'expired', 'scan step should say why (expired)'); ok(/At submission/.test(devText(W)), 'DEV notes should have the At submission row');
  go(W, ['Scan Document']); if (W.has('I Agree')) go(W, ['I Agree']); if (W.has('Allow')) go(W, ['Allow']); at(W, 'netki'); ex.until(W, w => w.where() !== 'netki', ['Continue', 'Allow']); at(W, 'declaration', 'after the new scan');
  const ins = W.inputs(); ok(ins[0].attrs.checked === true && ins[1].attrs.checked === true, 'both boxes should still be ticked'); sees(W, 'ID: VALID');
  go(W, ['Continue', 3000]); at(W, 'outcome'); sees(W, 'Your Account Is Ready');
});
j('Declaration: ID: EXPIRED, Back from the scan step returns to Declaration', W => { ex.regToFunds(W); ex.fundsP(W); ex.pepNo(W); go(W, [['t', 0, true], 'ID: VALID', 'Continue', 500]); at(W, 'document'); go(W, ['Back', 300]); at(W, 'declaration'); ok(W.inputs()[0].attrs.checked === true, 'oath still ticked'); });
j('Declaration notes cover the second check', W => { jump(W, 'R19'); const t = devText(W); ok(/El Salvador time/.test(t), 'ID expiry row should name El Salvador time'); ok(/ID: EXPIRED|ID: VALID|ID pill|pill/.test(t), 'notes should mention the test pill'); });
// ── Results
j('Results: every RESULT state renders and the note rows hold', W => { jump(W, 'R20'); at(W, 'outcome'); const seen = []; for (let i = 0; i < 8; i++) { W.advance(3000); const lab = W.clickables().map(W.label).find(l => /^RESULT:/.test(l)); if (seen.includes(lab)) break; seen.push(lab); ok(dev(W).some(r => r.k === 'Submitting'), lab + ': Submitting row present'); ok(W.errors.length === 0, lab + ' errors'); W.click(lab); } ok(seen.length >= 2, 'RESULT pill cycles through ' + seen.join(', ')); });
j('Results notes: leaving during submission', W => { jump(W, 'R20'); const t = devText(W); ok(/Submitting/.test(t) && /AlphaPoint/.test(t), 'Submitting row mentions AlphaPoint'); ok(!/Keep the app open/i.test(W.pageText()), 'old “Keep the app open” line is gone'); });
// ── What sends a registration to review (decision 176, wired in build 777)
j('Results: a Yes on the PEP screen ends under review', W => {
  ex.regToFunds(W); ex.fundsP(W); at(W, 'pep'); go(W, ['Yes', 300, 'FILL: VALID', 'Continue', 1500]); at(W, 'declaration'); ex.declare(W); at(W, 'outcome'); sees(W, 'Your Application Is Under Review');
});
j('Results: a user who lives outside El Salvador ends under review', W => {
  go(W, [...p.toContact, 'FILL: VALID', 'Continue', 2000]); at(W, 'document'); go(W, ['Scan Document', 'I Agree', 'Allow']); ex.until(W, w => w.where() !== 'netki', ['Continue', 'Allow']); ex.fundsP(W); ex.pepNo(W); ex.declare(W); at(W, 'outcome'); sees(W, 'Your Application Is Under Review');
});
j('Results: a resident Personal registration with No on both PEP questions is approved', W => { ex.regToOutcome(W); at(W, 'outcome'); sees(W, 'Your Account Is Ready'); sees(W, 'RESULT: APPROVED'); });
j('Results notes name the four cases the prototype plays', W => { jump(W, 'R20'); const t = devText(W); ok(/for a Business registration, after a Yes to either PEP question, and for a user who lives outside El Salvador/.test(t), 'Goes to review row'); });
// ── Registration type (build 740/741)
j('Registration type: HAS PERSONAL pill only on the add-account path', W => { go(W, [...p.toAccount]); notSees(W, 'HAS PERSONAL'); ok(W.inputs()[0].attrs.disabled !== true, 'Personal available on a plain registration'); });
j('Add an account from Register: HAS PERSONAL: YES blocks Personal, NO frees it', W => {
  go(W, ['RE-KYC’D: FALSE', 'Register', ...p.ack, 'PHONE IN USE: NO', ...p.phone, ...p.code, 3000]);
  const acts = W.clickables().map(W.label); const add = acts.find(l => /add|another|new account|register/i.test(l) && !/^(Register|JUMP)$/.test(l));
  ok(!!add, 'in-use sheet should offer adding an account; have ' + acts.join(' | ').slice(0, 300)); W.click(add); W.advance(500);
  if (W.where() !== 'account') ex.until(W, w => w.where() === 'account', [...p.pin, 'Continue', 'Next'], 30);
  at(W, 'account'); sees(W, 'HAS PERSONAL: YES'); ok(W.inputs()[0].attrs.disabled === true || W.inputs()[0].attrs.checked !== true, 'Personal should be unavailable');
  go(W, ['HAS PERSONAL: YES']); sees(W, 'HAS PERSONAL: NO'); ok(W.inputs()[0].attrs.disabled !== true, 'Personal available when the person holds none');
});
// ── ID check
j('ID check: NETKI pill states all render', W => { jump(W, 'R14'); at(W, 'verifying'); const seen = []; for (let i = 0; i < 8; i++) { W.advance(4000); const lab = W.clickables().map(W.label).find(l => /^NETKI:/.test(l)); if (seen.includes(lab)) break; seen.push(lab); ok(W.errors.length === 0, lab + ' errors'); W.click(lab); } ok(seen.length >= 2, 'NETKI states: ' + seen.join(', ')); });
j('ID check: ACCOUNT LOOKUP match → duplicate → registration cancelled wording', W => { jump(W, 'R14'); go(W, ['ACCOUNT LOOKUP: NO MATCH', 4000]); const t = devText(W); ok(/registration in progress is cancelled/.test(t), 'Duplicate row should say the registration in progress is cancelled'); });
j('ID check notes: user retakes are unlimited; no count of Netki tries (build 769)', W => { jump(W, 'R11'); const t = devText(W); ok(/there is no limit/.test(t) && /not confirmed/.test(t) && !/up to 3 times/.test(t), 'Attempts row wording'); });
// ── Netki outage screens (build 773)
j('ID scan: SDK: CAN’T START shows the app’s outage screen; Try again returns to the capture', W => {
  jump(W, 'R11'); at(W, 'netki'); sees(W, 'SDK: OK'); go(W, ['SDK: OK']); sees(W, 'SDK: CAN’T START'); sees(W, 'Identity Check Unavailable'); sees(W, 'Sorry, we can’t start your identity check right now. Please try again later.');
  ok(!W.has('SKIP: TEST ONLY') && !W.has('NEXT SCAN: PASS'), 'capture pills hidden on the outage screen'); ok(/Outage/.test(devText(W)), 'Outage row in the notes');
  go(W, ['Try Again', 300]); at(W, 'netki'); notSees(W, 'Identity Check Unavailable'); sees(W, 'SDK: OK'); ok(W.has('Continue'), 'capture intro is back');
});
j('ID scan: SDK: CAN’T SEND shows the outage screen after processing; Try again restarts the capture', W => {
  jump(W, 'R11'); go(W, ['SDK: OK', 'SDK: CAN’T START']); sees(W, 'SDK: CAN’T SEND'); notSees(W, 'Identity Check Unavailable');
  ex.until(W, w => w.pageText().indexOf('Identity Check Unavailable') >= 0, ['Continue', 'Allow'], 60); at(W, 'netki'); sees(W, 'Sorry, we can’t complete your identity check right now. Please try again later.');
  go(W, ['Try Again', 300]); at(W, 'netki'); notSees(W, 'Identity Check Unavailable'); sees(W, 'SDK: OK'); sees(W, 'Front of ID');
  ex.until(W, w => w.where() !== 'netki', ['Continue', 'Allow'], 60); ok(W.where() !== 'netki', 'after Try again the capture completes and moves on (' + W.where() + ')');
});
j('Outage screen: Exit in a registration goes to Welcome with the device still known', W => {
  go(W, [...p.toScan, 'Scan Document', 'I Agree', 'Allow']); at(W, 'netki'); go(W, ['SDK: OK', 'Exit', 300]); at(W, 'welcome'); ok(W.root.state.device === 'known', 'device stays known (state.device=' + W.root.state.device + ')');
});
j('Outage screen: Exit in a PIN reset goes to Welcome and ends the reset', W => {
  jump(W, 'L4'); go(W, ['Forgot Your PIN?', 500]); ex.until(W, w => { if (w.where() === 'authPhone' && w.has('Next') && w.isDisabled('Next')) w.type('Phone number', '70001234'); if (w.has('FILL: VALID') && w.has('Scan Document') && w.isDisabled('Scan Document')) w.click('FILL: VALID'); return w.where() === 'netki'; }, ['I Agree', 'Allow', 'Next', 'Continue', 'Scan Document', '1'], 120);
  go(W, ['SDK: OK']); sees(W, 'Identity Check Unavailable'); go(W, ['Exit', 300]); at(W, 'welcome'); ok(!W.root.state.pc, 'the reset flow has ended');
});
j('Outage screens in Spanish', W => { go(W, ['ES', 'IR A', ['c', 'R11 ·*'], 'SDK: OK']); sees(W, 'SDK: NO INICIA'); sees(W, 'Verificación de identidad no disponible'); sees(W, 'Lo sentimos, no podemos iniciar tu verificación de identidad en este momento. Inténtalo más tarde.'); ok(W.has('Reintentar') && W.has('Salir'), 'Spanish buttons'); });
// ── PIN reset and Change phone
j('PIN reset from Enter PIN → … → Done → Welcome', W => { jump(W, 'L4'); go(W, ['Forgot Your PIN?', 500]); const path = [W.where()]; ex.until(W, w => { if (path[path.length - 1] !== w.where()) path.push(w.where()); if (w.where() === 'authPhone' && w.has('Next') && w.isDisabled('Next')) w.type('Phone number', '70001234'); if (w.where() === 'pcDocP' && w.has('FILL: VALID') && w.isDisabled('Scan Document')) w.click('FILL: VALID'); if (w.where() === 'pinNew') go(w, [...p.pin, 2000, ...p.pin, 3000]); return w.where() === 'pinDone'; }, ['I Agree', 'Allow', 'Next', 'Continue', 'Scan Document', '1'], 120); at(W, 'pinDone'); go(W, ['Continue', 500]); ok(['welcome', 'unlock', 'pinEnter', 'authPhone'].includes(W.where()), 'after reset: ' + W.where() + ' via ' + path.join('>')); });
j('Change phone from Log in → … → Done', W => { go(W, ['RE-KYC’D: FALSE', 'Log In', ...p.ack, 'Changed Your Number?', 500]); at(W, 'pcIntro'); const path = []; ex.until(W, w => { if (path[path.length - 1] !== w.where()) path.push(w.where()); if (w.has('FILL: VALID') && w.has('Scan Document') && w.isDisabled('Scan Document')) w.click('FILL: VALID'); if (w.where() === 'pcPhone' && w.has('Next') && w.isDisabled('Next')) w.type('Phone number', '70009999'); return w.where() === 'pcDone'; }, ['I Agree', 'Allow', 'Next', 'Continue', 'Scan Document', '1'], 150); at(W, 'pcDone'); go(W, ['Continue', 500]); ok(W.where() !== 'pcDone', 'Done leaves'); });
j('Create PIN: weak PINs are refused, a mismatch on confirm is refused', W => {
  jump(W, 'R6'); at(W, 'pinCreate');
  for (const bad of ['111111', '123456', '654321']) { go(W, [...bad.split(''), 2000]); ok(W.pageText().indexOf('Confirm Your PIN') < 0, bad + ' should be refused'); at(W, 'pinCreate'); while (W.inputs()[0].attrs.value) W.click('Delete last digit'); }
  go(W, [...p.pin, 2000]); sees(W, 'Confirm Your PIN'); go(W, ['2', '4', '6', '8', '0', '2', 2500]); at(W, 'pinCreate', 'mismatch must not pass:');
});
j('Create PIN notes: Registration row (builds 742–744)', W => { jump(W, 'R6'); const t = devText(W); for (const need of ['30 days', 'Log in', 'cancelled', '15 years', 'registration in progress']) ok(t.indexOf(need) >= 0, 'Registration notes should mention “' + need + '”'); ok(!/SMS code is confirmed, the 30|from the SMS code/.test(t), 'no leftover “30 days from the SMS code”'); });
j('Phone notes: number held by a registration in progress (build 744)', W => { jump(W, 'R2'); const t = devText(W); ok(/holds the number for its 30 days/.test(t), 'Should row: number held'); ok(!/does not reserve the number/.test(t), 'old “does not reserve the number” line is gone'); });
j('ID details notes: two registrations may share a document (build 744)', W => { jump(W, 'R4'); const t = devText(W); ok(/registrations in progress/.test(t), 'Duplicate row covers registrations in progress'); });
// ── second batch: codes, scan failures, residence, resume
j('SMS code: CODE: EXPIRED is refused, Resend sends a new one, the timer blocks a second resend', W => {
  go(W, [...p.toOtp, 'CODE: FRESH']); sees(W, 'CODE: EXPIRED'); go(W, [...p.code, 3000]); at(W, 'phone'); sees(W, 'This code has expired');
  go(W, ['Resend SMS', 300]); sees(W, 'New code sent.'); ok(W.isDisabled('Resend SMS') || !W.has('Resend SMS'), 'Resend should be blocked while the timer runs'); W.advance(61000); ok(!W.isDisabled('Resend SMS'), 'Resend available again after the wait');
});
j('SMS code: every CODE pill state renders', W => { go(W, [...p.toOtp]); const seen = []; for (let i = 0; i < 8; i++) { const lab = W.clickables().map(W.label).find(l => /^CODE:/.test(l)); if (seen.includes(lab)) break; seen.push(lab); W.click(lab); W.advance(300); ok(W.errors.length === 0, lab + ' errors'); } ok(seen.length >= 2, 'CODE states ' + seen.join(', ')); cur.info = seen.join(', '); });
j('SMS code: iOS autofill chip fills the code', W => { go(W, [...p.toOtp, 31000]); const chip = W.clickables().find(v => /^From Messages/.test(W.label(v))); ok(!!chip, 'autofill chip appears'); if (chip) { W.click(chip); W.advance(3000); at(W, 'account'); } });
j('ID scan: NEXT SCAN: FAIL → Let’s try that again → Retake; Continue Anyway needs the box', W => {
  jump(W, 'R11'); go(W, ['NEXT SCAN: PASS']); sees(W, 'NEXT SCAN: FAIL'); go(W, ['Continue', 8000]); sees(W, 'Let’s try that again'); ok(W.isDisabled('Continue Anyway'), 'Continue Anyway off before the box');
  go(W, [['t', 0, true]]); ok(!W.isDisabled('Continue Anyway'), 'Continue Anyway on after the box'); go(W, ['Retake', 500]); at(W, 'netki'); notSees(W, 'Let’s try that again');
});
j('ID check outcome PROBLEM carries to Results (via JUMP R14)', W => {
  jump(W, 'R14'); go(W, ['Not Now', 300, 'NETKI: SUCCESS', 6000]); sees(W, 'NETKI: PROBLEM'); const acts = W.clickables().map(W.label).filter(l => !/^(NETKI|ACCOUNT LOOKUP|BACK|PUSH|OS|JUMP|SCREEN NAME|PILLS|DEV|CHANGE LOG)/.test(l)); cur.info = 'actions on PROBLEM: ' + acts.join(' | ');
  ok(acts.length > 0, 'PROBLEM state offers an action');
});
j('Welcome: ID SCAN DONE: YES → first 4.0 log in skips the document step', W => {
  go(W, ['ID SCAN DONE: NO']); sees(W, 'ID SCAN DONE: YES'); go(W, ['Log In', ...p.ack, ...p.phone, ...p.code, 3000, ...p.pin, 3000]); ok(!/^document|netki$/.test(W.where()), 'document step should be skipped, on ' + W.where()); cur.info = 'lands on ' + W.where();
});
j('Welcome: ID SCAN DONE pill has two states; L12 opens the rescan as the Declaration reopens it', W => {
  go(W, ['ID SCAN DONE: NO']); sees(W, 'ID SCAN DONE: YES'); go(W, ['ID SCAN DONE: YES']); sees(W, 'ID SCAN DONE: NO');
  const l12 = () => { W.click('JUMP'); W.click(W.clickables().map(W.label).find(x => x.startsWith('L12 '))); };
  l12(); at(W, 'document'); sees(W, 'Your ID has expired'); go(W, ['Back', 300]); at(W, 'declaration');
  l12(); go(W, ['Scan Document', 'I Agree', 'Allow']); ex.until(W, w => w.where() !== 'netki', ['Continue', 'Allow']); ex.until(W, w => w.where() !== 'verifying', ['Continue', 'Not Now'], 12); at(W, 'declaration');
});
j('Contact: lives outside El Salvador → country → skips the address screen', W => {
  jump(W, 'R7'); go(W, [['t', 'residence', 'abroad']]); ok(W.isDisabled('Continue'), 'Continue off until a country is chosen'); go(W, ['Select country', 300]); const c = W.clickables().find(v => /^United States/.test(W.label(v))); ok(!!c, 'country list has United States'); W.click(c); W.advance(300);
  ok(!W.isDisabled('Continue'), 'Continue on with a country'); go(W, ['Continue', 2000]); ok(W.where() !== 'address', 'no address screen for a non-resident (on ' + W.where() + ')');
});
j('Contact: resident → Address in El Salvador → department, district, address → on', W => {
  jump(W, 'R7'); go(W, ['Continue', 500]); at(W, 'address'); ok(W.isDisabled('Continue'), 'Address Continue off when empty');
  W.type(0, 'SV-SS'); W.type(1, 'San'); W.advance(300);
  const opt = W.all(v => v.attrs.role === 'option' && typeof v.attrs.onMouseDown === 'function'); ok(opt.length >= 3, 'district suggestions appear (' + opt.length + ')'); ok(opt.every(o => /San Salvador/.test(W.label(o))), 'suggestions stay inside the chosen department'); W.fire(opt[2], 'onMouseDown'); W.advance(300);
  const ai = W.inputs().findIndex(i => /Col\. Las Flores/.test(i.attrs.placeholder || '')); W.type(ai, 'Col. Escalón, Calle 3, casa 12'); W.advance(200);
  ok(!W.isDisabled('Continue'), 'Address Continue on when complete'); go(W, ['Continue', 1500]); ok(W.where() !== 'address', 'leaves Address (on ' + W.where() + ')');
});
j('Contact: Business needs an email, Personal does not; a bad address is refused', W => {
  jump(W, 'R7'); ok(!W.isDisabled('Continue'), 'Personal: Continue on with no email'); go(W, [['t', 0, 'no-es-correo']]); W.advance(300); ok(W.isDisabled('Continue') || (go(W, ['Continue', 500]), W.where() === 'contact'), 'bad email refused');
  go(W, [['t', 0, ''], 'ACCOUNT: PERSONAL']); sees(W, 'ACCOUNT: BUSINESS'); ok(W.isDisabled('Continue') || (go(W, ['Continue', 500]), W.where() === 'contact'), 'Business: Continue refused with no email'); go(W, [['t', 0, 'ana@negocio.com']]); W.advance(300); ok(!W.isDisabled('Continue'), 'Business: Continue on with an email');
});
// ── third batch: whole flows on auto-pilot, both languages
const ORDER_P = 'register>phone>account>idDetails>pinCreate>contact>address>document>netki>fundsPersonal>pep>declaration>outcome>bioOffer>home';
const ORDER_B = 'register>phone>account>idDetailsB>pinCreate>contact>documentBusiness>netki>fundsBusiness>pep>declaration>outcome';   // every Business registration ends under review (build 777)
const REVIEW = /Your Application Is Under Review|Tu solicitud está en revisión/;
for (const lang of ['en', 'es']) for (const biz of [false, true]) j('Whole registration, ' + (biz ? 'Business' : 'Personal') + ', ' + (lang === 'es' ? 'Spanish' : 'English') + ', typed address', W => {
  if (lang === 'es') W.click('ES'); W.click(lang === 'es' ? 'Registrarse' : 'Register');
  const path = ex.autopilot(W, w => { if (biz && w.where() === 'account' && w.inputs()[1].attrs.checked !== true) w.type(1, true); return biz ? (w.where() === 'outcome' && REVIEW.test(w.pageText())) : w.where() === 'home'; }).join('>');
  ok(path === (biz ? ORDER_B : ORDER_P), 'screen order was ' + path); if (biz) ok(REVIEW.test(W.pageText()), 'Business ends under review'); else sees(W, lang === 'es' ? 'Cuenta Personal' : 'Personal account');
});
for (const lang of ['en', 'es']) j('Whole first 4.0 log in, ' + (lang === 'es' ? 'Spanish' : 'English'), W => {
  if (lang === 'es') W.click('ES'); W.click(lang === 'es' ? 'Iniciar sesión' : 'Log In'); const path = ex.autopilot(W, w => w.where() === 'home').join('>');
  ok(path === 'login>phone>pinLegacy>account>idDetails>contact>address>document>netki>fundsPersonal>pep>declaration>outcome>bioOffer>home', 'screen order was ' + path); ok(path.indexOf('pinCreate') < 0, 'no new PIN on a first 4.0 log in');
});
j('Whole log in, verified user, Spanish', W => { go(W, ['ES', 'RE-KYC: NO', 'Iniciar sesión']); const path = ex.autopilot(W, w => w.where() === 'home').join('>'); ok(path === 'login>authPhone>pinEnter>bioOffer>home', 'screen order was ' + path); });
j('Passport instead of DUI runs to the ID check', W => { go(W, [...p.toAccount, 'Next', ['t', 'doctype', 'passport']]); cur.info = 'inputs: ' + W.inputs().map(i => i.attrs['aria-label'] || i.attrs.placeholder || i.attrs.id).join(', '); ex.fillTexts(W, 'A1234567'); ex.fillSelects(W, 20); if (W.isDisabled('Continue') && W.has('FILL: VALID')) W.click('FILL: VALID'); go(W, ['Continue', 3000]); at(W, 'pinCreate'); });
j('ID check PROBLEM → Continue → Results says under review → Continue → Application status', W => {
  jump(W, 'R14'); go(W, ['Not Now', 300, 'NETKI: SUCCESS', 6000, 'Continue', 1500]); const path = ex.autopilot(W, w => w.where() === 'outcome'); W.advance(3000); sees(W, 'Your Application Is Under Review'); sees(W, 'RESULT: REVIEW');
  go(W, ['Continue', 500]); sees(W, 'Turn On Notifications'); go(W, ['Not Now', 800, 'Exit', 500]); at(W, 'welcome'); go(W, ['Log In', 500]); const p2 = ex.autopilot(W, w => ['reviewStatus', 'home'].includes(w.where()), 20); cur.info = 'after Exit: ' + p2.join('>'); at(W, 'reviewStatus', 'under review must not reach Home:'); sees(W, 'REVIEW: PENDING');
});
j('Under review: log in again shows Application status, not Home', W => {
  jump(W, 'L14'); sees(W, 'REVIEW: PENDING'); const t = devText(W); ok(t.length > 200, 'notes present'); go(W, ['REVIEW: PENDING']); const lab = W.clickables().map(W.label).find(l => /^REVIEW:/.test(l)); ok(/DECLINED/.test(lab), 'second state is declined: ' + lab); ok(/15 years|declined/i.test(devText(W)), 'declined notes present');
});
// ── Accounts, review, Home
j('Choose an account (3) → PIN → Home', W => { jump(W, 'L3'); at(W, 'accounts'); W.click(W.clickables().find(v => /Personal account/.test(W.label(v)))); W.advance(500); ok(W.where() !== 'accounts', 'picking an account leaves the list: ' + W.where()); });
j('Application under review / declined: REVIEW pill states', W => { jump(W, 'L14'); at(W, 'reviewStatus'); const seen = []; for (let i = 0; i < 6; i++) { const lab = W.clickables().map(W.label).find(l => /^REVIEW:/.test(l)); if (seen.includes(lab)) break; seen.push(lab); ok(dev(W).length > 2, lab + ' notes'); W.click(lab); } ok(seen.length >= 2, 'REVIEW states: ' + seen.join(', ')); go(W, ['Log Out', 300]); ex.until(W, w => w.where() === 'welcome', ['Log Out']); });
j('Home pills: REGION and EMAIL flip without errors', W => { jump(W, 'L7'); for (const pre of ['REGION:', 'EMAIL:', 'PUSH:', 'OS:']) for (let i = 0; i < 4; i++) { const lab = W.clickables().map(W.label).find(l => l.indexOf(pre) === 0); if (!lab) break; W.click(lab); W.advance(300); ok(W.errors.length === 0, lab + ' → errors'); } at(W, 'home'); });
j('Titles reworded in build 825: the Cancel sheet of the identity check and L9, in both languages', W => { jump(W, 'P3'); go(W, ['Cancel', 400]); sees(W, 'Exit the Identity Check'); notSees(W, 'Stop here?'); go(W, ['Keep Going', 300]); notSees(W, 'Exit the Identity Check');
  const W2 = ex.start(); jumpSub(W2, 'L9'); sees(W2, 'Choose an Account to Verify'); notSees(W2, 'Which Account Do You Want to Verify');
  const W3 = ex.start(); go(W3, ['ES', 'IR A', ['c', 'C2 ·*'], 'Cancelar', 400]); sees(W3, 'Salir de la verificación de identidad'); notSees(W3, '¿Salir ahora?');
  const W4 = ex.start(); go(W4, ['ES', 'IR A', ['c', 'L9 ↳*']]); sees(W4, 'Elige una cuenta para verificar'); });
// ── Frame: language, tour, change log, build line
j('Language switch keeps the screen and translates', W => { go(W, ['ES']); sees(W, 'Registrarse'); go(W, ['IR A', ['c', 'R19 ·*']]); at(W, 'declaration'); sees(W, 'Continuar'); sees(W, 'DOCUMENTO: VIGENTE'); go(W, ['IR A', ['c', 'W ·*'], 'EN']); sees(W, 'Register'); go(W, ['JUMP', ['c', 'R19 ·*']]); sees(W, 'One Last Step'); }, {});
j('Account lists show the account type as an icon, not letters (build 831)', W => { const st = v => typeof v.attrs.style === 'string' ? v.attrs.style : JSON.stringify(v.attrs.style || ''); const shown = w => w.all(v => v.attrs && v.attrs['data-acct-icon'] && !/display"?:\s*"?none/.test(st(v))).map(v => v.attrs['data-acct-icon']).join(','); jump(W, 'L3'); at(W, 'accounts'); ok(shown(W) === 'personal,business,business', 'L3 with three accounts: a person, then two storefronts (got ' + shown(W) + ')'); const W2 = ex.start(); jumpSub(W2, 'L9'); ok(shown(W2) === 'personal,business', 'L9: a person and a storefront (got ' + shown(W2) + ')'); const W3 = ex.start(); jumpSub(W3, 'L13'); ok(/^personal(,business)+$/.test(shown(W3)), 'L13: a person, then storefronts (got ' + shown(W3) + ')'); const B = require('./rt.js').makeWorld(); B.mount('Accounts', { mode: 'verify', ids: 'b1,b2' }); ok(shown(B) === 'business,business', 'a number with two Business accounts and no Personal one: two storefronts (got ' + shown(B) + ')'); ok(!/\bbadge\d|initials\(/.test(require('fs').readFileSync(require('./rt.js').SRC + '/Accounts.dc.html', 'utf8')), 'the Accounts board no longer builds letters for the circles'); });
j('ID check icon: the person in the magnifying glass is the outlined person of the account lists (build 833)', W => { const v = require('fs').readFileSync(require('./rt.js').SRC + '/Verifying.dc.html', 'utf8'); const m = /<svg[^>]*data-icon="idcheck"[^>]*>.*?<\/svg>/.exec(v); ok(!!m, 'the Verifying board holds the ID check icon'); const g = m ? m[0] : ''; ok(/<circle cx="47" cy="42.57" r="3.65" stroke="#101A3C" stroke-width="2.5">/.test(g), 'the head is an outlined circle'); ok(/<path d="M39.9 54.28c[^"]*" stroke="#101A3C" stroke-width="2.5" stroke-linecap="round"/.test(g), 'the shoulders are an open line'); ok(!/fill="#101A3C"/.test(g), 'no filled navy shape is left in the icon'); jump(W, 'R14'); ok(W.all(x => x.attrs && x.attrs['data-icon'] === 'idcheck').length === 1, 'R14 shows the ID check icon while it verifies'); });
j('Build 835: R3 headline, checklist icons from the icon set, room in the ID forms, drawings centred between their neighbours', W => { const fs = require('fs'), SRC = require('./rt.js').SRC, rd = n => fs.readFileSync(SRC + '/' + n + '.dc.html', 'utf8'), cnt = (t, re) => (t.match(re) || []).length; jump(W, 'R3'); at(W, 'account'); sees(W, 'Choose an Account Type'); notSees(W, 'Choose the Account You Want to Register'); const E = ex.start(); go(E, ['ES', 'IR A', ['c', 'R3 ·*']]); at(E, 'account'); sees(E, 'Elige un tipo de cuenta'); notSees(E, 'Elige el tipo de cuenta que quieres registrar'); const v = rd('Verifying'), small = n => new RegExp('width: 40px; height: 40px; margin: -5\\.5px; display: flex"><svg[^>]*data-icon="' + n + '"', 'g'); ok(cnt(v, small('success')) === 4 && cnt(v, small('progress')) === 1 && cnt(v, small('review')) === 1, 'the checklist uses the icon set with its soft ring: 4 checks (2 while the check runs, 2 on the problem result; none on the verified result since 838), 1 spinner, 1 clock (got ' + [cnt(v, small('success')), cnt(v, small('progress')), cnt(v, small('review'))].join(', ') + ')'); ok(!/width: 31px; height: 31px|width: 29px; height: 29px/.test(v), 'no small badge without the ring is left in the checklist'); for (const b of ['Document', 'DocumentBusiness']) { const d = rd(b); ok(cnt(d, /<div data-air aria-hidden="true" style="flex: 1 [01] \d+px;[^"]*max-height: \d+px"><\/div>/g) === 3 && cnt(d, /<div data-air aria-hidden="true" style="flex: 2 0 0px"><\/div>/g) === 1, b + ': three gaps that can open, and the rest of the free space stays above the button'); ok(!/margin: -22px 0 -5px/.test(d), b + ': the intro paragraphs sit 10px under what is above them'); } ok(/flex: 1 1 27px; min-height: 18px/.test(rd('DocumentBusiness')), 'Company form: the gap under the intro can give 9px back on a full screen (R10; 5px in 835, 9px since 842)'); ok(/<div style="flex: 1 1 0; min-height: 0;[^"]*align-items: center; justify-content: center"><img[^>]*data-illus="accounts"/.test(rd('AccountType')), 'R3: the drawing is centred in the space between the Business card and the button'); for (const b of ['Netki', 'Verifying']) ok(/<div aria-hidden="true" style="flex: 58 1 8px; max-height: 66px"><\/div><div style="flex: 280 1 0; min-height: 0;[^"]*"><img[^>]*data-illus="error"/.test(rd(b)), b + ': the Error drawing’s offset is a share of the room (one button or two)'); jump(W, 'P4'); W.advance(7000); ok(W.all(x => x.attrs && x.attrs['data-icon'] === 'success').length === 1, 'P4 after the check: one check mark only, no checklist (838)'); });
j('Build 840: about 5 minutes everywhere, C5 text and a larger drawing, L5 left-aligned without its icon, room between the sections of Funds, text links underlined', W => { const fs = require('fs'), SRC = require('./rt.js').SRC, rd = n => fs.readFileSync(SRC + '/' + n + '.dc.html', 'utf8'), cnt = (t, re) => (t.match(re) || []).length; jump(W, 'R1'); sees(W, 'good lighting and about 5 minutes.'); notSees(W, 'three minutes'); jump(W, 'L1'); sees(W, 'you’ll need your ID, good lighting and about 5 minutes.'); notSees(W, 'three minutes'); jump(W, 'P2'); sees(W, 'To keep your money and your information safe, we need to first verify your identity.'); sees(W, 'You’ll need your DUI, good lighting and about 5 minutes.'); notSees(W, 'The process takes'); notSees(W, '3 minutes'); jump(W, 'C1'); sees(W, 'You’ll also need good lighting and about 5 minutes.'); notSees(W, '3 minutes'); const E = ex.start(); go(E, ['ES', 'IR A', ['c', 'R1 ·*']]); sees(E, 'buena iluminación y unos 5 minutos.'); notSees(E, 'tres minutos'); go(E, ['IR A', ['c', 'P2 ·*']]); sees(E, 'Necesitarás tu DUI, buena iluminación y unos 5 minutos.'); notSees(E, '3 minutos'); for (const b of ['PrivacyRegister', 'PrivacyRegisterEs', 'PrivacyLogin', 'PrivacyLoginEs', 'PhoneChange']) ok(!/(three|tres|\b3) (minutes|minutos)/.test(rd(b)), b + ': no “three minutes” or “3 minutes” is left'); jump(W, 'C5'); sees(W, 'We sent a notification of this change to your old phone number.'); notSees(W, 'From now on'); const r = rd('PhoneChangeResult'); ok(/tap “Changed Your Number\?”\.'/.test(r) && !/okBodyNum|“Changed Your Number\?” again|newPhone/.test(r), 'C5: the line about another account ends at the link’s name, and the screen no longer takes the new number'); ok(/okBody: 'Enviamos una notificación de este cambio a tu número anterior\.'/.test(r) && /toca «¿Cambiaste de número\?»\.'/.test(r), 'C5 Spanish: the same two lines'); ok(/<div aria-hidden="true" style="flex: 0 100 37px; min-height: 12px"><\/div><div style="flex: 1 1 328px; min-height: 0;[^"]*"><img[^>]*data-illus="phone-number-updated"/.test(r), 'C5: the space above the drawing gives way before the drawing shrinks'); jump(W, 'L5'); sees(W, 'Log In Faster Next Time'); const bo = rd('BiometricOffer'); ok(!/<div aria-hidden="true" style="width: 84px; height: 84px; flex: none">/.test(bo), 'L5: no icon above the title'); ok(/font-weight: 600; text-align: left">\{\{t\.title\}\}/.test(bo) && !/top: 144px;[^"]*text-align: center/.test(bo), 'L5: title and text start at the left margin'); for (const [b, n] of [['FundsPersonal', 3], ['FundsBusiness', 1]]) { const f = rd(b); ok(/padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 32px">/.test(f), b + ': sections sit 32px apart'); ok(cnt(f, /<div style="margin-top: -16px; display: flex; flex-direction: column; gap: 8px"/g) === n, b + ': an Other field stays 16px under its question (' + n + ')'); } ok(/text-decoration: underline; text-underline-offset: 3px; cursor: pointer">\{\{t\.cancel\}\}/.test(rd('Profile')), 'A1: Cancel is underlined like Edit and Remove'); ok(cnt(rd('AbroadWeb'), /font-weight: 600; text-decoration: underline; text-underline-offset: 2px">\{\{t\.(privacy|terms)\}\}/g) === 2, 'abroad web page: both footer links are underlined'); for (const b of ['BiometricOffer', 'PhoneChange', 'AccountType', 'PrivacyRegister', 'PrivacyLogin']) ok(!/<h2 style="[^"]*text-align: center/.test(rd(b)), b + ': a screen without a status icon has no centred title'); jumpSub(W, 'L9'); sees(W, 'Choose an Account to Verify'); sees(W, 'Please select the account you want to verify now. You can verify your other account'); notSees(W, 'If you want'); const ac = rd('Accounts'); ok(!/If you want, you can|Si quieres, puedes/.test(ac) && /verifyPick: 'Selecciona la cuenta que quieres verificar ahora\. Puedes verificar tu otra cuenta después de esta\.'/.test(ac), 'L9: both languages and both counts say the other account can be verified after this'); });
j('Build 841: PEP questions are body copy 10px under the title with 32px between sections; One Last Step first line 10px under the title', W => { const fs = require('fs'), SRC = require('./rt.js').SRC, rd = n => fs.readFileSync(SRC + '/' + n + '.dc.html', 'utf8'), cnt = (t, re) => (t.match(re) || []).length; jump(W, 'R18'); at(W, 'pep'); sees(W, 'Are you, or have you been in the last 5 years, a Politically Exposed Person (PEP)?'); const p = rd('Pep'), BODY = 'font-size: 14px; line-height: 18px; letter-spacing: 0\\.02em; color: #121A3A'; ok(cnt(p, new RegExp('<span id="q[12]Label" style="' + BODY + '">', 'g')) === 2 && !/font-size: 16px; font-weight: 600; line-height: 1\.35/.test(p), 'R18: both questions are in the body copy style'); ok(/padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 32px">/.test(p), 'R18: sections sit 32px apart'); ok(/<!-- Q1 -->\n<div style="margin-top: -18px; display: flex; flex-direction: column; gap: 12px">/.test(p), 'R18: the first question sits under the title where body copy sits (10px in 841, 14px since 842)'); ok(/<div role="note" style="margin: -14px 0 8px; /.test(p) && /<p style="margin: 0 0 -5px; [^"]*">\{\{detailsIntro\}\}/.test(p), 'R18: the definition and the details intro keep their distances'); W.click('No'); sees(W, 'Are you the spouse, life partner, a relative up to the second degree or a close associate of a PEP?'); jump(W, 'R19'); at(W, 'declaration'); sees(W, 'One Last Step'); ok(/<p style="margin: -4px 0 0; [^"]*">\{\{t\.intro\}\}/.test(rd('Declaration')), 'R19: the first line sits under the title where body copy sits (10px in 841, 14px since 842)'); });
j('Build 842: the first paragraph 14px under the title on every screen; Support number rows built like the account rows', W => { const fs = require('fs'), SRC = require('./rt.js').SRC, rd = n => fs.readFileSync(SRC + '/' + n + '.dc.html', 'utf8'), cnt = (t, re) => (t.match(re) || []).length; const left = /<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">[^<]*<\/h2>\n<p style="margin: (\d+)px 0 0;/g, status = /<h2 style="margin: 24px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">[^<]*<\/h2>\n<p (?:role="alert" )?style="margin: (\d+)px 0 0;/g; for (const [b, n] of [['Accounts', 1], ['BiometricOffer', 1], ['PinEnter', 1], ['PinNew', 1], ['Unlock', 1]]) { const g = [...rd(b).matchAll(left)].map(m => m[1]); ok(g.length === n && g.every(x => x === '14'), b + ': the first paragraph sits 14px under the title (got ' + g.join(', ') + ')'); } for (const [b, n] of [['Outcome', 3], ['PhoneChangeResult', 2], ['PinDone', 1], ['ReviewStatus', 1], ['Verifying', 4], ['Netki', 1]]) { const g = [...rd(b).matchAll(status)].map(m => m[1]); ok(g.length === n && g.every(x => x === '14'), b + ': the text sits 14px under the title on every result (got ' + g.join(', ') + ')'); } for (const b of ['Document', 'DocumentBusiness']) { const d = rd(b); ok(/<\/sc-if>\n<p style="margin: 14px 0 0; [^"]*">\{\{introText\}\}/.test(d) && /<div role="alert" style="margin: 32px 0 -4px; /.test(d), b + ': the intro sits 14px under the title, and 10px under the expired-ID notice when that shows'); } ok(/<h2 style="margin: 0 0 4px; [^"]*">\{\{t\.h2\}\}/.test(rd('PhoneChange')), 'P2, C1: the title carries the 4px, so the account line or the body sits 14px under it'); ok(cnt(rd('Phone'), /<p style="margin: 2px 0 28px; /g) === 2 && /<h2 style="margin: 0 0 12px; /.test(rd('Phone')), 'Your Phone Number: 12px + 2px = 14px (it was 8px)'); ok(/<h2 style="margin: 0 0 14px; /.test(rd('Otp')), 'SMS code: 14px (it was 12px)'); ok(/<p style="margin: -18px 0 -5px; /.test(rd('FundsBusiness')) && /<p style="margin: -18px 0 -5px; /.test(rd('Address')), 'R17, R8: the intro sits 14px under the title in a form with 32px sections'); for (const b of ['PrivacyRegister', 'PrivacyRegisterEs', 'PrivacyLogin', 'PrivacyLoginEs']) ok(/<\/h1>\s*<div style="margin: 14px 0 0; font-size: 14px; line-height: 18px;/.test(rd(b)), b + ': the text sits 14px under the title'); ok(/<p style="margin: 14px 0 0; [^"]*">\{\{duBody\}\}/.test(rd('Main')), 'L15: the text sits 14px under the title'); ok(/flex: 1 1 27px; min-height: 18px/.test(rd('DocumentBusiness')), 'R10: the company form gives the 4px back so the date fields stay clear of the buttons'); for (const b of ['ReviewStatus', 'PhoneChangeResult', 'Outcome']) { const t = rd(b); ok(cnt(t, /<a href="tel:[^"]*" target="_blank" rel="noopener" data-support-row style="[^"]*min-height: 72px;[^"]*">\n<span aria-hidden="true" style="width: 40px; height: 40px; flex: none; border-radius: 999px;[^"]*"><svg width="20" height="20"/g) === 3, b + ': three Support rows, each with the phone in a circle'); ok(cnt(t, /<\/span><\/span>\n<svg aria-hidden="true" width="18" height="18"[^>]*><path d="M9 6l6 6-6 6"><\/path><\/svg>\n<\/a>/g) === 3 && !/min-height: 64px/.test(t), b + ': each row ends in the chevron of the account rows, and no old row is left'); ok(/margin-top: 20px; text-align: left">\n<div style="display: flex; flex-direction: column; gap: 16px">/.test(t), b + ': rows 16px apart, 20px under the text'); } jump(W, 'L14'); at(W, 'reviewStatus'); sees(W, 'El Salvador'); sees(W, '+503 2211-9990'); jump(W, 'P7'); sees(W, 'We Could Not'); sees(W, '+1 (210) 756-2362'); });
j('Build line and change log name the current build', W => { sees(W, BUILD_LINE); go(W, [['c', 'CHANGE LOG*']]); const rows = W.root.__vals.logRows || []; ok(rows.length > 5, 'change log rows: ' + rows.length); ok(new RegExp('b' + BUILD_N + ' ').test(JSON.stringify(rows[0])), 'first change-log entry should be the current build: ' + JSON.stringify(rows[0]).slice(0, 120)); for (let b = 739; b <= BUILD_N; b++) ok(JSON.stringify(rows).indexOf('b' + b + ' ') >= 0, 'change log has b' + b); });
j('Testing guide: 8 cards forward and back, then closes', W => { for (let i = 1; i <= 8; i++) { sees(W, i + ' of 8'); if (i < 8) W.click('Next'); } const acts = W.clickables().map(W.label); const done = acts.find(l => /^(Done|Finish|Start|Close|Got it|Let’s go)/.test(l)) || 'Next'; W.click(done); ok(!W.root.state.tourOpen, 'tour closes at the end (clicked ' + done + ')'); }, { tour: true });
j('SCREEN NAME tag shows the JUMP label', W => { jump(W, 'R6'); go(W, ['SCREEN NAME']); sees(W, 'COPIED'); ok(W.clipboard === 'R6 · Create PIN · ' + BUILD_TAG, 'copied tag is “' + W.clipboard + '”'); W.advance(4000); sees(W, 'SCREEN NAME'); });

let checks = 0, bad = 0; res.forEach(r => { checks += r.checks; if (r.fails.length) bad++; });
console.log('JOURNEYS: ' + res.length + ' journeys, ' + checks + ' checks, ' + bad + ' with failures');
res.forEach(r => { if (r.info) console.log(' i ' + r.name + ' → ' + r.info); if (r.fails.length) { console.log(' ✗ ' + r.name); r.fails.forEach(f => console.log('     - ' + f.slice(0, 700))); } else if (process.argv[2] === '-v') console.log(' ✓ ' + r.name + ' (' + r.checks + ')'); });
