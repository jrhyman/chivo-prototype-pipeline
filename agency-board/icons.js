const {chromium}=require('playwright');const fs=require('fs');
const states=JSON.parse(fs.readFileSync('states.json','utf8'));
const src=fs.readFileSync('measure_b.js','utf8');var B,face,page_html;eval(src.slice(src.indexOf('const B='),src.indexOf('(async')).replace(/const (B|face|page_html)=/g,'$1='));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const out=[];
for(let i=0;i<states.length;i++){const s=states[i];await p.setContent(page_html(s.html),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 const ic=await p.evaluate(()=>{const r=[];for(const el of document.querySelectorAll('svg,img')){const q=el.getBoundingClientRect();if(q.width<30||q.height<30||q.top>844||q.top<84)continue;
   // outermost round wrapper
   let w=el,box=q;for(let e=el.parentElement,k=0;e&&k<3;e=e.parentElement,k++){const c=getComputedStyle(e);const eq=e.getBoundingClientRect();if(parseFloat(c.borderRadius)>=eq.width/2-1&&Math.abs(eq.width-eq.height)<2&&eq.width<=260){w=e;box=eq;}}
   if(el.closest('button'))continue;
   const h=(document.querySelector('h2')||{}).textContent||'';
   r.push({tag:el.tagName,svg:Math.round(q.width),box:Math.round(box.width),x:Math.round(box.left),y:Math.round(box.top),bg:w!==el?getComputedStyle(w).backgroundColor:'',paths:el.tagName==='svg'?el.innerHTML.replace(/\s+/g,' ').slice(0,90):el.getAttribute('alt'),h:h.slice(0,50)});}
  return r;});
 if(ic.length)out.push({i,row:s.row,state:s.state,ic});}
fs.writeFileSync('icons.json',JSON.stringify(out));
for(const o of out)for(const c of o.ic)console.log(o.row.split(' ')[0].padEnd(4),o.state.slice(0,34).padEnd(35),String(c.box).padStart(4),String(c.svg).padStart(3),String(c.x+','+c.y).padEnd(8),c.bg.padEnd(20),(c.h||'').padEnd(40),c.paths.slice(0,60));
await b.close()})();
