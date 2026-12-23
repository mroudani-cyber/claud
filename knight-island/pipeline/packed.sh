#!/bin/bash
# packed.sh [tests...] : packs the game as a release would and plays the tests from that package alone, far from the project,
# so that anything the export leaves behind is missed here and not on somebody's phone
source "$(dirname "$0")/../env.sh"; O=$(mktemp -d); trap 'rm -rf "$O"' EXIT; P=${@:-t_walk t_world t_car}
$GD --headless --path "$KI/game" --export-pack Linux "$O/k.pck" > "$O/log" 2>&1; cp "$GD" "$O/game"; cp "$KI/game/native/libisland.linux.so" "$O/"; cd "$O"; bad=0
echo $P | tr ' ' '\n' | xargs -P 3 -I{} bash -c "timeout ${T:-280} ./game --headless --main-pack k.pck --fixed-fps 30 -- auto={} > {}.log 2>&1"
for p in $P; do e=$(grep "ERROR" $p.log | grep -v "still in use at exit" | sort | uniq -c | head -5); r=$(grep RESULT $p.log || echo "no result"); echo "packed $p: $r"; grep "FAIL" $p.log | cut -c1-200; [ -n "$e" ] && echo "$e"; case "$r" in *"bad 0"*) ;; *) bad=1; tail -5 $p.log | cut -c1-200;; esac; done; exit $bad
