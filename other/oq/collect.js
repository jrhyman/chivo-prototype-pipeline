const fs=require('fs');const ex=require('/home/claude/suite/ex.js');const {makeWorld,SRC}=require('/home/claude/suite/rt.js');
let seed=20261212;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};const pick=a=>a[Math.floor(rnd()*a.length)];
const FRAME=/^(JUMP|SCREEN NAME|PILLS: ON|PILLS: OFF|DEV|CHANGE LOG|COPIED|GUIDE|ES|EN|×)$/;
const got={};const roles={};
const grab=(W,where)=>{for(const v of W.clickables()){const t=W.text(v);if(!t||FRAME.test(t)||/^[A-Z0-9’'.\- ]+: [A-Z0-9’'.\- ]+$/.test(t))continue;const role=v.attrs.role||'';const key=v.tag+(role?'/'+role:'');(got[t]=got[t]||new Set()).add(key);(roles[t]=roles[t]||new Set()).add(where);}};
const vals=['70001234','7','','11111111-1','a@b.co','no-es-correo','María','123456','000000','sv','otro'];
for(let r=0;r<700;r++){const W=ex.start();try{
 if(rnd()<0.85){W.click('JUMP');const rows=W.clickables().filter(v=>/^(W|[RLAPC]\d+) [·↳]/.test(W.label(v)));W.click(pick(rows));}
 for(let s=0;s<90;s++){grab(W,W.where());const x=rnd();
  if(x<0.12)W.advance(pick([200,1500,4000,31000]));
  else if(x<0.27&&W.inputs().length){const ins=W.inputs().filter(i=>i.attrs.disabled!==true);if(ins.length){const i=pick(ins);let v=pick(vals);if(i.tag==='select'){const o=W.all(o=>o.tag==='option',i.children);if(o.length)v=pick(o).attrs.value;}if(i.attrs.type==='checkbox'||i.attrs.type==='radio')v=true;W.type(W.inputs().indexOf(i),v);}}
  else{const c=W.clickables().filter(v=>v.attrs.disabled!==true&&!/^(ES|EN)$/.test(W.label(v))&&v.tag!=='a');if(!c.length)break;const body=c.filter(v=>!FRAME.test(W.label(v)));W.click((body.length&&rnd()<0.93)?pick(body):pick(c));}
  W.errors=[];W.missing.clear&&W.missing.clear();}
 }catch(e){}}
// static variants too
const names=fs.readdirSync(SRC).filter(f=>f.endsWith('.dc.html')).map(f=>f.replace('.dc.html',''));
for(const name of names){const probe=makeWorld().board(name);const enums=Object.keys(probe.propDefs).filter(k=>probe.propDefs[k]&&Array.isArray(probe.propDefs[k].options)&&k!=='lang'&&k!=='navy');const sets=[{}];enums.forEach(k=>probe.propDefs[k].options.forEach(v=>sets.push({[k]:v})));
 for(const set of sets){try{const W=makeWorld({defaults:true});W.mount(name,Object.assign({lang:'en',report:()=>{}},set));W.advance(4000);grab(W,name);}catch(e){}}}
const out=Object.keys(got).map(t=>({t,kinds:[...got[t]],where:[...roles[t]].slice(0,6)}));
fs.writeFileSync('clicks.json',JSON.stringify(out));
console.log(out.length,'distinct clickable texts');
const kinds={};out.forEach(o=>o.kinds.forEach(k=>kinds[k]=(kinds[k]||0)+1));console.log(kinds);
