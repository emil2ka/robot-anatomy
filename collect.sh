#!/bin/zsh
# collect.sh машина серия задание — дождаться облака, скачать, перевести в webp для страницы
cd ${0:a:h}; B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b -P blender/rb.py -- wait $3 2400 2>&1 | grep -oE 'FINAL.*|"cost_usd": [0-9.]+' | tail -2 | tr '\n' ' '
for t in 1 2 3; do $B -b -P blender/rb.py -- fetch $3 work/out/$1_$2 2>&1 | grep "^RB FETCH" | grep -q "FETCH done" && break; done
mkdir -p site/$1/$2; for f in work/out/$1_$2/frames/*.jpg; do nice cwebp -quiet -q ${Q:-84} -m 4 $f -o site/$1/$2/${${f:t}:r}.webp; done
echo DONE $1 $2 $(ls work/out/$1_$2/frames | wc -l) $(du -sh site/$1/$2 | cut -f1)
