#!/bin/bash
# walk.sh place x z yaw seconds : DO="t:order:x,..."
cd "$(dirname "${BASH_SOURCE[0]}")/game" && source ../env.sh && timeout ${LIM:-100} $GD --headless --path . -s src/walktest.gd -- "$@" 2>&1 | grep -v "^$\|^Godot"
