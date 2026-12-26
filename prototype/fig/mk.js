// node fig/mk.js <id> <lang> → writes fig/scenes/<id>_<lang>.code.js with the right name and grid position
const fs=require('fs'); const [id,lang]=process.argv.slice(2); const {names,pos}=JSON.parse(fs.readFileSync('fig/names.json','utf8'));
const page = lang==='es' ? 'Proto/Screens ES' : 'Proto/Screens EN'; const p=pos[id];
require('child_process').execSync(`node fig/run.js fig/scenes/${id}_${lang}.json "${page}" "${names[id].replace(/"/g,'')}" ${p.x} ${p.y}`,{stdio:'inherit'});
