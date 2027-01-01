"""credits.md, publication.md et descriptions/ (textes à copier, avec auteur, licence et page de chaque photo) à partir de reelles.json."""
import json, pathlib
from texte import CHAPITRES
H = pathlib.Path(__file__).resolve().parent; R = {r["id"]: r for r in json.loads((H / "reelles.json").read_text())}
FILM_PHOTOS = ["face26", "euro04", "celtic08", "united09", "madrid09", "ballonor", "ligue18", "aeroport", "nassr23", "seul26", "banc26"]      # dans l'ordre du film ; les autres ne servent pas
T = {s["id"]: s["start"] for s in json.loads((H / "audio/timing.json").read_text())["segments"]}
AUTEUR = lambda r: r["credit"].replace(" from UK", ""); IA = "Maquettes, voix, musique et bruitages créés avec une IA."
ABO = """👉 Abonnez-vous : un sportif, une histoire vraie, avant la gloire.
💬 Quel sportif pour le prochain film ?"""


def credits_photos(ids):
    if not ids: return "Toutes les images sont des maquettes."
    r = [R[i] for i in ids]
    return "PHOTOS (Wikimedia Commons, recadrées)\n" + "\n".join(f"{AUTEUR(x)}, {x['license']} : {x['source']}" for x in r) + "\n\nLICENCES\n" + "\n".join(sorted({f"{x['license']} : {x['license_url'].rstrip('/')}/" for x in r}))


ch, i = [], 1
for n, l in CHAPITRES:
    t = 0 if i == 1 else T[i] - .5; ch.append(f"{int(t // 60)}:{int(t % 60):02d} {n}"); i += len(l)
FILM = f"""Lisbonne, la nuit. Derrière un McDonald's, des enfants frappent à une porte. Ils ont faim. Le plus timide a 12 ans, et il s'appelle Cristiano Ronaldo. Plus tard, le monde entier va le connaître. Mais il n'a jamais oublié cette porte, ni les femmes qui l'ont ouverte. Un jour, il en retrouve une.

{ABO}

{chr(10).join(ch)}

{IA} Carte : Natural Earth.

{credits_photos(FILM_PHOTOS)}

#CristianoRonaldo #CR7 #Football #AvantLaGloire
"""
COURTS = {1: ("Il attendait derrière un McDonald's pour manger", "Il avait 12 ans, il avait faim, et une femme ouvrait la porte. Toute l'histoire est dans le film complet, sur la chaîne.", ["face26"], "#CristianoRonaldo #CR7 #AvantLaGloire"),
          2: ("Son père n'a jamais vu ce qu'il est devenu", "Quinze ans plus tard, on lui montre une vidéo qu'il n'avait jamais vue. Le film complet est sur la chaîne.", ["ballonor"], "#CristianoRonaldo #CR7 #AvantLaGloire"),
          3: ("Le papillon qui s'est posé sur ses larmes", "Finale de l'Euro 2016 : il sort sur une civière, et il gagne quand même. Le film complet est sur la chaîne.", ["euro16"], "#CristianoRonaldo #Euro2016 #AvantLaGloire")}
D = H / "descriptions"; D.mkdir(exist_ok=True); (D / "film.txt").write_text(FILM)
nom = lambda x: x["source"].split("File:")[1].rsplit(".", 1)[0].replace("_", " ").replace("%22", '"')
TT = f"""Il avait 12 ans et il avait faim. Derrière un McDonald's de Lisbonne, des femmes ouvraient la porte. Il ne les a jamais oubliées. ⚽

{ABO}

#CristianoRonaldo #CR7 #Football #AvantLaGloire

Images, voix et musique créées avec une IA.
PHOTOS recadrées, sur commons.wikimedia.org (nom du fichier) :
{chr(10).join(f"{AUTEUR(R[i])}, {R[i]['license']} : {nom(R[i])}" for i in FILM_PHOTOS)}
Licences : creativecommons.org/licenses/by/2.0, /by-sa/2.0, /by-sa/4.0
"""
(D / "film_tiktok.txt").write_text(TT)
for n, (_, texte, ids, tags) in COURTS.items(): (D / f"vertical_{n}.txt").write_text(f"{texte}\n\n{ABO}\n\n{IA}\n\n{credits_photos(ids)}\n\n{tags}\n")
(H / "credits.md").write_text("\n".join(["# Crédits", "", "Les photos viennent de Wikimedia Commons. Elles sont recadrées ou posées sur un tirage, sans autre retouche que la lumière du film.", "", "| Photo | Auteur | Licence | Source |", "|---|---|---|---|",
    *[f"| {R[i]['what']} | {AUTEUR(R[i])} | [{R[i]['license']}]({R[i]['license_url']}) | [Commons]({R[i]['source']}) |" for i in FILM_PHOTOS], "",
    "- Maquettes : images créées avec une IA (Nano Banana 3), huit sont animées avec Gemini Omni Flash. Les figurines n'ont pas de visage.", "- Ambiances et bruitages : ElevenLabs Sound Effects. Musique : ElevenLabs Music.", "- Voix : Paul K, voix de synthèse ElevenLabs.",
    "- Cartes : Natural Earth, domaine public (paquet world-atlas).", "- Polices : Bebas Neue (SIL OFL 1.1), Homemade Apple (Apache 2.0).", "- Les faits et les citations : `sources.md`.", ""]))
(H / "publication.md").write_text(f"""# Publication

Les crédits des photos ne sont pas dans l'image : ils doivent être **en entier** dans chaque description, sur chaque site. Les textes à copier sont dans `descriptions/`.

## Le film

**Titre** : La porte de derrière : l'histoire de Cristiano Ronaldo

**Titres à tester** : Il avait faim. Elle a ouvert la porte. · Ronaldo n'a jamais oublié cette porte · Avant CR7, il y avait une porte

**Miniatures YouTube à tester** : `miniature.jpg` (« Il avait faim »), `miniature_b.jpg` (« Un papillon sur ses larmes ») ; elles se refont avec `python chaine/miniatures.py ronaldo`

**Description** : `descriptions/film.txt` ({len(FILM)} caractères) ; pour TikTok : `descriptions/film_tiktok.txt` ({len(TT.encode("utf-16-le")) // 2} caractères)

**Commentaires à épingler**, juste après chaque publication :

- Film : Et vous, qui vous a ouvert la porte ? Écrivez son prénom ici ❤️
- Verticale 1 : Vous auriez ouvert la porte, vous ? 👇 Le film complet est épinglé sur le profil.
- Verticale 2 : Qui est fier de vous ? Écrivez son prénom ici ❤️
- Verticale 3 : À qui avez-vous déjà dit « tu vas y arriver » ? 👇

## Les trois vidéos verticales

| Fichier | Titre | Description |
|---|---|---|
{chr(10).join(f"| `vertical_{n}.mp4` | {c[0]} | `descriptions/vertical_{n}.txt` |" for n, c in COURTS.items())}

## Ordre conseillé

1. Publier le film, puis l'épingler sur le profil.
2. Le même jour ou le lendemain, publier `vertical_1.mp4`.
3. Publier `vertical_2.mp4` deux jours après, puis `vertical_3.mp4` encore deux jours après.

**Avant de publier** : vérifier le nombre de buts. Le film dit 992 à la fin de 2026 et « il en veut mille ». Si le 1000e but arrive avant la mise en ligne, la phrase 76 est à refaire (voix, puis `retoucher.py`).

**À chaque mise en ligne** : cocher « contenu généré par IA » et copier la description en entier.
""")
print("film :", len(FILM), "caractères ; TikTok :", len(TT.encode("utf-16-le")) // 2, ";", *ch, sep="\n")
