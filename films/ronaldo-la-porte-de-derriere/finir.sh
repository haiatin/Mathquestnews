#!/bin/bash
# Après rendre.sh : sous-titres, son, signature de la chaîne, version HD et version TikTok (720p, 68 Mo au plus).
set -e; cd "$(dirname "$0")/../.."; P=films/ronaldo-la-porte-de-derriere; S=.claude/skills/cinematic-film/scripts; PY="${PY:-/home/user/.venv-film/bin/python}"
$PY $S/burn_captions.py --project $P --srt-only --out captions.srt
$PY $S/burn_captions.py --project $P --video out/image.mp4 --audio audio/mix.m4a --style highlighter --scale 1.25 --max-chars 34 --base .905 --crf 15 --workers 4 --out out/final.mp4
$PY chaine/signer.py $P/out/final.mp4 $P/out/ronaldo_la_porte_de_derriere_HD.mp4 --crf 23
$PY chaine/signer.py $P/out/final.mp4 $P/out/ronaldo_la_porte_de_derriere_tiktok.mp4 --max 68
# Le son d'origine, sans recompression pour la version HD : la pose des sous-titres ajoutait une pointe à +2 dB.
cd $P; son() { ffmpeg -v error -y -i "$1" -i audio/mix.m4a -map 0:v -map 1:a -c:v copy "${@:2}" -shortest -movflags +faststart out/son.mp4 && mv out/son.mp4 "$1"; }
son out/ronaldo_la_porte_de_derriere_HD.mp4 -c:a copy; son out/ronaldo_la_porte_de_derriere_tiktok.mp4 -c:a aac -b:a 128k -af volume=-0.3dB
