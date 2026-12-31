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
| `illustrations/` | The Añil y Oro halftone set. `masters/` = crisp-upscaled, ink-snapped delivery masters (C1, C4, C5 at 2766×4096; the P1 lock L2 and the Accounts 4b scene at 4096×4096; `accounts_illus_alpha_tight@3x.png` is the file placed in the prototype since build 815; the Phone number scene G2 at 4096×4096, `PHONE_G2_up_snap.png` and the transparent `PHONE_G2_up_alpha.png`, with `phone_illus_alpha_tight@3x.png` the file placed in the prototype since build 817 (R2, L2) and build 819 (P1, C4)). Placed since build 829, each with its `_up_snap`, `_up_alpha` and `..._alpha_tight@3x.png` files: ERROR_UMBRELLA_C1 (R11 and the expired ID screens), IDCHECK_A (P2, C1), READY_TOAST1 (R20), PINRESET_A (P6), NEWNUMBER_MAN (C5); since build 830 BIOMETRIC_GLANCE (L5) and SUBMITTING_SUN (R20 submitting). The large icons are `prototype/icons.py`; `icons/` holds them as SVG files, and since build 831 the two account type icons of the account lists (`chivo-icon-account-personal.svg`, `chivo-icon-account-business.svg`; the same paths as in `account_icons_831` in `prototype/build.py`). `production-1024/` = the release set at 1024 px wide as placed in Figma (F4, C1 to C5, P1; `C4_1024.png` is the chosen C4, option 1, and `C4_option2_G7_1024.png` the one not chosen, Dec 27, 2026; `PHONE_G2_1024.png` is the Phone number scene; `P1_stipple_superseded_1024.png` is the replaced lock). `originals-as-generated/` = the seven Figma originals before any change. `figure-candidates/`, `lock-candidates/`, `accounts-explorations/`, `phone-explorations/` = the Recraft outputs (full files) behind the choices. `sun-series/` = the El Salvador scenes in front of the gold halftone sun, finished at 4096 px with a transparent background (`*_up_alpha.png`): IZOTE, IZALCO, CENTRO_HISTORICO (the National Palace), SURFER, SURFER_2, PALM_LEFT and MAQUILISHUAT (the national tree). Since Dec 30, 2026 `MAQUILISHUAT_up_alpha.png` is the tree with pink blossom, the only drawing of the set with a third ink (pink #E03C70, in the flowers alone; Jeff, Dec 30: "there needs to be clear pink tones to the flowers", then, of the pink one, "i think this is good. lets update it everywhere"); `MAQUILISHUAT_pink_2` and `MAQUILISHUAT_pink_3` are its two other pink versions, and `MAQUILISHUAT_white`, `MAQUILISHUAT_white_2` and `MAQUILISHUAT_white_3` the white-blossom versions of Dec 29, superseded (the first of them was `MAQUILISHUAT_up_alpha.png` until Dec 30). It is on no screen of the master prototype. In the post-KYC standalone it was on Settings (A2) from that prototype's build 22 (Dec 30, 5:04 PM ET), placed from `MAQUILISHUAT_up_alpha.png`, the pink tree (its build 21 had placed the white one for a few minutes), and since its build 24 (Dec 31, 10:47 AM ET) it is on Home, while there are no transactions: it changed places with the National Palace, which is on Settings since (Jeff, told that the palace of master build 876 would show on PEP and again on Home minutes later: "for no transactions lets swap out the tree"; that Settings takes the palace is the illustrations chat's reading, so that no drawing shows twice after log in). The scripts that finish the series are here too: `mirror_subject.py --scale 1` throws away the reflection the generator drew and prints a true mirror of the drawing (with `--ink3 RRGGBB` for a drawing that has a third ink), and `snap_three_inks.py` snaps such a drawing to navy, gold and its third ink (its `--reink-from` prints the blossom in another pink from the finished file alone). The raw candidates are in `candidates-2026-12-29/` (`maq1` to `maq6` are the white tree) and `candidates-2026-12-30/` (`maq_pink1` to `maq_pink3`, the pink one; `maq_pink1` became the master). `sheet/` = `make.py` and `t.html`, which build the public sheet "Chivo illustrations" (https://claude.ai/artifact/Se6W1ReZDDZjPfp7sTKfnD) from this repository alone, byte for byte; read the first lines of `make.py` before adding a drawing (a new one carries its own code, N117 and up; the next free code is N118). A drawing with an N code that gets placed on a screen keeps its place in the lists and its picture, and is named in `make.py` twice: in `PLACED` with its screen, which moves its card to "Used", and in `UCODE` with the next U number, which is the code its card then shows. Its N code is retired and never used again (Jeff, Dec 31, 2026, 2:57 PM ET, asked whether the placed drawings get renumbered U12 to U16: "we should re number"). So the National Palace is U12 (it was N2), the Maquilishuat U13 (N117), the palm U14 (N19), the Izalco volcano U15 (N1) and the surfer U16 (N3); what was written on Dec 30 and until that hour names them by their N codes. In the post-KYC standalone the palace is on Settings and the tree on Home, while there are no transactions, since its build 24. The captions of "Used" name the master's screens as of build 877 and the standalone's as of its build 28. Since master build 876 (Dec 31, 2026; Jeff: "Lets replace the PEP illustration with teh national palace.") the National Palace is on the master as well, on Politically Exposed Person (R18): its placed file is `masters/centro_historico_illus_alpha_tight@3x.png`, 1074 × 977, the ink box of `sun-series/CENTRO_HISTORICO_up_alpha.png` reduced to the slot's 358px at 3x; the izote stays on We’ve Updated Our Terms (L15). | Procedure: the Claude Doc "Chivo 4.0 illustration production workflow" (https://claude.ai/artifact/TmwexS5D7JVEhXBG2CzyqJ); scripts in `prototype/illus/` |
| `illustrations/gallery/` | The gallery "Chivo illustrated screens" (artifact `81db7435-94cf-412c-831c-b04a8328f2c5`, https://claude.ai/artifact/H33qVpvF23sMt7HvGpcwcx, public): one screen for every drawing of the master and of the post-KYC standalone, in English and Spanish, with Welcome's opening as a clip. `make.py` renders it from the built boards of both branches, `index.html` is the page, `check.js` tests the page, `scan.js` lists the screens that show a drawing. It is pictures: it is refreshed by hand after a build that changes a drawing, a screen that carries one, or Welcome. In the repository since Dec 31, 2026 (master build 877, post-KYC build 24). | `python3 illustrations/gallery/make.py <work folder>`; the steps are in `illustrations/gallery/README.md` |
| `other/` | Smaller supporting folders: `design_copy` (Design Team copy tooling), `figdesign`, `netki`, `oq` (open questions tooling), `rigpub`, `spec778`, `fonts_in` (Articulat CF: the four WOFF2 files that `render.js` and `rlib.js` load, and the OTF family; licensed, keep the repository private). | |

Not included: rendered screenshot folders (`prototype/p797/` is ignored; regenerable with `render.js`), `node_modules` (`setup_links.sh` installs the rig's dependency; Playwright is preinstalled in the Claude environment), and the Recraft/Figma preview files.

## Testing (the rig)

In `suite/`: `node s_journeys.js`, `node s_jump.js`, `node s_748.js`, `node s_static.js`, `node s_fuzz.js`.
In `prototype/`, since Dec 30, 2026: `python3 fit_gate.py`, the fit gate (about a minute and a half; see "Other screen sizes" below).

Every suite tests `prototype/out`, the boards `build.py` just wrote, and says which build it is testing
(`rig: testing build 876 · …`, on stderr). `CHIVO_SRC=<folder>` tests another folder of boards, for example
`CHIVO_SRC=../prototype/outeng` or `CHIVO_SRC=../prototype/copy/boards_812`. The default is set in one place, `suite/rt.js`.

| Suite | Must hold | Counts at build 876 |
| --- | --- | --- |
| Journeys | 0 with failures | 114 journeys, 2,255 checks (build 877 added a journey of 32 checks: the four small sizes carry `--kh:48px;--il:none` together and the Galaxy A16 nothing; the DEV rows Sizes hold the seven new sentences once in each language and none of the old ones; the DEV row Date fields on both ID boards; R2's drawing still reads `--il`. It rewrote nine checks of the journey of 875 for text and values this build changed on purpose. Before it, at 876: 113 journeys, 2,223 checks; build 876 added a journey of 13 checks: on the Pep board the National Palace stands once, in the izote's slot, under its asset id on the master or on the engineering copy, capped at 326px high and hidden on a small phone like every drawing, with no izote and no asset of it left there, while Main keeps the izote once, for L15; R18 opens with the palace and L15 with the izote in both languages, a No keeps the palace and a Yes takes it away; it also rewrote the checks of the journeys of 857, of 848 and 855, and of 862 that had looked for the izote on R18. A journey is a statement of its own at the top level of `s_journeys.js`: the journey of 876 was first inserted inside the body of the journey of 875, where it ran and passed but made the rig count 2,395 checks, and it was moved out after the release; build 875 added a journey of 158 checks: what each SIZE sets, from the helmet's rules (keys 48px under 820 high, no illustration under 800 high, tighter date of birth fields under 384 wide, nothing at 390 × 844 or on the Galaxy A16) and the arithmetic behind the 384; on the four keypad boards the ten keys and the backspace read their height from the phone, one scrolling area stands above the keypad and holds everything of the panel but the keypad, live on R6, P5, L4, L10, L6, L11 and the Android SMS code screen; all 18 illustrations read `--il`, Welcome's art does not; the DEV rows Keypad size and Date fields where they belong, in both languages; Welcome's eight DEV rows Sizes in order, with their line counts and their rules, and every number of the English in the Spanish; the SIZE pill's tooltip; the JUMP rows marked; it also rewrote checks of the journeys of 845, 854, 863, 864 and 874 for markup this build changed on purpose; build 874 added a journey of 40 checks: the block of Main's no-widows helper stands once between its two markers and is run, as it is written, against a made-up page: off where the browser knows `text-wrap: pretty`, on where it does not; it joins a lone last word and nothing else, takes back a join that does not fit, and leaves fields, two-word labels and texts that cannot wrap alone; the copy registry equals the one of build 872; the DEV rows Text wrapping and Language read as decided in both languages; no board's note above its copy table calls the Spanish a draft; and when the SIZE pill gives the phone another width, every join is taken back and decided again there; build 873 added a journey of 86 checks: the SIZE pill goes through its six sizes and back, in both languages, and keeps the size through JUMP, the language switch and PILLS: OFF; at 390 × 844 the phone box is the board itself, with no offset, outline, background or bars; on every other size it has the phone's size and place, the dark board behind it, the button bar where the phone has one and the clock where the row of pills does not stand on it; the rules for `data-size` in Main's helmet hold the frame the formula gives, 823, 791, 771, 698 and 560 high; no board keeps a fixed 390 × 844 frame and 29 read it from the phone; Welcome is measured from the bottom edge; the pill's place on R6, R14, L7 and R11; the tooltip and the change log. Three older checks were rewritten for text the build changed on purpose: Point of Sale's `top` in the journey of 856, the footer line's place in the journey of 858, and the newest build on Welcome's JUMP row in the journey of 872, which now accepts 872 or later. Build 872 added a journey of 20 checks: Welcome's footer line is one `L()` pair in Main, `footerLine`, “CHIVO, S.A. de C.V. · v4.00 Build ###” in English and “… Compilación ###” in Spanish, bound once and never written as static text; the line follows the language switch both ways; the DEV row App version names which word goes with which language, five cases in both languages; no other board holds the footer's words; and the pair is in the copy registry and once in `copy/new_copy.json`. The 858 and 867 journeys check the Spanish line now, and the journey of the build line has one more check. Build 871 added a journey of 37 checks: Main's frame element carries `onClickCapture` once and no other pointer listener; nothing of the two corner hotspots is left; one button for the keyboard, `data-pills-back`, invisible and out of the pointer's reach until it has the focus, where the row of pills starts; the style of PILLS: OFF; the tooltip, the message and card 8 of the testing guide in both languages; and the handler called with made-up clicks on R6, Welcome and R9 in Spanish: one click, two clicks too far apart in time or place, a click on a control that never counts and breaks a pair, the same key three times, two clicks close together, and a second click that the system itself counts as a double click. The 866 journey now brings the pills back with a double click and counts four places that take the row's edge. Builds 869 and 870, made in the functional changes chat, added a journey each, of 52 and 9 checks: no tray has a handle, and the text of the tray Turn On Notifications. The journey of the build line has three more checks, one for each new change log entry. Build 868 added a journey of 20 checks: Main holds nothing of the NEW COPY tab, no data, no tab and no state; the CHANGE LOG panel is the change log alone in both languages, a region with its label, one line of help, GUIDE and the close button; the pill reads CHANGE LOG / CAMBIOS with no dot; its tooltip and card 6 of the testing guide no longer name the tab; `copy/new_copy.json` is of the build under test and holds the six bar titles of build 805 last, with the language that changed, and `copy/log.json` does not file them. It took the 14 checks of the NEW COPY tab out of the 867 journey, which has 32 now, and the journey of the build line has one more, for the new change log entry. Build 867 added a journey of 46 checks, 32 of them left: the scan board tells Main whether it shows a screen of the app, `tellFrame()` after it mounts and after every update, `netkiApp` in Main; on R11 the row of test pills is at the bottom as the capture opens, at the top on the outage screen after the SDK pill, at the bottom again after Try Again, at the bottom while Netki processes and at the top when the capture cannot be sent; Exit leaves for Welcome and the scan opened again starts at the bottom; reached through the scan, the verifying screen and the expired ID result have the row at the top, with Not Now and Exit for Now there, and BACK: TEST ONLY puts it back at the bottom; the same in Spanish; the footer line of Welcome reads “CHIVO, S.A. de C.V. · v4.00 Build ###” in both languages and the DEV row App version says where the two numbers come from. It rewrote the checks of the 858 journey that named the footer line and the check of the 866 journey that named the rule for the ID scan. Build 866 added a journey of 53 checks: the row of five test pills takes its edge from `rowAt` and its tooltips their side from `tipLeft`, `tipCenter` and `tipRight`; on every one of the 50 JUMP rows in both languages the row is at the top with tooltips that open downward, except on W, R11 to R13, L7 and L8, where it is at the bottom with the tooltips it had; on R9 the three placements are 12px from the top, DEV, SCREEN NAME and PILLS work from there, and DEV and CHANGE LOG are not drawn while the JUMP menu is open; both SMS banners of Otp are drawn above the row; cards 2, 7 and 8 of the testing guide say where the row is, in both languages; the ten sentences that were written inline are keys of the STR tables of Document, DocumentBusiness, Phone and Verifying and five `L()` pairs of `pcFailBody` in Main, all in `copy/registry_866.json`, and the screens still read the same in both languages; and no board holds a sentence written inline as `lang === 'es' ? … : …`, so the journey fails when one is added. Build 865 added a journey of 37 checks: on Unlock, the board of the known-device log in (L6, L11), the PIN boxes sit 32px under the intro and the message line 14px under the boxes, the values PinEnter and PinNew have, and the 24px and 8px are gone; the line above the number on the SMS code screen carries the body style that sits under a PIN title, 14px navy on an 18px line, and is no longer grey; Your Account Type and Exit the Identity Check are keys of the STR tables of AccountType, Document and DocumentBusiness, each text written once, and all three are in `copy/registry_865.json`; the screens still read the same in both languages (C1 after Continue, the Cancel tray of C2 and P3, the save tray of R9, the SMS code screen); and L6 and L11 still show the keypad, the link and Log Out. Build 864 added a journey of 75 checks: the seven white buttons on Document, DocumentBusiness, Phone and Profile carry the outline of the keys, 1.5px in navy at 50%, with the height, corners and shadow they had, and no white button with the 1px outline at 10% is left on any of the 31 boards, while Welcome is not touched; the DEV row Keypad on R6, P5, L4, L10, L6 and L11 states the spoken names, the key feedback, the pressed state and the Android screenshot rule in six cases, right above Should, and on the SMS code screen in three cases between Autofill and Should; the same in Spanish on R6, L4 and L6; the row names the backspace with the boards’ own spoken name and is in all three variants of PinEnter; L11 carries a row mark of 864 or later; and Log Out on A1 still leaves to Welcome. Build 863 added a journey of 74 checks: on PinNew, PinEnter, Unlock and Otp the keypad is one grid marked `data-keypad` of ten keys drawn as the white button with a 1.5px outline, `{{keyEdge}}`, and a backspace with no outline; on R6, P5, L4, L10, L6 and L11 each digit is one key, two keys type two digits and backspace takes one away; the outline goes to 20% while a PIN is being saved; the Android keypad of the SMS code screen is that same keypad and the iPhone keeps its own number pad; and on Unlock the name row is the light blue box, with Not you? Log Out inside it. Build 862 added a journey of 87 checks: in Reset Your PIN and Change Number (P4, C3) an ID check that comes back with a problem or an expired ID opens the could-not-verify screen at once, with its own text, the three Support rows and Exit as the only button, in both languages, while R14 and R15 keep their two result states; and the R18 drawing stays while the answers are No and leaves with a Yes. The same build changed what four older journeys said about the first failure screen that is gone: the build 845 journey looks for the larger umbrella drawing on R14 and finds none on C3, the build 853 journey reaches the could-not-verify screen from P4 without tapping Continue, check 32 of the build 854 journey reads the gap of the expired state as a fixed 0px, and the build 860 journey reads the checklist on R14 and R15 only (16 checks, six fewer). The izote journey of builds 848 and 855 gained one check: the drawing is still there after a No. Build 861 added a journey of 44 checks for the locked PIN on L4, L10, L6 and L11: the keypad and Forgot Your PIN? are drawn only while the PIN is not locked, and one gold Reset Your PIN button, 350 x 60 at 20px from the bottom, takes their place when it is, in both languages. The same build rewrote what three older checks said about the lock: the two journeys that lock the PIN on L4 and L6, check 39 of the build 854 journey, and the lock check of the 748 suite, which looked for a keypad that does nothing and for the link. Build 860 added a journey of 22 checks: the checklist of the ID check result that needs a review reads Document received, Selfie received, Verification pending on R14, R15, P4 and C3 in both languages, and it changed the two checks of the build 853 journey that described the old wording. Build 859 added a journey of 78 checks for Jeff’s decisions of Dec 29 on the audit: Yes / No on R7, the country field, the list sheets of R16 and R17, the account type statement and the plain cards, the L14 line and five copy pairs. It changed two older checks to the new markup: the build 842 journey counts two white sheets on each Funds board, the save tray and the list sheet, and the build 854 journey counts the fields that open a list among the fields with 18px text, 40 in all. `ex.fillSelects` also answers the list sheets, through `ex.fillLists` and `ex.pickList(W, id, nth)`: a field that opens a list carries `data-list-field` and its answer in `data-value`. Build 858 added a journey of 15 checks for the app version on the footer line of Welcome: one line, in its place and style, ending “· v4.00”, the same in both languages, and the DEV row that says the number is read from the build. Build 857 added a journey of 8 checks for the true-mirror drawings on R18, L15 and R20. Build 856 added a journey of 14 checks for the underline under Point of Sale on Welcome in both languages; it finds the link among all nodes, because a button with no action is not in `W.clickables()`. Build 854 added a journey of 76 checks for its look and copy fixes and changed four older checks that described the stretching gaps of the ID forms and the 20px typed text). The check count rises by one with every build, because one journey checks that the change log names every build since 739. Build 825 added a journey (11 checks) for the titles reworded in it, build 831 one (9 checks) for the account type icons on the account lists, build 833 one (8 checks) for the person in the ID check icon, and build 835 one (20 checks) for the Registration type headline, the checklist icons with their ring, the form gaps that open when a screen has room, and the drawings centred between their neighbours. Build 840 added a journey (45 checks) for the 5 minutes wording, the C5 text and drawing, L5 left-aligned without its icon, the room in Funds, the L9 line and the underlined links, and build 841 one (13 checks) for the PEP questions as body copy and the first line of One Last Step. Build 842 added one (31 checks) for the 25 trays in the house style, Close & Exit as a link or a button, and the number pad closing under a tray. Build 843 added one (15 checks) for Exit for Now, Not Now and Verify Later as links. Build 844 added one (55 checks) for the 14px between a title and its first paragraph on every screen and in every tray, and the Support number rows built like the account rows. Build 849 added one (22 checks) for the C5 line without the period after its quoted question mark and for the Support rows centred by ink (the phone glyph 0.6px up and right, the text 1px lower). Build 850 added one (81 checks) for the button bar of a scrolling form: the raised edge in place of the fade on ten boards, and the second action under the gold button as a link that still opens its tray (Save Draft, Verify Later, Cancel). Build 851 added one (37 checks) for five fixes from the UI audit: the R7 note for someone who lives abroad as helper text under the country field, the R3 form with nothing left to scroll, every one-line placeholder short enough for its field in both languages, a real message for a number that is not valid (DUI, passport, NIT) in both languages, and the back arrow of P7 and C6 named in Spanish. Build 852 added one (11 checks) that reads every name only a screen reader reads (aria-label, alt, title) on Welcome and the 49 JUMP rows in both languages and fails if one is the same string in English and Spanish, apart from the logo’s alt and the two drawings on Netki’s stand-in screens; it also checks the names of Welcome’s language switch and of the tab bar. Build 853 added one (89 checks) for fourteen flow fixes from the UI audit: the bar of the ID check inside Reset Your PIN and Change Number and of the SMS code screens, Back on the PIN confirmation, no back arrow on R7 in a registration or on P7 and C6, the email error of R7 only after the field is left, the phone number error as one red line with grey help, every field red when no account matches, the review clock on the problem state of R14 and R15, R20 and L14 under review, El Salvador first on R18, the year list from 18 years back, and the names of the ES and EN buttons. In the same build the build 851 checks of the back arrow’s Spanish name on P7 and C6 became checks that the arrow is gone, and the build 852 journey allows the language names Español and English. |
| JUMP | 0 failures, and `English left on Spanish screens: 0` | 50 rows in 2 languages, 2,015 checks (42 more since build 874: eight DEV rows Sizes on Welcome, the row Keypad size on six rows and the row Date fields on seven, each in two languages; two more since build 873: the DEV row Text wrapping on Welcome, in two languages; twelve more since build 863: the Keypad row in the DEV notes of R6, P5, L4, L10, L6 and L11, in two languages; six more since build 859: the Title row in the DEV notes of L15 and the Long answers row of R16 and R17, in two languages; two more since build 858, which added a DEV row on Welcome) |
| 748 suite | 0 failures | 54 checks |
| Static | exactly 384 distinct failures, all known: buttons with no action on Home, Profile and Main (Point of Sale), and two DEV rows with the same name on the Document board | 31 boards, 684 variants, 37,910 checks (744 more than at builds 873 and 874, which had 37,166: the DEV rows build 875 added on the keypad boards and the two ID boards; those two builds had 24 more than builds 867 to 872, which had 37,142: build 873 added one control to Main, the SIZE pill; those builds had six more than build 865, which had 37,136: the six keys build 866 added to the STR tables, one check each; build 865 had three more than build 864, which had 37,133: its three new keys; build 864 had 240 more than builds 862 and 863, which had 36,893: the DEV row Keypad on four boards; the 384 failures are the same lines) |
| Fuzz | 0 distinct problems | 300 runs, 24,000 actions |
| Fit gate | `fit gate: PASS`: no finding that `prototype/fit_known.json` does not hold | 448 states at the 5 frames of the SIZE pill's phones. Known at build 875: Galaxy A16 none; 360 × 800 and 360 × 780 six each, all L8 (the card covers Refresh; Home is being redrawn in the post-KYC standalone); iPhone SE 21 on 15 states; 320 × 569 99 on 60 states. Build 875 took 16 away at 360 × 780 (the keypad of L6 and L11, which ended 12px under the phone's bar and ends 22px above it with 48px keys), 20 at the iPhone SE and 61 at 320 × 569; at builds 873 and 874 the two smallest had 41 on 35 states and 160 on 93 |

Since build 868 the list of new and changed copy is a file, `prototype/copy/new_copy.json`, and nothing in the prototype shows it: the NEW COPY tab of the CHANGE LOG panel, which held it from build 813 to build 867, is gone, and so is `copy_flag()` in `build.py` (Jeff, Dec 29: he wants that list on the copy review sheet only, the Sheets artifact `49cf6097-57a1-4435-bcd8-d6ea9bb4c269`). `build_all()` writes the file on every build: `build`, `base` (812), `entries` (one per key: `k`, the board `b`, `st` = `new`, `both`, `en` or `es` for what changed, the `build` it changed in, and `en` and `es`, or `xx` for a text that is the same in both languages) and `rows` (the JUMP rows of each board). The tab New since sign-off on the review sheet is filled from it; `claude/chivo-copy-review-matrix.md` in the project says how. At build 868 the count is the same 154 and `copy/registry_868.json` holds 840 keys.

`prototype/copy/sheet_tab.py` builds that tab's rows from `new_copy.json`, the baseline, the registry, what every JUMP row shows as it opens
(`node suite/opening_texts.js`) and an export of the sheet itself, whose Review list says what the reviewers have seen. A row is one
English/Spanish pair that the Review list does not show as it is now, with what changed (new text, reworded, or capitals or punctuation
only, and in which language), the reviewed wording beside it, its JUMP rows and whether it is in view as the row opens. At build 868:
154 keys, 139 pairs (the privacy screens keep their English and their Spanish on two boards, and the twelve parts of the definition of a
politically exposed person are one row beside the reviewed paragraph), 11 left out because the Review list already shows that exact pair,
101 rows. `prototype/copy/sheet/new_since_signoff_868.csv` is the file the sheet imported on Dec 29, 2026, so no text was typed again on
the way, and the `.json` beside it holds the same rows with their keys. After later builds, `--after 868` gives only the newer rows, to add
under the ones the reviewers have marked. A text that already has a row on the tab and has changed again: if that row carries no mark,
suggestion or comment, bring the row itself up to date (the changed cells and its Build cell); if it carries one, leave it and add the
new wording as a new row. On Dec 30, 2026, at build 872, `--after 868` gave three rows (`prototype/copy/sheet/new_since_signoff_872_added.*`):
the footer line of Welcome, whose row 1 was brought up to date in place (Spanish “… Compilación ###”, Build 872), and the two sentences of
the notification tray that build 870 changed, added as rows 102 and 103. The tab has 103 rows since, 60 of them with new or changed Spanish. The script prints which reviewed text it took a new one to replace where it had to guess: read
that before the rows go anywhere.

`python3 build.py all` prints `new copy since 812: 158 entries (6 of them from before it: COPY_BEFORE_BASE)` at build 872 (four more than at 867: the four sentences of the notification tray that build 870 changed, `Home.notifBody`, `Home.notifNext`, `Outcome.notifNext` and `Verifying.notifNext`. At build 872 the footer line of Welcome stopped being static text: it is the `L('en', 'es')` pair `footerLine` in Main, “… Build ###” in English and “… Compilación ###” in Spanish, and its key is `Main.L:footerLine:CHIVO, S.A. de C.V. · v4.00 Build ###`. `suite/copy_registry.js` reads it because `MAIN_L_KEEP` names `footerLine` beside the `du…` values; the rule finds nothing new in `copy/boards_812`, so `copy/base_812.json` is unchanged, and the line stays one entry of the list, filed under build 872. A pass that looks for the footer by its static text, `>CHIVO, S.A. de C.V.`, finds none since this build. `copy/registry_872.json` holds 840 keys). It printed 154 at build 867 (six more than at 866: the six bar titles that changed at build 805, after the copy review sheet of build 780 and before the baseline, are listed too, `Document.bar`, `DocumentBusiness.bar`, `Netki.outBar` and `Verifying.title`, “Identity Check” / “Verificación”, and `PhoneChange.bar` and `PhoneChangeResult.bar`, “Change Number”, where only the English changed; `COPY_BEFORE_BASE` in `build.py` names them with the build they changed in, they are not written to `copy/log.json`, and the list has them last; the footer line of Welcome changed its text and with it its key, then `Main.text:CHIVO, S.A. de C.V. · v4.00 Build ###`, so it stays one entry; `copy/registry_867.json` holds 840 keys). It printed 148 at build 866 (eleven more than at 865: ten sentences that were written inline, where the registry cannot see them, are STR keys now, `Document.exitBody`, `DocumentBusiness.exitBody`, `Phone.introNewNumber`, `Verifying.problemBodyLogin`, `Verifying.successBodyPin` and `Verifying.successBodyPhone`, and five `L('en', 'es')` pairs of `pcFailBody` in Main, which `suite/copy_registry.js` reads since this build, keyed `Main.L:pcFailBody:<English>`; no word on a screen changed; `copy/registry_866.json` holds 840 keys; the new rule of the extractor finds nothing in `copy/boards_812`, so `copy/base_812.json` is unchanged). It printed 137 at build 865 (three more than at 864: the title Your Account Type of the account type statement in Change Number, and the tray title Exit the Identity Check on the two Document boards; no word on a screen changed, the three texts were written inline as `lang === 'es' ? … : …`, where `suite/copy_registry.js` cannot see them, and moved into the STR tables; `copy/registry_865.json` holds 829 keys, three more). Copy written inline like that is on no list: put new copy into a STR table. It printed 134 at build 864 (864 changed no copy; DEV rows are not on that list), at build 863 (863 changed no copy) and at build 862 (the same as at 861: 862 added and changed no string, and took two out of the ID check board, the expired-ID sentences it showed inside Reset Your PIN and Change Number; `copy/registry_862.json` holds 826 keys, two fewer). At build 861 it printed 134 (two more than at 860: the label of the gold button on the two PIN boards, Reset Your PIN / Restablece tu PIN). At build 860 it printed 132 (the same as at 859: the one string 860 changed, the checklist row, was on the list since 853). At build 859 it printed 132 (sixteen more than 858: Continue on the account type statement, Yes and No on R7, the title of the camera tray after a refusal on both Document boards, the six texts that say contact Chivo Support, the SMS sentence of P6 in its two forms, the five texts with We’ll, and the L15 title for the Privacy Policy alone; three of the nineteen keys were on the list already). At build 858 it printed 116 (one more than at 857: the footer line of Welcome, which now ends with the version number). At builds 855 to 857 it printed 115 (856 and 857 changed no copy; twelve more than 853: the PEP definition as an intro, ten list items and a closing line, in place of one string; the Spanish title of C5 and of the duplicate ID tray changed). At build 853 it printed 103 (twelve from 853: the email message of R7, the grey help under the phone number error, the bar names of the ID check inside Reset Your PIN and Change Number, the bar and the line before the Support numbers under review, the two PIN messages that now end “or tap Back to start over.”, and the shorter Spanish no-match message; two from 852, the tab bar’s name on Home and Profile; the screen and sheet titles that went to title case in 822, two of them reworded in 825; nine from 851: four placeholders, four messages for a number that is not valid, and the back arrow’s name on the phone change result).

The counts change only when a build is made or journeys, boards or checks are added; update this table in the
same commit as such a change. On the engineering copy (`outeng`) one journey fails by design: the change-log check.

`prototype/shots_results.json` (since build 860) holds the result states of the ID check that no JUMP row opens by itself: the
result that needs a review and the expired ID, on R14, R15, P4 and C3, in both languages (16 shots; since build 862 the P4 and C3
shots land on the could-not-verify screen, because the ID check shows no failure state of its own in those two flows). The lists of every
row, tray and form state do not reach them, so a build that touches the Verifying board renders this list as well, on the
previous build's boards and on the new ones.

`prototype/shots_pin_sms.json` (since build 865) holds 30 shots, 15 in each language, of states that those lists do not reach
either: the known-device log in (L6) empty, after a wrong PIN, locked and with the biometric button, and L11 empty and after a
wrong PIN; the SMS code screen of the four flows (R2, L2, P1, C4) on the iPhone, and on R2 also on Android and with digits typed;
the account type statement of Change Number (C1 after Continue); and the tray behind Cancel on the ID check of Change Number and
Reset Your PIN (C2, P3). Every shot measures `h2`, `p`, `[data-keypad]`, `[data-who]`, `button` and `label`. A build that
touches the Unlock or Otp board renders it on the previous build's boards and on the new ones.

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

The row of five test pills (JUMP, SCREEN NAME, PILLS, CHANGE LOG, DEV) sits at the top of every screen with a title bar
since build 866, and at the bottom on Welcome, during Netki's capture in the ID scan and on the home screen, where the top is
taken (`rowLow` in Main). Since build 867 the scan board tells Main when it shows a screen of the app and not the capture, its two
outage screens and the verifying screens (`tellFrame()` in Netki, `netkiApp` in Main), and the row sits at the top there too.
`prototype/shots_scan_app.json` holds those screens, 16 shots: the two outage screens, the verifying screen with its notifications
tray and the expired ID result, reached through the scan from R11, in both languages, without and with the pills.
A build that moves the row, or puts something into the top 44px of a screen, renders every row, tray and state with
`"keepChrome": true` on the previous build's boards and on the new ones: outside the two strips of the row (y 10 to 42 and
802 to 836) only the build line, the moving marks and the random SMS code may differ. `prototype/splash26/look_pills.py`
looks at the row in the real viewer: where each pill is, which way its tooltip opens, whether the link under a main button
is the topmost thing at its own centre, and whether the two SMS banners of the code screen lie over the row while they show.
Since build 867 it also plays the ID scan from R11: the capture, both outage screens (the second by playing the capture through
with the SDK pill on CAN'T SEND), the verifying screen, the expired ID result and the way back into the capture.
Since build 868 it also opens the CHANGE LOG panel from R9 and reports what the pill reads, the panel's label, its buttons and how
its text starts (`panel` in look.json, `panel_log_en.png`): the panel must hold GUIDE and the close button and no tab.

PILLS: OFF hides every yellow pill, the row included. Since build 871 the way back is a double click or a double tap anywhere
on the screen that is not a button, a link, a key or a field (`pillsTap` in Main, on the frame's own element through
`onClickCapture`; two clicks within half a second and 30px, or a second click that the system itself counts as a double click);
the two invisible hotspots of the bottom-right corner are gone. One button is left for the keyboard, SHOW PILLS
(`data-pills-back`): it sits where the row starts, and it shows and takes a click only while it has the focus. The rig calls the
handler with made-up events, so a build that touches this is also looked at with `prototype/splash26/look_pills_back.py`, which
uses a real mouse, a real keyboard and emulated touch in the real viewer: that the viewer forwards `onClickCapture` at all, what
a real double click sends, that a double click on a key types two digits and leaves the pills hidden, that Tab reaches the
button, what a double tap sends, and with `cover` how much of every JUMP row is not a control (at build 871 at least 66% of
the screen on every row but R14 and R15, where the open notifications tray leaves 24%). It makes the viewer's window taller
(`Browser.setWindowBounds`), which is what lets real clicks reach the whole phone screen. It is Chromium, not Safari: on an
iPhone the double tap is not checked by anything here. In the viewer React's root container is `div#dc-root`, below `<body>`,
and it is the element that listens for clicks; that is what makes iOS send a click for a tap on plain text.
A spinner turns on R20 as well as on P4, C3, R14, R15 and the notifications tray: two renders of those may differ there.

The pictures of `render.js` leave the test pills and the build line out unless a shot sets `"keepChrome": true`. With it, a step
can open a panel that a pill opens: `{"id":"R6","lang":"en","keepChrome":true,"steps":["DEV",300],"devRow":"Keypad"}` shows the
DEV panel of R6, scrolled so that the row named in `devRow` is at its top (since build 864; the panel scrolls, and a new row is
often below what a picture shows). A build that adds or changes a DEV row renders it this way in both languages. No shot list
reaches the SMS code screen or the tray with Open Another Account: `{"board":"Otp","pills":["OS: ANDROID"]}` and
`{"board":"Phone","props":{"path":"register"},"state":{"Phone":{"takenOpen":true,"screen":"otp","code":"503","number":"76676222"}}}`.

### Safari's engine (WebKit), since Dec 30, 2026

Every render and every look in the real viewer is Chromium. Since Dec 30, 2026 `render.js` and `splash26/frames.js` also draw in
Safari's engine: `CHIVO_ENGINE=webkit`. It is Playwright's WebKit for Linux (26.6 when it was installed), the engine of Safari and
of every browser on an iPhone, without anything that is the phone's own. Install it once per workspace with
`python3 -m playwright install webkit`; the workspace must be allowed to reach `cdn.playwright.dev` and
`playwright.download.prss.microsoft.com` (Jeff allowed both for his account on Dec 30; an open chat got the change at once).

- `sh prototype/engines.sh webkit prototype/out /abs/run_webkit` renders the five pills-hidden shot lists, 254 screens, trays and
  states in both languages, in about a minute, and `engines.sh chromium …` does the same in Chromium. With `CHIVO_RECTS=1`, which
  the script sets, `index.json` holds every element's box, its lines and where each line breaks.
- `python3 prototype/engines.py /abs/run_chromium /abs/run_webkit` compares the two runs element by element.
- At build 872: 237 of the 254 are laid out the same within 1px. In 17 the checkbox rows (R1, L1, L15, R19 and one tray) sit
  1.5px lower in Safari's engine and what follows them up to 2px lower, and L12's form is 1px longer. No text takes another number
  of lines anywhere. 268 texts on 182 screens and states break their lines at other words: both engines honour `text-wrap: pretty`
  (the no-widows rule of build 802) and each chooses its own breaks, Safari's over the whole paragraph. With it neither engine
  leaves a lone last word on any screen but Home. All 840 style declarations of the boards are understood by both engines
  (`CSS.supports`), and the edge of the button bar follows the scroll in both.
- A Safari that does not know `text-wrap: pretty` or scroll-driven animations (both came with Safari 26, so iOS 18 and earlier)
  wraps plainly and never shows the edge of the button bar. `CHIVO_CSS='*:not(h1):not(h2):not(h3):not([style*="text-wrap"]){text-wrap:wrap !important}'`
  renders that: 65 lone last words on 57 of the 254 screens and states outside Home, with every box where it was.
- What this engine cannot show: the blur behind Welcome's glass tray and language switch (it accepts `backdrop-filter` and does not
  draw it; an iPhone does, and Main carries the prefixed and the plain form), and everything a phone does on its own: touch
  gestures, the on-screen keyboard, text size settings, the safe areas. The real viewer cannot be opened in it either: the
  emulator serves its page to its own Chromium only.
- Safari's engine decodes a large picture after the page's load event. `render.js` waits until every picture is decoded and a
  frame is drawn, and draws two frames after a scroll; without that the illustrations were missing from its pictures. The
  Chromium pictures did not change (241 of 254 identical, the rest at the spinners and the random SMS code).
- The opening animation: `CHIVO_ENGINE=webkit node splash26/frames.js out <dir> en` gives the same 95 frames; they go through
  the same stages as Chromium's.

### No widowed words in every browser (build 874)

The no-widows rule of build 802 is `text-wrap: pretty`, which a browser either knows or ignores. Since build 874 Main carries a
helper for the browsers that ignore it (Safari before 26, so every browser on iOS 18 and earlier). It stands in Main's
constructor after the tooltip helper, between the markers `/* widows:start */` and `/* widows:end */`, and installs once per page.

- It stops at once where `CSS.supports('text-wrap', 'pretty')` is true: in Chrome and in Safari 26 or later nothing of it runs,
  and `window.__chivoWidows` reads `off`. Where it runs it reads `on`.
- It runs when the board loads, whenever a text is added or changed (a MutationObserver) and when the fonts have loaded. For a
  text of three words or more whose last line holds one word it puts a no-break space between the last two words, measures
  again, and takes the join back when the pair does not fit its box. It joins only at the end of a block (a line break or a
  block may follow), never in a field, in a text that cannot wrap, or in a text that itself puts its last word on a new line.
  `window.__chivoWidowsCount` holds how many texts it joined and how many it left.
- `window.__chivoWidowsForce = true`, set before the board loads, makes it run in any browser. For tests only.
- No string of a board changes: the copy tables, the copy registry and the review sheet know nothing of it. The rig has no page
  to measure, so nothing of it runs there; the 873 journey cuts the block out and runs it against a made-up page.
- `CHIVO_WIDOWS=1` for `render.js` (and through `engines.sh`) cuts the block out of Main and runs it in the page, forced on, in
  a fresh window for every shot; `index.json` then holds `widows` (`state`, `joined`, `left`). Together with the `CHIVO_CSS`
  rule of the section above this draws what an older iPhone shows. At build 874: 77 lone last words on 65 of the 254 screens
  and states before the helper (65 on 57 outside Home), none after; it joined 77 texts and left 5 hidden labels, and every box
  stayed where it was.
- `splash26/look_widows.py`, run through the emulator's wrapper like `look_viewer.py`, walks every JUMP row in the real viewer
  three ways (normal, with the rule taken away, and with the helper forced on as well) and counts lone last words by itself.
- The SIZE pill of build 873 gives the phone another width through the attribute `data-size`. The helper watches that one
  attribute, takes every join back and decides again at the new width. At 320 × 569, drawn the same way: 193 lone last words
  on 124 of the 254 screens and states before the helper and 18 after (Home's greeting, whose box is too narrow for the pair,
  link texts and two-word names); it joined 183 texts and left 13, and every box stayed where it was. `look_widows.py` also
  taps the pill through its six sizes on five rows with the helper live: no lone last word at any size.
- Not covered: a text whose last word is a link. Not tested: a real iPhone on iOS 18 or earlier.
- The app: the rule is a requirement for engineering (DEV row Text wrapping on Welcome). The helper is the prototype's
  stand-in, not code to port.

### Other screen sizes (the fit check), since Dec 30, 2026

The prototype is drawn at 390 × 844. Of the phones of Chivo's active accounts (Jeff's data of Dec 30, 2026; record
`claude/chivo-screen-size-analysis-2026-12-30.md` in the Project) 64% are narrower and 52% shorter: the most common is
384 × 832 (23%) and 22% are 360 wide. `prototype/fit.js` lays every state of the shot lists out at other frame sizes and
measures what is cut off, covered, overlapping or clipped sideways, how far each form scrolls, how tall each drawing is
and how many lines each text takes. `prototype/fit_report.py` reports what is new against 390 × 844.
`prototype/fit_sizes.json` is the ladder of 50 sizes used on build 872, and `prototype/shots_fit_extra.json` holds the two
rows that open under a tray (R14, R15) with the tray closed. How to run them, and how a screen height becomes a frame
height once the status bar and the three-button bar are taken off, is at the top of `fit.js`. Since build 873 the boards read their frame from `--fw` and `--fh` themselves and Welcome is held to the
bottom edge by `--sh`; `fit.js` sets the three and replaces only Main's own box and the phone's, and `RULE8=1` matters only
for boards older than 873.

On build 872 (448 states, both languages): nothing is cut or covered down to a frame of 820 at any width from 360 up.
L8 (Home outside El Salvador) breaks from 810, and Welcome as the prototype draws it, from the top, from 790; with
`RULE8=1`, the way the app anchors it, Welcome holds at all 50 sizes. L6 and L11 need a frame of 770. Everything else
fits down to 719. At 360 and at 320 wide nothing is clipped sideways but the name in the box of L6 and L11, at 320.

**The fit gate.** `python3 fit_gate.py`, from `prototype/`, is run on every build with the rig. It runs `fit.js` at
390 × 844 and at the five frames of the SIZE pill's phones (384 × 823, 360 × 791, 360 × 771, 375 × 698, 320 × 560) over
the eight shot lists, and fails when a state has a finding that `prototype/fit_known.json` does not hold. A finding is
(state, frame, kind): cut off, covered, overlapping a control or clipped sideways where 390 × 844 is not, or under the
phone's own bar. That last kind is new with the gate: a size may carry a third number, the px at the bottom of the frame
that lie under the phone's bar (12 with the three-button bar, because a button 20px above the frame's bottom is 8px above
the bar; 0 on the iPhone SE), and text or a control with a box of its own that shows there is recorded as `bar`. A bare
control such as a tab counts through its text.

The rule for `fit_known.json` is at the top of `fit_gate.py`. Galaxy A16, 360 × 800 and 360 × 780 are the sizes the
design is judged at: a new finding there is a defect of the build and is fixed, not recorded. iPhone SE and 320 × 569
are below the design target: a new finding there is looked at and, if the screen is simply not fitted for that size yet,
recorded with `--update`, with a line in the change record. `--update` also drops findings that are gone; commit the file
with the build. `--src outeng` tests another folder, `--keep <dir>` keeps the two result files for `fit_report.py`.
Checked when it was written: with the keys of PinNew made 92px high the gate fails with 16 new findings (R6 and P5, the 0
key cut off, from 360 × 800 down) and names them.

### The SIZE pill and the frame, since build 873

SIZE is a test pill at the left under the title bar. One tap goes to the next phone: 390 × 844 (the design size), Galaxy
A16 (384 × 832, the most common phone of Chivo's accounts), 360 × 800, 360 × 780, iPhone SE (375 × 667), 320 × 569. It
fits nothing: it shows every screen on the frame that phone leaves the app, so a screen that does not fit shows it.
"Fits" is judged with SIZE: GALAXY A16, not at 390 × 844 (Jeff, Dec 30, 2026).

How it is built, and what a later pass has to respect:

- Main draws every screen inside one box, `<div data-phone="1" data-size="{{sizeKey}}">`. Main's own test controls (the
  row of pills, SIZE, the JUMP, DEV and CHANGE LOG panels, the guide, the toast) are outside it. At 390 × 844 the box is
  the board itself and must stay invisible: no offset, no clip, no outline, no background. A second full-size navy layer
  under the real viewer's rounded corners hardens their edge; `look_viewer.py` shows it as about 48 pixels a corner.
- `SIZES_873` in `build.py` is the one table of sizes. It writes the rules for `data-size` into Main's helmet
  (`--fw` and `--fh` the frame, `--ft` its lift, `--sh` the screen height, `--st` the status bar, `--tb` what a button
  bar takes beyond 30px, `--dk` the scale of Welcome's art) and `var CHIVO_SIZES` into Main's script. The frame of a
  phone is its height + 51 − its status bar − (max(20, bottom inset + 8) − 20). On every other size the phone stands
  36px minus its status bar under the top of the board, so the frame starts 15px above the board on all of them
  (`SIZE_LIFT_873`) and a screen stands at one height.
- Custom properties are set only by those helmet rules and read only as `var(--x, default)` in inline styles.
- A board never carries a literal `width: 390px; height: 844px`: it says `width: var(--fw, 390px); height: var(--fh, 844px)`,
  and the pass `size_switch_873` stops the build otherwise. A new board, or a new frame on an old one, goes into
  `FRAMES_873` with its count. A position is measured from an edge every phone has, not from the top of an 844px frame.
- The pill is a button with the pills' shared style. Its place is `sizeAt` in `renderVals()`: 133 under the top of the
  frame, 163 on Home, 201 on the ID check's own screens, where that board keeps two pills of its own at the left. It
  takes taps 15px beyond itself (`data-size-hit`, a `::before` rule in the helmet), above itself at 390 × 844 and below
  on the other sizes, so the area that takes a tap never moves. A board keeps its own test pills off the left side at
  133, and out of the top 27px of its frame, which the phone's status bar takes on the other sizes (Home's BACK: TEST
  ONLY and REGION and the ID scan's NEXT SCAN are cut there and still take a tap).
- A `render.js` shot sets the phone with `"state": {"Main": {"size": 1}}` (1 to 5 in the order above) and shows the
  phone's clock in a picture without pills with `"pillsOff": true` beside it.
- `prototype/splash26/look_size.py` is the real-viewer look: real clicks at one point through the six sizes on Welcome
  and on R6, and the frame of the mounted board must be the phone's on every size, which proves that the helmet's custom
  properties reach the boards there. Run it for a build that touches SIZE, the phone box or the boards' frame. Same
  set-up and arguments as `look_viewer.py`.

### The small-phone layout, since build 875

Jeff's decisions of Dec 30, 2026, from his data of active accounts by screen size (records
`claude/chivo-screen-size-analysis-2026-12-30.md` and `claude/chivo-prototype-changes-2026-12-30d.md` in the Project):
the layout changes by the phone's screen size at fixed numbers, not by the room a screen happens to have. Build 875 had two
heights; **since build 877 it is one height and one width** (Jeff, Dec 31, 2026, in the functional changes chat, on two
cut-offs or one: "lets just keep one rule"; record `claude/chivo-prototype-changes-2026-12-31c.md`; 2026-12-31b is the
record of build 876).

| Rule | Phones | Share of accounts | SIZE that shows it |
| --- | --- | --- | --- |
| Screen height under 820: keypad keys 48px high, not 60px, and no illustration (until build 877 illustrations went only under 800) | shorter than 820 | 21.3% | 360 × 800, 360 × 780, IPHONE SE, 320 × 569 |
| Screen width under 384: the three date of birth fields tighter (8px between them, 10px and 22px inner padding, the arrow 8px from the edge) | narrower than 384 | 25.6% | 360 × 800, 360 × 780, IPHONE SE, 320 × 569 |

How it is built, and what a later pass has to respect:

- `one_cutoff_877` runs after `palace_pep_876`: in Main it puts `small_css_877()` in the place of what `small_css_875()` wrote
  (`--kh:48px;--il:none` together for every size under 820 high, so `--il` is set by four sizes), and it rewrites, by exact
  replacement, the sentences of the DEV rows Sizes on Welcome, of the SIZE pill's tooltip and of the DEV row Date fields that
  the ClickUp task for engineering (17tn9eah2z2) no longer agrees with: one cut-off, reading text up to 130% with no lower
  limit, nothing cut off on screens at least 360 × 780 with no extra work for smaller ones, two sizes to test at, no bar
  above the keyboard. `SIZES_TEXT_877` and `DOB_TEXT_877` hold the pairs; the pass stops the build when an old sentence is
  not found once. A later change to a rule changes those rows, the screen's own row and the task together.
- `small_phones_875` runs after `no_widows_874`. `small_css_875()` derives the rules from `SIZES_873` and appends them to
  the helmet after the rule of `data-size-hit`: `--kh` (key height), `--il` (`none` for illustrations), `--dg`, `--dl`,
  `--dr`, `--dc` (the date row's gap, left and right padding, the arrow's distance). As at 873, a custom property is set
  only by a rule of a named size and read only as `var(--x, default)` in an inline style, so 390 × 844 and the Galaxy
  A16 draw what they drew: at 390 × 844 the 461 pictures with the pills hidden and the 238 with them shown equal build
  874 but for the build line, the spinners and the random SMS code.
- Keypad boards (PinNew, PinEnter, Unlock, Otp): the ten keys and the backspace are `height: var(--kh, 60px)`. The one
  `height: 60px` left on PinEnter and Unlock is the Reset PIN button of the locked state. A pass that finds a key by
  `height: 60px; padding: 0; box-sizing` finds none.
- On those boards everything of the white panel but the keypad stands in `<div data-keypad-top …><div style="display:
  flex; flex-direction: column">`: a scrolling area that takes the room the spacer `<div style="flex: 1"></div>` took
  (the spacer is gone; Unlock keeps the one inside its row of links), with the panel's top and side padding moved inside
  it so it clips nothing that was not clipped, and `scrollbar-width: none`, because a phone shows no scrollbar and a
  browser that draws one takes 15px from the area. Otp's Android keypad lost its `margin: auto`: the area pushes it down.
  A pass that inserts something above the keypad inserts it inside the inner column; a check that walked from the panel
  to the title has two more elements on the way.
- Every `<img … data-illus="…">` starts its style with `display: var(--il, block);` (18 on 16 boards; the journey counts
  them). A new illustration is written the same way. Welcome's dots, its opening animation and the logo never read it.
  The drawing's box is flexible on every board, so a hidden drawing leaves empty room, not a hole of fixed height.
- Document and DocumentBusiness: the date of birth row reads `--dg`, its three selects `--dl` and `--dr`, its three
  arrows `--dc`. The cut-off is `DOB_TIGHT_875 = 384`. The widest chosen value is "05 may" in Spanish, 63.2px (Articulat
  CF Medium 18px, 0.02em). The room a field leaves its text is (W − 40 − 2 gaps) / 3 − 2 − padding: as drawn 68px at 390
  and 66px at 384, but 63.0px at 375 and 58px at 360; tighter, 72.3px at 375 and 67.3px at 360, and enough from 348 wide
  up. Under 348 wide (0.14% of the accounts) it is still cut: open.
- DEV rows: on Welcome eight rows `Sizes: …` in front of App version (`DEV_ROWS_875`: terms, screen structure, phone
  bars, small phones, keyboard, text size, devices, logging), the list for engineering, one rule a line; `Keypad size`
  under `Keypad` on the four keypad boards; `Date fields` on the two ID boards, in all three stages (`R.dobSize`). The
  ClickUp task for engineering carries the same rules; when one changes, both change.

Checks for a build that touches any of this, beside the rig and the fit gate:

- `prototype/splash26/look_small.py`, the real-viewer look (same set-up and arguments as `look_viewer.py`): on R6 and L6
  the height of every key, the keypad, the area above it and the phone's bar at each of the six sizes; on R2 whether the
  drawing shows; on R4 a chosen date of birth in each field, its padding, and whether the text fits the room, measured
  with the field's own font. `problems` must be empty. Its first run is why the cut-off for the date fields is 384: with
  375 the iPhone SE's fields were too narrow for "05 May". The measure needs the brand font: fetch the uploads first (the
  skill's Uploads step, `EMU_UPLOADS`). Without them the viewer draws a fallback font and the look reports R4 on the
  Galaxy A16 as a problem ("05 May" 66.4px for 66px of room; in Articulat CF it is 62.2px), on every build alike: seen at
  877, where the look was run on 876 and 877 after the release and differed in one state, R2 at 360 × 800 (the drawing
  `display: block` on 876, `none` on 877).
- The keypad, date and illustrated screens at the six sizes in both engines: a shot list with
  `"state": {"Main": {"size": n}}` and `measure` on `[data-keypad]`, `[data-keypad-top]`, `[data-keypad] button`,
  `[aria-labelledby=dobLabel] select` and `img[data-illus]`, rendered with and without `CHIVO_ENGINE=webkit`. At 875 the
  48 states measured the same in both.
- Every state that shows a drawing (107 of the 469 shots at 360 × 800) rendered at 360 × 780: none of the 85 that run
  through Main shows one. A shot that names a `board` is drawn without the phone, so SIZE does not apply to it.

Known at 875, for the next build of the two smallest phones: on the iPhone SE the known-device log in (L6, L11) scrolls
by 59 to 69px (by state and language), so "Forgot Your PIN?" and the message line start below the fold; at 320 × 569
every keypad screen scrolls (by 53 to 241px) and the PIN boxes start below the fold; in the locked state at 320 × 569
the Reset PIN button, which is pinned to the panel, lies over the last 32px of the area. Proposed and not decided: the
area opens scrolled to its end.

### The Welcome package for engineering (React Native), in the repository since build 875

`prototype/splash26/rn_package/` is the package that the ClickUp task "Implement Chivo Welcome Screen Animation — iOS &
Android" (17tn9eaezhv) hands to engineering as a zip, as it stands at prototype build 875: `README.md`, `src/`
(`ChivoWelcome.tsx`, `timeline.ts`, `types.ts`, `index.ts` and the two player adapters), `assets/` (`chivo.mp4`, the
clip, and `chivo.png`, its last frame) and `reference/` (the opening as it must look, ES and EN). To hand it over, copy
the folder as `Chivo-React-Native-build-<n>` and zip that. Since Dec 30, 2026, 11:44 PM ET that task
carries it as Chivo-React-Native-build-875.zip, with a short description (what changed, why, what to do now) and a note to
the owner. The build 824 package (Dec 27, 2026) is attached beside it and was never in this repository. A chat's workspace
cannot upload a file to ClickUp unless the host mcp.clickup.com is allowed for it: Jeff attached both zips himself. In a
ClickUp text, write a file name that ends in .zip as code: ClickUp turns a bare one into a link to a web address.

What 875 changed against 824 is in the package's own README: no text follows the phone's text size
(`allowFontScaling={false}` on every `Text`; Jeff, Dec 30, 2026), the gold is #F9AE00, Point of Sale is underlined, and
the footer line ends with the app's version and build number (props `appVersion`, `buildNumber`; "Build" in English,
"Compilación" in Spanish). `assets/`, `timeline.ts`, `types.ts`, `index.ts` and the two player adapters are byte for
byte those of 824. A change to Welcome in the prototype (its texts, colours, the tray, the timings) is a change to this
package too: bring it up to date in the same build or say that it is behind.

`prototype/splash26/rn_tools/` is what made and checked it:

- `film.js <outdir> art|en|es <scale>` draws every frame of the opening at 60 fps from the built boards, without the
  prototype's pills, label and build line: 210 frames for a reference video, 150 for the clip (`art`). The paths at its
  top are the workspace's (`/home/claude/...`). A reference video is the 210 frames at scale 2 through ffmpeg: libx264,
  High, yuv420p, crf 12, 60 fps, tagged bt709 with tv range (780 × 1688, 3.5 s). Without the colour tags a player may
  show the navy differently.
- `package.json`, `tsconfig.json`, `src_sample.tsx`: the strict type-check. `npm install`, link the package's `src` and
  `assets` beside them, `npx tsc`. At 875: React Native 0.89.1, Expo 58.1.5, expo-video 58.0.14, react-native-video
  6.20.0, no error.
- `web.tsx`, `play.js`: the package played in a browser through react-native-web. Bundle `web.tsx` with esbuild into
  `www/` with `--preserve-symlinks` (without it React is bundled twice) and `--define:global=globalThis`; `play.js`
  serves `www/` and runs normal play, a missing video, no start, a stall, reduced motion, a screen reader, both
  languages and the widths 320, 390 and 430, and reads when the finished screen shows. `?v=none` leaves out the two
  footer props, `?b=` sets the build number.

Not checked without a phone: `allowFontScaling` and `adjustsFontSizeToFit`, which react-native-web does not apply.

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
you gave up, and a rebuild does not move them, so `copy/new_copy.json`, the list for the copy review sheet (the NEW COPY tab until build 867), files them under the build that landed. Take main's file
(`git checkout origin/main -- prototype/copy/log.json`, and the same for the `registry_<n>.json` of the landed build) and
build again. Build 859 was first numbered 856 and showed its strings under 856 until that was done.

The clones the chats work in are single-branch: `git fetch` alone does not see the `wip/` branches. `buildsync.py` fetches
them by name.

A tree that comes from a chat that cannot push (a zip hand-off) is merged, never copied over a clone; the procedure is in `claude/chivo-pipeline-repo-setup.md`.

Records of every build, decision and open question live in the claude.ai Project "Chivo" (named "Chivo Copywriting" until Dec 26, 2026): documents `claude/chivo-prototype-changes-*.md`, `claude/chivo-working-handbook.md`, `claude/chivo-open-questions.md`, `claude/chivo-illustration-style.md`, `claude/chivo-pipeline-repo-setup.md`.
