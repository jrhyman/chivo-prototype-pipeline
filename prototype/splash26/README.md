# Opening animation from the designer's 00D26 "Soft Center Dot" (Figma 746:9)

In the master since build 820 (Dec 27, 2026). `build.py` calls `apply.py` when SPLASH26 is True (after `footer_line`). Motion approved by Jeff on Dec 27, 2026.

- `designer_dots.json`, `translations.json`: her 1,248 dots, read from Figma (row, col, x, y, size, ease set, rest opacity, pop start/end, peak, settle start, peak, fade start).
- `gen.py`: writes `designer.json` (her geometry, for testing) and `prototype.json` (moved so the wave closes on the "i" of the approved Welcome's logo; each dot then glides to its approved place or fades out).
- `engine.js`: draws one moment on a canvas. `apply.py`: hooks, SPLASH pill, lifecycle.
- `test_designer.js designer <outdir>`: her geometry, frame by frame. `frames.js <src> <outdir> en|es`: Welcome frame by frame.
- `scratch/stage.py`: files of the private test copy (paths of the chat that made it).
- `look_viewer.py`, `look_compare.py`: Welcome and the opening animation in the real viewer, and the comparison of two such runs inside the phone screen (build 856). For a build that changes Welcome; how to run them is at the top of each file.
- `look_pin.py`: the PIN screens in the real viewer: empty, after wrong PINs, locked, and the way out of the lock (build 861). For a build that changes a PIN screen; compare two runs with `look_compare.py`. How to run it is at the top of the file.
- `look_pills.py`: the row of five test pills in the real viewer (builds 866 to 868). `look_pills_back.py`: PILLS: OFF and the way back, with a real mouse, a real keyboard and emulated touch (build 871). How to run them is at the top of each file.

## The illustrations' halftone on Welcome (branch `welcome-dots`, not in the master)

- `gen_dots.py`: writes `dots.json` (the wave on a staggered 7 pt grid, timing from the designer's dots at the same place) and `welcome_dots.svg` (Welcome at rest). `engine_dots.js` replaces `engine.js` there.
- `apply.py`: `DOTS_ID` is a placeholder. Before a build: upload `welcome_dots.svg` to the master and to the engineering copy, put the master's id in `DOTS_ID`, the pair in `ENG_IDS` (build.py), and the same id in `render.js` and `rlib.js`.
