# The gallery "Chivo illustrated screens"

Artifact `81db7435-94cf-412c-831c-b04a8328f2c5`, https://claude.ai/artifact/H33qVpvF23sMt7HvGpcwcx, public (Jeff shares the link).
A plain page with 41 files: `index.html`, 38 pictures in `img/` and two clips in `video/`.

It shows one screen for every drawing, in English and Spanish, in two groups:

- **Pre-KYC prototype**: the master (`main`), 13 screens: Welcome, whose card plays the opening animation, and one screen for each of the 12 drawings.
- **Post-KYC prototype**: the standalone (branch `postkyc`), 6 screens.

It is pictures. It does not follow the prototypes by itself: after a build that changes a drawing, a screen that carries one, or Welcome, refresh it or tell Jeff that it is behind.

State: version `1798734061-74bd`, Dec 31, 2026, 11:21 AM ET; master build 877, post-KYC build 24. Made first on Dec 27 (build 845, then 848) with tools that lived in one chat's workspace; in the repository since Dec 31.

## Refresh it

1. `main`, pulled. `prototype/out` is committed, so no build is needed.
2. The post-KYC boards for the renderer (`outpk_rig` is not tracked). In the clone:

   ```
   git fetch origin postkyc:refs/remotes/origin/postkyc
   git worktree add --detach /home/claude/pk origin/postkyc
   cp -r suite/node_modules /home/claude/pk/suite/node_modules
   cd /home/claude/pk/prototype && python3 -c "import postkyc; postkyc.B.SUITE = '/home/claude/pk/suite'; postkyc.build_pk()"
   git -C /home/claude/pk status --short     # prints nothing: the build gave the committed files again
   ```

   Do not run `setup_links.sh` in that worktree: it would point `/home/claude/b793` and `/home/claude/suite` at the branch.
3. `python3 illustrations/gallery/make.py <an empty work folder>`: about four minutes. It writes `site/` and `site_manifest.json` there, prints every screen with its drawing, and stops if a screen does not show exactly one.
4. The page is `index.html` in this folder. When a screen, a build or the count changes, change it there: the list `F` (two groups: heading, screens, build, name on the bar), "19 screens" in the intro (twice in English, once in Spanish), the date in the footer, and `<meta name="claude:search">` if what the page is changed. `MASTER` and `POSTKYC` in `make.py` name the same files as `F`. Then run `make.py` again.
5. `NODE_PATH=$(npm root -g) node illustrations/gallery/check.js <work>/site <work>/look` must end `0 failed of 31`. Look at the pictures it saves. Its expected numbers are the page's of Dec 31; change them with the page.
6. Update the artifact: `list_files`, compare with `site_manifest.json`, send what differs with `publish_files` (`mode: "patch"`, `base_version`, `shared_live: "public"`, `artifact_title: "Chivo illustrated screens"`), name a file the page no longer uses in `remove`, then `list_files` again and compare.

## What to know

- Each prototype is drawn by its own branch's `render.js` from its own branch's files. `make.py` adds only the phone's status bar (9:41, white, over the top 44px).
- Welcome's top row reads the status bar's height from `--st` since build 875. `make.py` sets it to 38px and stops if the language switch and Point of Sale did not move by exactly that.
- The clip is `prototype/splash26/rn_tools/film.js` with the same status bar, 180 frames at 60 a second. The picture of Welcome under the clip must equal the film tool's resting picture, and `make.py` stops if it does not.
- Two runs give the same files, byte for byte, except `r20-submitting`, where the spinner is caught at another angle.
- `node illustrations/gallery/scan.js <boards> <suite folder>` lists every JUMP row and state that shows a drawing. It does not reach Identity Check Unavailable (R11), which `make.py` lists by hand.
- The page loads Albert Sans from Google Fonts; a workspace without that host shows a system font in `check.js`'s pictures.
- When a slice of the post-KYC work is merged into the master, its screens are on `main` too. The second group still shows the standalone until Jeff says otherwise.
