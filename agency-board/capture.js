const fs=require('fs');const ex=require('/home/claude/suite/ex.js');
const VOID=new Set(['img','br','input','hr','path','circle','rect','line','polyline','polygon','ellipse','stop','use']);
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const escA=s=>String(s).replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
function txt(v){return v.text!=null?v.text:(v.children||[]).map(txt).join(' ');}
function ser(v){
  if(v.text!=null)return esc(v.text);
  const a=v.attrs||{};
  if(a['data-tip']!==undefined)return '';
  if(v.tag==='p'&&/^(Master Prototype|Prototipo maestro|build \d+|compilación \d+)/.test(txt(v).trim()))return '';
  let tag=v.tag==='dc-import'?'div':v.tag;
  let at='';
  if(v.tag==='dc-import')at=' style="display:contents"';
  else for(const k in a){const val=a[k];if(typeof val==='function'||val===false||val==null)continue;if(/^on[A-Z]/.test(k)||k==='ref'||k==='key')continue;at+=' '+k+(val===true?'':'="'+escA(val)+'"');}
  const kids=(v.children||[]).map(ser).join('');
  if(tag==='div'&&!kids.trim()&&v.tag!=='dc-import'&&(v.children||[]).length&&(v.children||[]).every(c=>c.text==null&&(c.attrs||{})['data-tip']!==undefined))return '';
  if(tag==='select'){ // show selected option text as static
  }
  if(VOID.has(tag)&&!kids)return '<'+tag+at+'>'+(['path','circle','rect','line','polyline','polygon','ellipse','stop','use'].includes(tag)?'</'+tag+'>':'');
  return '<'+tag+at+'>'+kids+'</'+tag+'>';
}
const board=W=>{let n=null;(function w(l){for(const v of l){if(v.text!=null)continue;if(v.tag==='dc-import'&&!n)n=v.attrs.name;w(v.children||[]);}})(W.tree);return n||'Main';};
const snap=(W)=>({html:W.tree.map(ser).join(''),text:W.tree.map(txt).join(' ').replace(/\s+/g,' '),board:board(W),where:W.where()});
const isPill=v=>(v.attrs||{})['data-tip']!==undefined&&/^[A-ZÁÉÍÓÚÑ0-9’'. \-]+: /.test(W_label(v));
let W_label;
const out=[];const seen=new Set();
const add=(row,state,W)=>{W.errors=[];const s=snap(W);const key=s.board+'|'+s.html.replace(/\d{6}/g,'#').length+'|'+s.text.replace(/\d/g,'#').slice(0,4000);if(seen.has(key))return;seen.add(key);out.push(Object.assign({row,state},s));};
let W=ex.start();W.click('JUMP');
const rows=W.clickables().map(W.label).filter(x=>/^(W|[RLAPC]\d+) [·↳]/.test(x)).map(x=>x.replace(/ · NEW$/,''));
const open=(id)=>{const w=ex.start();w.click('JUMP');w.click(w.clickables().map(w.label).find(x=>x.split(' ')[0]===id));return w;};
for(const r of rows){const id=r.split(' ')[0];
  let w=open(id);W_label=w.label;w.advance(300);add(r,'opens',w);w.advance(7000);add(r,'after a few seconds',w);
  // pills, one at a time
  w=open(id);W_label=w.label;w.advance(300);
  const pills=w.clickables().filter(v=>(v.attrs||{})['data-tip']!==undefined).map(w.label).filter(l=>/^[A-ZÁÉÍÓÚÑ0-9’'. \-]+: /.test(l)&&!/^(PILLS|RE-KYC|DEVICE)/.test(l));
  for(const p0 of pills){const name=p0.split(':')[0];
    let w2=open(id);W_label=w2.label;w2.advance(300);
    for(let i=0;i<7;i++){const cur=w2.clickables().map(w2.label).find(l=>l.startsWith(name+':'));if(!cur)break;try{w2.click(cur);}catch(e){break;}w2.advance(300);const now=w2.clickables().map(w2.label).find(l=>l.startsWith(name+':'))||'';add(r,now,w2);w2.advance(7000);add(r,now+', after a few seconds',w2);if(now===p0)break;}
  }
}
fs.writeFileSync('states.json',JSON.stringify(out));
console.log(out.length,'distinct states;',[...new Set(out.map(o=>o.board))].length,'boards');
const by={};out.forEach(o=>by[o.board]=(by[o.board]||0)+1);console.log(JSON.stringify(by));
