"""credits.md à partir de reelles.json, et publication.md (titre, description, chapitres calés sur la voix)."""
import json, pathlib
from texte import CHAPITRES
H = pathlib.Path(__file__).resolve().parent
R = json.loads((H / "reelles.json").read_text())
T = {s["id"]: s["start"] for s in json.loads((H / "audio/timing.json").read_text())["segments"]}
L = {"CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.fr", "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.fr", "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/deed.fr", "CC BY-SA 2.5 es": "https://creativecommons.org/licenses/by-sa/2.5/es/deed.fr",
     "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/deed.fr", "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/deed.fr", "CC BY 3.0 br": "https://creativecommons.org/licenses/by/3.0/br/deed.pt", "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/deed.fr", "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.fr"}
o = ["# Crédits", "", "Les photos viennent de Wikimedia Commons. Elles sont recadrées ou posées sur un tirage, sans autre retouche que la lumière du film. La photo du PSG seul est un détail de celle du trio.", "", "| Photo | Auteur | Licence | Source |", "|---|---|---|---|"]
o += [f"| {r['what']} | {r['court']} | [{r['license']}]({L[r['license']]}) | [Commons]({r['source']}) |" for r in R]
o += ["", "Image du Camp Nou tirée de la vidéo « FC Barcelona - Chelsea FC - Messi misses a penalty », 24 avril 2012, Marc Cluet, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/deed.fr), [Commons](https://commons.wikimedia.org/wiki/File:FC_Barcelona_-_Chelsea_FC_-_Messi_misses_a_penalty.ogv)."]
o += ["", "- Maquettes : images créées avec une IA (Nano Banana 3), huit sont animées avec Gemini Omni Flash. Les figurines n'ont pas de visage.", "- Ambiances et bruitages : ElevenLabs Sound Effects.", "- Voix : Paul K, voix de synthèse ElevenLabs. Musique : ElevenLabs Music.", "- Carte : Natural Earth, domaine public (paquet world-atlas).", "- Polices : Bebas Neue (SIL OFL 1.1), Homemade Apple (Apache 2.0).",
      "- La lettre manuscrite est une reconstitution : seule la phrase citée est vraie.", ""]
(H / "credits.md").write_text("\n".join(o))
ch, i = [], 1
for n, l in CHAPITRES:
    t = 0 if i == 1 else T[i] - .5; ch.append(f"{int(t // 60)}:{int(t % 60):02d} {n}"); i += len(l)
lic = []
for r in R:
    s = f"{r['court']} ({r['license']})"
    if s not in lic: lic.append(s)
(H / "publication.md").write_text(f"""# Publication

## Le film

**Titre** : À qui parle Messi quand il montre le ciel ?

**Titres à tester** : Deux mots de sa grand-mère ont tout changé · Pourquoi Messi montre toujours le ciel · 4 finales perdues, puis il lève les yeux au ciel

**Miniatures à tester** : `miniature_b.jpg` (« À qui parle-t-il ? », pose la question), `miniature.jpg` (« Ce geste est pour mamie »), `miniature_c.jpg` (« 2 mots ont tout changé »).

**Description**

Un seul penalty. Messi lève les yeux au ciel et murmure quelque chose. À qui parle-t-il ? La réponse commence à Rosario, avec sa grand-mère Celia et deux mots dits à un entraîneur. De Barcelone à Paris, du Qatar à Miami, jusqu'aux adieux à l'Argentine en 2026 : voici tout son trajet.

{chr(10).join(ch)}

Photos (Wikimedia Commons) : {' · '.join(lic)}. Photos recadrées.
Image du Camp Nou : vidéo de Marc Cluet (CC BY 3.0). Liens et licences : voir credits.md.
Maquettes, voix, musique et bruitages créés avec une IA. Carte : Natural Earth.

#Messi #Argentine #Football

**Commentaire à épingler** : Qui a cru en vous avant tout le monde ? Écrivez son prénom ici.

## Les trois vidéos verticales

| Fichier | Titre | Texte |
|---|---|---|
| `vertical_1.mp4` (38 s) | À qui parle Messi avant le penalty ? | Regardez ses yeux au prochain but. #Messi #Argentine #Shorts |
| `vertical_2.mp4` (51 s) | Deux mots de sa grand-mère ont tout changé | « Mets-le. » Tout part de là. #Messi #Football #Shorts |
| `vertical_3.mp4` (50 s) | 4 finales perdues. Il a tout arrêté. | Puis il est revenu. #Messi #CoupeDuMonde #Shorts |

Dans la description de chacune, garder : « Photos : {' · '.join(x for x in lic if any(q in x for q in ("Venediktov", "Berlin", "Agência", "Borges")))}. Maquettes, voix et musique créées avec une IA. »

## Ordre conseillé

1. Mettre en ligne le film, avec les sous-titres `captions.srt`.
2. Le même jour, publier `vertical_1.mp4` et choisir le film comme « vidéo associée ».
3. Publier `vertical_2.mp4` deux jours après, puis `vertical_3.mp4` encore deux jours après.
4. Regarder la courbe de rétention après une semaine : si beaucoup de gens partent avant 0:30, changer d'abord le titre et la miniature.

**À chaque mise en ligne** : cocher « contenu modifié ou généré par IA » et garder la ligne « Photos » dans la description.
""")
print(len(R), "photos,", len(ch), "chapitres")
