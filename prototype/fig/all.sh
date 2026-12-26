#!/bin/bash
# export every JUMP row in one language: fig/scenes/<id>_<lang>.json
cd /home/claude/b793
LANG_=$1
IDS=$(CHIVO_SRC=/home/claude/b793/out node -e "const ex=require('/home/claude/suite/ex.js'); const w=ex.start(); w.click('JUMP'); console.log(['W',...w.clickables().map(w.label).filter(x=>/^[RLAPC]\d+ [·↳]/.test(x)).map(x=>x.split(' ')[0])].join(' '))")
for id in $IDS; do CHIVO_SRC=/home/claude/b793/out node fig/export.js $id $LANG_ 2>&1 | grep -v "^$" | tail -1; done
