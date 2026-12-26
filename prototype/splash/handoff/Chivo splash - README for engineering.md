# Chivo 4.0 opening animation (splash): engineering reference

Source: the designer's Figma keyframe timeline "00D23_Splash · 2× Duration" (file Chivo Visual Design, page "V05 —Jeff Claude Test", frame 664:9), as built into the prototype in build 803 (Dec 18, 2026). The prototype plays it on Welcome, once per open, in both languages.

## Timeline (seconds from first paint; the designer's loop is 3.09 s)

| Element | What happens | Start | End | Easing |
|---|---|---|---|---|
| Every dot | Pops in white: scale 0.001 → peak (1.0 to 1.52, per dot) | per dot, 0.003 to 0.66 | start + 0.12 to 0.80 (per dot) | cubic-bezier(0.23, 0.04, 0.17, 1) |
| Every dot with a peak above 1 | Settles from its peak to 1 | end of its pop | 1.46 | cubic-bezier(0.34, 0, 0.68, 1) |
| Every dot | Fades from white 100% to #505D8F 34% | per dot, 0.60 to 0.82 | 1.46 | opacity cubic-bezier(0.41, 0, 0.72, 1); colour cubic-bezier(0.33, 0, 0.72, 1) |
| Logotype (and in the prototype: language switch, Point of Sale, build line) | Opacity 0 → 1 | 1.36 | 2.43 | cubic-bezier(0.4, 0, 0.55, 1) |
| Panel and its two buttons | Rise from below the screen (designer: 204 px; prototype: 224 px) to 4.5 px above their resting place | 1.36 | 2.06 | cubic-bezier(0.23, 0.09, 0.3, 1) |
| Panel and buttons | Settle the 4.5 px back; the panel also scales Y 1.0227 → 1 so no gap shows under it | 2.06 | 2.43 | cubic-bezier(0.206, 0, 0.42, 1) |

The dot wave starts at the top-left and bottom-right corners at the same moment and meets at the centre (grid row 27, column 13, under the lettering) at 0.66 s. The per-dot start times do not follow a clean radial formula (a radial fit is 31 ms off on average, 100 ms at worst), so use the table.

## Files

- `Chivo splash - designer grid timing 1248 dots.csv`: the designer's full 52 × 24 grid (16.2 px row pitch, 16.5 px column pitch, first centre at 8.1 / 8.1 on a 390 × 844 screen). One row per dot: pop start and end, peak scale, settle end, fade start and end, resting opacity (0.34 nearly everywhere; near 0 under the lettering), eases. The single "focus" dot (row 27, col 13) has the designer's odd animation and is marked form = focus.
- `Chivo splash - prototype dots timing build 803.csv`: the prototype's own dots (the approved Welcome patterns), each with its screen position and the timing it uses, taken from the designer's dot at the nearest grid position.
- `Chivo splash - prototype build 803 EN.mp4` and `… ES.mp4`: the prototype's animation rendered at 30 fps, 2x, 0 to 3.5 s (test pills included: they appear at 3.05 s).
- The designer's own render: export the frame 664:9 as video from Figma (File → Export video on the frame) for a 1:1 reference of the designer's full-screen grid.

## Rules in the prototype

- Plays once per app open (in the prototype: once per page load). Coming back to Welcome does not replay it.
- When something covers Welcome at launch (in the prototype: the testing guide on a first visit), the animation waits and plays when Welcome is uncovered.
- Welcome at rest is unchanged: the animation ends on exactly the approved screen.
- Prototype only: the SPLASH pill turns the animation off and on (on again replays it).
