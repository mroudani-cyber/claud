#!/bin/bash
# tour.sh <out> <w> <h> [name:x,y,z,yaw,pitch ...] : pictures of every room of Salt Street 14 from two corners ( names can be picked with ONLY=a|b )
cd "$(dirname "${BASH_SOURCE[0]}")/game" && source ../env.sh; o=$1; W_=$2; H_=$3; shift 3
if [ $# = 0 ]; then set -- $(python3 - <<'P'
import math,os,re
R=dict(living=(.43,4.57,.43,4.75),bed=(4.75,7.52,.43,4.75),hall=(.43,7.52,4.93,6.27),small=(.43,2.28,6.45,9.97),bath=(2.46,4.1,6.45,9.97),kitchen=(4.28,7.52,6.45,9.97),extra=(7.83,10.57,.43,4.72))
for f,y in (('',0),('b_',3.1)):
    for n,(a,b,c,d) in R.items():
        for s,(x,z,u,v) in (('0',(a+.35,c+.35,b,d)),('1',(b-.35,d-.35,a,c)) if n!='living' else ('1',(b-.35,c+.4,a,d))):
            print('%s%s+%s:%.2f,%.2f,%.2f,%.0f,14'%(f,n,s,x,y+1.62,z,math.degrees(math.atan2(u-x,v-z))))
for s in ('entry+0:9.1,-1.4,.9,0,8','entry+1:9.1,-1.4,4.5,180,8','stair+0:9.1,-1.4,5.2,0,-10','stair+1:8.3,1.7,5.3,30,18','stair+2:8.3,4.8,5.3,30,-18','roof+0:1.2,11,1.2,60,8','roof+1:17,11,1.2,-60,8','roof+2:5,11,9,150,8'): print(s)
P
); fi
A=(); for s in "$@"; do [[ -z "$ONLY" || "$s" =~ ^($ONLY)\+ ]] && A+=("$s"); done
timeout ${LIM:-900} $GD --audio-driver Dummy --path . --resolution ${W_}x$H_ -s src/tourshot.gd -- $o $W_ $H_ "${A[@]}" 2>&1 | grep --line-buffered -v "^$\|^Godot Engine\|^Vulkan"
