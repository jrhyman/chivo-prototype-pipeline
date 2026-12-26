#!/bin/sh
# Run once in a fresh Claude workspace after cloning: the pipeline uses absolute paths under /home/claude.
set -e
R="$(cd "$(dirname "$0")" && pwd)"
ln -sfn "$R/prototype" /home/claude/b793
ln -sfn "$R/suite" /home/claude/suite
ln -sfn "$R/agency-board" /home/claude/illus
mkdir -p /home/claude/halftone && ln -sfn "$R/illustrations/masters" /home/claude/halftone/prod
for d in design_copy figdesign netki oq rigpub spec778 fonts_in; do ln -sfn "$R/other/$d" "/home/claude/$d"; done
# The rig's one dependency (htmlparser2), at the exact version recorded in suite/package-lock.json.
cd "$R/suite"
if [ ! -d node_modules ]; then
  npm ci --silent >/dev/null 2>&1 || echo "WARNING: htmlparser2 was not installed; run 'npm ci' in $R/suite before building or testing"
fi
echo "links made; build with: cd /home/claude/b793 && python3 build.py all"
