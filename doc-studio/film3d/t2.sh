#!/bin/bash
# t2.sh ROOM [n] – the first n scenes set in this room, two moments each
cd "$(dirname "$0")"; P=/tmp/claude-0/s/926879003119/scratchpad/gl/bin/python
T=$($P - "$1" "${2:-4}" <<'PY' 2>/dev/null
import sys,film
Q=[q for q in film.scenes()[0] if q['room']==sys.argv[1]][:int(sys.argv[2])];o=[]
for q in Q:
    for x in q['S']: o.append(round(x["a"]+.35*(x['e']-x['a']),2))
print(*o[:9])
PY
); ./t.sh $1 $T
