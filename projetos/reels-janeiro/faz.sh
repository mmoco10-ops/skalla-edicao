# faz.sh v2 nome : imagens todas + som + vídeo
set -e; v=$1; rm -rf fr_$v; mkdir -p fr_$v; node r.js $v all; python3 som2.py $v
ffmpeg -v error -y -framerate 30 -i fr_$v/f%04d.jpg -i ${v}_mix.wav -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:a aac -b:a 192k -shortest -movflags +faststart ../final/$2.mp4
ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of compact ../final/$2.mp4; ffmpeg -hide_banner -i ../final/$2.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
