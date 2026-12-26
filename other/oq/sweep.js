const fs=require('fs');const ex=require('/home/claude/suite/ex.js');
const texts=W=>{const out=[];(function walk(l){for(const v of l){if(v.text!=null){const s=String(v.text).replace(/\s+/g,' ').trim();if(s)out.push(s);}else{ if(v.attrs&&v.attrs.placeholder)out.push('[placeholder] '+v.attrs.placeholder); if(v.attrs&&v.attrs['aria-label'])out.push('[aria] '+v.attrs['aria-label']); walk(v.children||[]);}}})(W.tree);return out;};
let W=ex.start();W.click('JUMP');const rows=W.clickables().map(W.label).filter(x=>/^(W|[RLAPC]\d+) [·↳]/.test(x)).map(x=>x.replace(/ · NEW$/,''));
console.log(rows.length,'rows');
const res=[];
for(const r of rows){const id=r.split(' ')[0];const o={id,label:r};
 for(const lang of ['en','es']){const w=ex.start();if(lang==='es')w.click('ES');w.click(lang==='es'?'IR A':'JUMP');const lab=w.clickables().map(w.label).find(x=>x.split(' ')[0]===id);w.click(lab);w.advance(3000);o[lang]=texts(w);o[lang+'label']=lab.replace(/ · (NEW|NUEVO)$/,'');}
 res.push(o);}
fs.writeFileSync('/home/claude/oq/sweep.json',JSON.stringify(res));
console.log(res.slice(0,3).map(o=>o.id+' en '+o.en.length+' es '+o.es.length+' | '+o.eslabel).join('\n'));
console.log(JSON.stringify(res[0].en).slice(0,1500));
