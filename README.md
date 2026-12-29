# Chivo 4.0 prototype pipeline

Everything needed to rebuild, test and extend the Chivo 4.0 onboarding/KYC prototype and its illustration set,
copied out of the Claude working environment on Dec 26, 2026 (first commit: build 814). The published artifacts
are on claude.ai; this repository holds the sources and tools that produce them. The current build number is
`BUILD` at the top of `prototype/build.py`.

## Setting up a fresh workspace

1. Clone the repository and run `sh setup_links.sh` once. The pipeline uses absolute paths under `/home/claude`
   (`/home/claude/b793` for `prototype/`, `/home/claude/suite`, `/home/claude/fonts_in`, `/home/claude/figdesign`,
   `/home/claude/halftone/prod` and others). The script links those paths to this clone and installs the rig's one
   dependency, htmlparser2, at the exact version recorded in `suite/package-lock.json`.
2. `cd prototype && python3 build.py all`.
3. Run the rig (see "Testing" below).

## What is where

| Folder | What it is | Key entry points |
| --- | --- | --- |
| `prototype/` | The build pipeline for the master prototype (Design artifact `56538118-0422-4284-a4b1-fa709c5c24f6`) and its engineering copy (`a6055b49-55ca-41fc-8724-dc70b0308c97`). `src/` = the 31 boards at build 792, `build.py` applies every pass from 793 to the current build and writes `out/` (master) and `outeng/` (engineering copy). `copy/` = the NEW COPY registry (base 812, log, per-build registries). `splash/` = the Welcome opening animation data and generator (designer's 1,248-dot timing, prototype dots, hand-off CSVs). `illus/` = snap.py, check.py, screen.py (retired), centre.py (measures where each drawing sits between its neighbours on rendered screens; the rule of build 835 is in its header, the state shots in `shots_centring.json`) and the Dec 25 sources. `fig/` = the Figma export builder. `render.js` renders screens with Playwright. A shot names a JUMP row (`id`) or, since build 850, a board on its own with props (`board`, `props`), which reaches every state a prop can set; `steps` click labels, type into fields (`['t', label, value]`) and click the nth of several equal labels (`['c', label, n]`); `scroll` scrolls the form above the pinned buttons; `measure` records boxes and opacity of CSS selectors. `index.json` lists, per shot, every scrolling area with how far it can scroll (`scrollers`: `sh`, `ch`, `top`; `body` is the form above the pinned buttons), which is how to find the screens that are longer than the phone. `shots_survey.json` holds 170 states of the 13 boards that have a scrolling area above pinned buttons (every prop value, every occupation on the personal Funds form, the PEP answers, since build 862 with both of them No, residence abroad, and since build 859 the long answers that wrap in their field on both Funds forms), and `shots_long_forms.json` the long forms at the top, the middle and the end; a build that changes the height of a pinned bar or of a form renders both before and after. | `python3 build.py all`; constants at the top of build.py (`BUILD`, `STAMP`, `SPLASH`, `COPY_BASE`, `SUITE`); `node render.js shots.json outdir` (renders `out/`) |
| `buildsync.py` | Keeps chats that build at the same time out of each other's way: notice, check, renumber, verify, done. See "Building alongside another chat". | `python3 buildsync.py check` |
| `suite/` | The test rig: journeys, JUMP coverage, English-on-Spanish, the 748 suite, static checks, fuzz, the copy registry extractor and the board-to-JUMP map. It tests `prototype/out` unless told otherwise; see "Testing" below. | `node s_journeys.js` and the other four suites; `node copy_registry.js` |
| `agency-board/` | The tooling that produced the agency brief "Chivo 4.0: screens with space for illustrations" (`21d57156-108e-49cb-8402-118787e91c8a`): captures, measurements, board builders. | `build13.py` |
| `illustrations/` | The Añil y Oro halftone set. `masters/` = crisp-upscaled, ink-snapped delivery masters (C1, C4, C5 at 2766×4096; the P1 lock L2 and the Accounts 4b scene at 4096×4096; `accounts_illus_alpha_tight@3x.png` is the file placed in the prototype since build 815; the Phone number scene G2 at 4096×4096, `PHONE_G2_up_snap.png` and the transparent `PHONE_G2_up_alpha.png`, with `phone_illus_alpha_tight@3x.png` the file placed in the prototype since build 817 (R2, L2) and build 819 (P1, C4)). Placed since build 829, each with its `_up_snap`, `_up_alpha` and `..._alpha_tight@3x.png` files: ERROR_UMBRELLA_C1 (R11 and the expired ID screens), IDCHECK_A (P2, C1), READY_TOAST1 (R20), PINRESET_A (P6), NEWNUMBER_MAN (C5); since build 830 BIOMETRIC_GLANCE (L5) and SUBMITTING_SUN (R20 submitting). The large icons are `prototype/icons.py`; `icons/` holds them as SVG files, and since build 831 the two account type icons of the account lists (`chivo-icon-account-personal.svg`, `chivo-icon-account-business.svg`; the same paths as in `account_icons_831` in `prototype/build.py`). `production-1024/` = the release set at 1024 px wide as placed in Figma (F4, C1 to C5, P1; `C4_1024.png` is the chosen C4, option 1, and `C4_option2_G7_1024.png` the one not chosen, Dec 27, 2026; `PHONE_G2_1024.png` is the Phone number scene; `P1_stipple_superseded_1024.png` is the replaced lock). `originals-as-generated/` = the seven Figma originals before any change. `figure-candidates/`, `lock-candidates/`, `accounts-explorations/`, `phone-explorations/` = the Recraft outputs (full files) behind the choices. | Procedure: the Claude Doc "Chivo 4.0 illustration production workflow" (https://claude.ai/artifact/TmwexS5D7JVEhXBG2CzyqJ); scripts in `prototype/illus/` |
| `other/` | Smaller supporting folders: `design_copy` (Design Team copy tooling), `figdesign`, `netki`, `oq` (open questions tooling), `rigpub`, `spec778`, `fonts_in` (Articulat CF: the four WOFF2 files that `render.js` and `rlib.js` load, and the OTF family; licensed, keep the repository private). | |

Not included: rendered screenshot folders (`prototype/p797/` is ignored; regenerable with `render.js`), `node_modules` (`setup_links.sh` installs the rig's dependency; Playwright is preinstalled in the Claude environment), and the Recraft/Figma preview files.

## Testing (the rig)

In `suite/`: `node s_journeys.js`, `node s_jump.js`, `node s_748.js`, `node s_static.js`, `node s_fuzz.js`.

Every suite tests `prototype/out`, the boards `build.py` just wrote, and says which build it is testing
(`rig: testing build 864 · …`, on stderr). `CHIVO_SRC=<folder>` tests another folder of boards, for example
`CHIVO_SRC=../prototype/outeng` or `CHIVO_SRC=../prototype/copy/boards_812`. The default is set in one place, `suite/rt.js`.

| Suite | Must hold | Counts at build 864 |
| --- | --- | --- |
| Journeys | 0 with failures | 101 journeys, 1,655 checks (build 864 added a journey of 75 checks: the seven white buttons on Document, DocumentBusiness, Phone and Profile carry the outline of the keys, 1.5px in navy at 50%, with the height, corners and shadow they had, and no white button with the 1px outline at 10% is left on any of the 31 boards, while Welcome is not touched; the DEV row Keypad on R6, P5, L4, L10, L6 and L11 states the spoken names, the key feedback, the pressed state and the Android screenshot rule in six cases, right above Should, and on the SMS code screen in three cases between Autofill and Should; the same in Spanish on R6, L4 and L6; the row names the backspace with the boards’ own spoken name and is in all three variants of PinEnter; L11 carries a row mark of 864 or later; and Log Out on A1 still leaves to Welcome. Build 863 added a journey of 74 checks: on PinNew, PinEnter, Unlock and Otp the keypad is one grid marked `data-keypad` of ten keys drawn as the white button with a 1.5px outline, `{{keyEdge}}`, and a backspace with no outline; on R6, P5, L4, L10, L6 and L11 each digit is one key, two keys type two digits and backspace takes one away; the outline goes to 20% while a PIN is being saved; the Android keypad of the SMS code screen is that same keypad and the iPhone keeps its own number pad; and on Unlock the name row is the light blue box, with Not you? Log Out inside it. Build 862 added a journey of 87 checks: in Reset Your PIN and Change Number (P4, C3) an ID check that comes back with a problem or an expired ID opens the could-not-verify screen at once, with its own text, the three Support rows and Exit as the only button, in both languages, while R14 and R15 keep their two result states; and the R18 drawing stays while the answers are No and leaves with a Yes. The same build changed what four older journeys said about the first failure screen that is gone: the build 845 journey looks for the larger umbrella drawing on R14 and finds none on C3, the build 853 journey reaches the could-not-verify screen from P4 without tapping Continue, check 32 of the build 854 journey reads the gap of the expired state as a fixed 0px, and the build 860 journey reads the checklist on R14 and R15 only (16 checks, six fewer). The izote journey of builds 848 and 855 gained one check: the drawing is still there after a No. Build 861 added a journey of 44 checks for the locked PIN on L4, L10, L6 and L11: the keypad and Forgot Your PIN? are drawn only while the PIN is not locked, and one gold Reset Your PIN button, 350 x 60 at 20px from the bottom, takes their place when it is, in both languages. The same build rewrote what three older checks said about the lock: the two journeys that lock the PIN on L4 and L6, check 39 of the build 854 journey, and the lock check of the 748 suite, which looked for a keypad that does nothing and for the link. Build 860 added a journey of 22 checks: the checklist of the ID check result that needs a review reads Document received, Selfie received, Verification pending on R14, R15, P4 and C3 in both languages, and it changed the two checks of the build 853 journey that described the old wording. Build 859 added a journey of 78 checks for Jeff’s decisions of Dec 29 on the audit: Yes / No on R7, the country field, the list sheets of R16 and R17, the account type statement and the plain cards, the L14 line and five copy pairs. It changed two older checks to the new markup: the build 842 journey counts two white sheets on each Funds board, the save tray and the list sheet, and the build 854 journey counts the fields that open a list among the fields with 18px text, 40 in all. `ex.fillSelects` also answers the list sheets, through `ex.fillLists` and `ex.pickList(W, id, nth)`: a field that opens a list carries `data-list-field` and its answer in `data-value`. Build 858 added a journey of 15 checks for the app version on the footer line of Welcome: one line, in its place and style, ending “· v4.00”, the same in both languages, and the DEV row that says the number is read from the build. Build 857 added a journey of 8 checks for the true-mirror drawings on R18, L15 and R20. Build 856 added a journey of 14 checks for the underline under Point of Sale on Welcome in both languages; it finds the link among all nodes, because a button with no action is not in `W.clickables()`. Build 854 added a journey of 76 checks for its look and copy fixes and changed four older checks that described the stretching gaps of the ID forms and the 20px typed text). The check count rises by one with every build, because one journey checks that the change log names every build since 739. Build 825 added a journey (11 checks) for the titles reworded in it, build 831 one (9 checks) for the account type icons on the account lists, build 833 one (8 checks) for the person in the ID check icon, and build 835 one (20 checks) for the Registration type headline, the checklist icons with their ring, the form gaps that open when a screen has room, and the drawings centred between their neighbours. Build 840 added a journey (45 checks) for the 5 minutes wording, the C5 text and drawing, L5 left-aligned without its icon, the room in Funds, the L9 line and the underlined links, and build 841 one (13 checks) for the PEP questions as body copy and the first line of One Last Step. Build 842 added one (31 checks) for the 25 trays in the house style, Close & Exit as a link or a button, and the number pad closing under a tray. Build 843 added one (15 checks) for Exit for Now, Not Now and Verify Later as links. Build 844 added one (55 checks) for the 14px between a title and its first paragraph on every screen and in every tray, and the Support number rows built like the account rows. Build 849 added one (22 checks) for the C5 line without the period after its quoted question mark and for the Support rows centred by ink (the phone glyph 0.6px up and right, the text 1px lower). Build 850 added one (81 checks) for the button bar of a scrolling form: the raised edge in place of the fade on ten boards, and the second action under the gold button as a link that still opens its tray (Save Draft, Verify Later, Cancel). Build 851 added one (37 checks) for five fixes from the UI audit: the R7 note for someone who lives abroad as helper text under the country field, the R3 form with nothing left to scroll, every one-line placeholder short enough for its field in both languages, a real message for a number that is not valid (DUI, passport, NIT) in both languages, and the back arrow of P7 and C6 named in Spanish. Build 852 added one (11 checks) that reads every name only a screen reader reads (aria-label, alt, title) on Welcome and the 49 JUMP rows in both languages and fails if one is the same string in English and Spanish, apart from the logo’s alt and the two drawings on Netki’s stand-in screens; it also checks the names of Welcome’s language switch and of the tab bar. Build 853 added one (89 checks) for fourteen flow fixes from the UI audit: the bar of the ID check inside Reset Your PIN and Change Number and of the SMS code screens, Back on the PIN confirmation, no back arrow on R7 in a registration or on P7 and C6, the email error of R7 only after the field is left, the phone number error as one red line with grey help, every field red when no account matches, the review clock on the problem state of R14 and R15, R20 and L14 under review, El Salvador first on R18, the year list from 18 years back, and the names of the ES and EN buttons. In the same build the build 851 checks of the back arrow’s Spanish name on P7 and C6 became checks that the arrow is gone, and the build 852 journey allows the language names Español and English. |
| JUMP | 0 failures, and `English left on Spanish screens: 0` | 50 rows in 2 languages, 1,971 checks (twelve more since build 863: the Keypad row in the DEV notes of R6, P5, L4, L10, L6 and L11, in two languages; six more since build 859: the Title row in the DEV notes of L15 and the Long answers row of R16 and R17, in two languages; two more since build 858, which added a DEV row on Welcome) |
| 748 suite | 0 failures | 54 checks |
| Static | exactly 384 distinct failures, all known: buttons with no action on Home, Profile and Main (Point of Sale), and two DEV rows with the same name on the Document board | 31 boards, 684 variants, 37,133 checks (240 more than at builds 862 and 863, which had 36,893: the DEV row Keypad on four boards; the 384 failures are the same lines) |
| Fuzz | 0 distinct problems | 300 runs, 24,000 actions |

`python3 build.py all` prints `new copy since 812: 134 entries` at build 864 (864 changed no copy; DEV rows are not on that list), at build 863 (863 changed no copy) and at build 862 (the same as at 861: 862 added and changed no string, and took two out of the ID check board, the expired-ID sentences it showed inside Reset Your PIN and Change Number; `copy/registry_862.json` holds 826 keys, two fewer). At build 861 it printed 134 (two more than at 860: the label of the gold button on the two PIN boards, Reset Your PIN / Restablece tu PIN). At build 860 it printed 132 (the same as at 859: the one string 860 changed, the checklist row, was on the list since 853). At build 859 it printed 132 (sixteen more than 858: Continue on the account type statement, Yes and No on R7, the title of the camera tray after a refusal on both Document boards, the six texts that say contact Chivo Support, the SMS sentence of P6 in its two forms, the five texts with We’ll, and the L15 title for the Privacy Policy alone; three of the nineteen keys were on the list already). At build 858 it printed 116 (one more than at 857: the footer line of Welcome, which now ends with the version number). At builds 855 to 857 it printed 115 (856 and 857 changed no copy; twelve more than 853: the PEP definition as an intro, ten list items and a closing line, in place of one string; the Spanish title of C5 and of the duplicate ID tray changed). At build 853 it printed 103 (twelve from 853: the email message of R7, the grey help under the phone number error, the bar names of the ID check inside Reset Your PIN and Change Number, the bar and the line before the Support numbers under review, the two PIN messages that now end “or tap Back to start over.”, and the shorter Spanish no-match message; two from 852, the tab bar’s name on Home and Profile; the screen and sheet titles that went to title case in 822, two of them reworded in 825; nine from 851: four placeholders, four messages for a number that is not valid, and the back arrow’s name on the phone change result).

The counts change only when a build is made or journeys, boards or checks are added; update this table in the
same commit as such a change. On the engineering copy (`outeng`) one journey fails by design: the change-log check.

`prototype/shots_results.json` (since build 860) holds the result states of the ID check that no JUMP row opens by itself: the
result that needs a review and the expired ID, on R14, R15, P4 and C3, in both languages (16 shots; since build 862 the P4 and C3
shots land on the could-not-verify screen, because the ID check shows no failure state of its own in those two flows). The lists of every
row, tray and form state do not reach them, so a build that touches the Verifying board renders this list as well, on the
previous build's boards and on the new ones.

A build that changes Welcome gets the longer check set (Welcome is the designer's approved screen): the rig, the
renders of every row in both languages against the previous build, and two checks of the opening animation, each run
on the previous build's boards and on the new ones:

- `node splash26/frames.js <boards> <outdir> en|es` (in `prototype/`): Welcome frame by frame, 94 frames and the rest
  picture. It is deterministic, so two builds may differ only where the new build changed Welcome and at the build line
  (the grey line under the logo that names the build, y 941 to 959 in these pictures).
- `prototype/splash26/look_viewer.py`: the same in the real viewer, through the artifact-emulator skill. It closes the
  testing guide, steps the animation, reads the Point of Sale link and the glass tray, switches to Spanish and replays
  through the SPLASH pill. `prototype/splash26/look_compare.py <run A> <run B> [boxes]` then counts the differing
  pixels inside the phone screen, with the build line and the boxes that were meant to change set apart; everything
  else must be 0. How to run both is at the top of each file. First used for build 856.

A build that changes what a PIN screen shows or does (PinEnter: L4 and L10; Unlock: L6 and L11) is looked at in the real
viewer as well, because no JUMP row opens the wrong-PIN or the locked state and `render.js` reaches them only by setting
the board's state. `prototype/splash26/look_pin.py` jumps to each row, enters 000000 five times, and takes a picture of
the empty screen, after the 1st and the 4th wrong PIN, of the locked screen and of the screen the way out of the lock
opens, in both languages; `look.json` holds what was on the screen each time. Run it on the previous build's boards and
on the new ones and compare the two runs with `look_compare.py`: every picture of a state the build did not change must
show 0 everywhere. How to run it is at the top of the file. First used for build 861, after its release.

The pictures of `render.js` leave the test pills and the build line out unless a shot sets `"keepChrome": true`. With it, a step
can open a panel that a pill opens: `{"id":"R6","lang":"en","keepChrome":true,"steps":["DEV",300],"devRow":"Keypad"}` shows the
DEV panel of R6, scrolled so that the row named in `devRow` is at its top (since build 864; the panel scrolls, and a new row is
often below what a picture shows). A build that adds or changes a DEV row renders it this way in both languages. No shot list
reaches the SMS code screen or the tray with Open Another Account: `{"board":"Otp","pills":["OS: ANDROID"]}` and
`{"board":"Phone","props":{"path":"register"},"state":{"Phone":{"takenOpen":true,"screen":"otp","code":"503","number":"76676222"}}}`.

## Rebuilding the prototype

1. `cd prototype && python3 build.py all` writes `out/` and `outeng/`. Every `rep()` in build.py asserts the exact count of replacements, so a pass that no longer matches fails loudly.
2. Run the rig; the results under "Testing" must hold.
3. Publish with the artifact tools: read the live version first (get_artifact + list_files), verify the live boards equal the previous build (the sha256 of the 31 files in `out/` against list_files), then publish_files with `base_version` set to the live version. Both prototype artifacts have outside guests; a refused publish is resent identically. When another chat has written a file since this chat last read or saved it (Main.dc.html, or canvas.json on the engineering copy), publish_files answers 409 and names the file: read it with read_file to its end, check it equals the copy on main the build was made from, then resend.
4. Sync the engineering copy from `outeng/` the same way, then update the Miro title, the project change record and the ClickUp/Slack text.
5. Commit and push.

The master's `project/canvas.json` (board labels and the flow note on the canvas) is not generated: `prototype/canvas.master.json` is the file as last published (build 825; unchanged in 826). The engineering copy's is generated into `outeng/canvas.json` from `src/canvas.json.eng`. A change to the canvas texts goes into both.

## Building alongside another chat

Several chats build this prototype at the same time and cannot talk to each other. What they share is this repository and
the live prototype. On Dec 27, 2026 two chats built the same build number five times; the last time, two builds landed
within four minutes of each other while a third was in test. `buildsync.py` (in the root) and four rules prevent the damage:

1. **Say that you are building.** `python3 buildsync.py start <chat> <topic> "<what, which screens>"` pushes a branch
   `wip/<chat>-<topic>` with a notice. A notice informs; it reserves nothing and nobody waits for one.
2. **Look before every full test pass and again right before the update**, not only before the update:
   `python3 buildsync.py check` (exit code 1 when main moved; it lists the landed builds, their screens, the overlap with
   yours and the other notices), and `get_artifact` on the master and the engineering copy. Git cannot see the live
   prototype: a version you have not seen means a build is landing, even if main has not moved yet. Fetch again in a minute.
3. **Whoever is ready goes first.** A long build never asks a short one to wait: it merges the short one.
4. **The build number is final only at release.** If another build landed first: `python3 buildsync.py renumber` (moves your
   number up on your own lines only), commit, `git merge origin/main`, settle `prototype/build.py` by the recipe the
   command prints, take main's `prototype/copy/log.json` and `registry_<n>.json`, `python3 buildsync.py verify`, rebuild,
   `verify` again, run the whole rig, render every row against the landed build.

After the release is on main: `python3 buildsync.py done`.

Three things a merge gets wrong without any error, all caught by `verify`. In `prototype/build.py` the change log line and
the CHANGED_IN chain must stay ONE line each (keeping both sides silently drops a build's entry), and two passes added at
the same place share their closing `return t`, which git keeps once, so the first pass loses it. In `prototype/copy`,
`log.json` remembers the build each string last changed in: your side of it still files your new strings under the number
you gave up, and a rebuild does not move them, so the NEW COPY tab shows them under the build that landed. Take main's file
(`git checkout origin/main -- prototype/copy/log.json`, and the same for the `registry_<n>.json` of the landed build) and
build again. Build 859 was first numbered 856 and showed its strings under 856 until that was done.

The clones the chats work in are single-branch: `git fetch` alone does not see the `wip/` branches. `buildsync.py` fetches
them by name.

A tree that comes from a chat that cannot push (a zip hand-off) is merged, never copied over a clone; the procedure is in `claude/chivo-pipeline-repo-setup.md`.

Records of every build, decision and open question live in the claude.ai Project "Chivo" (named "Chivo Copywriting" until Dec 26, 2026): documents `claude/chivo-prototype-changes-*.md`, `claude/chivo-working-handbook.md`, `claude/chivo-open-questions.md`, `claude/chivo-illustration-style.md`, `claude/chivo-pipeline-repo-setup.md`.
