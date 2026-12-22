#!/bin/bash
# live.sh start [method] [WxH] [args]  : opens the game once and leaves it open   |  live.sh do <name> <<'G' … G : runs a scene in it, prints what it said
source "$(dirname "$0")/../env.sh"; export OUT=${OUT:-/tmp/claude-0/s/690573811639/scratchpad/live}; mkdir -p $OUT/in; C=$1; shift
case $C in
start) M=${1:-forward_plus}; R=${2:-960x540}; shift 2; rm -f $OUT/in/*; nohup $GD --path $KI/game --resolution $R --rendering-method $M --disable-vsync --audio-driver Dummy -- auto=live "$@" > $OUT/log 2>&1 & echo $! > $OUT/pid; for i in $(seq ${T:-110}); do grep -q "^LIVE" $OUT/log && break; sleep 1; done; grep "ERROR\|^LIVE" -A2 $OUT/log | awk '!s[$0]++' | head -20 ;;
do) N=$1; A=$(wc -l < $OUT/log); rm -f $OUT/in/$N.done; cat > $OUT/in/.$N; mv $OUT/in/.$N $OUT/in/$N.gd; for i in $(seq $(( ${T:-100} * 5 )) ); do [ -f $OUT/in/$N.done ] && break; kill -0 $(cat $OUT/pid) 2>/dev/null || { echo "game is gone"; break; }; sleep .2; done; tail -n +$(( A + 1 )) $OUT/log | grep -v "^$\|backtrace" | awk '!s[$0]++' | cut -c1-240 | head -${L:-30} ;;
stop) kill $(cat $OUT/pid) 2>/dev/null; rm -f $OUT/pid ;;
esac
