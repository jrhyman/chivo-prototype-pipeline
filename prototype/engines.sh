#!/bin/sh
# usage: sh engines.sh <chromium|webkit> <folder of boards> <out dir>
# Renders the five pills-hidden shot lists (every JUMP row in both languages, the trays, the PIN and SMS states, the results)
# in one engine, with the element boxes that engines.py compares. Safari's engine is installed once per workspace with
# `python3 -m playwright install webkit`; cdn.playwright.dev and playwright.download.prss.microsoft.com must be allowed.
# CHIVO_CSS, if set, is passed on to render.js.
E=$1
NEW=$(cd "$2" && pwd)
mkdir -p "$3"; R=$(cd "$3" && pwd)
cd "$(dirname "$0")"
one() { CHIVO_ENGINE=$E CHIVO_RECTS=1 CHIVO_SRC=$NEW node render.js "$1" "$R/$2" > "$R/$2.log" 2>&1; }
( one shots_all_en.json n_all_en; one shots_pin_sms.json n_pin_sms ) &
( one shots_all_es.json n_all_es; one shots_trays.json n_trays; one shots_results.json n_results ) &
wait
echo "$E: $(find "$R" -name '*.png' | wc -l) pictures in $R"
