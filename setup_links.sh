#!/bin/sh
# Run once in a fresh Claude workspace after cloning: the pipeline uses absolute paths under /home/claude.
set -e
R="$(cd "$(dirname "$0")" && pwd)"
ln -sfn "$R/prototype" /home/claude/b793
ln -sfn "$R/suite" /home/claude/suite
ln -sfn "$R/agency-board" /home/claude/illus
mkdir -p /home/claude/halftone && ln -sfn "$R/illustrations/masters" /home/claude/halftone/prod
for d in design_copy figdesign netki oq rigpub spec778 fonts_in; do ln -sfn "$R/other/$d" "/home/claude/$d"; done
cd "$R/suite" && [ -d node_modules ] || npm install --silent htmlparser2 >/dev/null 2>&1 || true
echo "links made; build with: cd /home/claude/b793 && python3 build.py all"
