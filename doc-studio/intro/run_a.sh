#!/bin/bash
PY=/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python
while pgrep -f "render.py day" >/dev/null;do sleep 1;done
$PY render.py day full;$PY render.py room1 full;$PY render.py trunk full;echo ADONE
