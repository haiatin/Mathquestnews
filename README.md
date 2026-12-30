# Films documentaires en code

Films narrés, dessinés image par image en Python et Skia avec le skill
[cinematic-film](https://github.com/Moh4696/cinematic-skill) (licence MIT, copié dans `.claude/skills/`).

## Projets

| Dossier | Film | Étape |
| --- | --- | --- |
| `films/rif/` | La République du Rif | Style et brouillon à valider |

## Fichiers d'un projet

- `script.json` : narration, image de chaque ligne et sources des faits (`fact_notes`)
- `beats.md` : découpage minuté, à valider avant toute image
- `photos.json` : photos d'archives, avec source et licence
- `scene.py` : la mise en scène (après validation du découpage)

## Installation

```bash
apt-get install -y libegl1 libgl1 libgles2 libfontconfig1 espeak-ng ffmpeg
python3 -m venv .venv-film
.venv-film/bin/pip install "skia-python>=87.6" "numpy>=1.24" "pillow>=10" "scipy>=1.10"
.venv-film/bin/python .claude/skills/cinematic-film/scripts/check_setup.py
```
