const fs=require('fs');const {makeWorld,SRC}=require('/home/claude/suite/rt.js');
const names=fs.readdirSync(SRC).filter(f=>f.endsWith('.dc.html')).map(f=>f.replace('.dc.html',''));
const flat=(o,pre,out)=>{for(const k of Object.keys(o||{})){const v=o[k];if(v&&typeof v==='object')flat(v,pre+k+'.',out);else out[pre+k]=v;}return out;};
let tot=0;
for(const n of names){const b=makeWorld().board(n);const t=fs.readFileSync(SRC+'/'+n+'.dc.html','utf8');
 const en=b.STR&&b.STR.en?flat(b.STR.en,'',{}):{};const ks=Object.keys(en);tot+=ks.length;
 const rep=t.indexOf('report()');const Lall=(t.match(/\bL\('/g)||[]).length;
 // L( calls outside report(): rough = those before report() or after renderVals
 const rv=t.indexOf('renderVals()');const Lrv=rv>0?(t.slice(rv).match(/\bL\('/g)||[]).length:0;
 const types=[...new Set(ks.map(k=>typeof en[k]))].join(',');
 console.log(n.padEnd(22),'STR',String(ks.length).padStart(4),types.padEnd(18),'L() total',String(Lall).padStart(4),'in/after renderVals',Lrv,'| other tables:',(t.match(/^var ([A-Z_]{3,}) =/gm)||[]).join(' '));}
console.log('total STR keys',tot);
