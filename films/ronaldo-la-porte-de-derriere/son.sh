#!/bin/bash
# Toute la bande-son : musique, bruitages, ambiances, mixage -> audio/mix.m4a
cd "$(dirname "$0")/../.." && P=films/ronaldo-la-porte-de-derriere S=.claude/skills/cinematic-film/scripts PY=${PY:-/home/user/.venv-film/bin/python}
$PY $P/musique/niveaux.py & ($PY $S/render.py --project $P --cues 2>&1 | tail -1; $PY $P/sons/alleger.py; $PY $S/build_sfx.py --project $P 2>&1 | tail -1) & wait
$PY $P/sons/placer.py && $PY $S/mix_soundtrack.py --project $P --music audio/fond.wav --sfx audio/effets.wav --music-db -6.5 --sfx-db -10 --duck-ratio 3 --duck-threshold 0.04 --music-eq-dip 4 --fade-in 0.01 --fade-out 0.5 --lufs -14.5 --out audio/mix.m4a
