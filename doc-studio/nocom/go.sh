#!/bin/bash
# go.sh SCENE t t t t — draws moments of a scene, two at a time, and puts them on one sheet
X=/tmp/claude-0/s/926879003119/scratchpad; s=$1; shift; mkdir -p $X/nc; rm -f $X/nc/$s*.png; T=("$@"); A=();B=(); for i in "${!T[@]}"; do ((i%2)) && B+=(${T[i]}) || A+=(${T[i]}); done
for L in "${A[*]}" "${B[*]}"; do [ -n "$L" ] && (DISPLAY=:77 timeout ${LIM:-100} $X/bv/bin/python scene_$s.py $X/nc/$s $SEC $L 2>&1 | grep -E "Error|line [0-9]|eevee|no texture|^[0-9.]+ [0-9.]+$" | tail -8) & done; wait
$X/gl/bin/python - $X/nc $s "${T[@]}" <<'P'
import cv2,sys,numpy as np,os
d,s,*T=sys.argv[1:];I=[]
for t in T:
    p=f'{d}/{s}{t}.png'
    if os.path.exists(p): a=cv2.imread(p);cv2.putText(a,t,(8,24),0,.7,(0,0,255),2);I.append(a)
if I:
    n=2 if len(I)<9 else 3
    while len(I)%n: I.append(I[0]*0)
    cv2.imwrite(f'{d}/{s}.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
P
