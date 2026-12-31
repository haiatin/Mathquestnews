# Le doigt vers le ciel

Film long (6 min 29 s, 1920x1080) : le trajet de Lionel Messi, de sa grand-mère Celia au 31 décembre 2026.

| Fichier | Rôle |
|---|---|
| `texte.py` | le récit, 10 chapitres et 71 phrases (`script.md` : version à lire) |
| `creer_voix.py`, `creer_images.py`, `musique/composer.py` | voix, maquettes et musique (clés dans l'environnement, jamais ici) |
| `reelles.json`, `assets/photos/reelles/` | les vraies photos : auteur, licence, page d'origine |
| `preparer.py` | écrit `script.json` et `photos.json` |
| `decor.py`, `scene.py` | le décor et la mise en scène |
| `verifier_titres.py`, `verifier_cadres.py` | aucun texte coupé, aucun bord de panneau visible |
| `musique/niveaux.py` | assemble la musique et règle son volume |
| `creer_credits.py` | `credits.md` et `publication.md` |

Ordre : voix, `preparer.py`, `split_takes`, `build_narration --lead 0.3 --tail 4.5`, `align_pauses`, `make_map`, `prep_assets`, vérifications,
`render --cues`, `build_sfx`, `niveaux.py`, `mix_soundtrack`, `render`, `burn_captions` (scripts du skill `cinematic-film`).
