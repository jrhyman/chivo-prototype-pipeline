const {chromium}=require('playwright');const fs=require('fs');
const T=JSON.parse(fs.readFileSync('states_es.json','utf8'));const all=JSON.parse(fs.readFileSync('states.json','utf8'));const states=T.map(x=>Object.assign({},all.find(s=>s.row.split(' ')[0]===x.id&&s.state===x.state),{f:x.f}));
const B=(s,w)=>'data:font/woff2;base64,'+fs.readFileSync('/home/claude/illus/node_modules/@fontsource/lato/files/lato-'+s+'-'+w+'-normal.woff2').toString('base64');
const face=[400,700,900].map(w=>['latin','latin-ext'].map(s=>`@font-face{font-family:'Lato';font-weight:${w};font-style:normal;src:url(${B(s,w)}) format('woff2');unicode-range:${s==='latin'?'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD':'U+0100-024F,U+0259,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF,U+2113,U+2C60-2C7F,U+A720-A7FF'}}`).join('')).join('');
const page_html=h=>`<!doctype html><html><head><meta charset="utf-8"><style>${face}body{margin:0}button{font-family:inherit}</style></head><body>${h}</body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const res=[];
for(let i=0;i<states.length;i++){const s=states[i];await p.setContent(page_html(s.html),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 if(i===0)console.log('LATO loaded:',await p.evaluate(()=>[...document.fonts].map(f=>f.status).join(',')));const m=await p.evaluate(()=>{const H=844,Wd=390;const iv=[];const add=(r)=>{if(r.width<2||r.height<2)return;if(r.right<=0||r.left>=Wd)return;const t=Math.max(0,r.top),bt=Math.min(H,r.bottom);if(bt-t>0)iv.push([t,bt]);};
  const vis=el=>{for(let e=el;e&&e!==document.body;e=e.parentElement){const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0)return false;}return true;};
  const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=tw.nextNode()){if(!n.nodeValue.trim())continue;if(!vis(n.parentElement))continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())add(q);}
  const root=document.body.firstElementChild;
  for(const el of document.body.querySelectorAll('*')){if(el===root||!vis(el))continue;const r=el.getBoundingClientRect();const tag=el.tagName.toLowerCase();
   if(['img','svg','input','select','textarea','button'].includes(tag)){add(r);continue;}
   if(el.closest('svg'))continue;const c=getComputedStyle(el);const bg=c.backgroundColor;const hasBg=bg&&bg!=='rgba(0, 0, 0, 0)'&&bg!=='transparent';const pc=el.parentElement?getComputedStyle(el.parentElement).backgroundColor:'';const bw=parseFloat(c.borderTopWidth)+parseFloat(c.borderBottomWidth);
   if(r.height<H*0.55&&((hasBg&&bg!==pc)||bw>0||c.boxShadow!=='none'||c.backgroundImage!=='none'))add(r);}
  iv.sort((a,b)=>a[0]-b[0]);let gaps=[];let cur=0;for(const [t,bt] of iv){if(t>cur)gaps.push([cur,t]);cur=Math.max(cur,bt);}if(cur<H)gaps.push([cur,H]);
  gaps.sort((a,b)=>(b[1]-b[0])-(a[1]-a[0]));return {gaps:gaps.slice(0,3).map(g=>[Math.round(g[0]),Math.round(g[1])])};});
 res.push({f:s.f,i,row:s.row,state:s.state,board:s.board,gap:m.gaps[0]?m.gaps[0][1]-m.gaps[0][0]:0,at:m.gaps[0]||[0,0],gaps:m.gaps,head:s.text.slice(0,70)});
 if(process.argv[2]==='shots')await p.screenshot({path:'shots/en_'+s.f+'.png'});
}
fs.writeFileSync('measure_en2.json',JSON.stringify(res));await b.close();
res.sort((a,b)=>b.gap-a.gap);for(const r of res)console.log(String(r.gap).padStart(4),String(r.at).padEnd(9),r.row.slice(0,34).padEnd(35),r.board.padEnd(18),r.state.slice(0,38).padEnd(39),r.head.slice(0,50));
})();
