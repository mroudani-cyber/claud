#!/bin/bash
# logic.sh : the game plays itself without a picture and checks how it behaves
source "$(dirname "$0")/../env.sh"; L=${LOG:-/tmp/claude-0/s/690573811639/scratchpad/run.log}; timeout -s INT ${T:-170} $GD --headless --path $KI/game --fixed-fps 30 -- auto=${A:-logic} "$@" > $L 2>&1; grep -v "^$\|GDScript backtrace\|^load\|^Godot" $L | awk '!s[$0]++' | cut -c1-${W:-230} | head -${N:-70}
