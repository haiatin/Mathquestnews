# Chaîne YouTube

| Champ | Valeur |
|---|---|
| Nom | Avant la gloire |
| Identifiant | @avantlagloire ; s'il est pris : @avantlagloire.sport, @avantlagloiresport, @avantlagloire.tv (le même que sur TikTok si possible) |
| Description | `youtube/description.txt` |
| Photo de profil | `avatar.jpg` (la même que sur TikTok) |
| Bannière | `youtube/banniere.jpg` (2560 × 1440, titre dans la zone vue sur téléphone) |
| Filigrane | `youtube/filigrane.png`, affiché pendant toute la vidéo : c'est un bouton d'abonnement |
| Mots clés de la chaîne | `youtube/mots_cles.txt` |
| Audience | « Non, cette chaîne n'est pas conçue pour les enfants » : les figurines ressemblent à des jouets, mais les films parlent de guerre et de deuil |

Titres, descriptions et commentaires de chaque vidéo : `films/<film>/youtube.txt` (`python chaine/textes_youtube.py`).

Les images se refont avec `python chaine/creer_youtube.py`.

**Pour chaque film** : version HD, titre et miniatures de `publication.md`, description `descriptions/film.txt`, sous-titres `captions.srt` en français, catégorie Sport, playlist « Films complets ».
**Pour chaque verticale** (YouTube en fait un Short) : `descriptions/vertical_N.txt`, et le film complet en « vidéo associée ».
