const {chromium}=require('playwright');const fs=require('fs');
const F='file:///home/claude/illus/node_modules/@fontsource/lato/files/';
const face=[400,700,900].map(w=>`@font-face{font-family:'Lato';font-weight:${w};src:url(${F}lato-latin-${w}-normal.woff2) format('woff2')}`).join('');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});
for(const f of fs.readdirSync('pub3').filter(x=>x.endsWith('.html'))){const t=fs.readFileSync('pub3/'+f,'utf8');const h=t.slice(t.indexOf('</helmet>')+9,t.indexOf('</x-dc>'));await p.setContent(`<html><head><style>${face}body{margin:0}button{font-family:inherit}</style></head><body>${h}</body></html>`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'shots/i_'+f+'.png'});}
await b.close();})();
