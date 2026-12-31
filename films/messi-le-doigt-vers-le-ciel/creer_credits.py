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


# les descriptions à copier : auteur, licence et page d'origine de chaque photo (le titre est dans l'adresse), liens des licences, « recadrées »
UTILES = {r["id"]: r for r in R}; CAMP = "Marc Cluet, CC BY 3.0 : https://commons.wikimedia.org/wiki/File:FC_Barcelona_-_Chelsea_FC_-_Messi_misses_a_penalty.ogv"


def credits_photos(ids, camp=False):
    vus, L2, lics = set(), [], set()
    for i in ids:
        r = UTILES[i]
        if r["source"] in vus: continue
        vus.add(r["source"]); L2.append(f"{r['court']}, {r['license']} : {r['source']}"); lics.add(r["license"])
    if camp: L2.append(CAMP + " (image tirée de la vidéo)"); lics.add("CC BY 3.0")
    return "PHOTOS (Wikimedia Commons, recadrées)\n" + "\n".join(L2) + "\n\nLICENCES\n" + "\n".join(f"{x} : {L[x].rsplit('/', 1)[0]}/" for x in sorted(lics))


ABO = """👉 Abonnez-vous : un sportif, une histoire vraie, avant la gloire.
Prochain film : un champion de tennis qui a grandi sous les bombes. 🎾
💬 Et vous, qui a cru en vous avant tout le monde ?"""
IA = "Maquettes, voix, musique et bruitages créés avec une IA."
FILM = f"""Un seul penalty. Messi lève les yeux au ciel et murmure quelque chose. À qui parle-t-il ? La réponse commence à Rosario, avec sa grand-mère Celia et deux mots dits à un entraîneur. De Barcelone à Paris, du Qatar à Miami, jusqu'aux adieux à l'Argentine en 2026 : voici tout son trajet.

{ABO}

{chr(10).join(ch)}

{IA} Carte : Natural Earth.
Affiche : photo de Kirill Venediktov (soccer.ru), CC BY-SA 3.0, recadrée, titre ajouté, même licence.

{credits_photos([r["id"] for r in R], True)}

#Messi #Argentine #Football #AvantLaGloire
"""
COURTS = {1: ("À qui parle Messi avant le penalty ?", "Regardez bien ses yeux au prochain but. Toute l'histoire est dans le film complet, sur la chaîne.", ["geste", "egypte", "portrait"], "#Messi #Argentine #AvantLaGloire"),
          2: ("Deux mots de sa grand-mère ont tout changé", "« Mets-le. » Tout part de là. Toute l'histoire est dans le film complet, sur la chaîne.", ["portrait", "egypte", "geste"], "#Messi #Football #AvantLaGloire"),
          3: ("4 finales perdues. Il a tout arrêté.", "Puis il est revenu. Toute l'histoire est dans le film complet, sur la chaîne.", ["larmes", "finale14", "retour"], "#Messi #CoupeDuMonde #AvantLaGloire")}
D = H / "descriptions"; D.mkdir(exist_ok=True); (D / "film.txt").write_text(FILM)
# TikTok peut limiter la description à 2200 caractères : même crédits, regroupés par auteur, avec le nom exact du fichier d'origine
G, vus = {}, set()
for r in R:
    if r["source"] in vus: continue
    vus.add(r["source"]); G.setdefault((r["court"], r["license"]), []).append(r["titre"].rsplit(".", 1)[0])
G[("Marc Cluet", "CC BY 3.0")] = ["FC Barcelona - Chelsea FC - Messi misses a penalty (vidéo)"]
TT = f"""Messi lève les yeux au ciel. À qui parle-t-il ? Tout commence avec sa grand-mère Celia. ⚽

{ABO}

#Messi #Argentine #Football #AvantLaGloire

Images, voix et musique créées avec une IA.
PHOTOS recadrées, sur commons.wikimedia.org (nom du fichier) :
{chr(10).join(f"{x}, {y} : {' / '.join(f)}" for (x, y), f in G.items())}
Licences : creativecommons.org/licenses/by/2.0, /by/3.0, /by/3.0/br, /by-sa/2.0, /by-sa/2.5/es, /by-sa/3.0, /by-sa/4.0
"""
(D / "film_tiktok.txt").write_text(TT); print("description TikTok :", len(TT.encode("utf-16-le")) // 2, "caractères")
for n, (titre, texte, ids, tags) in COURTS.items(): (D / f"vertical_{n}.txt").write_text(f"{texte}\n\n{ABO}\n\n{IA}\n\n{credits_photos(ids)}\n\n{tags}\n")
(H / "publication.md").write_text(f"""# Publication

Les crédits des photos ne sont pas dans l'image : ils doivent donc être **en entier** dans chaque description, sur chaque site. Les textes à copier sont dans `descriptions/`.

## Le film

**Titre** : À qui parle Messi quand il montre le ciel ?

**Titres à tester** : Deux mots de sa grand-mère ont tout changé · Pourquoi Messi montre toujours le ciel · 4 finales perdues, puis il lève les yeux au ciel

**Miniatures à tester** : `miniature.jpg` (« À qui parle-t-il dans le ciel ? », vraie photo, à utiliser d'abord), `miniature_b.jpg` (« Ce geste est pour mamie »), `miniature_c.jpg` (« 2 mots ont tout changé »). Elles se refont avec `python chaine/miniatures.py messi`. Le crédit de la photo de l'affiche est dans la description.

**Description** : `descriptions/film.txt` ({len(FILM)} caractères, limite YouTube 5000) ; si TikTok la refuse : `descriptions/film_tiktok.txt`

**Commentaires à épingler**, juste après chaque publication :

- Film : Qui a cru en vous avant tout le monde ? Écrivez son prénom ici 👇
- Verticale 1 : « Mamie » : vous l'entendez, vous aussi ? 👀 Le film complet est épinglé sur le profil.
- Verticale 2 : Une seule personne a cru en lui : Celia. Et vous, c'était qui ? ❤️
- Verticale 3 : Après 4 finales perdues, vous auriez arrêté ? Oui ou non 👇

## Les trois vidéos verticales

| Fichier | Titre | Description |
|---|---|---|
{chr(10).join(f"| `vertical_{n}.mp4` | {c[0]} | `descriptions/vertical_{n}.txt` |" for n, c in COURTS.items())}

## Ordre conseillé

1. Mettre en ligne le film, avec les sous-titres `captions.srt`.
2. Le même jour, publier `vertical_1.mp4` et choisir le film comme « vidéo associée ».
3. Publier `vertical_2.mp4` deux jours après, puis `vertical_3.mp4` encore deux jours après.
4. Regarder la courbe de rétention après une semaine : si beaucoup de gens partent avant 0:30, changer d'abord le titre et la miniature.

**À chaque mise en ligne** : cocher « contenu modifié ou généré par IA » et copier la description en entier.
""")
print("description du film :", len(FILM), "caractères")
print(len(R), "photos,", len(ch), "chapitres")
