const fs=require('fs');const {chromium}=require('playwright');const R=require('./rlib.js');
(async()=>{const ids=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});
for(const id of ids){const w=R.open(id,false);w.advance(300);const html=w.tree.map(v=>R.ser(v,false)).join('');const board=R.boardOf(w);
 await p.setContent(R.page_html(html,board==='Main'?['Main']:['Main',board]),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 const boxes=await p.evaluate(()=>{const out=[];for(const el of document.querySelectorAll('h1,h2,p,label,span,input,select,button,fieldset,div')){const r=el.getBoundingClientRect();if(r.width<2||r.height<2||r.height>700)continue;const t=(el.childNodes.length&&el.childNodes[0].nodeType===3?el.childNodes[0].nodeValue.trim():'')||el.getAttribute('placeholder')||el.getAttribute('aria-label')||'';if(!t&&!['input','select','fieldset'].includes(el.tagName.toLowerCase()))continue;out.push([el.tagName.toLowerCase(),Math.round(r.top),Math.round(r.bottom),Math.round(r.left),Math.round(r.width),t.slice(0,28)]);}return out;});
 console.log('== '+id);for(const x of boxes)console.log(x.join('\t'));}
await b.close();})();
