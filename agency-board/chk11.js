const {chromium}=require('playwright');const fs=require('fs');
const B=(s,w)=>'data:font/woff2;base64,'+fs.readFileSync('/home/claude/illus/node_modules/@fontsource/lato/files/lato-'+s+'-'+w+'-normal.woff2').toString('base64');
const face=[400,700,900].map(w=>['latin','latin-ext'].map(s=>`@font-face{font-family:'Lato';font-weight:${w};font-style:normal;src:url(${B(s,w)}) format('woff2');unicode-range:${s==='latin'?'U+0000-00FF,U+2000-206F,U+2212':'U+0100-024F'}}`).join('')).join('');
(async()=>{const b=await chromium.launch();
for(const f of fs.readdirSync('pub11').filter(x=>x.endsWith('.html'))){const P=/P\d_/.test(f);const w=f.includes('P0_')?2990:P?640:390,h=f.includes('P0_')?840:844;const p=await b.newPage({viewport:{width:w,height:h}});const t=fs.readFileSync('pub11/'+f,'utf8');const hh=t.slice(t.indexOf('</helmet>')+9,t.lastIndexOf('</x-dc>'));await p.setContent(`<html><head><style>${face}body{margin:0}button{font-family:inherit}</style></head><body>${hh}</body></html>`);await p.evaluate(()=>document.fonts.ready);
 const m=await p.evaluate(()=>{let m=0;const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=tw.nextNode()){if(!n.nodeValue.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.bottom>m)m=q.bottom}return [Math.round(m),document.fonts.check('700 13px Lato')]});
 if(P)console.log(f,'lowest text',m[0],'of',h,m[0]>h-20?'  <<< TIGHT/OVER':'','lato',m[1]);await p.screenshot({path:'shots/11_'+f+'.png'});await p.close();}
await b.close()})();
