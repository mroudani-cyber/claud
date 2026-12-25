#!/bin/bash
# resumable: finished frames are skipped
PY=/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python
q(){ for s in 4 1;do for p in "$@";do [ $p = room2 ] && [ $s = 4 ] && PCT=100 SPP=14 $PY render.py room2 full;STEP=$s $PY render.py $p full;done;done; }
q room1 day nether >> out/qA.log 2>&1 &
q room2 trunk dusk >> out/qB.log 2>&1 &
wait; echo ALLDONE >> out/qA.log
