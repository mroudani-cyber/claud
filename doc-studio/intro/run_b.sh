#!/bin/bash
PY=/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python
PCT=100 SPP=14 $PY render.py room2 full;STEP=4 $PY render.py room2 full;$PY render.py trunk full;$PY render.py room2 full;echo BDONE
