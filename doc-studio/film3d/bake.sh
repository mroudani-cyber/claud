#!/bin/bash
# bake.sh  – one room after the other; skips what is done
cd "$(dirname "$0")"; PY=/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python
for r in "$@"; do [ -f assets/rooms/$r/env.npy ] && [ -z "$FORCE" ] && continue; echo "$(date +%T) $r"; nice -n 10 $PY rooms.py $r ${RES:-1024} ${SPP:-40} > out/bake_$r.log 2>&1; ls assets/rooms/$r/env.npy 2>&1; done; echo BAKED
