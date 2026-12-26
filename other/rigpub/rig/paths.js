exports.toOtp = ['Register',['t',0,true],['t',1,true],'Continue',['t','Phone number','70001234'],'Next'];
exports.code = ['1','2ABC','3DEF','4GHI','5JKL','6MNO'];
exports.toAccount = [...exports.toOtp, ...exports.code, 3000];
exports.toPin = [...exports.toAccount,'Next','FILL: VALID','Continue',3000];
exports.pin = ['1','3','5','7','9','0'];
exports.toContact = [...exports.toPin, ...exports.pin, 2000, ...exports.pin, 3000];
// Contact as a resident of El Salvador (FILL: VALID on Contact fills a user who lives abroad, and that registration ends under review since build 777), then the address.
exports.addr = W => { W.type(0, 'SV-SS'); W.type(1, 'San'); W.advance(300); const o = W.all(v => v.attrs.role === 'option' && typeof v.attrs.onMouseDown === 'function'); W.fire(o[0], 'onMouseDown'); W.advance(300); const ai = W.inputs().findIndex(i => /Col\. Las Flores/.test(i.attrs.placeholder || '')); W.type(ai, 'Col. Escalón, Calle 3, casa 12'); W.advance(200); };
exports.toScan = [...exports.toContact,'Continue',500,exports.addr,'Continue',2000];
exports.ack = [['t',0,true],['t',1,true],'Continue'];
exports.phone = [['t','Phone number','70001234'],'Next'];
