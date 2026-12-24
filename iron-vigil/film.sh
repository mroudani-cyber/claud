#!/bin/bash
# film.sh <out> <w> <h> <scale> t t t | from:to:fps
cd "$(dirname "${BASH_SOURCE[0]}")/game" && source ../env.sh && timeout ${LIM:-115} $GD --audio-driver Dummy --path . --resolution $2x$3 -s src/filmshot.gd -- "$@" 2>&1 | grep -v "^$\|^Godot Engine\|^Vulkan"
