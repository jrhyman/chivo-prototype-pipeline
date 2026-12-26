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

const rowsEN=(()=>{const w=ex.start();w.click('JUMP');return w.clickables().map(w.label).filter(x=>/^(W|[RLAPC]\d+) [·↳]/.test(x)).map(x=>x.replace(/ · NEW$/,''));})();const rowsES=(()=>{const w=ex.start();w.click('ES');w.click('IR A');return w.clickables().map(w.label).filter(x=>/^(W|[RLAPC]\d+) [·↳]/.test(x)).map(x=>x.replace(/ · (NEW|NUEVO)$/,''));})();const T=rowsEN.map(r=>[r.split(' ')[0],r.split(' ')[0],'opens']);
const st=JSON.parse(fs.readFileSync('states.json','utf8'));
const open=(id,es)=>{const w=ex.start();if(es)w.click('ES');w.click(es?'IR A':'JUMP');w.click(w.clickables().map(w.label).find(x=>x.split(' ')[0]===id));return w;};
const out=[];
for(const [f,id,state] of T){
  const wait=/after a few seconds$/.test(state);const pill=state.replace(/,? ?after a few seconds$/,'');
  const w=open(id);w.advance(300);const e=open(id,true);e.advance(300);
  if(pill&&pill!=='opens'){const name=pill.split(':')[0];for(let i=0;i<8;i++){const ls=w.clickables().map(w.label);const k=ls.findIndex(l=>l.startsWith(name+':'));if(k<0)throw new Error('no pill '+pill);
    const le=e.clickables().map(e.label);w.click(ls[k]);w.advance(300);e.click(le[k]);e.advance(300);if(w.clickables().map(w.label).find(l=>l.startsWith(name+':'))===pill)break;w.advance(7000);e.advance(7000);}}
  if(wait){w.advance(7000);e.advance(7000);}
  w.errors=[];e.errors=[];const en=snap(w);const ref=st.find(s=>s.row.split(' ')[0]===id&&s.state===state);
  const es=snap(e);
  out.push({f,id,row:rowsES.find(x=>x.split(' ')[0]===id)||id,state,html:es.html,enSame:!!ref&&ref.html===en.html});
  console.log(f,id,state,'| EN==earlier:',!!ref&&ref.html===en.html,'|',es.text.replace(/^.*?(?=[A-ZÁÉÍÓÚ¿¡][a-záéíóúñ])/,'').slice(0,80));
}
fs.writeFileSync('fig/states_es_all.json',JSON.stringify(out));
