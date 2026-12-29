#!/bin/zsh
# get.sh ЗАДАНИЕ имя секунд — подождать облако, скачать и сделать jpg для просмотра
cd ${0:a:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; O=/private/tmp/claude-501/s/504332030872/scratchpad
$B -b -P rb.py -- wait $1 ${3:-50} 2>&1 | grep "^RB" | tail -1 | grep -oE '"(state|cost_usd)": [^,}]*|FINAL.*' | tr '\n' ' '
$B -b -P rb.py -- fetch $1 ../work/out/$2 2>&1 | grep "^RB FETCH" | cut -c1-60
for f in ../work/out/$2/frames/*.png(N[1]); do sips -s format jpeg -s formatOptions 92 $f --out $O/$2.jpg >/dev/null; echo OK $2; done
