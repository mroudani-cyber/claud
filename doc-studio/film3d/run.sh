#!/bin/bash
# run.sh MODE DIR LAST [workers]   the capture, in the background: MODE 1 quick, 2 higher resolution, "" the real render
cd "$(dirname "$0")"; mkdir -p $2; for i in $(seq ${4:-4}); do ( sleep $((i*2)); while :; do PREVIEW=$1 $PY film.py work $2 370 $3 >> $2/w$i.log 2>&1; [ $? = 7 ] || break; done ) & done; wait; echo finished >> $2/done
