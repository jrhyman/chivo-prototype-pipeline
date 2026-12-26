# Chivo 4.0 prototype pipeline

Everything needed to rebuild, test and extend the Chivo 4.0 onboarding/KYC prototype and its illustration set,
copied out of the Claude working environment on Dec 26, 2026 (prototype at build 816). The published artifacts
are on claude.ai; this repository holds the sources and tools that produce them.

| Folder | What it is | Key entry points |
| --- | --- | --- |
| `prototype/` | The build pipeline for the master prototype (Design artifact `56538118-0422-4284-a4b1-fa709c5c24f6`) and its engineering copy (`a6055b49-55ca-41fc-8724-dc70b0308c97`). `src/` = the 31 boards at build 792, `build.py` applies every pass from 793 to 816 and writes `out/` (master) and `outeng/` (engineering copy). `copy/` = the NEW COPY registry (base 812, log, per-build registries). `splash/` = the Welcome opening animation data and generator (designer's 1,248-dot timing, prototype dots, hand-off CSVs). `illus/` = snap.py, check.py, screen.py (retired) and the Dec 25 sources. `fig/` = the Figma export builder. `render.js` renders screens with Playwright. | `python3 build.py all`; constants at the top of build.py (`BUILD`, `STAMP`, `SPLASH`, `COPY_BASE`, `SUITE`) |
| `suite/` | The test rig: journeys, JUMP coverage, English-on-Spanish, the 748 suite, static checks, fuzz, the copy registry extractor and the board-to-JUMP map. Expected on 816: journeys 75/647/0 (the change-log journey adds one check per build), JUMP 1945/0, English on Spanish 0, 748 suite 54/0, static exactly 384 known failures, fuzz 300/0. | `CHIVO_SRC=../prototype/out node s_journeys.js` etc.; `node copy_registry.js` |
| `agency-board/` | The tooling that produced the agency brief "Chivo 4.0: screens with space for illustrations" (`21d57156-108e-49cb-8402-118787e91c8a`): captures, measurements, board builders. | `build13.py` |
| `illustrations/` | The Añil y Oro halftone set. `masters/` = crisp-upscaled, ink-snapped delivery masters (C1, C4, C5 at 2766×4096; the P1 lock L2 and the Accounts 4b scene at 4096×4096; `accounts_illus_alpha_tight@3x.png` is the file placed in the prototype since build 815). `production-1024/` = the release set at 1024 px wide as placed in Figma (F4, C1 to C5, P1; `C4_option2_G7_1024.png` is the open C4 alternative; `P1_stipple_superseded_1024.png` is the replaced lock). `originals-as-generated/` = the seven Figma originals before any change. `figure-candidates/`, `lock-candidates/`, `accounts-explorations/` = the Recraft outputs (full files) behind the choices. | Procedure: the Claude Doc "Chivo 4.0 illustration production workflow" (https://claude.ai/artifact/TmwexS5D7JVEhXBG2CzyqJ); scripts in `prototype/illus/` |
| `other/` | Smaller supporting folders: `design_copy` (Design Team copy tooling), `figdesign`, `netki`, `oq` (open questions tooling), `rigpub`, `spec778`, `fonts_in` (the Articulat CF files render.js needs; licensed, keep the repository private). | |

Not included: rendered screenshot folders (regenerable with `render.js`), `node_modules` (run `npm install playwright` is not needed in the Claude environment, where Playwright is preinstalled), and the Recraft/Figma preview files.

## Rebuilding the prototype

1. `cd prototype && python3 build.py all` writes `out/` and `outeng/`. Every `rep()` in build.py asserts the exact count of replacements, so a pass that no longer matches fails loudly.
2. Run the rig against `out/` (see `suite/`); the expected numbers above must hold.
3. Publish with the artifact tools: read the live version first (get_artifact + list_files), verify the live boards equal the previous build, then publish_files with `base_version` set to the live version. Both prototype artifacts have outside guests; a refused publish is resent identically.
4. Sync the engineering copy from `outeng/` the same way, then update the Miro title, the project change record and the ClickUp/Slack text.

Records of every build, decision and open question live in the claude.ai Project "Chivo Copywriting" (documents `claude/chivo-prototype-changes-*.md`, `claude/chivo-working-handbook.md`, `claude/chivo-open-questions.md`, `claude/chivo-illustration-style.md`).
