#!/bin/zsh
# Собирает готовую папку для флешки: ./pack.sh
cd ${0:a:h}; P="Анатомия робота"; mkdir -p "$P"; rsync -a --delete --delete-excluded --exclude .DS_Store --include 'dio/row/*.webp' --exclude '*.webp' --exclude '*.bin' --exclude fly/ --exclude orbit/ --exclude zoom/ site/ "$P/файлы/"
sed -i '' 's/window.WEBP=1/window.WEBP=0/' "$P/файлы/data.js"
cat > "$P/Открыть.html" <<'H'
<!doctype html><meta charset="utf-8"><title>Анатомия робота</title><meta http-equiv="refresh" content="0;url=файлы/index.html"><a href="файлы/index.html">Анатомия робота</a>
H
cp "Как показать.txt" "$P/"; du -sh "$P"; find "$P" -type f | wc -l
