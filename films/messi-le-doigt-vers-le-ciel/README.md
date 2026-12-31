# Le doigt vers le ciel

Film long (6 min 43 s, 1920x1080) et trois vidéos verticales : le trajet de Lionel Messi, de sa grand-mère Celia au 31 décembre 2026.

| Fichier | Rôle |
|---|---|
| `texte.py` | le récit, 10 chapitres et 71 phrases (`script.md` : version à lire) |
| `creer_voix.py`, `creer_images.py`, `musique/composer.py` | voix, maquettes et musique (clés dans l'environnement, jamais ici) |
| `reelles.json`, `assets/photos/reelles/` | les vraies photos : auteur, licence, page d'origine |
| `creer_videos.py`, `preparer_videos.py`, `assets/videos/` | huit maquettes animées, puis leurs images à 30 par seconde |
| `creer_ouverture.py`, `monter_ouverture.py` | l'accroche des douze premières secondes |
| `sons/creer_sons.py`, `sons/placer.py`, `sons/alleger.py` | ambiances et bruitages, posés mot par mot |
| `son.sh` | toute la bande-son en une commande |
| `creer_courts.py` | les trois vidéos verticales : `voix`, `son N`, `planche N`, `image N` |
| `../../chaine/miniatures.py messi` | trois affiches YouTube, avec l'étiquette « FILM COMPLET » |
| `preparer.py` | écrit `script.json` et `photos.json` |
| `decor.py`, `scene.py` | le décor et la mise en scène |
| `verifier_titres.py`, `verifier_cadres.py` | aucun texte coupé, aucun bord de panneau visible |
| `musique/niveaux.py` | assemble la musique et règle son volume |
| `creer_credits.py` | `credits.md`, `publication.md` et les textes à copier dans `descriptions/` (les crédits ne sont pas dans l'image) |

Ordre : voix, `preparer.py`, `split_takes`, `build_narration --lead 0.3 --tail 4.5`, `align_pauses`, `make_map`, `prep_assets`, `monter_ouverture.py`, `preparer_videos.py`, vérifications,
`son.sh`, `rendre.sh`, `burn_captions` (scripts du skill `cinematic-film`).
