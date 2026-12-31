#!/usr/bin/env python3
"""Crée les maquettes 16:9 du film avec Nano Banana (API Gemini).

  python creer_images.py mamie terrain --essais 2           essais dans assets/photos/essais/
  python creer_images.py mamie --partir a --consigne "..."  retouche un essai (en anglais)
  python creer_images.py --choisir mamie b                  garde l'essai b

La clé est lue dans GEMINI_API_KEY. Elle n'est jamais écrite ni affichée. Un essai payé n'est jamais écrasé.
"""
import argparse, base64, io, json, os, pathlib, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
PHOTOS, REF = HERE / "assets" / "photos", HERE.parent / "champions/01-messi/assets/photos/image_2.jpg"
STYLE = ("Handmade miniature diorama built from balsa wood, cardboard, paper and felt, photographed with a macro lens, shallow depth of field. "
         "Figurines are simple wooden toys with completely blank smooth faces: no eyes, no mouth, no facial features, never resembling a real person. "
         "Cinematic warm light against a deep teal-black background, visible wood grain and paper texture, tiny dust in the light beam. "
         "Wide horizontal 16:9 composition, main subject in the middle, calm empty area in the lowest fifth of the frame for subtitles. "
         "No text, no letters, no logo, no crest, no brand, no flag, no watermark.")
MAMIE = "a small wooden grandmother figurine with grey woollen hair in a bun, a knitted lilac shawl and a long felt skirt"
PETIT = "a tiny wooden boy figurine with messy painted brown hair and a tiny hand-sewn felt football shirt, half red and half black, much too big for him, black shorts"
DIX = "a wooden footballer figurine with brown painted hair, seen from behind, wearing a tiny hand-sewn felt football shirt with vertical sky-blue and white stripes and a plain black number 10 on the back, black shorts"
IMAGES = {
    "mamie": f"Seen from behind, {MAMIE} walks hand in hand with a tiny wooden boy figurine with messy painted brown hair, a plain oversized white felt shirt and brown shorts, "
             "along a dusty dirt path between small cardboard houses, towards a little neighbourhood football pitch with two small wooden goals glowing in golden sunset light. Tender, quiet mood. Long shadows.",
    "terrain": f"A small dirt neighbourhood football pitch with a low cardboard fence and wooden goals. At the touchline stands {MAMIE}, one arm stretched out, pushing gently forward a tiny wooden boy figurine "
               "with messy painted brown hair and an oversized plain white felt shirt. In front of them a taller plain wooden coach figurine with a whistle looks down at the boy. In the background, four plain wooden children, all taller than the boy. A wooden ball on the ground.",
    "ciel": f"{DIX}, standing alone in the middle of a dark miniature football stadium made of cardboard, both arms raised, both index fingers pointing up at a huge night sky. "
            "High in the sky, one single warm golden star shines above him and sends down a soft beam of light. Tiny paper crowd in the shadows with minuscule lights.",
    "classe": "A miniature 1990s classroom made of cardboard: rows of tiny wooden school desks, a plain empty green blackboard, a window with a warm light beam. Alone at the last desk at the back, a tiny wooden boy figurine "
              "with messy painted brown hair and an oversized plain white felt shirt, head slightly down, a small wooden ball under his chair. The other wooden children figurines sit far in front. Silent, shy mood.",
    "banc": f"An empty wooden bench beside a small dirt neighbourhood football pitch at dusk. On the bench lies {MAMIE.replace('a small wooden grandmother figurine with grey woollen hair in a bun, ', '').replace(' and a long felt skirt', '')} neatly folded, with nobody there. "
            "A tiny wooden boy figurine with messy painted brown hair and an oversized plain white felt shirt stands alone near the bench, seen from behind, looking up. One soft beam of light falls from the dark sky on the bench. Very quiet, respectful mood.",
    "jongle": f"{PETIT}, juggling a small wooden ball on his knee in the centre circle of a small cardboard football stadium at half-time, seen from slightly above, with a paper crowd standing in the stands and warm floodlights. Joyful mood.",
    "toise": f"{PETIT}, seen from behind, standing very small against a wooden door frame with pencil height marks carved in the wood, in a dim cardboard room. The large shadow of a grown man falls on the wall beside it. A long empty wooden floor.",
    "soin": "A child's bedroom made of cardboard at night: small wooden bed with white sheets, a bedside table with a small blue cooler box and a tiny glass vial, a wooden football on the floor, moonlight through a little window. Nobody in the room.",
    "ocean": "A white folded-paper airplane flying from left to right high above a wide ocean made of layered torn blue paper, with a tiny cardboard suitcase and a small wooden ball hanging from it on a thread. "
             "On the shore in the foreground, seen from behind, stand two wooden figurines side by side: a father and his tiny son with messy painted brown hair and an oversized half red half black felt shirt. A warm horizon.",
    "serviette": "Two pairs of articulated wooden mannequin hands signing with a blue ballpoint pen on a plain white paper napkin with no writing on it, on a small round wooden cafe table with two tiny coffee cups, a miniature tennis court blurred in the background, one warm lamp.",
    "penalty": "A single white wooden ball resting on a penalty spot in a huge dark miniature football stadium made of cardboard, a wooden goal with a string net in the background under floodlights, seen from low behind the ball, an immense paper crowd in shadow. Tension, silence.",
    "genoux": f"{DIX}, kneeling down on felt grass in the centre of a miniature stadium at night, both fists closed in relief, while eight other plain wooden figurines in sky-blue and white striped felt shirts run towards him with open arms. Golden light, small paper confetti in the air.",
    "lettre": "A folded handwritten-style letter on cream paper with only illegible wavy blue pen lines, lying on a dark wooden table beside a blue ballpoint pen, a mate gourd with its metal straw, and a warm desk lamp. A window with night outside. Intimate, solitary mood. Nobody.",
    "micro": f"{DIX}, standing alone in the centre circle of an enormous miniature stadium at night in front of a tiny microphone on a stand, seen from behind, head bowed, with the full paper crowd around holding thousands of tiny warm lights like stars.",
    "vide": "An empty small dirt neighbourhood football pitch at golden sunset, with two little wooden goals, a low cardboard fence, small cardboard houses around, and one lone wooden ball in the centre. Long shadows, nobody, peaceful mood.",
    "deux": "A very wide view of a tiny cardboard neighbourhood with one small dirt football pitch lit from inside at the very bottom, under an immense deep blue night sky that fills most of the picture. High in the sky, two warm golden stars shine side by side, close together. Their soft light falls on the little pitch.",
    "tireur": "A wooden footballer figurine seen from behind, plain wooden head without hair, wearing a tiny hand-sewn felt football shirt with vertical sky-blue and white stripes and no number, black shorts, "
              "standing a few steps behind a white wooden ball on the penalty spot, facing a wooden goal with a string net and a tiny wooden goalkeeper, in a huge dark miniature cardboard stadium at night. Low camera behind the figurine. Extreme tension, silence.",
    "coupe": f"{DIX}, standing on a small wooden podium with both arms raised, holding high a small simple golden cup with two handles, while about ten plain wooden figurines in sky-blue and white striped felt shirts jump around with raised arms. Golden paper confetti rain, warm golden floodlights, dark cardboard stadium. Triumphant mood.",
    "micros": "A small empty press room made of cardboard: a wooden lectern with several tiny microphones, a crumpled white paper tissue lying on the lectern, and on the long shelf behind it a row of many tiny golden wooden cups in the shadow. "
              "An empty wooden chair. One cold spotlight on the lectern, the rest in darkness. Nobody. Sad, final mood.",
}


def call(path, body):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("GEMINI_API_KEY est absente de cette session")
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/" + path, data=json.dumps(body).encode(),
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e)["error"]["message"]
        except Exception:
            msg = "réponse illisible"
        raise RuntimeError(f"HTTP {e.code} : {msg[:300]}") from None


def inline(f):
    im = Image.open(f).convert("RGB")
    im.thumbnail((1536, 1536))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=92)
    return {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}


def create(job):
    name, tag, parts, a = job
    try:
        d = call(f"models/{a.modele}:generateContent", {"contents": [{"role": "user", "parts": parts}],
                 "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9", "imageSize": "2K"}}})
    except RuntimeError as e:
        return f"{name}_{tag} : {e}"
    cand = (d.get("candidates") or [{}])[0]
    for p in cand.get("content", {}).get("parts", []):
        if "inlineData" in p and not p.get("thought"):
            im = Image.open(io.BytesIO(base64.b64decode(p["inlineData"]["data"]))).convert("RGB")
            out = PHOTOS / "essais" / f"{name}_{tag}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            im.save(out)
            return f"{name}_{tag} : {im.width}x{im.height}"
    return f"{name}_{tag} : pas d'image ({cand.get('finishReason') or d.get('promptFeedback')})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("noms", nargs="*")
    ap.add_argument("--essais", type=int, default=1)
    ap.add_argument("--modele", default="gemini-nano-banana-3")
    ap.add_argument("--partir")
    ap.add_argument("--consigne")
    ap.add_argument("--choisir", nargs=2)
    a = ap.parse_args()
    if a.choisir:
        n, t = a.choisir
        Image.open(PHOTOS / "essais" / f"{n}_{t}.png").save(PHOTOS / f"{n}.jpg", quality=95)
        return print(f"{n}.jpg = essai {t}")
    if set(a.noms) - set(IMAGES) or not a.noms:
        sys.exit("noms possibles : " + ", ".join(IMAGES))
    jobs = []
    for n in a.noms:
        done = {p.stem[len(n) + 1:] for p in (PHOTOS / "essais").glob(f"{n}_?.png")}
        for t in [c for c in "abcdefghijklmnop" if c not in done][:a.essais]:
            if a.consigne:
                parts = [inline(PHOTOS / "essais" / f"{n}_{a.partir}.png"), {"text": a.consigne}]
            else:
                parts = [inline(REF), {"text": "Use the attached picture only as the reference for style, materials, lighting and colours. Create a completely new horizontal scene: " + IMAGES[n] + " " + STYLE}]
            jobs.append((n, t, parts, a))
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(create, jobs):
            print(r, flush=True)


if __name__ == "__main__":
    main()
