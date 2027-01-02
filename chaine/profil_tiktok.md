# Profil TikTok

Une chaîne pour tous les sportifs, à tour de rôle. Un sportif = un film complet + trois verticales.

- **Nom** : Avant la gloire
- **Nom d'utilisateur** : avantlagloire.sport (avantlagloire est pris ; sinon : avantlagloire.fr, avant.la.gloire, avantlagloire.tv)
- **Biographie** : L’histoire vraie des légendes du sport, avant la gloire ⚽🎾🏀
- **Photo** : `avatar.jpg` (maillot blanc à étoile, sans équipe ni sport précis)

Ordre des publications : le film complet d'abord, épinglé en haut du profil (les verticales y renvoient), `vertical_1.mp4` le même jour, `vertical_2.mp4` deux jours après, `vertical_3.mp4` encore deux jours après.
À chaque fois : copier la description du dossier `descriptions/` et activer « contenu généré par IA ».

## L'appel final (toutes les vidéos à partir de Djokovic)

- **Film complet** : dernier chapitre « À vous », dit par Paul. Il demande quel sportif, ou quelle sportive, on veut voir dans le prochain film, d'écrire son nom en commentaire, puis de s'abonner. La question et le bouton jaune « Abonnez-vous » restent à l'écran au moins 5 secondes après la voix.
- **Verticales** : toujours la même prise, `voix/appel.wav` : « Abonnez-vous. Et dites-moi en commentaire : quel sportif, ou quelle sportive, pour le prochain film ? » Une seule question par vidéo : rien d'autre à écrire en commentaire.
- **Commentaire à épingler** : la même question, mot pour mot.
- **Mention de l'IA** : seulement dans la description et avec la case « contenu généré par IA ». Jamais à l'écran.

## Couvertures, signature et épinglage

- **Couverture** : 1080 × 1920. Le profil n'en montre que le centre (3:4, 1080 × 1440) : titre et visage y restent. `python chaine/couvertures.py messi` les crée dans `couvertures/`.
- **Signature** : « AVANT LA GLOIRE », discrète, dans l'image. `python chaine/signer.py entree.mp4 sortie.mp4` (ajouter `--max 68` pour un envoi depuis un téléphone).
- **Épingler** : le film complet sur le profil (trois vidéos au plus) et un commentaire par vidéo (textes dans `publication.md` de chaque film).
