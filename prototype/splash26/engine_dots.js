// Opening animation, from the designer's 00D26 "Soft Center Dot" (Figma 746:9), on the illustrations' halftone: staggered rows 7 pt apart. Draws one moment t (seconds) on a 390 x 844 canvas.
// Per dot, two base-36 digits each: a radius in the wave, b pop start, c peak scale over 1, d fade start, e radius at rest (0: the dot fades out).
function chivoSplashEase(a, b, c, d) {
  var n = 200, lut = [], j = 0, i, k, s, x, y, px = 0, py = 0;
  for (i = 0; i <= n; i++) lut.push(1);
  for (k = 1; k <= 1000; k++) { s = k / 1000; x = 3 * (1 - s) * (1 - s) * s * a + 3 * (1 - s) * s * s * c + s * s * s; y = 3 * (1 - s) * (1 - s) * s * b + 3 * (1 - s) * s * s * d + s * s * s;
    while (j <= n && j / n <= x) { lut[j] = x > px ? py + (y - py) * (j / n - px) / (x - px) : y; j++; } px = x; py = y; }
  return function (v) { if (v <= 0) return 0; if (v >= 1) return 1; var q = v * n, f = Math.floor(q); return lut[f] + (lut[f + 1] - lut[f]) * (q - f); };
}
function chivoSplashMake(D) {
  var E = chivoSplashEase, pop = E(.23, .04, .17, 1), soft = E(.37, 0, .63, 1), focus = E(.25, .35, .5, 1);
  var seg = function (t, k) { if (t <= k[0][0]) return k[0][1]; for (var i = 1; i < k.length; i++) if (t < k[i][0]) return k[i - 1][1] + (k[i][1] - k[i - 1][1]) * k[i][2]((t - k[i - 1][0]) / (k[i][0] - k[i - 1][0])); return k[k.length - 1][1]; };
  var pen = [[.6601, 0], [1.0121, .3016, E(.28, .15, .66, .6)], [1.0793, .3806, E(.34, .33, .67, .54)], [1.1326, .5017, E(.3, .31, .61, .87)], [1.5102, .8051, E(.285, .3, .68, .69)], [1.635, .9547, E(.3, .23, .67, .72)], [1.7268, 1, E(.32, .44, .67, 1)]];
  var ink = [[.6601, 0], [.8201, .87, E(.17, .49, .45, 1)], [1.7268, 1, E(.29, 0, .62, 1)]];
  var letters = new Path2D(D.letters), stroke = new Path2D(D.pen), CALM = 2.4, INK = .165, full = Math.PI * 2, L = 90, F = D.focus, dots = [], n = 0, i, j, x, y;
  var num = function (s, k) { return parseInt(s.substr(k * 2, 2), 36); };
  for (j = -D.k0; j <= Math.floor((844 - F[1]) / D.ry) + 2; j++) for (i = -32; i < 32; i++) {
    x = F[0] + i * D.p + (j % 2 ? D.p / 2 : 0); y = F[1] + j * D.ry; if (x <= -D.p || x >= 390 + D.p || y <= -D.p || y >= 844 + D.p || (!i && !j)) continue;
    dots.push([x, y, num(D.a, n) / 100, num(D.b, n) / 1000, 1 + num(D.c, n) / 1000, (num(D.d, n) + 500) / 1000, num(D.e, n) / 100]); n++; }
  var css = []; for (i = 0; i <= L; i++) css.push('rgb(' + Math.round(255 - 204 * i / L) + ',' + Math.round(255 - 191 * i / L) + ',' + Math.round(255 - 144 * i / L) + ')');
  return function (ctx, k, t) {
    ctx.setTransform(k, 0, 0, k, 0, 0); ctx.clearRect(0, 0, 390, 844);
    var bins = [], b, d, r, w, q, m;
    for (m = 0; m <= L; m++) bins.push(null);
    for (q = 0; q < dots.length; q++) { d = dots[q]; if (t <= d[3]) continue;
      w = soft((t - d[5]) / (CALM - d[5])); r = t < d[3] + .124 ? .001 + (d[4] - .001) * pop((t - d[3]) / .124) : d[4];   // each dot's light (its area times its brightness, INK at rest) falls on one even curve from her fade start to 2.4 s; the size follows from it (hers ends at 1.46 s; Jeff, Dec 27: smoother and more gradual)
      r *= d[2]; if (w > 0) r = Math.sqrt((r * r * (1 - w) + d[6] * d[6] * INK * w) / (1 - (1 - INK) * w)); if (r < .02) continue;
      m = Math.round(w * L); b = bins[m] || (bins[m] = new Path2D()); b.moveTo(d[0] + r, d[1]); b.arc(d[0], d[1], r, 0, full); }
    for (m = 0; m <= L; m++) if (bins[m]) { ctx.fillStyle = css[m]; ctx.fill(bins[m]); }
    var a = focus((t - .6601) / .05); if (a > 0) { ctx.fillStyle = 'rgba(255,255,255,' + a.toFixed(3) + ')'; ctx.beginPath(); ctx.arc(F[0], F[1], F[2], 0, full); ctx.fill(); }
    var p = seg(t, pen); if (p <= 0) return;
    ctx.save(); ctx.translate(D.logo[0], D.logo[1]); ctx.scale(D.logo[2], D.logo[2]); ctx.globalAlpha = seg(t, ink); ctx.fillStyle = ctx.strokeStyle = '#FFFFFF';
    if (p >= 1) ctx.fill(letters); else { ctx.clip(letters); ctx.translate(5.1, 5.05); ctx.lineWidth = 14.2; ctx.lineCap = ctx.lineJoin = 'round'; ctx.setLineDash([p * D.penLen, D.penLen * 2]); ctx.stroke(stroke); }
    ctx.restore();
  };
}
