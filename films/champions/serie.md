# L'objet du destin

Une star mondiale, un objet, 65 à 75 secondes, en vertical. L'objet ouvre le film ; le nom du champion n'arrive qu'à la fin.
Univers visuel : des maquettes miniatures en papier et en bois, avec des figurines sans visage.

| N° | Sport | Champion | Objet | Fait de départ | Point de vigilance |
| --- | --- | --- | --- | --- | --- |
| 1 | Football | Lionel Messi | Une serviette en papier | Accord écrit le 14 décembre 2000, vendu 762 400 £ (965 000 $) chez Bonhams en 2024 | Coût du traitement et âge du diagnostic (10 ou 11 ans) varient selon les sources : ne pas chiffrer |
| 2 | Tennis | Novak Djokovic | Une piscine vide | Enfant à Belgrade en 1999, il s'entraîne dans une piscine vidée transformée en court | Détail rapporté par la presse d'après Reuters ; Ana Ivanovic décrit la même piscine |
| 3 | Hockey | Jacques Plante | Un masque | 1er novembre 1959 : blessé au visage, il refuse de revenir sans son masque | Pas le premier gardien masqué (Clint Benedict, 1930), mais le premier à le garder |
| 4 | Basket | Giannis Antetokounmpo | Une paire de chaussures pour deux | Il partage les baskets de son frère Thanasis à Athènes | Les récits diffèrent sur le moment de l'échange |
| 5 | Athlétisme | Usain Bolt | Un lacet défait | Pékin 2008 : 9 s 69, record du monde, lacet défait et bras écartés avant la ligne | Record actuel : 9 s 58 (Berlin 2009) |

## Règles de la série

- Aucun visage de vraie personne généré par IA, aucun logo, blason ou équipement de marque, aucun extrait de match.
- Voix : un narrateur, jamais l'imitation d'un sportif ou d'un commentateur.
- Images d'archives seulement si leur licence le permet, et créditées.
- Mention « Maquettes créées avec une IA » dans la description. Case « contenu IA » cochée si une image paraît réelle.
- Chaque phrase de la narration renvoie à une source.

## Sources de l'épisode 1

- Serviette, date, signataires, prix : NBC News, ESPN, Bleacher Report (texte traduit).
- Traitement, clubs argentins, essai de septembre 2000, accord du Barça : Irish Times (« Messi's tall tale »).
- Piqûres du soir : entretien repris par Sportskeeda.
- 672 buts en 778 matchs : FC Barcelone.

## Monter l'épisode quand la voix et les images arrivent

Depuis la racine, avec `S=.claude/skills/cinematic-film/scripts` et `P=films/champions/01-messi` :

0. Création automatique : `python $P/creer_images.py 1 --essais 2`, puis `--choisir 1 a`, puis `creer_images.py 2 3 4 5 6 7 8` ; voix avec `python $P/creer_voix.py --voix IDENTIFIANT`. Les clés restent dans l'environnement, jamais dans le dépôt.
1. Voix découpée en quatre prises dans `$P/audio/takes/` (noms dans `preparer.py`), images dans `$P/assets/photos/image_1` à `image_8`.
2. `python $P/preparer.py && python $S/prep_assets.py --project $P`
3. `python $S/split_takes.py --project $P && python $S/build_narration.py --project $P --tail 3 && python $S/align_pauses.py --project $P`
4. `python $S/render.py --project $P --cues && python $S/build_sfx.py --project $P`, puis la musique et `mix_soundtrack.py`
5. `python $S/render.py --project $P --size 1080x1920 --out out/final.mp4`, puis `burn_captions.py`
