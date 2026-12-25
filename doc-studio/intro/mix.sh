#!/bin/bash
# narration + one music bed, no effects.  music: "The Complex" Kevin MacLeod (incompetech.com) CC BY 4.0
D=${1:-15.4}
ffmpeg -v error -y -i assets/vo.mp3 -ss 0.15 -i ../dream/assets/mus/The_Complex.mp3 -filter_complex "
[0]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,adelay=220|220,apad,atrim=0:$D,asplit[v][k];
[1]aresample=48000,atrim=0:$D,asetpts=PTS-STARTPTS,volume=0.62,equalizer=f=2600:t=q:w=1:g=-3[m0];
[m0][k]sidechaincompress=threshold=0.03:ratio=3.2:attack=60:release=420[m];
[v][m]amix=inputs=2:normalize=0,afade=t=out:st=$(python3 -c "print($D-.45)"):d=0.45,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[o]" -map "[o]" out/mix.wav
