#!/bin/bash
# shot.sh <method> <WxH> args... : run the game, print only real errors and our own lines
source "$(dirname "$0")/../env.sh"; export OUT=${OUT:-/tmp/claude-0/s/690573811639/scratchpad/shot}; mkdir -p $OUT; M=$1; R=$2; shift 2
timeout ${T:-110} $GD --path "$KI/game" --resolution $R --rendering-method $M --disable-vsync --audio-driver Dummy -- "$@" 2>&1 | grep -v "^$\|^Godot Engine\|^Vulkan\|GDScript backtrace\|^ALSA" | awk '!s[$0]++' | head -${L:-30}
