#!/bin/bash
# finish.sh DIR LAST NAME   join, a file small enough to send, and the checks: black, frozen, silent, loudness
cd "$(dirname "$0")"; set -e; bash join.sh $1 $2 out/$3_full.mp4; ffmpeg -v error -y -i out/$3_full.mp4 -c:v libx264 -preset ${PRESET:-veryfast} -crf ${CRF:-26} -c:a aac -b:a 160k -movflags +faststart out/$3.mp4; ls -la out/$3*.mp4
ffmpeg -hide_banner -nostats -i out/$3.mp4 -vf blackdetect=d=0.7:pix_th=0.06,freezedetect=n=-58dB:d=2.5 -af silencedetect=n=-50dB:d=1.6,ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|silence_start|I:  |Peak: " | tail -30
