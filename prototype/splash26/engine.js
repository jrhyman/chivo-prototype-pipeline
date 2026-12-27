// Opening animation, from the designer's 00D26 "Soft Center Dot" (Figma 746:9). Draws one moment t (seconds) on a 390 x 844 canvas.
// D.d: one row per dot [x, y, radius, popStart, popEnd, peakScale, fadeStart, restOpacity, dx, dy, endX, endY, endRadius] in the integer units of D.u (endRadius -1: the dot fades out).
function chivoSplashEase(a, b, c, d) {
  var n = 200, lut = [], j = 0, i, k, s, x, y, px = 0, py = 0;
  for (i = 0; i <= n; i++) lut.push(1);
  for (k = 1; k <= 1000; k++) { s = k / 1000; x = 3 * (1 - s) * (1 - s) * s * a + 3 * (1 - s) * s * s * c + s * s * s; y = 3 * (1 - s) * (1 - s) * s * b + 3 * (1 - s) * s * s * d + s * s * s;
    while (j <= n && j / n <= x) { lut[j] = x > px ? py + (y - py) * (j / n - px) / (x - px) : y; j++; } px = x; py = y; }
  return function (v) { if (v <= 0) return 0; if (v >= 1) return 1; var q = v * n, f = Math.floor(q); return lut[f] + (lut[f + 1] - lut[f]) * (q - f); };
}
function chivoSplashMake(D) {
  var E = chivoSplashEase, pop = E(.23, .04, .17, 1), settle = E(.34, 0, .68, 1), fade = E(.41, 0, .72, 1), tint = E(.33, 0, .72, 1), glide = E(.52, 0, .55, 1), focus = E(.25, .35, .5, 1);
  var seg = function (t, k) { if (t <= k[0][0]) return k[0][1]; for (var i = 1; i < k.length; i++) if (t < k[i][0]) return k[i - 1][1] + (k[i][1] - k[i - 1][1]) * k[i][2]((t - k[i - 1][0]) / (k[i][0] - k[i - 1][0])); return k[k.length - 1][1]; };
  var pen = [[.6601, 0], [1.0121, .3016, E(.28, .15, .66, .6)], [1.0793, .3806, E(.34, .33, .67, .54)], [1.1326, .5017, E(.3, .31, .61, .87)], [1.5102, .8051, E(.285, .3, .68, .69)], [1.635, .9547, E(.3, .23, .67, .72)], [1.7268, 1, E(.32, .44, .67, 1)]];
  var ink = [[.6601, 0], [.8201, .87, E(.17, .49, .45, 1)], [1.7268, 1, E(.29, 0, .62, 1)]];
  var letters = new Path2D(D.letters), stroke = new Path2D(D.pen), REST = 1.4601, MOVE = 1.03, u = D.u, full = Math.PI * 2;
  return function (ctx, k, t) {
    ctx.setTransform(k, 0, 0, k, 0, 0); ctx.clearRect(0, 0, 390, 844);
    var g = glide((t - MOVE) / (REST - MOVE)), i, d, r, a, x, y, w, c;
    for (i = 0; i < D.d.length; i++) { d = D.d[i]; var ps = d[3] / 1000, pe = d[4] / 1000, pk = d[5] / 1000, fs = d[6] / 1000, op = d[7] / 1000, er = d[12];
      if (t <= ps) continue;
      w = (t - fs) / (REST - fs); r = t < pe ? .001 + (pk - .001) * pop((t - ps) / (pe - ps)) : pk + (1 - pk) * settle(w); a = 1 + (op - 1) * fade(w); c = tint(w);
      x = d[0] / u + d[8] / 1000 * (1 - g); y = d[1] / u + d[9] / 1000 * (1 - g);
      if (er === undefined) r *= d[2] / 1000; else if (er < 0) { r *= d[2] / 1000; a *= 1 - g; } else { x += (d[10] / u - d[0] / u) * g; y += (d[11] / u - d[1] / u) * g; r *= (d[2] + (er - d[2]) * g) / 1000; a += (.34 - op) * g; }
      if (a <= .002 || r <= .01) continue;
      ctx.fillStyle = 'rgba(' + Math.round(255 - 175 * c) + ',' + Math.round(255 - 162 * c) + ',' + Math.round(255 - 112 * c) + ',' + a.toFixed(3) + ')';
      ctx.beginPath(); ctx.arc(x, y, r, 0, full); ctx.fill(); }
    a = focus((t - .6601) / .05); if (a > 0) { ctx.fillStyle = 'rgba(255,255,255,' + a.toFixed(3) + ')'; ctx.beginPath(); ctx.arc(D.focus[0], D.focus[1], D.focus[2], 0, full); ctx.fill(); }
    var p = seg(t, pen); if (p <= 0) return;
    ctx.save(); ctx.translate(D.logo[0], D.logo[1]); ctx.scale(D.logo[2], D.logo[2]); ctx.globalAlpha = seg(t, ink); ctx.fillStyle = ctx.strokeStyle = '#FFFFFF';
    if (p >= 1) ctx.fill(letters); else { ctx.clip(letters); ctx.translate(5.1, 5.05); ctx.lineWidth = 14.2; ctx.lineCap = ctx.lineJoin = 'round'; ctx.setLineDash([p * D.penLen, D.penLen * 2]); ctx.stroke(stroke); }
    ctx.restore();
  };
}
