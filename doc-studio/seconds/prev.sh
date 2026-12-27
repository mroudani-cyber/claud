# prev.sh SCRATCH OUT PART:FROM:TO … — a quick small version (960x540, 30 a second), four workers, joined with the sound
X=$1;O=$2;shift 2;cd "$(dirname "$0")";export TS_W=960 TS_H=540 LP_NUM_THREADS=1;: > out/pl.txt
for p in "$@";do IFS=: read m a b <<< "$p";for k in 0 1 2 3;do nice -n 5 $X/gl/bin/python film.py $k 4 $m $a $b out/v_${m}_$k.mp4 2 2 & done;wait;for k in 0 1 2 3;do echo "file 'v_${m}_$k.mp4'" >> out/pl.txt;done;done
ffmpeg -v error -y -f concat -safe 0 -i out/pl.txt -i out/film.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O && ffprobe -v error -show_entries format=duration,size -of csv=p=0 $O
