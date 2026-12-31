"""Écrit script.json et photos.json à partir de texte.py et de reelles.json (vraies photos : auteur, licence, page)."""
import json, pathlib
from texte import CHAPITRES
HERE = pathlib.Path(__file__).resolve().parent
PHOTOS = HERE / "assets" / "photos"
FIN = {"Le geste": 1.6, "Rosario, 1987": 1.6, "L'enfant trop petit": 1.2, "Barcelone": 1.1, "La blessure bleue et blanche": 1.2, "L'été des larmes": 1.2,
       "Le Qatar": 2.0, "Miami": 1.2, "2026": 1.8, "Aujourd'hui": 1.0}
APRES = {"C'était sa grand-mère.": 0.8, "Mets-le »": 0.8, "Puis trois.": 0.7, "pas encore 11 ans.": 1.3, "47 secondes.": 0.8, "Il est en larmes.": 0.9, "rate son penalty.": 0.9,
         "Il a 29 ans.": 1.2, "il gagne enfin.": 0.9, "Et c'est fini.": 1.0, "s'avance.": 1.0, "murmure-t-il.": 1.0, "s'en souvient plus.": 1.1, "coup franc. But.": 0.8,
         "dernière Coupe du monde.": 1.0, "avec son fils.": 1.4, "rien à donner. »": 1.3, "« Mets-le ».": 1.0, "Une Coupe du monde.": 0.8, "ses yeux.": 1.3}


def main():
    takes, i = [], 0
    for k, (nom, lignes) in enumerate(CHAPITRES, 1):
        out = []
        for j, (texte, dit, vu) in enumerate(lignes):
            i += 1
            l = {"id": i, "text": texte, "spoken": dit or texte, "hero": vu, "typed": ""}
            gap = FIN[nom] if j == len(lignes) - 1 else next((g for a, g in APRES.items() if texte.endswith(a) or a in texte), None)
            if gap:
                l["gap_after"] = gap
            out.append(l)
        takes.append({"take": f"T{k:02d}", "lines": out})
    (HERE / "script.json").write_text(json.dumps({"title": "Le doigt vers le ciel", "takes": takes}, ensure_ascii=False, indent=1))
    ph = [{"id": f.stem, "kind": "photo", "file": f.name, "credit": "Maquette créée avec une IA (Nano Banana 3)", "license": "création", "license_ok": True}
          for f in sorted(PHOTOS.glob("*.jpg"))]
    reel = json.loads((HERE / "reelles.json").read_text()) if (HERE / "reelles.json").exists() else []
    ph += [{"id": r["id"], "kind": "raw", "file": "reelles/" + r["file"], "what": r["what"], "credit": r["credit"], "license": r["license"], "source": r["source"], "license_ok": True} for r in reel]
    (HERE / "photos.json").write_text(json.dumps({"grade": "natural", "photos": ph}, ensure_ascii=False, indent=1))
    print(i, "lignes,", len(ph), "images")


if __name__ == "__main__":
    main()
