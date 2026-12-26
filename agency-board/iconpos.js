const {chromium}=require('playwright');const fs=require('fs');
const src=fs.readFileSync('measure_b.js','utf8');var B,face,page_html;eval(src.slice(src.indexOf('const B='),src.indexOf('(async')).replace(/const (B|face|page_html)=/g,'$1='));
const bodies=JSON.parse(fs.readFileSync('bodies12.json','utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const out={};
for(const f in bodies){await p.setContent(page_html(bodies[f]),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 out[f]=await p.evaluate(()=>{for(const el of document.querySelectorAll('svg')){const q=el.getBoundingClientRect();if(q.width<30||q.top<84||el.closest('button'))continue;let box=q;for(let e=el.parentElement,k=0;e&&k<3;e=e.parentElement,k++){const c=getComputedStyle(e);const eq=e.getBoundingClientRect();if(parseFloat(c.borderRadius)>=eq.width/2-1&&Math.abs(eq.width-eq.height)<2&&eq.width<=260)box=eq;}return {x:Math.round(box.left),y:Math.round(box.top),box:Math.round(box.width)};}return null;});
 console.log(f,JSON.stringify(out[f]));}
fs.writeFileSync('iconpos.json',JSON.stringify(out));await b.close()})();
