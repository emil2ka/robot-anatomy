#!/bin/zsh
# sheet.sh имя колонок — лист предпросмотра из скачанных кадров
cd ${0:a:h}/../work/out/$1/frames; f=(*.(jpg|png|jpeg)(N)); n=${#f}; c=${2:-2}; a=(); for x in $f; do a+=(-i $x); done
ffmpeg -loglevel error -y $a -filter_complex "$(for i in {0..$((n-1))}; do echo -n "[$i:v]scale=960:-2,setsar=1[v$i];"; done; for i in {0..$((n-1))}; do echo -n "[v$i]"; done)xstack=inputs=${n}:layout=$(python3 -c "n,c=$n,$c;print('|'.join(('+'.join(['w0']*(i%c)) or '0')+'_'+('+'.join(['h0']*(i//c)) or '0') for i in range(n)))"):fill=black" -q:v 3 -frames:v 1 /private/tmp/claude-501/s/504332030872/scratchpad/$1-sheet.jpg && echo SHEET $1 $f
