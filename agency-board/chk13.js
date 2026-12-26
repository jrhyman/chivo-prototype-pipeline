const {chromium}=require('playwright');const fs=require('fs');
const src=fs.readFileSync('measure_b.js','utf8');var B,face,page_html;eval(src.slice(src.indexOf('const B='),src.indexOf('(async')).replace(/const (B|face|page_html)=/g,'$1='));
(async()=>{const b=await chromium.launch();
for(const [f,w] of [['rig_en',1440],['rig_es',1440],['rig_en',420]]){const p=await b.newPage({viewport:{width:w,height:900}});await p.setContent(page_html(fs.readFileSync(f+'.html','utf8')),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 const h=await p.evaluate(()=>[document.documentElement.scrollHeight,document.documentElement.scrollWidth]);console.log(f,w,'page height',h[0],'scroll width',h[1]);
 await p.screenshot({path:'shots/13_'+f+'_'+w+'.png',fullPage:true});await p.close();}
await b.close()})();
