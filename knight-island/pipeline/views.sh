#!/bin/bash
# views.sh method WxH out.jpg "v1,v2" "v3,v4" ... [-- args] : run view groups side by side, make one sheet
S=/tmp/claude-0/s/690573811639/scratchpad; m=$1; r=$2; o=$3; shift 3; G=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do G+=("$1"); shift; done; shift; rm -rf $S/v; mkdir -p $S/v; i=0
for g in "${G[@]}"; do ( sleep $i; OUT=$S/v T=${T:-110} $(dirname $0)/shot.sh $m $r views=$g "$@" ) & i=$((i+1)); done; wait; F=(); for g in "${G[@]}"; do for v in ${g//,/ }; do [ -f $S/v/$v.png ] && F+=($S/v/$v.png); done; done; $S/sheet.sh $o ${COLS:-2} "${F[@]}"
