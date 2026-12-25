#!/bin/bash
# waits for the passes, then word matte -> composite -> encode.  every step is resumable
cd "$(dirname "$0")"; PY=/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python
while pgrep -f run_all.sh >/dev/null;do sleep 3;done
$PY render.py word full >> out/qW.log 2>&1
mkdir -p out/fin
comp4(){ for i in 0 1 2 3;do python3 comp.py f out/fin $(seq $i 4 369) >> out/qC.log 2>&1 & done;wait; }
comp4
ffmpeg -v error -y -framerate 24 -i out/fin/%04d.jpg -i out/mix.wav -t 15.4 -vf "fade=t=out:st=15.05:d=0.35" -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart out/intro.mp4 && echo ALLOK >> out/qC.log
