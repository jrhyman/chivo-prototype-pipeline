const fs=require('fs'); const src=fs.readFileSync('fig/builder.js','utf8');
const code = `const NAME='Proto/_system (do not edit)'; let p=figma.root.children.find(x=>x.name===NAME); if(!p){p=figma.createPage(); p.name=NAME;} await p.loadAsync();
await figma.loadFontAsync({family:'Inter',style:'Regular'});
let t=p.findOne(n=>n.name==='__builder__'); if(!t){t=figma.createText(); t.name='__builder__'; p.appendChild(t); t.fontName={family:'Inter',style:'Regular'}; t.fontSize=8;} t.locked=false; t.characters=${JSON.stringify(src)}; t.textAutoResize='WIDTH_AND_HEIGHT'; t.locked=true;
return JSON.stringify({builderChars:t.characters.length, expected:${src.length}});`;
fs.writeFileSync('fig/install.code.js', code); console.log('install code bytes', code.length);
