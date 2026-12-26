const fs=require('fs');const {makeWorld}=require('/home/claude/suite/rt.js');const ex={start(){const W=makeWorld();W.mount('Main',{});return W;}};
const src=fs.readFileSync('capture.js','utf8');eval(src.slice(src.indexOf('const VOID'),src.indexOf('const board=')).replace(/const (VOID|esc|escA)=/g,'var $1='));
let W=ex.start();console.log('errors',JSON.stringify(W.errors||[]).slice(0,300));
const labels=()=>W.clickables().map(W.label);console.log('clickables',labels().slice(0,10));
const h1=W.tree.map(ser).join('');fs.writeFileSync('rig_en.html',h1);console.log('EN len',h1.length,'imports rendered',(h1.match(/display:contents/g)||[]).length,/Accounts illustration/.test(h1),/Ilustración de cuentas/.test(h1));
W.click('Español');const h2=W.tree.map(ser).join('');fs.writeFileSync('rig_es.html',h2);console.log('ES len',h2.length,(h2.match(/display:contents/g)||[]).length,/Accounts illustration/.test(h2),/Ilustración de cuentas/.test(h2),'errors',JSON.stringify(W.errors||[]).slice(0,300));
W.click('English');console.log('back to EN',/Accounts illustration/.test(W.tree.map(ser).join('')));
