const fs=require('fs');const {makeWorld,SRC}=require('/home/claude/suite/rt.js');
const names=fs.readdirSync(SRC).filter(f=>f.endsWith('.dc.html')).map(f=>f.replace('.dc.html',''));
const flat=(o,pre,out)=>{for(const k of Object.keys(o||{})){const v=o[k];if(v&&typeof v==='object')flat(v,pre+k+'.',out);else out[pre+k]=v;}return out;};
const all={};
for(const n of names){const b=makeWorld().board(n);if(b.STR&&b.STR.en){const en=flat(b.STR.en,'',{}),es=flat(b.STR.es,'',{});all[n]=Object.keys(en).map(k=>({k,en:en[k],es:es[k]}));}
 else console.log(n,'keys on board object:',Object.keys(b).slice(0,30).join(','));}
fs.writeFileSync('/home/claude/oq/str.json',JSON.stringify(all,null,1));
for(const n of ['Otp','Netki','Home']) console.log(n,all[n].slice(0,200).map(r=>r.k+'='+String(r.en).slice(0,40)).join(' | ').slice(0,1800),'\n');
