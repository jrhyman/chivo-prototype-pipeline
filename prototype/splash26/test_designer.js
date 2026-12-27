// Engine with the designer's own geometry, frame by frame, against her video (upper part: the panel is glass there and is not drawn by the engine).
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => { const out = process.argv[3], which = process.argv[2]; fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), p = await b.newPage(); await p.setContent('<canvas width="780" height="1688"></canvas>');
  await p.addScriptTag({ content: fs.readFileSync(__dirname + '/engine.js', 'utf8') + ';var DD=' + fs.readFileSync(__dirname + '/' + which + '.json', 'utf8') + ';var dr=chivoSplashMake(DD),cv=document.querySelector("canvas"),cx=cv.getContext("2d");function shot(t){dr(cx,2,t);cx.globalCompositeOperation="destination-over";cx.setTransform(1,0,0,1,0,0);cx.fillStyle="#121A3A";cx.fillRect(0,0,780,1688);cx.globalCompositeOperation="source-over";return cv.toDataURL("image/png")}' });
  for (let i = 0; i < 60; i++) { const u = await p.evaluate(t => shot(t), i / 30); fs.writeFileSync(path.join(out, 'f_' + String(i + 1).padStart(4, '0') + '.png'), Buffer.from(u.split(',')[1], 'base64')); }
  const ms = await p.evaluate(() => { const s = performance.now(); for (let i = 0; i < 60; i++) dr(cx, 3, i / 30); return (performance.now() - s) / 60; }); console.log('draw ms per frame', ms.toFixed(2)); await b.close(); })();
