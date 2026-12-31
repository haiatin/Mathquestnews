#!/usr/bin/env python3
"""Prépare script.json et photos.json, et dessine une image d'attente pour chaque maquette pas encore reçue.

Les vraies images vont dans assets/photos/ sous les noms image_1 à image_9 (png, jpg ou webp).
"""
import json
import pathlib
import re

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
PHOTOS = HERE / "assets" / "photos"
WHAT = ["La serviette sous la lumière", "Le terrain de Rosario", "La toise sur la porte", "La table de nuit",
        "La traversée de l'océan", "Les bureaux", "La signature au café", "Le stade de papier", "L'essai à Barcelone"]
HERO = ["M1 : la serviette, et le prix qui monte", "la serviette de près, le stylo court", "le titre de la série sur la serviette",
        "M2 : le terrain, ROSARIO", "M3 : la toise qui s'arrête", "M3 puis M4 : la table de nuit", "M4 : tampon TROP CHER",
        "M5 : l'avion, 13 ANS", "M2 de près, puis M6 : les bureaux", "M6 : tampon EN ATTENTE", "M7 : 14 DÉCEMBRE 2000",
        "la serviette s'écrit, le nom reste caché", "trois paraphes", "M8 : le stade, compteur 672", "M8 : LIONEL MESSI",
        "recul sur les douze panneaux"]
GAPS = {3: 0.9, 7: 0.9, 13: 1.0, 15: 4.55}         # silences voulus ; après le nom, les vraies photos
REELLES = [("R2005", "messi_2005.jpg", "Contre Málaga, 26 octobre 2005", "Josep Tomàs", "CC BY-SA 4.0", "Leo_messi_barce_2005.jpg"),
           ("R2011", "messi_2011.jpg", "Coupe du monde des clubs, 18 décembre 2011", "Christopher Johnson", "CC BY-SA 2.0",
            "Lionel_Messi_Player_of_the_Year_3,_2011.jpg"),
           ("R2015", "messi_2015.jpg", "Contre l'AS Rome, 5 août 2015", "Justine Magny", "CC BY-SA 2.0", "Messi_v_AS_Roma_2015.jpg")]
TAKES = ["T01_accroche", "T02_enfant", "T03_attente", "T04_revelation"]


def script():
    text = (HERE / "texte_elevenlabs.txt").read_text().strip()
    fix = {"Septembre deux mille.": "Septembre 2000.", "quatorze décembre": "14 décembre", "Six cent soixante-douze": "672"}
    takes, i = [], 0
    for name, block in zip(TAKES, re.split(r"\n\s*\n", text)):
        lines = []
        for l in block.splitlines():
            i += 1
            shown = l.strip()
            for a, b in fix.items():
                shown = shown.replace(a, b)
            lines.append({"id": i, "text": shown, "spoken": l.strip(), "hero": HERO[i - 1], "typed": ""})
            if i in GAPS:
                lines[-1]["gap_after"] = GAPS[i]
        takes.append({"take": name, "lines": lines})
    (HERE / "script.json").write_text(json.dumps({"title": "L'objet du destin : la serviette", "takes": takes}, ensure_ascii=False, indent=1))
    return i


def main():
    n = script()
    PHOTOS.mkdir(parents=True, exist_ok=True)
    photos, waiting = [], []
    for i, what in enumerate(WHAT, 1):
        real = [p for p in sorted(PHOTOS.glob(f"image_{i}.*")) if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
        if real:
            f = real[0]
        else:
            f = PHOTOS / f"attente_{i}.png"
            waiting.append(i)
            im = Image.new("RGB", (756, 1344))
            d = ImageDraw.Draw(im)
            hue = [(92, 60, 40), (150, 104, 60), (96, 84, 70), (40, 58, 88), (34, 86, 104), (70, 66, 72), (104, 70, 44), (28, 44, 80), (150, 104, 60)][i - 1]
            for y in range(1344):
                k = 1.15 - 0.75 * y / 1344
                d.line([(0, y), (756, y)], fill=tuple(min(255, int(v * k)) for v in hue))
            big, small = (ImageFont.truetype(str(HERE / "fonts" / "cond.ttf"), s) for s in (330, 58))
            d.text((378, 690), str(i), font=big, fill=(255, 255, 255), anchor="mm")
            d.text((378, 880), what.upper(), font=small, fill=(255, 255, 255), anchor="mm")
            im.save(f)
        photos.append({"id": f"M{i}", "what": what, "kind": "color", "file": f.name, "credit": "Maquette créée avec une IA (Nano Banana)",
                       "license": "Image du projet", "license_ok": True})
    for pid, f, what, author, lic, page in REELLES:              # vraies photos : ni recadrées, ni retouchées
        if not (PHOTOS / "reelles" / f).exists():
            waiting.append(pid)
            Image.new("RGB", (1500, 1000) if pid == "R2015" else (1000, 1400), (90, 100, 110)).save(PHOTOS / f"attente_{pid}.png")
        photos.append({"id": pid, "what": what, "kind": "raw", "file": f"attente_{pid}.png" if pid in waiting else f"reelles/{f}", "credit": author,
                       "license": lic, "source": f"https://commons.wikimedia.org/wiki/File:{page}", "license_ok": True})
    (HERE / "photos.json").write_text(json.dumps({"grade": "natural", "photos": photos}, ensure_ascii=False, indent=1))
    print(f"{n} lignes ; images d'attente : {waiting or 'aucune'}")


if __name__ == "__main__":
    main()
