#!/bin/bash
# t.sh NAME T...  – two workers, stills, one contact sheet
cd "$(dirname "$0")"; P=/tmp/claude-0/s/926879003119/scratchpad/gl/bin/python; n=$1; shift; rm -f out/s/${n}_*.jpg; a=("$@"); h=$(( (${#a[@]}+1)/2 ))
timeout 75 $P film.py still out/s/$n ${a[@]:0:$h} > out/s/$n.1 2>&1 & timeout 75 $P film.py still out/s/$n ${a[@]:$h} > out/s/$n.2 2>&1 & wait
grep -hE "Error|^[0-9.]+ " out/s/$n.1 out/s/$n.2 | tr '\n' '|'; $P ../intro/sheet.py out/s/$n.jpg 3 out/s/${n}_*.jpg 2>&1 | grep -v WARN
