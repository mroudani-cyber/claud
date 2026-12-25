#!/bin/bash
# join.sh DIR lastframe OUT   the intro, the rendered parts up to a frame, and the sound
cd "$(dirname "$0")"; set -e; D=$1; L=$2; O=$3; S=$(awk "BEGIN{print $L/24}"); R=$(awk "BEGIN{print 370/24}")
T=$(mktemp -d -p out); trap 'rm -rf $T' EXIT
for f in $(ls $D | grep -E '^[0-9]{6}\.mp4$' | sort); do n=$((10#${f%.mp4})); [ $n -lt $L ] && echo "file '$PWD/$D/$f'"; done > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -c copy $T/b.mp4
H=$(ffprobe -v error -show_entries stream=height -of csv=p=0 $T/b.mp4)      # previews are smaller
ffmpeg -v error -y -framerate 24 -i ../intro/out/fin/%04d.jpg -frames:v 370 -vf scale=-2:$H:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset fast -crf 15 -r 24 -video_track_timescale 12288 $T/a.mp4
printf "file '$PWD/$T/a.mp4'\nfile '$PWD/$T/b.mp4'\n" > $T/m.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/m.txt -i ../intro/out/intro.mp4 -i out/mix.wav -filter_complex "[1:a]aresample=48000,atrim=0:$R,afade=t=out:st=$(awk "BEGIN{print $R-.25}"):d=0.25[i];[2:a]aresample=48000[m];[i][m]amix=2:normalize=0:duration=longest,atrim=0:$S,afade=t=out:st=$(awk "BEGIN{print $S-1.2}"):d=1.2[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 224k -t $S -movflags +faststart $O
ffprobe -v error -show_entries format=duration,size -of compact $O
