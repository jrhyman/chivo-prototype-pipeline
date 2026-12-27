# Opening animation from the designer's 00D26 "Soft Center Dot" (Figma 746:9)

Not in the master yet. On this branch `build.py` calls `apply.py` when SPLASH26 is True (after `footer_line`). Motion approved by Jeff on Dec 27, 2026. `out/` and `outeng/` are left at build 819 until the build is made.

- `designer_dots.json`, `translations.json`: her 1,248 dots, read from Figma (row, col, x, y, size, ease set, rest opacity, pop start/end, peak, settle start, peak, fade start).
- `gen.py`: writes `designer.json` (her geometry, for testing) and `prototype.json` (moved so the wave closes on the "i" of the approved Welcome's logo; each dot then glides to its approved place or fades out).
- `engine.js`: draws one moment on a canvas. `apply.py`: hooks, SPLASH pill, lifecycle.
- `test_designer.js designer <outdir>`: her geometry, frame by frame. `frames.js <src> <outdir> en|es`: Welcome frame by frame.
- `scratch/stage.py`: files of the private test copy (paths of the chat that made it).
