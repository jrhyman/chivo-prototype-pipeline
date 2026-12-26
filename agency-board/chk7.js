const {chromium}=require('playwright');const fs=require('fs');
const F='file:///home/claude/illus/node_modules/@fontsource/lato/files/';
const face=[400,700,900].map(w=>`@font-face{font-family:'Lato';font-weight:${w};src:url(${F}lato-latin-${w}-normal.woff2) format('woff2')}`).join('');
(async()=>{const b=await chromium.launch();
for(const [f,w,h] of [['P0_Brief.dc.html',2990,700],['P1_Accounts.dc.html',640,844],['P3_Error.dc.html',640,844],['P6_Other.dc.html',640,844]]){const p=await b.newPage({viewport:{width:w,height:h}});const t=fs.readFileSync('pub7/'+f,'utf8');const hh=t.slice(t.indexOf('</helmet>')+9,t.indexOf('</x-dc>'));await p.setContent(`<html><head><style>${face}body{margin:0}</style></head><body>${hh}</body></html>`);await p.evaluate(()=>document.fonts.ready);
 const over=await p.evaluate(()=>{const r=document.body.firstElementChild;let m=0;for(const el of r.querySelectorAll('*')){const q=el.getBoundingClientRect();m=Math.max(m,q.bottom);}return [r.getBoundingClientRect().height,Math.round(m)];});console.log(f,'height,content bottom',over);
 await p.screenshot({path:'shots/p_'+f+'.png'});await p.close();}
await b.close();})();
