#!/bin/bash
# bodyshot.sh <out> <w> <h> <what> <time> ...     DO="aim:.5,shoot:1" OUT=1 ( whole body from outside ) AT=x,z,yaw
cd "$(dirname "${BASH_SOURCE[0]}")/game" && source ../env.sh && timeout ${LIM:-110} $GD --audio-driver Dummy --path . --resolution $2x$3 -s src/bodyshot.gd -- "$@" 2>&1 | grep -v "^$\|^Godot Engine\|^Vulkan"
