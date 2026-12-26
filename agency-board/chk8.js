const {chromium}=require('playwright');const fs=require('fs');
const F='file:///home/claude/illus/node_modules/@fontsource/lato/files/';
const face=[400,700,900].map(w=>`@font-face{font-family:'Lato';font-weight:${w};src:url(${F}lato-latin-${w}-normal.woff2) format('woff2')}`).join('');
(async()=>{const b=await chromium.launch();
for(const [f,w,h] of [['P0_Brief.dc.html',2990,700],['P3_Error.dc.html',640,844],['A05_Identitycheckunavailableouta.dc.html',390,844],['A06_IDcheckdocumentexpired.dc.html',390,844]]){const p=await b.newPage({viewport:{width:w,height:h}});const t=fs.readFileSync('pub8/'+f,'utf8');const hh=t.slice(t.indexOf('</helmet>')+9,t.indexOf('</x-dc>'));await p.setContent(`<html><head><style>${face}body{margin:0}button{font-family:inherit}</style></head><body>${hh}</body></html>`);await p.evaluate(()=>document.fonts.ready);
 const m=await p.evaluate(()=>{let m=0;for(const el of document.querySelectorAll('p,span,h2,div')){if(!el.textContent.trim())continue;const r=el.getBoundingClientRect();if(r.height&&r.bottom>m)m=r.bottom}return m});
 console.log(f,'lowest text bottom',Math.round(m),'of',h);await p.screenshot({path:'shots/8_'+f+'.png'});await p.close();}
await b.close()})();
