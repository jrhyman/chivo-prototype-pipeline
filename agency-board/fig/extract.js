// Turn each captured screen into a flat list of drawable nodes (rects, texts, svgs), from a real render with Lato.
const {chromium}=require('playwright');const fs=require('fs');
const src=fs.readFileSync('measure_b.js','utf8');var B,face,page_html;eval(src.slice(src.indexOf('const B='),src.indexOf('(async')).replace(/const (B|face|page_html)=/g,'$1='));
const inFile=process.argv[2],outFile=process.argv[3];const states=JSON.parse(fs.readFileSync(inFile,'utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const out=[];
for(const s of states){await p.setContent(page_html(s.html),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 const nodes=await p.evaluate(()=>{
  const R=n=>Math.round(n*10)/10;const out=[];const H=844,W=390;
  const vis=el=>{for(let e=el;e&&e!==document.body;e=e.parentElement){const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0)return false;}return true;};
  const col=c=>{const m=c.match(/rgba?\(([^)]+)\)/);if(!m)return null;const a=m[1].split(',').map(x=>parseFloat(x));if(a.length>3&&a[3]===0)return null;return [a[0],a[1],a[2],a.length>3?a[3]:1];};
  const root=document.body.firstElementChild;
  (function walk(el){
    if(!vis(el))return;const tag=el.tagName.toLowerCase();const c=getComputedStyle(el);const r=el.getBoundingClientRect();
    if(r.width<=0||r.height<=0){ if(tag!=='div'&&tag!=='span')return; }
    if(tag==='svg'){out.push({t:'svg',x:R(r.left),y:R(r.top),w:R(r.width),h:R(r.height),svg:el.outerHTML.replace(/\s+/g,' ').replace(/currentColor/g,c.color)});return;}
    if(tag==='img'){out.push({t:'img',x:R(r.left),y:R(r.top),w:R(r.width),h:R(r.height),alt:el.getAttribute('alt')||''});return;}
    const bg=col(c.backgroundColor);const bw=parseFloat(c.borderTopWidth)||0;const bc=bw?col(c.borderTopColor):null;const rad=Math.min(parseFloat(c.borderTopLeftRadius)||0,Math.min(r.width,r.height)/2);
    const sh=c.boxShadow&&c.boxShadow!=='none';
    if(el!==root&&r.width>0&&r.height>0&&(bg||(bw&&bc)||sh)){
      // corner radii may differ (sheets): keep all four
      const rr=[c.borderTopLeftRadius,c.borderTopRightRadius,c.borderBottomRightRadius,c.borderBottomLeftRadius].map(v=>Math.min(parseFloat(v)||0,Math.min(r.width,r.height)/2));
      out.push({t:'rect',x:R(r.left),y:R(r.top),w:R(r.width),h:R(r.height),f:bg,bw:bw,bc:bc,bs:c.borderTopStyle,r:rr.every(v=>v===rr[0])?R(rr[0]):rr.map(R),sh:sh?1:0,tag:tag,role:el.getAttribute('role')||'',al:el.getAttribute('aria-label')||''});
    }
    if(tag==='input'&&(el.type==='radio'||el.type==='checkbox')){out.push({t:'chk',x:R(r.left),y:R(r.top),w:R(r.width),h:R(r.height),kind:el.type==='radio'?0:1,on:el.checked?1:0});return;}
    if(tag==='input'||tag==='textarea'||tag==='select'){
      let txt=tag==='select'?(el.options[el.selectedIndex]||{}).text||'':el.value;const ph=!txt;if(ph)txt=el.getAttribute('placeholder')||'';
      if(txt){const pl=parseFloat(c.paddingLeft)||0;const fs_=parseFloat(c.fontSize);const pc=ph?(col(getComputedStyle(el,'::placeholder').color)||[117,117,117,1]):col(c.color);
        out.push({t:'text',x:R(r.left+pl+bw),y:R(r.top+(r.height-fs_*1.2)/2),w:R(r.width-2*pl),h:R(fs_*1.2),s:txt,fs:fs_,fw:+c.fontWeight,c:pc,a:c.textAlign==='center'?'C':'L',lh:R(fs_*1.2),ls:0,one:1,ph:ph?1:0});}
      return;}
    for(const ch of el.childNodes){
      if(ch.nodeType===3){const s=ch.nodeValue.replace(/\s+/g,' ').trim();if(!s)continue;const rg=document.createRange();rg.selectNodeContents(ch);const rects=[...rg.getClientRects()].filter(q=>q.width>0);if(!rects.length)continue;const q=rg.getBoundingClientRect();
        const lines=new Set(rects.map(x=>Math.round(x.top))).size;const fs_=parseFloat(c.fontSize);let lh=parseFloat(c.lineHeight);if(!(lh>0))lh=fs_*1.2;
        let txt=s;if(c.textTransform==='uppercase')txt=s.toUpperCase();
        // block width: the containing block decides wrapping
        let blk=el;while(blk&&getComputedStyle(blk).display.startsWith('inline')&&blk.parentElement)blk=blk.parentElement;const br=blk.getBoundingClientRect();const bcst=getComputedStyle(blk);
        const cl=br.left+(parseFloat(bcst.paddingLeft)||0)+(parseFloat(bcst.borderLeftWidth)||0),cw=br.width-(parseFloat(bcst.paddingLeft)||0)-(parseFloat(bcst.paddingRight)||0)-(parseFloat(bcst.borderLeftWidth)||0)-(parseFloat(bcst.borderRightWidth)||0);
        const al=c.textAlign==='center'?'C':(c.textAlign==='right'||c.textAlign==='end')?'R':'L';
        out.push({t:'text',x:R(lines>1?cl:q.left),y:R(q.top-(lh*lines-q.height)/2),w:R(lines>1?cw:q.width),h:R(lh*lines),s:txt,fs:fs_,fw:+c.fontWeight,c:col(c.color),a:al,lh:R(lh),ls:c.letterSpacing==='normal'?0:R(parseFloat(c.letterSpacing)),one:lines>1?0:1,u:c.textDecorationLine.includes('underline')?1:0,inline:c.display.startsWith('inline')?1:0});
      } else if(ch.nodeType===1) walk(ch);
    }
  })(root);
  const rc=getComputedStyle(root);return {bg:rc.backgroundColor,nodes:out.filter(n=>n.x<W&&n.y<H&&n.x+n.w>0&&n.y+n.h>0)};});
 out.push({row:s.row||s.id,state:s.state,f:s.f||null,board:s.board||null,bg:nodes.bg,nodes:nodes.nodes});}
fs.writeFileSync(outFile,JSON.stringify(out));await b.close();
const n=out.reduce((a,o)=>a+o.nodes.length,0);console.log(out.length,'screens,',n,'nodes, avg',Math.round(n/out.length));})();
