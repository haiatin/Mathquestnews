"""Écrit script.json à partir de texte.py, avec les silences ; choisit les maquettes gardées (essais -> assets/photos)."""
import json, pathlib
from PIL import Image
from texte import CHAPITRES
HERE = pathlib.Path(__file__).resolve().parent; PHOTOS = HERE / "assets/photos"
FIN = {"La bombe d'hier": 1.8, "La montagne": 1.3, "La coupe": 1.5, "78 jours": 1.8, "Dix marks": 1.4, "Le champion qui s'écroule": 1.4, "Le dernier appel": 1.6, "Seul contre le stade": 1.3, "La terre de Paris": 1.6, "2026": 1.4, "Le mur": 2.7, "À vous": 1.0}
APRES = {"cette nuit.": .8, "aucun autre homme.": .7, "accroché au grillage.": .7, "pas ma mère. »": .8, "Il a 6 ans.": .9, "champion de Wimbledon. »": .8, "un avion passe.": 1.1, "choisit le court.": .7, "continue quand même.": 1.0, "Il a 12 ans.": .9, "10 marks.": .8,
         "tout ce qu'on a. »": 1.1, "6 défaites.": .7, "Roland-Garros.": .6, "l'attend.": 1.0, "pour le lui dire.": 1.4, "deuxième mère. »": 1.0, "Puis la deuxième.": .9, "j'entends Novak. »": .7, "il craque.": .8, "L'or olympique.": .7, "Il pleure.": 1.1,
         "le disent fini.": .8, "Il a 39 ans.": .7, "du mur ?": .8, "Criblé de trous.": .8, "ne rate jamais.": .7, "il tape la balle.": 1.6, "tout renvoyé.": .8, "votre camp.": .6, "prochain film ?": .7}
GARDE = {"bombe": "bombe_b", "entree": "bombe_c", "sac": "sac_b", "grillage": "grillage_b", "coupe_or": "coupe_b", "deux": "deux_b"}      # les autres : essai a


def main():
    takes, i = [], 0
    for k, (nom, L) in enumerate(CHAPITRES, 1):
        out = []
        for j, (t, dit, vu) in enumerate(L):
            i += 1; l = {"id": i, "text": t, "spoken": dit or t, "hero": vu, "typed": ""}
            g = FIN[nom] if j == len(L) - 1 else next((g for a, g in APRES.items() if t.endswith(a)), None)
            out.append(l | ({"gap_after": g} if g else {}))
        takes.append({"take": f"T{k:02d}", "lines": out})
    (HERE / "script.json").write_text(json.dumps({"title": "Le mur", "takes": takes}, ensure_ascii=False, indent=1))
    E = PHOTOS / "essais"; n = 0
    for nom, src in ({f.stem[:-2]: f.stem for f in E.glob("*_a.png")} | GARDE).items():
        f = PHOTOS / f"{nom}.jpg"; n += 1
        if not f.exists() or f.stat().st_mtime < (E / f"{src}.png").stat().st_mtime: Image.open(E / f"{src}.png").save(f, quality=95)
    ph = [{"id": f.stem, "kind": "photo", "file": f.name, "credit": "Maquette créée avec une IA (Nano Banana 3)", "license": "création", "license_ok": True} for f in sorted(PHOTOS.glob("*.jpg"))]
    ph += [{"id": r["id"], "kind": "raw", "file": "reelles/" + r["file"], "what": r["what"], "credit": r["credit"], "license": r["license"], "source": r["source"], "license_ok": True} for r in json.loads((HERE / "reelles.json").read_text())]
    (HERE / "photos.json").write_text(json.dumps({"grade": "natural", "photos": ph}, ensure_ascii=False, indent=1))
    print(i, "lignes,", n, "maquettes,", len(ph), "images")


if __name__ == "__main__":
    main()
