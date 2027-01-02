"""Écrit script.json à partir de texte.py, avec les silences, et photos.json (maquettes et vraies photos)."""
import json, pathlib
from texte import CHAPITRES, dit
HERE = pathlib.Path(__file__).resolve().parent; PHOTOS = HERE / "assets/photos"
FIN = {"La porte": 2.5, "L'île": 1.45, "Les lunettes noires": 1.5, "Ce qui reste": 1.6, "Le cœur": 2.1, "La chaise vide": 1.6, "Tout gagner": 1.5, "Le papillon": 1.5, "La vidéo": 1.3, "On le dit fini": 1.4, "L'aéroport": 1.7, "À vous": 2.6}
APRES = {"s'appelle Cristiano Ronaldo.": .75, "devant une porte.": .6, "jamais oubliées.": .7, "Une seule chambre.": .7, "Tout seul.": 1.0, "ses sœurs.": .6, "Seul.": .7, "lunettes de soleil.": .9, "dans l'avion.": 1.0, "quatre mois.": .6, "si petit. »": .9, "pas d'argent.": .7,
         "hamburgers ? »": 1.5, "vendu.": .9, "plus timide.": .8, "trop vite.": .8, "plus jamais.": .7, "Plusieurs fois.": .8, "3 à 1.": .7, "l'achète.": .7, "Il est fier.": .8, "tout son pays.": 1.0, "lui parler.": 1.2, "il buvait.": 1.3, "je pars. »": .8,
         "presque tout.": .6, "23 ans.": .7, "le voir arriver.": .7, "Ligues des champions.": .8, "ne peut pas.": .8, "partout.": .6, "sur son visage.": 1.4, "une civière.": .8, "de la victoire.": .8, "son histoire.": 1.4, "vieille vidéo.": .7, "fier de son fils.": 1.0, "fond en larmes.": 1.2, "inviter à dîner. »": .9,
         "tout le temps. »": 1.3, "le disent fini.": .9, "arriver à 1000. »": .7, "Coupes du monde.": .9, "additionnel.": .9, "il s'excuse.": .7, "reste une porte.": .8, "regarde ! »": .7, "du McDonald's.": .8, "on l'éloigne.": .8, "c'est elle.": 1.3, "même pas.": 1.1, "dans ses bras.": 1.9, "tu fais ? »": 1.1, "Il en veut 1000.": .8, "son 1000e but.": .9, "celui qui marque.": .9, "ouvrent la porte.": 1.1, "qui la choisissez.": .6, "prochain film ?": .7}


def main():
    takes, i = [], 0
    for k, (nom, L) in enumerate(CHAPITRES, 1):
        out = []
        for j, (t, vu) in enumerate(L):
            i += 1; l = {"id": i, "text": t, "spoken": dit(t), "hero": vu, "typed": ""}
            g = FIN[nom] if j == len(L) - 1 else next((g for a, g in APRES.items() if t.endswith(a)), None)
            out.append(l | ({"gap_after": g} if g else {}))
        takes.append({"take": f"T{k:02d}", "lines": out})
    (HERE / "script.json").write_text(json.dumps({"title": "La porte de derrière", "takes": takes}, ensure_ascii=False, indent=1))
    ph = [{"id": f.stem, "kind": "photo", "file": f.name, "credit": "Maquette créée avec une IA (Nano Banana 3)", "license": "création", "license_ok": True} for f in sorted(PHOTOS.glob("*.jpg"))]
    r = HERE / "reelles.json"
    ph += [{"id": r["id"], "kind": "raw", "file": "reelles/" + r["file"], "what": r["what"], "credit": r["credit"], "license": r["license"], "source": r["source"], "license_ok": True} for r in (json.loads(r.read_text()) if r.exists() else [])]
    (HERE / "photos.json").write_text(json.dumps({"grade": "natural", "photos": ph}, ensure_ascii=False, indent=1)); print(i, "lignes,", len(ph), "images")


if __name__ == "__main__":
    main()
