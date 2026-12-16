#!/bin/sh
# Baut ein Reel. Vorher in material/ ablegen: bild.jpg (Standbild), video.mp4 (Bewegung), stimme.mp3 (Sprecher)
set -e
cd "$(dirname "$0")"
mkdir -p material/einzelbilder
ffmpeg -v error -y -i material/video.mp4 -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -q:v 2 material/einzelbilder/%04d.jpg
ffmpeg -v error -y -i material/stimme.mp3 -ac 1 -ar 48000 -af "aresample=48000,asetrate=48000*0.94,aresample=48000,atempo=1.06383,highpass=f=65,equalizer=f=130:t=q:w=1:g=4,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=120:makeup=6" material/stimme.wav
python3 ton_einkauf.py
ffmpeg -v error -y -i material/ton_roh.wav -af loudnorm=I=-13:TP=-1:LRA=14 -ar 48000 material/ton.wav
python3 reel_einkauf.py
mv reel.tmp.mp4 reel.mp4
