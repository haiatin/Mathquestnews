# Le mur

Film long (7 min 38 s, 1920x1080) et trois vidéos verticales : la vie de Novak Djokovic, du mur de son enfance au 31 décembre 2026. À la dernière phrase, la caméra recule : les 56 scènes sont les briques d'un mur. Puis elle y replonge, et Paul pose la question de la chaîne : quel sportif, ou quelle sportive, pour le prochain film ?

| Fichier | Rôle |
|---|---|
| `texte.py`, `sources.md` | le récit (12 chapitres, 85 phrases), les verticales, et d'où vient chaque fait |
| `voix.py`, `maquettes.py`, `musique/composer.py`, `sons/creer_sons.py` | voix, maquettes, musique et bruitages (clés dans l'environnement, jamais ici) |
| `reelles.py`, `reelles.json`, `assets/photos/reelles/` | les vraies photos : auteur, licence, page d'origine |
| `creer_videos.py`, `preparer_videos.py`, `assets/videos/` | huit maquettes animées, puis leurs images à 30 par seconde |
| `map.json`, `corriger_carte.py` | les trois cartes, et les contours qui passent la ligne des 180° |
| `decor.py`, `scene.py` | le mur de briques et la mise en scène |
| `verifier_titres.py`, `verifier_cadres.py` | aucun texte coupé, aucun bord de panneau visible |
| `retoucher.py` | recalcule quelques secondes du film et les remet en place, sans tout rendre |
| `finir.sh` | sous-titres, son, signature, version HD et version TikTok |
| `son.sh` | toute la bande-son en une commande (`musique/niveaux.py`, `sons/alleger.py`, `sons/placer.py`) |
| `decouper_courts.py`, `son_courts.py`, `creer_courts.py` | les trois verticales : voix, son, image |
| `../../chaine/miniatures.py djokovic` | deux affiches YouTube, avec l'étiquette « FILM COMPLET » |
| `creer_credits.py` | `credits.md`, `publication.md` et les textes à copier dans `descriptions/` |

Ordre : `voix.py`, `preparer.py`, `split_takes`, `build_narration`, `align_pauses`, `make_map`, `corriger_carte.py`, `prep_assets`, `preparer_videos.py`, vérifications, `son.sh`, `rendre.sh`, `burn_captions`, puis `chaine/signer.py` pour la signature et la version TikTok.
