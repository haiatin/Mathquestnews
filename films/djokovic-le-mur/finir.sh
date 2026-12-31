#!/bin/bash
# Après rendre.sh : sous-titres, son, signature de la chaîne, version HD et version TikTok (720p, 68 Mo au plus).
set -e; cd "$(dirname "$0")/../.."; P=films/djokovic-le-mur; S=.claude/skills/cinematic-film/scripts; PY="${PY:-/home/user/.venv-film/bin/python}"
$PY $S/burn_captions.py --project $P --srt-only --out captions.srt
$PY $S/burn_captions.py --project $P --video out/image.mp4 --audio audio/mix.m4a --style highlighter --crf 15 --workers 4 --out out/final.mp4
$PY chaine/signer.py $P/out/final.mp4 $P/out/djokovic_le_mur_HD.mp4 --crf 23
$PY chaine/signer.py $P/out/final.mp4 $P/out/djokovic_le_mur_tiktok.mp4 --max 68
