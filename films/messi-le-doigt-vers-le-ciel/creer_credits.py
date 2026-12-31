"""credits.md à partir de reelles.json, et publication.md (titre, description, chapitres calés sur la voix)."""
import json, pathlib
from texte import CHAPITRES
H = pathlib.Path(__file__).resolve().parent
R = json.loads((H / "reelles.json").read_text())
T = {s["id"]: s["start"] for s in json.loads((H / "audio/timing.json").read_text())["segments"]}
L = {"CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.fr", "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.fr", "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/deed.fr", "CC BY-SA 2.5 es": "https://creativecommons.org/licenses/by-sa/2.5/es/deed.fr",
     "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/deed.fr", "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/deed.fr", "CC BY 3.0 br": "https://creativecommons.org/licenses/by/3.0/br/deed.pt", "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/deed.fr", "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.fr"}
o = ["# Crédits", "", "Les photos viennent de Wikimedia Commons. Elles sont recadrées ou posées sur un tirage, sans autre retouche que la lumière du film.", "", "| Photo | Auteur | Licence | Source |", "|---|---|---|---|"]
o += [f"| {r['what']} | {r['court']} | [{r['license']}]({L[r['license']]}) | [Commons]({r['source']}) |" for r in R]
o += ["", "Vidéo : « FC Barcelona - Chelsea FC - Messi misses a penalty », 24 avril 2012, Marc Cluet, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/deed.fr), [Commons](https://commons.wikimedia.org/wiki/File:FC_Barcelona_-_Chelsea_FC_-_Messi_misses_a_penalty.ogv). Extrait raccourci, sans le son."]
o += ["", "- Maquettes : images créées avec une IA (Nano Banana 3). Les figurines n'ont pas de visage.", "- Voix : Paul K, voix de synthèse ElevenLabs. Musique : ElevenLabs Music.", "- Carte : Natural Earth, domaine public (paquet world-atlas).", "- Polices : Bebas Neue (SIL OFL 1.1), Homemade Apple (Apache 2.0).",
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

**Titre** : Pourquoi Messi montre toujours le ciel

**Autres titres** : Messi : sans sa grand-mère, rien n'aurait commencé · Le doigt vers le ciel : toute l'histoire de Messi

**Description**

Après presque chaque but, Lionel Messi lève les yeux et montre le ciel. Ce geste est pour Celia, sa grand-mère, celle qui l'a poussé sur son premier terrain. De Rosario à Barcelone, de Paris au Qatar, puis Miami et les adieux à l'Argentine en 2026 : voici tout son trajet.

{chr(10).join(ch)}

Photos (Wikimedia Commons) : {' · '.join(lic)}. Photos recadrées.
Vidéo (Wikimedia Commons) : Marc Cluet (CC BY 3.0), extrait. Liens et licences : voir credits.md.
Maquettes, voix et musique créées avec une IA. Carte : Natural Earth.

#Messi #Argentine #Football

**À la mise en ligne** : cocher « contenu modifié ou généré par IA », garder la ligne « Photos » dans la description, ajouter le fichier captions.srt.
""")
print(len(R), "photos,", len(ch), "chapitres")
