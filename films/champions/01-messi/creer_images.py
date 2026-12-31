#!/usr/bin/env python3
"""Crée les maquettes avec Nano Banana (API Gemini), à partir des commandes de images_nano_banana.md.

  python creer_images.py --modeles          liste les modèles d'image disponibles (gratuit)
  python creer_images.py 1 --essais 2       crée 2 essais de l'image 1 dans assets/photos/essais/
  python creer_images.py --choisir 1 b      garde l'essai b comme image 1 du film
  python creer_images.py 8 --partir b --consigne "..."   retouche l'essai b de l'image 8 (en anglais)
  python creer_images.py 2 3 4              crée les suivantes, avec l'image 1 comme référence de style

La clé est lue dans la variable d'environnement GEMINI_API_KEY. Elle n'est jamais écrite ni affichée.
"""
import argparse
import base64
import io
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
PHOTOS = HERE / "assets" / "photos"
API = "https://generativelanguage.googleapis.com/v1beta/"


def call(path, body=None):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("GEMINI_API_KEY est absente de cette session")
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e)["error"]["message"]
        except Exception:
            msg = "réponse illisible"
        raise RuntimeError(f"HTTP {e.code} : {msg[:400]}") from None


def prompts():
    md = (HERE / "images_nano_banana.md").read_text()
    style = " ".join(l[1:].strip() for l in md.splitlines() if l.startswith(">"))
    rows = re.findall(r"^\| (\d) \|[^|]*\| `([^`]+)` \|$", md, re.M)
    assert len(rows) == 9 and style, "images_nano_banana.md : 9 commandes et le style attendus"
    return {int(n): f"{p} {style}" for n, p in rows}


def reference(f=None):
    f = f or next((p for p in sorted(PHOTOS.glob("image_1.*"))), None)
    if not f:
        return None
    im = Image.open(f).convert("RGB")
    im.thumbnail((1536, 1536))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=92)
    return {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}


def create(n, tag, text, ref, a):
    parts = [{"text": text}]
    if a.consigne:
        parts = [ref, {"text": a.consigne}]
    elif ref:
        parts = [ref, {"text": "Use the attached picture only as the reference for style, materials, lighting and colours. "
                               "Create a completely new scene: " + text}]
    d = call(f"models/{a.modele}:generateContent", {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16", "imageSize": a.taille}}})
    cand = (d.get("candidates") or [{}])[0]
    for p in cand.get("content", {}).get("parts", []):
        if "inlineData" in p and not p.get("thought"):
            im = Image.open(io.BytesIO(base64.b64decode(p["inlineData"]["data"]))).convert("RGB")
            out = PHOTOS / "essais" / f"image_{n}_{tag}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            im.save(out)
            return f"image {n}{tag} : {im.width}x{im.height} -> {out.relative_to(HERE)}"
    return f"image {n}{tag} : pas d'image ({cand.get('finishReason') or d.get('promptFeedback')})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("numeros", nargs="*", type=int)
    ap.add_argument("--essais", type=int, default=1)
    ap.add_argument("--modele", default="gemini-nano-banana-3")
    ap.add_argument("--taille", default="2K")
    ap.add_argument("--partir", metavar="ESSAI")
    ap.add_argument("--consigne")
    ap.add_argument("--modeles", action="store_true")
    ap.add_argument("--choisir", nargs=2, metavar=("N", "ESSAI"))
    a = ap.parse_args()
    if a.modeles:
        for m in call("models?pageSize=1000")["models"]:
            if re.search("image|banana", m["name"] + m.get("displayName", ""), re.I):
                print(m["name"].split("/")[1], "|", m.get("displayName"))
        return
    if a.choisir:
        n, tag = a.choisir
        src = PHOTOS / "essais" / f"image_{n}_{tag}.png"
        Image.open(src).save(PHOTOS / f"image_{n}.jpg", quality=95)
        print(f"image_{n}.jpg = essai {tag}")
        return
    if bool(a.partir) != bool(a.consigne) or (a.partir and len(a.numeros) != 1):
        sys.exit("--partir et --consigne vont ensemble, pour une seule image")
    todo, ref = prompts(), reference(PHOTOS / "essais" / f"image_{a.numeros[0]}_{a.partir}.png" if a.partir else None)
    if any(n not in todo for n in a.numeros) or not a.numeros:
        sys.exit("donnez des numéros de 1 à 9")
    if set(a.numeros) - {1} and not ref:
        sys.exit("choisissez d'abord l'image 1 : elle sert de référence de style")
    done = {t for p in (PHOTOS / "essais").glob("image_*_*.png") for t in [p.stem[6:]]}
    jobs = []
    for n in a.numeros:
        free = [c for c in "abcdefghijklmnop" if f"{n}_{c}" not in done]          # ne jamais écraser un essai déjà payé
        jobs += [(n, c) for c in free[:a.essais]]
    ok = True
    with ThreadPoolExecutor(4) as ex:
        for f in [ex.submit(create, n, c, todo[n], ref if n != 1 or a.partir else None, a) for n, c in jobs]:
            try:
                print(f.result(), flush=True)
            except Exception as e:
                ok = False
                print("échec :", e, flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
