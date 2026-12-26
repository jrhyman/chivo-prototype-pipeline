const ex=require('/home/claude/suite/ex.js');
const W=ex.start();
function show(list,d){for(const v of list){if(v.text!=null)continue;const st=(v.attrs&&v.attrs.style||'').slice(0,90);if(d<4)console.log(' '.repeat(d*2)+v.tag+(v.attrs&&v.attrs.name?':'+v.attrs.name:'')+' | '+st+(v.attrs&&v.attrs['data-tip']?' [tip]':''));if(d<3)show(v.children||[],d+1);}}
show(W.tree,0);
console.log('----R6');W.click('JUMP');W.click(W.clickables().map(W.label).find(x=>x.startsWith('R20 ')));show(W.tree,0);
