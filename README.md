# Films documentaires en code

Films narrés, dessinés image par image en Python et Skia avec le skill
[cinematic-film](https://github.com/Moh4696/cinematic-skill) (licence MIT, copié dans `.claude/skills/`).

## Projets

| Dossier | Film | Étape |
| --- | --- | --- |
| `films/rif/` | La République du Rif | Version finale, 93 s |
| `films/galois/` | Génies des maths, pilote Galois | Quatre directions à choisir |
| `films/champions/` | L'objet du destin, épisode 1 Messi | Terminé : 76 s, vertical 1080 × 1920 |
| `films/messi-le-doigt-vers-le-ciel/` | Avant la gloire : Messi, « Le doigt vers le ciel » | Terminé : 6 min 43 s, et trois verticales |
| `films/djokovic-le-mur/` | Avant la gloire : Djokovic, « Le mur » | Terminé : 7 min 22 s, et trois verticales |
| `films/ronaldo-la-porte-de-derriere/` | Avant la gloire : Ronaldo, « La porte de derrière » | Script à valider : 79 phrases, environ 8 min 20, et trois verticales |
| `chaine/` | Outils communs de la chaîne : signature, couvertures | |

## Fichiers d'un projet

- `script.json` : narration, image de chaque ligne et sources des faits (`fact_notes`)
- `beats.md` : découpage minuté, à valider avant toute image
- `photos.json` : photos d'archives, avec source et licence
- `scene.py` : la mise en scène (après validation du découpage)
- `voix/` : l'enregistrement de la narration
- `musique/composer.py` : la musique originale, synthétisée et calée sur la voix
- `captions.srt`, `credits.md` : sous-titres pour YouTube et crédits à publier avec le film

## Refaire le film du Rif

Depuis la racine, avec `S=.claude/skills/cinematic-film/scripts` et `P="--project films/rif"` :

```bash
python $S/build_narration.py $P --tail 5 && python $S/align_pauses.py $P
python $S/prep_assets.py $P && python $S/make_map.py $P
python $S/render.py $P --cues && python $S/build_sfx.py $P
python films/rif/musique/composer.py
python $S/mix_soundtrack.py $P --music audio/musique.wav --music-db -6 --sfx-db -5 --duck-ratio 3 \
  --duck-threshold 0.03 --music-level 0.09 --music-eq-dip 4 --out audio/mix_musique.m4a
python $S/render.py $P --size 1920x1080 --out out/final.mp4 --audio audio/mix_musique.m4a
python $S/burn_captions.py $P --video out/final.mp4 --audio audio/mix_musique.m4a --out out/final_captions.mp4
```

`build_narration.py` lit les prises découpées dans `audio/takes/`, à recréer depuis `voix/voix_rif.wav`
(coupes à 14,74 / 31,82 / 55,18 / 83,86 s) puis `split_takes.py`.

## Installation

```bash
apt-get install -y libegl1 libgl1 libgles2 libfontconfig1 espeak-ng ffmpeg
python3 -m venv .venv-film
.venv-film/bin/pip install "skia-python>=87.6" "numpy>=1.24" "pillow>=10" "scipy>=1.10"
.venv-film/bin/python .claude/skills/cinematic-film/scripts/check_setup.py
```
