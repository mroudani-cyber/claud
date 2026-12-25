#!/bin/bash
PY=/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python
while pgrep -f "render.py room2" >/dev/null;do sleep 1;done
PCT=100 SPP=14 $PY render.py room2 full;SPP=8 STEP=4 $PY render.py room2 full;SPP=8 $PY render.py room2 full;echo BDONE
