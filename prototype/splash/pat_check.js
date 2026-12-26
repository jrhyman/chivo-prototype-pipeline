const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 375, height: 373 }, deviceScaleFactor: 2 });
  for (const name of ['pattern_topright', 'pattern_bottomleft']) {
    for (const [tag, file] of [['orig', '/home/claude/figdesign/svg/' + name + '.svg'], ['circ', '/home/claude/b793/splash/pat/' + name + '_circles.svg']]) {
      const svg = fs.readFileSync(file, 'utf8');
      await pg.setContent('<html><body style="margin:0;background:#121A3A">' + svg + '</body></html>');
      await pg.screenshot({ path: 'pat/' + name + '_' + tag + '.png' });
    }
  }
  await b.close();
})();
