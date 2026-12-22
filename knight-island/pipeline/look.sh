#!/bin/bash
# look.sh out.jpg "args of view 1" "args of view 2" ... : each view its own run, three at a time, one sheet
S=/tmp/claude-0/s/690573811639/scratchpad; o=$1; shift; rm -rf $S/v; mkdir -p $S/v; i=0
rm -f $o; for a in "$@"; do i=$((i+1)); ( OUT=$S/v T=${T:-100} $(dirname $0)/shot.sh ${M:-forward_plus} ${R:-720x720} $a tag=$i ) & [ $((i%3)) = 0 ] && wait; done; wait; $S/sheet.sh $o ${COLS:-3} $S/v/*.png
