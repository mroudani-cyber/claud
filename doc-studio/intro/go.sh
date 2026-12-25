#!/bin/bash
# go.sh out.jpg cols "pass half f f" ...  : render test stills in parallel and make a sheet
PY=/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python;o=$1;c=$2;shift 2;L=()
for a in "$@";do set -- $a;n=$1;timeout 110 $PY render.py $a > out/log_$n.txt 2>&1 & shift 2;for f in "$@";do L+=(out/p/$n/$(printf %04d $f).png);done;done;wait
grep -h -E "FRAME|Error|line [0-9]" out/log_*.txt | grep -v CUEW|tail -14;python3 sheet.py $o $c "${L[@]}"
