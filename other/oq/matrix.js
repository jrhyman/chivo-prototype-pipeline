const fs=require('fs');const sweep=require('./sweep.json'),STR=require('./str.json');
const chrome=t=>/^\[aria\] (Demo|Jump to a section|Show |Test pills|Language$)/.test(t)||/^(JUMP|IR A|SCREEN NAME|PANTALLA|DEV|CHANGE LOG|Master Prototype|ES|EN|REGISTRO DE CAMBIOS|Prototipo maestro)$/.test(t)||/^build \d+/.test(t)||/^[A-ZÁÉÍÓÚÑ0-9’'.\- ]+: [A-ZÁÉÍÓÚÑ0-9’'.\- ]+$/.test(t)||/^PILLS|^PASTILLAS/.test(t);
const hasLetters=t=>/[A-Za-zÁÉÍÓÚÑáéíóúñ]{2}/.test(t.replace(/^\[(aria|placeholder)\] /,''));
// index STR by en text -> board,key
const idx={};for(const b in STR)for(const x of STR[b])if(typeof x.en==='string'){(idx[x.en.trim()]=idx[x.en.trim()]||[]).push({b,k:x.k});}
const typeOf=(b,k)=>b==='Netki'&&!/^(out|tryAgain|exit)/.test(k)?'Netki SDK stand-in (Netki owns this text)':/^(ios|and)[A-Z]/.test(k)?'Phone system dialog (Apple / Google own this text)':/^sms|^chip/.test(k)?'Simulated SMS / keyboard':'App copy';
const byScreen=[];const uniq=new Map();const boardRows={};
const add=(en,es,screen,state,type)=>{const key=en+'\u0001'+es;let u=uniq.get(key);if(!u){u={en,es,screens:[],states:new Set(),type};uniq.set(key,u);}if(!u.screens.includes(screen))u.screens.push(screen);u.states.add(state);};
let dropped=[];
const screenBoards={};for(const o of sweep)for(const raw of o.en){const en=raw.replace(/^\[\w+\] /,'');const h=idx[en];if(h&&h.length===1&&en.length>3){(screenBoards[o.id]=screenBoards[o.id]||new Set()).add(h[0].b);(boardRows[h[0].b]=boardRows[h[0].b]||new Set()).add(o.id);}}
for(const o of sweep){const seen=new Set();for(let i=0;i<o.en.length;i++){let en=o.en[i],es=o.es[i];if(chrome(en)){dropped.push(en);continue;}if(!hasLetters(en)&&!hasLetters(es))continue;if(en===es&&!/ /.test(en.replace(/^\[\w+\] /,''))&&!idx[en])continue; // identical single tokens (names, DUI) not in STR
  const kind=/^\[aria\]/.test(en)?'Screen-reader label':/^\[placeholder\]/.test(en)?'Placeholder':'Text';en=en.replace(/^\[\w+\] /,'');es=es.replace(/^\[\w+\] /,'');
  const k=en+'|'+es;if(seen.has(k))continue;seen.add(k);
  const hit0=idx[en];const sb=screenBoards[o.id]||new Set();const hit=hit0&&(hit0.filter(h=>sb.has(h.b)).length?hit0.filter(h=>sb.has(h.b)):hit0);const type=hit?typeOf(hit[0].b,hit[0].k):'App copy';
  byScreen.push({id:o.id,screen:o.label,order:seen.size,kind,en,es,type});add(en,es,o.id,'Opening state',kind==='Text'?type:kind+' · '+type);}}
// other states: STR pairs not seen
const seenPairs=new Set([...uniq.keys()]);let other=0;const otherRows=[];
for(const b in STR){const rows=boardRows[b]?[...boardRows[b]]:[];for(const x of STR[b]){if(typeof x.en!=='string'||!x.en.trim())continue;const en=x.en.trim(),es=String(x.es).trim();if(seenPairs.has(en+'\u0001'+es))continue;if(!hasLetters(en)&&!hasLetters(es))continue;
  const type=typeOf(b,x.k);const where=rows.length?rows.join(', '):'('+b+')';otherRows.push({b,where,k:x.k,en,es,type});const key=en+'\u0001'+es;let u=uniq.get(key);if(!u){u={en,es,screens:[],states:new Set(),type};uniq.set(key,u);}rows.forEach(r=>{if(!u.screens.includes(r))u.screens.push(r);});if(!rows.length)u.screens.push('('+b+')');u.states.add('Other state: '+x.k);other++;}}
// inconsistency: same en, different es (case-sensitive), and reverse
const enMap={},esMap={};for(const u of uniq.values()){(enMap[u.en.toLowerCase()]=enMap[u.en.toLowerCase()]||new Set()).add(u.es);(esMap[u.es.toLowerCase()]=esMap[u.es.toLowerCase()]||new Set()).add(u.en);}
const list=[...uniq.values()].map(u=>{const a=[...enMap[u.en.toLowerCase()]].filter(x=>x!==u.es),b=[...esMap[u.es.toLowerCase()]].filter(x=>x!==u.en);let note='';if(a.length)note+='Same English is also translated as: '+a.map(x=>'“'+x+'”').join(' / ')+'. ';if(b.length)note+='Same Spanish also stands for: '+b.map(x=>'“'+x+'”').join(' / ')+'.';return {en:u.en,es:u.es,screens:u.screens.join(', '),state:[...u.states].map(s=>s.replace('Other state: ','Other state · ')).slice(0,4).join('; '),type:u.type,note:note.trim()};});
const order=s=>{const m=/^([WRLAPC])(\d*)/.exec(s.screens)||['','Z','99'];return 'WRLAPC'.indexOf(m[1])*100+(+m[2]||0);};
list.sort((a,b)=>order(a)-order(b));
fs.writeFileSync('matrix.json',JSON.stringify({list,byScreen,otherRows}));
console.log('unique pairs',list.length,'| by-screen rows',byScreen.length,'| other-state strings',other,'| with consistency note',list.filter(x=>x.note).length);
console.log('types',JSON.stringify(list.reduce((a,x)=>(a[x.type]=(a[x.type]||0)+1,a),{})));
console.log('dropped chrome sample',[...new Set(dropped)].slice(0,60).join(' | '));
console.log('unparented boards',[...new Set(otherRows.filter(r=>r.where.startsWith('(')).map(r=>r.b))].join(','));
console.log(list.filter(x=>x.note).slice(0,12).map(x=>x.en+' → '+x.es+' :: '+x.note).join('\n'));
console.log('ALLCAPS kept:',list.filter(x=>x.en===x.en.toUpperCase()).map(x=>x.en).slice(0,40).join(' | '));
