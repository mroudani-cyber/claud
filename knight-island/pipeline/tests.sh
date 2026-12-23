#!/bin/bash
# tests.sh [parts...] : every behaviour test, the parts side by side, one line of result each and all that failed
cd "$(dirname "$0")"; O=${OUT:-/tmp/claude-0/s/690573811639/scratchpad/tests}; mkdir -p $O; P=${@:-t_move t_arms trees t_world t_walk boat}
echo $P | tr ' ' '\n' | xargs -P ${J:-4} -I{} bash -c "LOG=$O/{}.log A={} T=${T:-110} N=200 ./logic.sh > $O/{}.txt 2>&1"
for p in $P; do echo "$p: $(grep RESULT $O/$p.txt || echo 'no result: cut off or stopped')"; grep "FAIL\|SCRIPT ERROR" $O/$p.txt | cut -c1-220; done
