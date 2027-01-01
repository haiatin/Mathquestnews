#!/bin/bash
# Rend un morceau du film (temps en secondes) et range ses fichiers à part : rendre.sh NOM DEBUT FIN
cd "$(dirname "$0")/../.." && P=films/ronaldo-la-porte-de-derriere
nice "${PY:-/home/user/.venv-film/bin/python}" .claude/skills/cinematic-film/scripts/render.py --project $P --size 1920x1080 --crf 15 --t0 $2 --t1 $3 --workers 4 --out out/$1.mp4 2>&1 | grep -v Fontconfig
