# La porte de derrière

Film long (7 min 31 s, 1920x1080) et trois vidéos verticales : la vie de Cristiano Ronaldo, de la porte d'un restaurant de Lisbonne au 31 décembre 2026. Chaque scène est derrière une double porte d'une même façade. À la fin, la caméra recule et toutes les portes se ferment, sauf une, petite et jaune. Elle s'ouvre sur la question de la chaîne : quel sportif, ou quelle sportive, pour le prochain film ?

| Fichier | Rôle |
|---|---|
| `texte.py`, `sources.md` | le récit (12 chapitres, 80 phrases), les verticales, et d'où vient chaque fait |
| `voix.py`, `maquettes.py`, `musique/composer.py`, `sons/creer_sons.py` | voix, maquettes, musique et bruitages (clés dans l'environnement, jamais ici) |
| `reelles.json`, `assets/photos/reelles/` | les vraies photos (Flickr, à télécharger à la main) : auteur, licence, page d'origine |
| `creer_videos.py`, `preparer_videos.py`, `assets/videos/` | huit maquettes animées, puis leurs images à 30 par seconde |
| `caler.py` | cale chaque mot sur la voix (rapide, même sur les longues phrases) |
| `decor.py`, `scene.py` | la façade, les portes et la mise en scène |
| `apercu.py` | une planche d'images du film, aux instants demandés |
| `verifier_titres.py`, `verifier_cadres.py` | aucun texte coupé, aucun bord de panneau visible |
| `retoucher.py` | recalcule quelques secondes du film et les remet en place, sans tout rendre |
| `son.sh` | toute la bande-son en une commande (`musique/niveaux.py`, `sons/alleger.py`, `sons/placer.py`) |
| `rendre.sh`, `finir.sh` | l'image, puis sous-titres, son, signature, version HD et version TikTok |
| `decouper_courts.py`, `son_courts.py`, `creer_courts.py` | les trois verticales : voix, son, image |
| `../../chaine/miniatures.py ronaldo`, `../../chaine/couvertures.py ronaldo` | affiches YouTube et couvertures TikTok |
| `creer_credits.py` | `credits.md`, `publication.md` et les textes à copier dans `descriptions/` |

Ordre : `voix.py`, `preparer.py`, `split_takes`, `build_narration`, `caler.py`, `make_map`, `prep_assets`, `preparer_videos.py`, vérifications, `son.sh`, `rendre.sh`, `finir.sh`.

Si le 1000e but arrive avant la mise en ligne : la phrase 74 est à refaire (le texte de remplacement est dans `texte.py`).
