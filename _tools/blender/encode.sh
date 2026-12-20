#!/bin/bash
# Кадры 12 fps → плавные 24 fps, затем WebM/MP4 для компьютера и вертикальная обрезка для телефона.
set -e
F=${1:-frames}
O=$(cd "$(dirname "$0")/../.." && pwd)/assets/hero
T=$(mktemp -d); mkdir -p $T
ffmpeg -y -loglevel error -framerate 12 -pattern_type glob -i "$F/f_*.png" -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -c:v ffv1 $T/master.mkv
ffmpeg -y -loglevel error -i $T/master.mkv -c:v libvpx-vp9 -b:v 0 -crf 38 -row-mt 1 -deadline good -cpu-used 2 -an $O/hero.webm
ffmpeg -y -loglevel error -i $T/master.mkv -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -movflags +faststart -an $O/hero.mp4
ffmpeg -y -loglevel error -i $T/master.mkv -vf "crop=480:720:500:0" -c:v libvpx-vp9 -b:v 0 -crf 40 -row-mt 1 -deadline good -cpu-used 2 -an $O/hero-m.webm
ffmpeg -y -loglevel error -i $T/master.mkv -vf "crop=480:720:500:0" -c:v libx264 -crf 27 -preset slow -pix_fmt yuv420p -movflags +faststart -an $O/hero-m.mp4
python3 -I -c "
from PIL import Image
im=Image.open('$F/f_0001.png').convert('RGB'); im.save('$O/poster.webp',quality=78)
im.crop((500,0,980,720)).save('$O/poster-m.webp',quality=78)"
ls -la $O
