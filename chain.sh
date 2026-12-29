#!/bin/zsh
# chain.sh файл.blend кадры лимит машина серия — отправить, как только освободится кредит, и забрать кадры
cd ${0:a:h}; B=/Applications/Blender.app/Contents/MacOS/Blender
for t in {1..60}; do J=$($B -b -P blender/rb.py -- submit $1 $2 1 $3 2>&1 | grep -oE 'job_[A-Za-z0-9]+' | head -1); [ -n "$J" ] && break; sleep 30; done
echo "JOB $4 $5 $J"; [ -n "$J" ] && Q=${Q:-77} ./collect.sh $4 $5 $J
