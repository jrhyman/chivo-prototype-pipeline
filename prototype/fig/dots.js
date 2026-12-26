// Convert the designer's dot-pattern SVG (one path of bezier circles) into <circle> elements: same picture, ~10x smaller.
const fs = require('fs');
for (const name of ['pattern_topright', 'pattern_bottomleft']) {
  const svg = fs.readFileSync(`fig/assets/${name}.svg`, 'utf8');
  const head = svg.match(/<svg[^>]*>/)[0];
  const paths = [...svg.matchAll(/<path\s([^>]*)\/?>(?:<\/path>)?/g)];
  let out = [];
  for (const p of paths) {
    const attrs = p[1]; const d = (attrs.match(/\sd="([^"]*)"/) || attrs.match(/^d="([^"]*)"/))[1]; const rest = attrs.replace(/\s?d="[^"]*"/, '').replace(/\/\s*$/, '').trim();
    const subs = d.split(/(?=M)/).filter(s => s.trim());
    for (const s of subs) {
      const nums = s.replace(/[A-Za-z]/g, ' ').trim().split(/[\s,]+/).map(Number).filter(n => !isNaN(n));
      const xs = nums.filter((_, i) => i % 2 === 0), ys = nums.filter((_, i) => i % 2 === 1);
      const minx = Math.min(...xs), maxx = Math.max(...xs), miny = Math.min(...ys), maxy = Math.max(...ys);
      const cx = (minx + maxx) / 2, cy = (miny + maxy) / 2, r = Math.max(maxx - minx, maxy - miny) / 2;
      if (r < 0.02) continue;
      out.push(`<circle cx="${cx.toFixed(2)}" cy="${cy.toFixed(2)}" r="${r.toFixed(2)}"/>`);
    }
    // group attributes once
    out = [`<g ${rest}>`, ...out, '</g>'];
  }
  const res = head + out.join('') + '</svg>';
  fs.writeFileSync(`fig/assets/${name}.min.svg`, res);
  console.log(name, 'dots', out.length - 2, 'bytes', res.length, 'attrs:', paths[0][1].replace(/\s?d="[^"]*"/, '').trim().slice(0, 80));
}
