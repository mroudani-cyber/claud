#!/bin/bash
# go.sh DIR first last [workers]  (frames)
cd "$(dirname "$0")"; P=/tmp/claude-0/s/926879003119/scratchpad/gl/bin/python; mkdir -p $1; rm -f $1/*.lock $1/*.tmp.mp4
for i in $(seq ${4:-4}); do $P film.py work $1 $2 $3 >> $1/log.txt 2>&1 & sleep 2; done; wait; echo ALLDONE >> $1/log.txt
