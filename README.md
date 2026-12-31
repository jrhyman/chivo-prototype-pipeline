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
| `illustrations/` | The Añil y Oro halftone set. `masters/` = crisp-upscaled, ink-snapped delivery masters (C1, C4, C5 at 2766×4096; the P1 lock L2 and the Accounts 4b scene at 4096×4096; `accounts_illus_alpha_tight@3x.png` is the file placed in the prototype since build 815; the Phone number scene G2 at 4096×4096, `PHONE_G2_up_snap.png` and the transparent `PHONE_G2_up_alpha.png`, with `phone_illus_alpha_tight@3x.png` the file placed in the prototype since build 817 (R2, L2) and build 819 (P1, C4)). Placed since build 829, each with its `_up_snap`, `_up_alpha` and `..._alpha_tight@3x.png` files: ERROR_UMBRELLA_C1 (R11 and the expired ID screens), IDCHECK_A (P2, C1), READY_TOAST1 (R20), PINRESET_A (P6), NEWNUMBER_MAN (C5); since build 830 BIOMETRIC_GLANCE (L5) and SUBMITTING_SUN (R20 submitting). The large icons are `prototype/icons.py`; `icons/` holds them as SVG files, and since build 831 the two account type icons of the account lists (`chivo-icon-account-personal.svg`, `chivo-icon-account-business.svg`; the same paths as in `account_icons_831` in `prototype/build.py`). `production-1024/` = the release set at 1024 px wide as placed in Figma (F4, C1 to C5, P1; `C4_1024.png` is the chosen C4, option 1, and `C4_option2_G7_1024.png` the one not chosen, Dec 27, 2026; `PHONE_G2_1024.png` is the Phone number scene; `P1_stipple_superseded_1024.png` is the replaced lock). `originals-as-generated/` = the seven Figma originals before any change. `figure-candidates/`, `lock-candidates/`, `accounts-explorations/`, `phone-explorations/` = the Recraft outputs (full files) behind the choices. `sun-series/` = the El Salvador scenes in front of the gold halftone sun, finished at 4096 px with a transparent background (`*_up_alpha.png`): IZOTE, IZALCO, CENTRO_HISTORICO (the National Palace), SURFER, SURFER_2, PALM_LEFT and, since Dec 29, 2026, MAQUILISHUAT (the national tree; `_2` and `_3` are its two other versions), with the scripts that finish them (`mirror_subject.py --scale 1` throws away the reflection the generator drew and prints a true mirror of the drawing) and the raw candidates in `candidates-2026-12-29/` (`maq1` to `maq6` are the tree). `sheet/` = `make.py` and `t.html`, which build the public sheet "Chivo illustrations" (https://claude.ai/artifact/Se6W1ReZDDZjPfp7sTKfnD) from this repository alone, byte for byte; read the first lines of `make.py` before adding a drawing (a new one carries its own code, N117 and up; the next free code is N118). | Procedure: the Claude Doc "Chivo 4.0 illustration production workflow" (https://claude.ai/artifact/TmwexS5D7JVEhXBG2CzyqJ); scripts in `prototype/illus/` |
| `other/` | Smaller supporting folders: `design_copy` (Design Team copy tooling), `figdesign`, `netki`, `oq` (open questions tooling), `rigpub`, `spec778`, `fonts_in` (Articulat CF: the four WOFF2 files that `render.js` and `rlib.js` load, and the OTF family; licensed, keep the repository private). | |

Not included: rendered screenshot folders (`prototype/p797/` is ignored; regenerable with `render.js`), `node_modules` (`setup_links.sh` installs the rig's dependency; Playwright is preinstalled in the Claude environment), and the Recraft/Figma preview files.

## Testing (the rig)

In `suite/`: `node s_journeys.js`, `node s_jump.js`, `node s_748.js`, `node s_static.js`, `node s_fuzz.js`.

Every suite tests `prototype/out`, the boards `build.py` just wrote, and says which build it is testing
(`rig: testing build 872 · …`, on stderr). `CHIVO_SRC=<folder>` tests another folder of boards, for example
`CHIVO_SRC=../prototype/outeng` or `CHIVO_SRC=../prototype/copy/boards_812`. The default is set in one place, `suite/rt.js`.

| Suite | Must hold | Counts at build 872 |
| --- | --- | --- |
| Journeys | 0 with failures | 109 journeys, 1,923 checks (build 872 added a journey of 20 checks: Welcome's footer line is one `L()` pair in Main, `footerLine`, “CHIVO, S.A. de C.V. · v4.00 Build ###” in English and “… Compilación ###” in Spanish, bound once and never written as static text; the line follows the language switch both ways; the DEV row App version names which word goes with which language, five cases in both languages; no other board holds the footer's words; and the pair is in the copy registry and once in `copy/new_copy.json`. The 858 and 867 journeys check the Spanish line now, and the journey of the build line has one more check. Build 871 added a journey of 37 checks: Main's frame element carries `onClickCapture` once and no other pointer listener; nothing of the two corner hotspots is left; one button for the keyboard, `data-pills-back`, invisible and out of the pointer's reach until it has the focus, where the row of pills starts; the style of PILLS: OFF; the tooltip, the message and card 8 of the testing guide in both languages; and the handler called with made-up clicks on R6, Welcome and R9 in Spanish: one click, two clicks too far apart in time or place, a click on a control that never counts and breaks a pair, the same key three times, two clicks close together, and a second click that the system itself counts as a double click. The 866 journey now brings the pills back with a double click and counts four places that take the row's edge. Builds 869 and 870, made in the functional changes chat, added a journey each, of 52 and 9 checks: no tray has a handle, and the text of the tray Turn On Notifications. The journey of the build line has three more checks, one for each new change log entry. Build 868 added a journey of 20 checks: Main holds nothing of the NEW COPY tab, no data, no tab and no state; the CHANGE LOG panel is the change log alone in both languages, a region with its label, one line of help, GUIDE and the close button; the pill reads CHANGE LOG / CAMBIOS with no dot; its tooltip and card 6 of the testing guide no longer name the tab; `copy/new_copy.json` is of the build under test and holds the six bar titles of build 805 last, with the language that changed, and `copy/log.json` does not file them. It took the 14 checks of the NEW COPY tab out of the 867 journey, which has 32 now, and the journey of the build line has one more, for the new change log entry. Build 867 added a journey of 46 checks, 32 of them left: the scan board tells Main whether it shows a screen of the app, `tellFrame()` after it mounts and after every update, `netkiApp` in Main; on R11 the row of test pills is at the bottom as the capture opens, at the top on the outage screen after the SDK pill, at the bottom again after Try Again, at the bottom while Netki processes and at the top when the capture cannot be sent; Exit leaves for Welcome and the scan opened again starts at the bottom; reached through the scan, the verifying screen and the expired ID result have the row at the top, with Not Now and Exit for Now there, and BACK: TEST ONLY puts it back at the bottom; the same in Spanish; the footer line of Welcome reads “CHIVO, S.A. de C.V. · v4.00 Build ###” in both languages and the DEV row App version says where the two numbers come from. It rewrote the checks of the 858 journey that named the footer line and the check of the 866 journey that named the rule for the ID scan. Build 866 added a journey of 53 checks: the row of five test pills takes its edge from `rowAt` and its tooltips their side from `tipLeft`, `tipCenter` and `tipRight`; on every one of the 50 JUMP rows in both languages the row is at the top with tooltips that open downward, except on W, R11 to R13, L7 and L8, where it is at the bottom with the tooltips it had; on R9 the three placements are 12px from the top, DEV, SCREEN NAME and PILLS work from there, and DEV and CHANGE LOG are not drawn while the JUMP menu is open; both SMS banners of Otp are drawn above the row; cards 2, 7 and 8 of the testing guide say where the row is, in both languages; the ten sentences that were written inline are keys of the STR tables of Document, DocumentBusiness, Phone and Verifying and five `L()` pairs of `pcFailBody` in Main, all in `copy/registry_866.json`, and the screens still read the same in both languages; and no board holds a sentence written inline as `lang === 'es' ? … : …`, so the journey fails when one is added. Build 865 added a journey of 37 checks: on Unlock, the board of the known-device log in (L6, L11), the PIN boxes sit 32px under the intro and the message line 14px under the boxes, the values PinEnter and PinNew have, and the 24px and 8px are gone; the line above the number on the SMS code screen carries the body style that sits under a PIN title, 14px navy on an 18px line, and is no longer grey; Your Account Type and Exit the Identity Check are keys of the STR tables of AccountType, Document and DocumentBusiness, each text written once, and all three are in `copy/registry_865.json`; the screens still read the same in both languages (C1 after Continue, the Cancel tray of C2 and P3, the save tray of R9, the SMS code screen); and L6 and L11 still show the keypad, the link and Log Out. Build 864 added a journey of 75 checks: the seven white buttons on Document, DocumentBusiness, Phone and Profile carry the outline of the keys, 1.5px in navy at 50%, with the height, corners and shadow they had, and no white button with the 1px outline at 10% is left on any of the 31 boards, while Welcome is not touched; the DEV row Keypad on R6, P5, L4, L10, L6 and L11 states the spoken names, the key feedback, the pressed state and the Android screenshot rule in six cases, right above Should, and on the SMS code screen in three cases between Autofill and Should; the same in Spanish on R6, L4 and L6; the row names the backspace with the boards’ own spoken name and is in all three variants of PinEnter; L11 carries a row mark of 864 or later; and Log Out on A1 still leaves to Welcome. Build 863 added a journey of 74 checks: on PinNew, PinEnter, Unlock and Otp the keypad is one grid marked `data-keypad` of ten keys drawn as the white button with a 1.5px outline, `{{keyEdge}}`, and a backspace with no outline; on R6, P5, L4, L10, L6 and L11 each digit is one key, two keys type two digits and backspace takes one away; the outline goes to 20% while a PIN is being saved; the Android keypad of the SMS code screen is that same keypad and the iPhone keeps its own number pad; and on Unlock the name row is the light blue box, with Not you? Log Out inside it. Build 862 added a journey of 87 checks: in Reset Your PIN and Change Number (P4, C3) an ID check that comes back with a problem or an expired ID opens the could-not-verify screen at once, with its own text, the three Support rows and Exit as the only button, in both languages, while R14 and R15 keep their two result states; and the R18 drawing stays while the answers are No and leaves with a Yes. The same build changed what four older journeys said about the first failure screen that is gone: the build 845 journey looks for the larger umbrella drawing on R14 and finds none on C3, the build 853 journey reaches the could-not-verify screen from P4 without tapping Continue, check 32 of the build 854 journey reads the gap of the expired state as a fixed 0px, and the build 860 journey reads the checklist on R14 and R15 only (16 checks, six fewer). The izote journey of builds 848 and 855 gained one check: the drawing is still there after a No. Build 861 added a journey of 44 checks for the locked PIN on L4, L10, L6 and L11: the keypad and Forgot Your PIN? are drawn only while the PIN is not locked, and one gold Reset Your PIN button, 350 x 60 at 20px from the bottom, takes their place when it is, in both languages. The same build rewrote what three older checks said about the lock: the two journeys that lock the PIN on L4 and L6, check 39 of the build 854 journey, and the lock check of the 748 suite, which looked for a keypad that does nothing and for the link. Build 860 added a journey of 22 checks: the checklist of the ID check result that needs a review reads Document received, Selfie received, Verification pending on R14, R15, P4 and C3 in both languages, and it changed the two checks of the build 853 journey that described the old wording. Build 859 added a journey of 78 checks for Jeff’s decisions of Dec 29 on the audit: Yes / No on R7, the country field, the list sheets of R16 and R17, the account type statement and the plain cards, the L14 line and five copy pairs. It changed two older checks to the new markup: the build 842 journey counts two white sheets on each Funds board, the save tray and the list sheet, and the build 854 journey counts the fields that open a list among the fields with 18px text, 40 in all. `ex.fillSelects` also answers the list sheets, through `ex.fillLists` and `ex.pickList(W, id, nth)`: a field that opens a list carries `data-list-field` and its answer in `data-value`. Build 858 added a journey of 15 checks for the app version on the footer line of Welcome: one line, in its place and style, ending “· v4.00”, the same in both languages, and the DEV row that says the number is read from the build. Build 857 added a journey of 8 checks for the true-mirror drawings on R18, L15 and R20. Build 856 added a journey of 14 checks for the underline under Point of Sale on Welcome in both languages; it finds the link among all nodes, because a button with no action is not in `W.clickables()`. Build 854 added a journey of 76 checks for its look and copy fixes and changed four older checks that described the stretching gaps of the ID forms and the 20px typed text). The check count rises by one with every build, because one journey checks that the change log names every build since 739. Build 825 added a journey (11 checks) for the titles reworded in it, build 831 one (9 checks) for the account type icons on the account lists, build 833 one (8 checks) for the person in the ID check icon, and build 835 one (20 checks) for the Registration type headline, the checklist icons with their ring, the form gaps that open when a screen has room, and the drawings centred between their neighbours. Build 840 added a journey (45 checks) for the 5 minutes wording, the C5 text and drawing, L5 left-aligned without its icon, the room in Funds, the L9 line and the underlined links, and build 841 one (13 checks) for the PEP questions as body copy and the first line of One Last Step. Build 842 added one (31 checks) for the 25 trays in the house style, Close & Exit as a link or a button, and the number pad closing under a tray. Build 843 added one (15 checks) for Exit for Now, Not Now and Verify Later as links. Build 844 added one (55 checks) for the 14px between a title and its first paragraph on every screen and in every tray, and the Support number rows built like the account rows. Build 849 added one (22 checks) for the C5 line without the period after its quoted question mark and for the Support rows centred by ink (the phone glyph 0.6px up and right, the text 1px lower). Build 850 added one (81 checks) for the button bar of a scrolling form: the raised edge in place of the fade on ten boards, and the second action under the gold button as a link that still opens its tray (Save Draft, Verify Later, Cancel). Build 851 added one (37 checks) for five fixes from the UI audit: the R7 note for someone who lives abroad as helper text under the country field, the R3 form with nothing left to scroll, every one-line placeholder short enough for its field in both languages, a real message for a number that is not valid (DUI, passport, NIT) in both languages, and the back arrow of P7 and C6 named in Spanish. Build 852 added one (11 checks) that reads every name only a screen reader reads (aria-label, alt, title) on Welcome and the 49 JUMP rows in both languages and fails if one is the same string in English and Spanish, apart from the logo’s alt and the two drawings on Netki’s stand-in screens; it also checks the names of Welcome’s language switch and of the tab bar. Build 853 added one (89 checks) for fourteen flow fixes from the UI audit: the bar of the ID check inside Reset Your PIN and Change Number and of the SMS code screens, Back on the PIN confirmation, no back arrow on R7 in a registration or on P7 and C6, the email error of R7 only after the field is left, the phone number error as one red line with grey help, every field red when no account matches, the review clock on the problem state of R14 and R15, R20 and L14 under review, El Salvador first on R18, the year list from 18 years back, and the names of the ES and EN buttons. In the same build the build 851 checks of the back arrow’s Spanish name on P7 and C6 became checks that the arrow is gone, and the build 852 journey allows the language names Español and English. |
| JUMP | 0 failures, and `English left on Spanish screens: 0` | 50 rows in 2 languages, 1,971 checks (twelve more since build 863: the Keypad row in the DEV notes of R6, P5, L4, L10, L6 and L11, in two languages; six more since build 859: the Title row in the DEV notes of L15 and the Long answers row of R16 and R17, in two languages; two more since build 858, which added a DEV row on Welcome) |
| 748 suite | 0 failures | 54 checks |
| Static | exactly 384 distinct failures, all known: buttons with no action on Home, Profile and Main (Point of Sale), and two DEV rows with the same name on the Document board | 31 boards, 684 variants, 37,142 checks (the same at builds 867 to 872; six more than at build 865, which had 37,136: the six keys build 866 added to the STR tables, one check each; build 865 had three more than build 864, which had 37,133: its three new keys; build 864 had 240 more than builds 862 and 863, which had 36,893: the DEV row Keypad on four boards; the 384 failures are the same lines) |
| Fuzz | 0 distinct problems | 300 runs, 24,000 actions |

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

### Other screen sizes (the fit check), since Dec 30, 2026

The prototype is drawn at 390 × 844. Of the phones of Chivo's active accounts (Jeff's data of Dec 30, 2026; record
`claude/chivo-screen-size-analysis-2026-12-30.md` in the Project) 64% are narrower and 52% shorter: the most common is
384 × 832 (23%) and 22% are 360 wide. `prototype/fit.js` lays every state of the shot lists out at other frame sizes and
measures what is cut off, covered, overlapping or clipped sideways, how far each form scrolls, how tall each drawing is
and how many lines each text takes. `prototype/fit_report.py` reports what is new against 390 × 844.
`prototype/fit_sizes.json` is the ladder of 50 sizes used on build 872, and `prototype/shots_fit_extra.json` holds the two
rows that open under a tray (R14, R15) with the tray closed. How to run them, and how a screen height becomes a frame
height once the status bar and the three-button bar are taken off, is at the top of `fit.js`. Nothing in the rig runs it
by itself yet.

On build 872 (448 states, both languages): nothing is cut or covered down to a frame of 820 at any width from 360 up.
L8 (Home outside El Salvador) breaks from 810, and Welcome as the prototype draws it, from the top, from 790; with
`RULE8=1`, the way the app anchors it, Welcome holds at all 50 sizes. L6 and L11 need a frame of 770. Everything else
fits down to 719. At 360 and at 320 wide nothing is clipped sideways but the name in the box of L6 and L11, at 320.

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

## The post-KYC standalone (branch `postkyc`, not on main)

The app after log in (Home, Profile and everything under them) is redrawn in the 4.0 patterns in a prototype of its own
before any of it enters the master: the Design artifact `50e41bd1-59eb-460f-98d7-05296156c9c5`
(https://claude.ai/artifact/AzMEDNFMZrva7yXk97MBcp), private to Jeff, first made on Dec 29, 2026. Plan, inventory and
decisions: `claude/chivo-postkyc-plan.md`, `claude/chivo-postkyc-inventory.md` and the records `claude/chivo-postkyc-changes-*.md`
in the Project.

It is the master plus the post-KYC passes, not a fork. `prototype/postkyc.py` runs `build.py`'s `build_all()` (so `out/` and
`outeng/` are the master's, unchanged), lays its own passes over a copy of `out/` and writes:

- `prototype/outpk/`: the files of the standalone as saved to the artifact, with the standalone's own asset ids
  (`prototype/pk/ids.json`: master asset id → the copy in the standalone). Its Main opens on Home, logged in.
- `prototype/outpk_rig/` (not tracked): the same boards with the master's asset ids and a Main that opens on Welcome,
  because every suite and `render.js` start on Welcome and `render.js` knows the master's ids.

`prototype/pk/` holds what the passes read: `home_body.html` (Home from the header to the tab bar), `icons/` (the SVG
files exported from Jeff's Figma frame "05_Hola-Juan", file Chivo Visual Design, node 487:7758) and
`figma_05_Hola-Juan.png` (the frame, for comparison). Since post-KYC build 10, `profile_pages.py` holds the Profile
section: Profile itself, the pages under it (layers of the Profile board, named by its prop `page`) and three trays,
with the phone's own Face ID and fingerprint dialogs taken from the built `BiometricOffer` board. Since build 11 (Jeff,
Dec 30, 2026: "i think card short is the right way since eveyrthing else is a tap away too") Profile is three white
cards as on Home (the account: photo, name, phone number and the email row; ATM, Top Up Your Chivo, Automatic
Conversion; Settings, More Information, Support) with Log Out, Terms and Conditions and the version under them; the
master's email card is a page of its own (Email Address, JUMP row A10, appended so that A2 to A9 keep their numbers);
and every menu under Profile is a plain row with hairlines (`lrow`, `lrows`). The grey gradient row with the icon in
a circle stays only where the master uses it, a choice between a few things: the three Support numbers. The three
options of Automatic Conversion are the master's own radio rows, grey too, and were not changed. Since build 12 (Jeff,
Dec 30: "yes lets do this") the address on the page Email Address may break after the @ and before a dot and no
longer in the middle of a word: `addrBreak` puts a zero-width space at those places when the address is shown
(`ADDR_BREAK_JS`, written as a JavaScript escape, so no board holds the character itself). Profile's row keeps the
plain address on one line. Home's reminder is the master's: break points in its sentence were tried and taken out,
because an address that fits on a line of its own then broke at a dot; the comment in `home_pk` says what would fix
its rare long case. Profile's version line reads "v4.00 Compilación ###" in Spanish, as Welcome's footer does since
master build 872. Since build 13 (Jeff, Dec 30: "agreed") the ES / EN switch in Settings shows the chosen language in
#243374 with white letters, the fill of a ticked box and of the biometric switch above it; Welcome's switch keeps gold,
because it sits on navy. Since build 14 the terms and the privacy policy are named as the reviewed registration
screens name them, "Terms & Conditions" / "Términos y Condiciones" and "Política de Privacidad". Since build 15 (Jeff,
Dec 30: "yes") the row of Settings that opens the Change Number flow reads "Change Number" in English; it read "Change
Phone", and its Spanish, "Cambiar número", did not change. Since build 16 Home has Jeff's decisions of Dec 30 on the seven points
that had been Claude's calls: the profile circle stays and shows the profile photo once one is set on Profile (the flow player
holds it: `photoSet` in Main, the props `photo` and `onPhoto`); the total is the exact balance with cents and carries no USD;
no figure of the list carries USD and a Bitcoin row leads with the Bitcoin amount, with its dollar value under it; Refresh
stays an icon; the greeting keeps the first name; and the scan icon is Google's Material icon "QR code scanner", taken from
the candidate on his Figma page (`pk/icons/scan_material.svg`; `icon_scan_frame()` in `postkyc.py` is the frame's icon,
which builds 1 to 15 had). The DEV row "Amounts and name" of Home states those rules for engineering. Since build 17 the
two screens of the board that had not been drawn exist as first drafts, which Jeff has not reviewed: Receive Bitcoin and
Send Dollars, in `pk/money_pages.py`. They are layers of the Profile board for now (pages `receive` and `send`), because Send
Dollars opens from a saved contact of Chivo Contacts and Receive Bitcoin lies under the top-up steps of ATMs, as in the app;
Receive on Home opens Receive Bitcoin through the flow player (`homeReceive`), after the notification step when that is due
(Home's `tapReceive`, `pkAfter`). In the JUMP menu they have a section of their own, M · MONEY (M1, M2), and while one of them
shows, the board reports their own DEV rows (`moneyRows`), which say what was not captured. The QR code is a drawing that does
not scan (`qr_svg`), and the address is a made-up string with letters no Bitcoin address has (`address`). When Send, Receive
and Convert are captured whole and drawn, they move to a board of their own. Since this build the suites take any section
letter in the JUMP menu (`[A-Z]` where they had `[RLAPC]`). Record: `claude/chivo-postkyc-changes-2026-12-30.md` in the Project.

Post-KYC build 18 (Dec 30, 2026; Jeff, on build 17): on Home the Refresh icon is the loader of the list (`pkRefresh` and
`refreshAnim` in Home's pass, the master's `chivoSpin` keyframes, one turn a second; nothing reloads in the prototype, so it turns
one and a half times and comes to rest, and its arrows point clockwise since this build); the tray Turn On Notifications is two
paragraphs with a second sentence of the standalone's own in its three boards, Home, Verifying and Outcome (`tray_pk`,
`TRAY_EN`, `TRAY_ES`); Profile has no Terms & Conditions link, and the terms stay a row of More Information. Home's DEV rows name
what Home does not simulate, and the Project doc `claude/chivo-postkyc-inventory.md` keeps the running list of what the
standalone does not simulate, with the items Jeff raises. A row that joins the sheet's tab after the tab went up stands last
(`ADDED` in `sheet_rows.py`), so the rows already there keep their numbers.

Post-KYC build 19 (Dec 30, 2026; Jeff, on build 18): in a numbered list of steps the number's circle is centred on its
step's text, however many lines the text takes (`steps` in `pk/profile_pages.py`: Withdraw Cash at an ATM and the tray Top
Up at an ATM); the page ATMs has its two rows and no link More Information.

Post-KYC build 20 (Dec 30, 2026; Jeff, on build 19): on More Information the rows Privacy Policy and Terms & Conditions
open the pages the master links to (`PRIVACY_URL`, `TERMS_URL` in `pk/profile_pages.py`; the build stops if the master's
boards PrivacyRegister, PrivacyLogin and AbroadWeb no longer link to exactly those two addresses), and Support carries the
surfer under its three numbers (`pk/illus/surfer_illus_alpha_tight@3x.png`, made by `pk/make_illus.py`, its asset id in
`pk/ids.json`, its picture for the renderer in `render.js`).

Post-KYC build 21 (Dec 30, 2026; Jeff, on four pictures of options): a row that opens a website shows the arrow leaving a box
in place of the chevron and a second line, Opens chivowallet.com (`lrow` with an address: Top Up Your Chivo, Privacy Policy,
Terms & Conditions; `lrow` refuses an address on another site, which would need a line of its own). Automatic Conversion has one
line on top and a line under each choice (`radio2`), and no box under the choices. Withdraw Cash at an ATM sets its five steps out
as rows under two headings, At the ATM and On your phone (`steps_places`), in shorter words; the tray Top Up at an ATM has its
three steps as rows of the same kind (`steps`). One drawing to a page and none twice after log in (`illus`, `ILLUS`): the
Maquilishuat on Settings, the Izalco volcano on ATMs, the palm on Email Address while the address is shown; none on Automatic
Conversion; More Information has none yet. To place another drawing: add it to `SET` in `pk/make_illus.py` and run it, upload the
file to the standalone and put its md5 and asset id into `pk/ids.json`, add its line to `BLOBS` in `render.js`, and its md5 and
slot to `ILLUS`. The sheet's rows keep their numbers from this build on: `sheet_rows.py` takes the rows of the last build
(`pk/sheet/postkyc_<n>.json`) as its seventh argument. A text that left the standalone is listed there under `retired` and keeps its
row on the sheet until Jeff says to delete it. Number 30 ("Information", the heading of the box that Automatic Conversion lost in
build 21) was deleted from the sheet on Dec 30, 2026 (Jeff: "delete it"; sheet revision 550): its entry in `postkyc_21.json` says so
under `deleted`, written by hand, and the script's report repeats it. The tab has 82 rows since, numbered 1 to 83 without 30.

Post-KYC build 22 (Dec 30, 2026): the Maquilishuat on Settings is the tree with the pink blossom, the master file on `main` since
`e574f08`. Build 21 had placed the white tree, the file this branch still held. The one file
`illustrations/sun-series/MAQUILISHUAT_up_alpha.png` was taken from `main`; `main` itself is not merged. Before a drawing from
`illustrations/` is placed, look at what `main` has for it (`git fetch origin main`, then `git log FETCH_HEAD -- illustrations/`):
the art is made in other chats and lands on `main`, not on this branch.

Post-KYC build 23 (Dec 30, 2026): the torogoz is on Email Address and the palm on More Information, where the first proposal had them
(Jeff, told why the bird had been proposed for Email Address: "Ok leave the bird"). Builds 21 and 22 had the palm on Email Address and no
drawing on More Information. The torogoz is the master's own placed file, the drawing of Submitting Your Registration (R20): `ILLUS` in
`pk/profile_pages.py` names it by the master's asset id (`6d28eb9e…`), which `render.js` and `pk/ids.json` already know, so there is no file
for it in `pk/illus/` and nothing was uploaded. A drawing that the master already places is reused that way; `pk/make_illus.py` is only for
drawings the master does not have.

Post-KYC build 24 (Dec 31, 2026; made in the illustrations chat, on Jeff's word there: "for no transactions lets swap out the tree"): two
drawings changed places. On Home, while there are no transactions, the drawing is the Maquilishuat: `pk/home_body.html` holds the placeholder
`@@ILLUS_EMPTY@@`, which `postkyc.py` fills from `ILLUS['maquilishuat']` of `pk/profile_pages.py`; the slot, 300 by 263, is written out in the
body and asserted in `postkyc.py`. Settings has the Centro Histórico drawing, the National Palace (`ILLUS['centro-historico']`, 300 by 273).
The reason is master build 876, which put the palace on Politically Exposed Person (R18): a new user would have seen it there and again on
Home minutes later. That Settings takes the palace in return is the illustrations chat's reading, so that no drawing shows twice after log in;
Jeff was told, and can have another drawing there. Both placed files and both assets are the ones of builds 6 and 22: nothing was drawn or
uploaded. The DEV rows say where each drawing is, in both languages: Home's note, and Section rules of the Profile section, which also names
the two drawings that show before log in too (the torogoz and, since master build 876, the palace). The build stands on master build 872,
like builds 12 to 23: the branch was not merged with `main` for it, so the standalone's own Politically Exposed Person still shows the izote
until it is. Three older journeys were changed in place, Post-KYC 21, 22 and 23, which had named the tree on Settings, and "Post-KYC 24" was
added: the two boards, the two placed files, Home with rows, without rows and outside El Salvador, Settings, each of the six drawings once
after log in, the DEV rows in both languages and the change log.

Post-KYC build 25 (Dec 31, 2026; made in the UI chat, on Jeff's word there at 10:45 AM ET, of the second Miro board, "SCREENSHOTS - POST KYC - IN APP
FLOWS": "We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC
prorotype?"): the first two screens from the captures of Dec 30, and the first board the standalone adds to the master's 31. `prototype/pk/history_board.py`
writes `History.dc.html` whole (it is not a pass over a master board): page `''` is History, the list behind View All on Home (a filter All / Dollars /
Bitcoin, a line "Refreshing history…" for 1.6 s when the screen opens, the days newest first, Load More), and page `tx` is one opened transaction (who or
which account the money left and reached, then the details in the app's order; a withdrawal has the button Refresh Withdrawal Details in the master's
button bar, whose edge shows while the details can scroll). `postkyc.py` takes the head and the base styles from the built `PinDone` board, writes the file
into `outpk/` and `outpk_rig/`, and adds the board to `canvas.json` under Home (x of Home, y 964: the standalone's own boards stand in a second row) and
after Home in `order`. The frame is written `width: var(--fw, 390px); height: var(--fh, 844px)`, so the board needs no change when `main` is merged in.
The sample transactions (`TXS`, ten of them, made up: the people are the sample contacts of Chivo Contacts, the bank is not a real one, the balances form
a chain that ends at Home's balances; `_check()` stops the build otherwise) and the row of a list (`row`, `pkTxRow`) are written into two boards from the
one file, Home and History (`shared_js`): Home shows the newest four, each row is now one button that opens its transaction (prop `openTx`), and View All
opens History (prop `history`, with whether the ROWS pill has the list empty). The flow player has the screen `history` and holds the page, the
transaction and the way in (`historyPage`, `historyTx`, `historyFrom`: a row of Home returns to Home, a row of History to History), and the JUMP menu has
M3 History and M4 Transaction. On the transaction a test pill, SAMPLE, steps through the ten. Nothing of the captures is in the repository: they hold
testers' names and account numbers, so the pictures stay out of it and no value is copied from them. The build stands on master build 872, like builds 12
to 24; the rule below, to merge `main` before a build that adds a screen, was not followed, because that merge (builds 873 to 877: the SIZE pill and the
small-phone layout) touches every pass of the standalone and is still the functional changes chat's open recommendation to Jeff. In `render.js` the option
`scrollPk` also scrolls the two areas of this board (`[data-pk-scroll]`, `[data-pk-panel]`). Journeys changed in place: the count of JUMP rows in the
journey of build 852 (62), the count of boards in the journey of build 864 (32), and three checks of Post-KYC 16, 17 and 18 that had View All and the rows
without handlers; "Post-KYC 25" is new. The real viewer was looked at before the save, on the built files (the emulator skill; taps were scripted, because
its mouse clicks did not reach the board): Home, History with its refresh line, Load More, the filter, three transactions, the bar's edge, the way back,
and the canvas with 32 boards. Send, Convert and Bank Withdrawal are captured too and come next, each as a board of its own. Record:
`claude/chivo-postkyc-changes-2026-12-31.md` in the Project.

Post-KYC build 26 (Dec 31, 2026; made in the UI chat, the second batch from the same board) is Send, from Home to Request Received, as the second
board of the standalone's own, `Send.dc.html`, built by `prototype/pk/send_board.py`: Choose an Option (dollars or Bitcoin); who gets it (a DUI or a
phone number that is typed, or a saved contact from a tray); the amount; Confirm Send, with a note; the PIN; Request Received. The PIN step is the
master's board `PinEnter` inside the board, with one more purpose, `send` (`send_board.py: pinenter`, which runs after the Profile section's own pass
over that board; props `bar` and `summary`). A send that goes out is kept by the flow player (`pkSent`, newest first, in the shape of the sample
transactions) and nowhere else, so a reload starts again: Home and History list it in front of the sample (prop `extra`; `pkAll` and `pkFind` in the
text the two boards share), and the balances are what the newest send of each currency left (`pkAfter` in Main; the sample price is 1 BTC = $100,000,
the price behind Home's Bitcoin balance). After a send History carries the app's notice, Review Previous Operation, on top until it is dismissed
(props `notice` and `onNotice`; `pkNotice` in Main, `pkNoticeDemo` for JUMP M10). Send Dollars, the amount page that build 17 drew as a page of the
Profile board, is the amount page of the new board: `money_pages.py` holds Receive Bitcoin only, and a saved contact of Chivo Contacts opens the amount
through the flow player (prop `send` of the Profile board; the way back is Chivo Contacts). Home's Send has its own handler (`tapSend`), and the
master's shared `tapMoney` is gone from the standalone's Home. The JUMP rows of the standalone's own boards are added by one helper,
`prototype/pk/jumps.py`, and the order of the section M · MONEY is set in one place, `M_ORDER` in `postkyc.py`, so a row keeps its number: M2 is where
Send starts, M3 and M4 are History's as before, M5 to M9 are the other pages of Send, M10 is History with the notice. The board is written for the
frame-size variables and the key-height variable of master build 873 on (`--fw`, `--fh`, `--kh`), like History, and the branch was again not merged
with `main` for it (the same reason as at build 25). It stands in the canvas beside History (x of Home + 470, y 964). Not drawn yet, though captured:
Bitcoin sent to an address or by Lightning; the list of kinds has them and Next stays off. Not captured, so they do nothing: the scan button, send by
NIT and by passport, every error. Journeys changed in place: the counts of JUMP rows (68) and of boards (33), the table of trays in the journey of
build 869 (Send has one list tray), Post-KYC 10 and 11 (Profile has eleven pages), 16 (Home's rows), 17 (Send Dollars moved; Home's Send has a handler)
and 25 (History's handlers, its props in Main, the canvas, its DEV rows); "Post-KYC 26" is new. The real viewer was looked at before the save, on the
built files, with scripted taps: a send of dollars to a contact from Home to History and back, a send of Bitcoin by DUI with the amount typed in
Bitcoin, the list of kinds, the tray and its search, the notice and its check box, the Spanish screens and a DEV panel. Fifteen screens that should
not have changed (Home, History, a transaction, Receive Bitcoin, Chivo Contacts, Profile, Settings, the log in PIN) were rendered from build 25 and
from build 26: no pixel differs. Record: `claude/chivo-postkyc-changes-2026-12-31.md` in the Project.

Post-KYC build 27 (Dec 31, 2026; made in the UI chat, the third batch from the same board) is the two ways of sending Bitcoin that build 26 left
out, to an address and by Lightning, from the board's two Bitcoin rows (22 captures). On the page that asks who gets it, the kinds Bitcoin and
Lightning take a value now: the master's multi-line field (`#pkDest`, a `<textarea>` whose rows follow its content: two when empty, three for an
address, ten for the sample invoice), where the app has a two-line field and a one-line field. An address goes on to the amount and to Confirm Send.
An invoice goes straight to Confirm Send with the amount it names, as in the app (`lnSats` reads the amount from the invoice's prefix). Next is on
for anything shaped like an address (`isAddr`), or like an invoice (`isInvoice`) whose amount is above zero and within the Bitcoin balance; what the
app says to anything else was not captured. Confirm Send shows an address whole on two lines and an invoice whole, in small type in a light box (the
app: ten large lines); the PIN sentence and the top of an opened transaction name either one by its first ten and last six characters (`pkShort`).
What a send becomes is what the captures show: to an address, a transfer to a Chivo user that is Approved (the one address in the captures belonged
to a Chivo user; an address outside Chivo was not captured); by Lightning, a Withdrawal that is Pending, whose details carry To and Destination
address (the invoice, whole, twice, as in the app), Bank / provider `ToExternalRiverAddress` and the button Refresh Withdrawal Details. The sample has
an eleventh transaction for it, `k11`, the oldest, so Load More adds four. The sample invoice and the sample address are made by `made_up()` in
`history_board.py` (a fixed seed) and hold the letters b, i and o, which no wallet accepts, so neither can be paid; `_check()` asserts it. Nothing
from the captures is in the files: not the address, the invoice, a name or a number. The page has a test pill of its own, FILL: VALID, which writes a
value that passes (a DUI, a phone number, the sample address, the sample invoice); it hides with the other pills. JUMP has two more rows, M11 (Send:
address) and M12 (Send: Lightning), both on Confirm Send; they set `sendVia` in Main, which the Send board takes as prop `via` and uses only while
no recipient was chosen. Journeys changed in place: the count of JUMP rows (70) in the journey of build 852, Post-KYC 17 (the rows of section M), 25
(eleven samples, the Bitcoin filter, Home's DEV row) and 26 (the handlers, the field, the pill); "Post-KYC 27" is new. The real viewer was looked at
before the save, on the built files, with scripted taps: both sends from Home to History, the opened transaction of each, Home after each, the two
JUMP rows and their way back, the pill on Send Dollars, the Spanish screens and a DEV panel; the field showed the whole value without scrolling
inside. 58 screens that should not have changed (Home, History and its filters, each of the ten older sample transactions, Receive Bitcoin, Chivo
Contacts, Profile, Settings, the log in PIN and every page of Send as build 26 had it, in both languages) were rendered from build 26 and from build
27: 57 are the same pixel for pixel, and the one that differs is the end of History's list after Load More, which has the eleventh sample. A static
render does not draw what a `<textarea>` holds (it shows the placeholder), so a filled field is checked in the real viewer. Record:
`claude/chivo-postkyc-changes-2026-12-31.md` in the Project.

Post-KYC build 28 (Dec 31, 2026; made in the UI chat, the fourth batch from the same board) is Convert, the tab between Home and Profile, from the
board's two Convert rows (17 captures: dollars to Bitcoin and Bitcoin to dollars). It is a board of the standalone's own, `Convert.dc.html`, made by
`prototype/pk/convert_board.py` on the model of `send_board.py`, with four pages that the flow player holds (`convertPage`: `''` the amount, `confirm`,
`pin`, `done`). The first page is the screen of a tab: a title bar with no back arrow, as Profile has none (the app draws one), a white card on the
light page, and the tab bar with Convert as the current tab; `tabbar()` in `postkyc.py` takes a handler for the Convert tab now, and Home and Profile
pass one (`openConvert`, prop `convert`), so the tab opens the board from both. The amount is typed into the master's field (`#pkConvAmt`, with the sign
of its currency inside the pill and the gold ring around the pill while it is typed in); under "I want to receive" the screen says what it buys at
the sample price (`RATE`, 1 BTC = $100,000, the price behind Home's Bitcoin balance); the round button turns the two currencies round and makes the
amount that was shown the one that is typed, as in the app. Continue is off for zero and above the balance (above the balance was not captured).
Confirm Conversion shows the two amounts and the app's sentence about the quote; Confirm opens the master's PIN screen with one more purpose
(`PinEnter`, purpose `convert`; `CB.pinenter` runs after `SB.pinenter`), and the conversion goes on at the sixth digit, as on every PIN screen of 4.0
(the app's own screen has a Confirm button under its keypad: Claude's call, named in the DEV row); then Request Received, as after a send. A
conversion is kept in the session's list beside the sends (`pkSent`, through `sendDone`) and changes both balances: `after` is the balance of the
currency its row names and `also` holds the balance of the other one, which `pkAfter` in Main reads since this build. History and Home list it as the
app lists a conversion today, in one row named by the currency that was given: dollars converted to Bitcoin read "Conversion, Dollars" with a plus,
although the dollars left; Bitcoin converted to dollars reads "Conversion, Bitcoin" with a minus (`out: true`; `pkTxRow`). That is finding 1 of the
board (High) and is Jeff's to decide: it is drawn as the app has it and named in the DEV rows of Request Received and of History. The row "Withdrawal,
Dollars, Pending" that the board ties to the conversion belongs, by the captures' clocks and amounts, to the bank withdrawal made half an hour
earlier: a conversion adds one row. The notice on History names a conversion ("Conversion · $2.00", as the app's "Conversion · 2.00 USD"), and
`pkNoticeDemo` can now hold the id of the sample it stands for (`k6`, after View History on a Request Received that JUMP opened). The opened
conversion of dollars to Bitcoin is the captured one (a trade from Chivo to the dollar account); the other way was not captured opened and is drawn
as its mirror, from the Bitcoin account to Chivo. Not drawn: the orange line "Automatic conversion", which the app shows under every conversion in
the captures, also under the ones made by hand. Not captured: a conversion asked for sooner than 3 minutes after the one before (here nothing stops
it), a quote that expired, any error. Nothing from the captures is in the files: no name, balance, amount or transaction number of the testers.
JUMP has four more rows, M13 to M16. The canvas has the board beside Send (x of Home + 940, y 964). Journeys changed in place: the count of JUMP rows
(74) in the journey of build 852, the count of boards (34) in the journey of build 864, Post-KYC 17 (the rows of section M, the dollar balance for
three boards), 18 and 25 (Home's DEV rows, the canvas) and 26 (the purposes of the PIN screen, the canvas); "Post-KYC 28" is new, 118 checks. The
static list lost the four lines "Convert has no handler" of Home and Profile (88 distinct fewer) and has two for the Convert board's own current tab
(8 more), which does nothing, as Home's and Profile's current tabs do nothing. The real viewer was looked at before the save, on the built files,
with scripted taps: the tab from Home, typing, the gold ring, an amount above the balance, the swap both ways, Confirm Conversion and Back to Amount,
the PIN, Request Received, History with the notice, the opened conversion, Home's balances; then the same from the Profile tab for Bitcoin to
dollars, the tabs of Convert, the four JUMP rows, a DEV panel and the Spanish screens. 77 screens that should not have changed (the 58 of build 27's
comparison and 19 more: the pages of build 27, the eleventh sample, a Lightning send to its end, Home after a send, six pages of the Profile
section, two PIN screens) were rendered from build 27 and from build 28: all 77 are the same pixel for pixel. Record:
`claude/chivo-postkyc-changes-2026-12-31.md` in the Project.

Post-KYC build 29 (Dec 31, 2026; made in the UI chat, the fifth and last batch from the same board) is Bank Withdrawal, from the board's row
"Start bank withdrawal" (13 captures, and two of the first board). It is a board of the standalone's own, `Bank.dc.html`, made by
`prototype/pk/bank_board.py` on the model of `convert_board.py`, with six pages that the flow player holds (`bankPage`: `''` the first screen,
`account`, `amount`, `review`, `pin`, `done`). It opens from Profile, More Information, the row Bank Withdrawal: `BK.profile` gives that row of the
Profile section a handler (`openBank`, prop `bank`) and corrects the two DEV rows that said the row does nothing; `profile_pages.py` itself is not
changed. The first screen has the three rows of the app, in its order, as rows of a menu (`PP.lrows`: Add Account, My Bank Accounts, Start Bank
Withdrawal), and Recent Withdrawals under them: the bank withdrawals of the session and of the sample transactions (`pkAll`, the sample's `k5`), then
three older ones (`OLDER`, one of them Cancelled), each with its amount and its status; with none, "No recent withdrawals." (prop `empty`, state
`bankEmpty`). Choose Your Account lists the saved accounts (`ACCOUNTS`: two made-up banks; the first is the bank of `k5`; the build checks that) as the
master's grey row with an icon in a circle. The amount page has the balance, the account in the master's list with a label (the app's card carries
a small arrow; what it opens was not captured), the amount in the master's field (`#pkBankAmt`, the dollar sign inside the pill, the gold ring around
the pill), and the app's note about Bitcoin in the light box; Review Withdrawal is off for zero and above the balance (above the balance was not
captured). The review is set as Confirm Send is. Continue opens the master's PIN screen with one more purpose (`PinEnter`, purpose `withdraw`;
`BK.pinenter` runs after `CB.pinenter`), and the withdrawal goes out at the sixth digit, as on every PIN screen of 4.0 (in the app the PIN is on the
review screen with a Withdraw button under the keypad: Claude's call, named in the DEV row). Request Received carries the app's sentences and its two
paragraphs, Important Information, and no amount, as in the app. View History then opens the first screen again, with the notice Review Previous
Operation on top, and not History: that is what the app does today and finding 26 of the board, Jeff's to decide; it is drawn as the app has it and
named in the DEV rows. The notice is History's, word for word (the build checks it), names the operation "Bank withdrawal · $2.00" (`nBank`, also on
History since this build), and has the app's View History as a link, which opens History, where the same notice stands until it is dismissed.
`pkBankNotice` in Main says which notice the screen shows: the session's, when it is a bank withdrawal's, or the sample one (`pkNoticeDemo: 'k5'`,
JUMP M23 and View History on a Request Received that JUMP opened); the notice of a send or of a conversion is not shown on Bank Withdrawal (not
captured). A withdrawal is kept in the session's list beside the sends (`pkSent`, through `sendDone`): a transaction of kind `withdrawal` with `bank`,
Pending, with the balance lower at once, as the capture's Balance afterwards has it; Home and History list it, and opened it shows the bank and the
whole account number, as the app does (drawn since build 25). The sample transactions and the dates are written into the board too
(`HB.shared_js()`, the same text as in Home and History). Not captured, so they do nothing: Add Account (on two screens), My Bank Accounts, View All.
Nothing from the captures is in the files: no name, bank, account number, balance or amount of the testers; a tester's transaction time that a DEV
note of History quoted since build 26 was taken out too. JUMP has eight more rows, M17 to M24 (M23 the notice, M24 no withdrawals). The canvas has
the board beside Convert (x of Home + 1410, y 964). Journeys changed in place: the count of JUMP rows (82) in the journey of build 852, the count of
boards (35) in the journey of build 864, Post-KYC 17 (the rows of section M, the dollar balance for four boards), 20 (More Information: Bank Withdrawal
has a handler), 25 (Home's DEV row, the canvas), 26 (the purposes of the PIN screen, the canvas) and 28 (the canvas); "Post-KYC 29" is new, 168
checks. The static list lost the two lines "Bank Withdrawal has no handler" of Profile (4 distinct fewer) and has six for the three controls of
the Bank board that were not captured (52 more). The real viewer was looked at before the save, on the built files, with scripted taps: Profile,
More Information, the row, the first screen, Choose Your Account, the amount (typing, the gold rings, an amount above the balance, the list), the
review, the PIN, Request Received, the first screen with the notice (it scrolls then), the box and Dismiss This Notice, View History in the notice,
History, the opened withdrawal, Home's balance, the dismissal, the eight JUMP rows, a DEV panel and the Spanish screens. 99 screens that should not
have changed (the 77 of build 28's comparison, the 14 of Convert and 8 more) were rendered from build 28 and from build 29: 98 are the same pixel for
pixel, and the 99th, History with the notice in Spanish, differed only in the frame of its turning refresh icon; rendered after the refresh ends it is
the same too. The shot list is in the repository since this build, `prototype/pk/cmp_shots.json` (those 99, the History shots with a wait, and the
19 of Bank Withdrawal). Two answers of Jeff's arrived while the build was made (Dec 31, sent 1:36 and 1:37 PM ET): Change PIN stays undrawn ("Correct we keeping the new
PIN creation and reset process."), and the wording of History's filter, All / Dollars / Bitcoin, is approved ("Approved."); the DEV row Draft of
History names that wording as his decision since this build. With this build every flow that the board of Dec 30 holds is drawn. Record:
`claude/chivo-postkyc-changes-2026-12-31.md` in the Project.

Post-KYC build 30 (Dec 31, 2026; made in the UI chat) comes from the board's captures of Dec 31 (33 new pictures in seven rows: Frequently asked
questions, Other ways to top up, Privacy policy, Terms and conditions, Support, Log out, and the Terms link of Profile) and from two remarks of
Jeff's on build 29. On More Information the rows Frequently Asked Questions and Other Ways to Top Up Chivo are links (`FAQ_URL`, `TOPUP_WAYS_URL`
in `pk/profile_pages.py`), drawn by `lrow` as the rows of build 21, so every row of that page leads somewhere. The two addresses are the ones the
app's in-app browser shows in the captures; neither could be opened from this workspace (the first has a stored copy on the web, the second none),
so Jeff was asked to tap both once. On Automatic Conversion, Done stores the choice and returns to Profile, where "Preference saved." shows under
the row Automatic Conversion (`AUTO_SAVED`, in the money card), as "Profile photo updated." shows under the photo; only the newer of the two lines
shows, and the back arrow leaves without storing (Jeff, Dec 31: "I think tapping done should take you back to home.", then "agreed" to Profile).
The stored choice is the flow player's since this build (`autoConv` in Main's state; props `auto` and `onAuto` of the Profile board, on the model
of the photo), so it is still there after a visit to Home or to another board; before, the Profile board kept it and lost it when it was
unmounted. The captures confirm what was built before: Log Out logs out at once, and Privacy Policy and Terms & Conditions open the website.
Support keeps its three numbers by Jeff's decision of Dec 30, although today's app opens the website's contact page there; the DEV row Section
rules says so. No text was added, so the review sheet needs nothing; in `pk/sheet_rows.py` the note of `Profile.autoSaved` says where the line
shows now. Jeff also decided that day that Email Address gets no drawing while the address is edited ("agreed": the keyboard takes that room),
which is what the board did already. Home's DEV row Draft (`DRAFT_EN`, `DRAFT_ES` in `postkyc.py`) names Settings keeping the National Palace as
Jeff's decision of Dec 31 ("correct", in the illustrations chat), as the handbook asked of the next build on this branch; it had read
"Claude's, unreviewed". `bank_board.py`'s `profile` searches the new wording of the DEV rows it rewrites. The journeys of builds 10
and 11, 20, 21 and 24 were updated in place (Done returns to Profile; five rows leave the app; the DEV texts), and "Post-KYC 30" is new, 63 checks. The
static list lost the four lines "has no handler" of the two rows (8 distinct fewer). The real viewer was looked at on the built files, with
scripted taps: Profile, More Information (the four links, their addresses, the gold ring on focus), Automatic Conversion, Done, Profile with the
line, the page opened again, the back arrow, Done with no change, a new photo and then Done (one line at a time), Settings and back, Home and
back, Bank Withdrawal and back (the choice is kept), Log Out, the JUMP rows A1, A3 and A4, a DEV panel, the Spanish screens and the change log.
The 118 shots of `prototype/pk/cmp_shots.json` were rendered from build 29 and from build 30: 116 are the same pixel for pixel and the two of
More Information differ, as they should; the list has two more shots since this build, Profile after Done in both languages. Record:
`claude/chivo-postkyc-changes-2026-12-31b.md` in the Project.

Post-KYC build 31 (Dec 31, 2026; made in the UI chat) is Withdraw Cash at an ATM as a timeline (Jeff, Dec 31, of four alternatives made from the
real board and shown on one sheet beside the page as it was: "I agree let’s implement the timeline pattern."). `steps_timeline` in
`pk/profile_pages.py` replaces `steps_places`, which is gone. A rail, a 2px line in pieces (`TL_RAIL`: one piece in each step and one beside the
second place), links the five numbers from the middle of the first to the middle of the last. Each place is a chip on the rail, with its icon. The
part that happens in the app, On your phone, is navy with white letters (`TL_ON`); the part at the machine is light; there are no hairlines. The
places stay `h2` and the two lists stay `ol`, the second starting at 4; the rail, the numbers and the icons are hidden from a screen reader. The
built page is the picture of the sheet pixel for pixel, in both languages. The words, the button and the tray Top Up at an ATM (`steps`, rows with
hairlines) are unchanged, and no text was added. One more change, found in the real viewer: a page title of the section stays on one line
(`[data-pk-page] h1 .sc-interp{text-wrap:nowrap}` in the Profile board's style). The viewer wraps a text that comes from the copy table in a span
of its own, and the shared rule `*{text-wrap:pretty}` let that span wrap although the `h1` says `white-space: nowrap`: in Spanish "Retira efectivo
en un cajero", 243.5px in 236px of room, took two lines and pushed the back arrow down. `render.js` draws no such span, so its pictures never
showed it: a title that is close to its room is looked at in the real viewer. A sweep of the 35 post-KYC JUMP rows in both languages found no
other title on two lines. The journeys of builds 19 and 21 were updated in place, and "Post-KYC 31" is new, 30 checks. The 120 shots of
`cmp_shots.json` were rendered from build 30 and from build 31: 119 are the same pixel for pixel and the one of the page differs; the list has the
page's Spanish shot since this build (121). In the real viewer the rail was measured: its six pieces join with no gap, start at the middle of the
first number and end at the middle of the last, and 193px are left between the last step and the button in both languages, so the page does not
scroll. Record: `claude/chivo-postkyc-changes-2026-12-31b.md` in the Project.

The standalone's new copy is on the copy review sheet as a tab of its own, "Post-KYC (new)", since Dec 30, 2026 (Jeff:
"add all new spanish to the review sheet"). `prototype/pk/sheet_rows.py` makes its rows: every English/Spanish pair
that the standalone's boards hold and the master's do not, with the columns of the tab "New since sign-off"; how to
run it is at the top of the file, and the rows that went onto the sheet are in `prototype/pk/sheet/`. The master's tab
is still made by `prototype/copy/sheet_tab.py` and is not touched by this. Twelve pages went onto it then: JUMP rows A2 to A10, M1 and what was M2
(Send Dollars, the amount), and the PIN step for biometrics. The copy of builds 25 to 29 (History, Send, Convert, Bank Withdrawal) is not on the sheet: that waits for Jeff's word. Builds 30 and 31 add no text. The standalone has build numbers of its own (`PK_BUILD` in `postkyc.py`), so it
never takes a number from the master's sequence.

- Build: `cd prototype && python3 postkyc.py`.
- Test: `cd suite && CHIVO_SRC=../prototype/outpk_rig node s_journeys.js` and the other four. At post-KYC build 31 on
  master build 872: journeys 130 / 3,291 checks / 3 with failures, all three by design (the journeys of builds 866 and
  867 expect the row of five test pills at the bottom on L7 and L8, and here it is at the top, since Home has a title
  bar; the first change-log entry is the standalone's own); JUMP 83 rows in 2 languages, 3,249 checks / 0, English on
  Spanish 0; 748 suite 54 / 0; static 35 boards, 312 distinct, every one a button with no handler (the master's, Home's, since
  build 10 the rows and buttons of the Profile section whose destination the app's captures do not show, and since build
  17 the two halves of Dollars / Bitcoin, Receive With Lightning and Request Amount on Receive Bitcoin, 16 of them; since
  build 18 Refresh on Home has a handler and Profile has no Terms link, 84 fewer; since build 20 the two legal rows of More
  Information are links, 8 fewer; since build 25 View All on Home has a handler, 48 fewer; since build 26 the scan button of Send, 4 more; since build 28 the Convert tab of Home and Profile has a handler, 88 fewer, and the current tab of the Convert board has none, 8 more; since build 29 the row Bank Withdrawal of More Information has a handler, 4 fewer, and Add Account, My Bank Accounts and View All of the Bank board have none, 52 more; since build 30 Frequently Asked Questions and Other Ways to Top Up Chivo of More Information are links, 8 fewer) or
  one of the master's two duplicate DEV row names on Document; fuzz 300 runs / 0, 43 screens reached. (Build 30 on 872: journeys 129 / 3,261 / 3, JUMP 83 rows, 3,249, static 35 boards, 312, fuzz 43 screens. Build 29 on 872: journeys 128 / 3,193 / 3, JUMP 83 rows, 3,249, static 35 boards, 320, fuzz 43 screens. Build 28 on 872: journeys 127 / 3,024 / 3, JUMP 75 rows, 2,973, static 34 boards, 272, fuzz 41 screens. Build 27 on 872: journeys 126 / 2,905 / 3, JUMP 71 rows, 2,839, static 33 boards, 352, fuzz 40 screens. Build 26 on 872: journeys 125 / 2,813 / 3, JUMP 69 rows, 2,775, static 33 boards, 352, fuzz 41 screens. Build 25 on 872: journeys 124 / 2,619 / 3, JUMP 63 rows, 2,577, static 32 boards, 348, fuzz 40 screens. Build 24 on 872: journeys 123 / 2,528 / 3, JUMP 61 rows, 2,509, static 31 boards, 396. Build 23 on 872: journeys 122 / 2,501 / 3, static 396. Build 22 on 872: journeys 121 / 2,479 / 3, static 396. Build 21 on 872: journeys 120 / 2,463 / 3, static 396. Build 20 on 872: journeys 119 / 2,398 / 3, static 396. Build 19 on 872: journeys 118 / 2,365 / 3, static 404. Build 18 on 872: journeys 117 / 2,337 / 3, JUMP 2,509,
  static 404. Build 17 on 872: journeys 116 / 2,278 / 3,
  JUMP 2,505, static 488. Build 16 on 872: journeys 115 / 2,181 / 3,
  JUMP 59 rows, 2,437, static 472. Build 15 on 872: journeys 114 / 2,156 / 3, JUMP 2,433. Build 14 on 872: journeys 113 / 2,145 / 3. Build 13 on 872: journeys 112 / 2,132 / 3. Build 12 on 872: journeys 111 / 2,114 / 3.
  Build 11 on 871: journeys 109 / 2,072 / 3.
  Build 10 on 870: journeys 108 / 1,988 / 3, JUMP 58 rows, 2,383. Build 9 on 870: 107 / 1,864 / 3, JUMP 1,977, static 376. Build 8 on 869: 106 / 1,854 / 3. Builds 1 to
  7 on 866: 103 / 1,747 / 2.)
- Render: `CHIVO_SRC=<repo>/prototype/outpk_rig node render.js shots.json outdir`. `prototype/pk/cmp_shots.json` is the list for a before-and-after
  comparison of two builds (render it from both rigs and compare the pictures; a shot of History's list carries a wait, so its refresh icon has stopped). Its headless browser hides scrollbars,
  so the list's scrollbar on Home shows only in the real viewer. A shot may carry `"scrollPk": px` to scroll the panels
  of the Profile section before the picture (Profile and Chivo Contacts are longer than the phone).
- Save to the artifact: `list_files` on the slug, check that the live files equal the last commit's `outpk/` by sha256,
  then `publish_files` with `mode: "patch"` and `base_version`.
- Before the first build of a working session, and before any build that adds a screen or readies a slice for the
  master: `git merge origin/main` into `postkyc`, then build and run the rig on both `out/` and `outpk_rig/`. A look change
  made while Jeff is reviewing a screen may stay on the base it was reviewed on (post-KYC build 2 stayed on 866 while the
  master was at 868); the record says which master build a post-KYC build stands on.
  `postkyc.py` changes nothing that `build.py` reads. The shared files this branch changes are `suite/s_journeys.js` and
  `prototype/render.js`. In the journeys: rule 50 of the build 854 journey counts an icon drawn as a filled shape too
  (`(?:stroke|fill)="#5C6279"`), which the master passes unchanged; and since post-KYC build 10 three counts are the
  standalone's (58 JUMP rows after Welcome in the build 852 journey since build 11, 57 at build 10; 41 fields in rule 35
  of the build 854 journey; and Profile's three trays in the table of the build 869 journey), with a journey of its
  own, "Post-KYC 10 and 11: the Profile section", and since builds 12 to 31 twenty more, "Post-KYC 12" to
  "Post-KYC 31". Since build 29 the JUMP rows after Welcome are 82 (74 at build 28, 70 at build 27, 68 at build 26, 62 at build 25) and the journey of master build 864 counts 35 boards (34 at build 28, 33 at builds 26 and 27, 32 at build 25). Since build 18 the journey of master build 870 expects the second sentence of the tray Turn On
  Notifications as the standalone words it (`tray_pk` in `postkyc.py` changes it in Home, Verifying and Outcome).
  Those counts, that journey and the twenty-one journeys fail on the master's `out/` until the section is merged, by design. Since build 12 the journey of
  master build 872 lets one more board hold the words "Build ###" and "Compilación ###": the standalone's Profile,
  known by `data-pk-main`, for its version line; on the master's boards that check is as strict as before. In `render.js`: the pictures of the standalone's five placed drawings (Centro Histórico, surfer, Maquilishuat, Izalco, palm) and the option
  `scrollPk`, which since build 25 also scrolls the list and the opened transaction of the board History. A note for any pass that adds a control: since master build 871 a click that is not on a `button`, `a`,
  `input`, `select`, `textarea`, `label`, a `contenteditable` element or an element with role button, radio, option,
  checkbox or switch counts as a tap on empty space (it brings hidden test pills back), so a control is never a bare `div` with a handler.
- A slice enters the master by moving its passes from `postkyc.py` into `build.py` as a numbered master build, through
  `buildsync.py` like any other build. Until then no other chat needs this branch.

Records of every build, decision and open question live in the claude.ai Project "Chivo" (named "Chivo Copywriting" until Dec 26, 2026): documents `claude/chivo-prototype-changes-*.md`, `claude/chivo-working-handbook.md`, `claude/chivo-open-questions.md`, `claude/chivo-illustration-style.md`, `claude/chivo-pipeline-repo-setup.md`.
