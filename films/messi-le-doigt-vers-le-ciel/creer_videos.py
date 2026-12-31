#!/usr/bin/env python3
"""Anime les maquettes avec Gemini Omni (image vers vidéo). Un essai payé n'est jamais écrasé ; chaque essai est noté dans assets/videos/couts.json.

  python creer_videos.py tireur mamie          un essai par nom : assets/videos/<nom>_a.mp4, _b, …
  python creer_videos.py --plafond 3 …         refuse de dépasser ce total estimé, en dollars

La clé est lue dans GEMINI_API_KEY. Elle n'est jamais écrite ni affichée.
"""
import argparse, base64, io, json, os, pathlib, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
OUT, PHOTOS, COUTS = HERE / "assets/videos", HERE / "assets/photos", HERE / "assets/videos/couts.json"
API, MODELE, PRIX = "https://generativelanguage.googleapis.com/v1beta/", "gemini-omni-1.2-flash", 0.07        # dollars par seconde en 720p (estimation)
REGLE = ("Start exactly from this image and keep its framing, light, colors and every object. Locked-off static camera on a tripod: no zoom, no pan, no cut. "
         "Handmade miniature world of wood, felt, paper and cardboard; wooden figurines move gently like delicate puppets, keep their proportions and stay completely blank-faced: "
         "no eyes, no mouth, never a real person. No text, no letters, no logo, no new character. Continuous single shot. Motion: ")
PLANS = {   # nom : (secondes, ce qui bouge)
    "mamie": (7, "the grandmother figurine and the little boy walk slowly away from us, hand in hand, with small soft steps along the dirt path towards the pitch; the shawl sways a little, fine dust floats in the golden light, the shadows move softly."),
    "banc": (5, "a light evening breeze gently lifts and moves the edge of the folded lilac shawl on the empty bench; dust floats slowly in the beam of light; the little boy stands still, then slowly lowers his head."),
    "jongle": (5, "the little boy figurine juggles the small wooden ball up and down, knee, foot, knee, with joy and perfect control; the paper crowd bounces and waves in the stands; the floodlights glow."),
    "ocean": (4, "the paper airplane glides from left to right across the sky with the little suitcase swinging on its thread; the torn-paper waves roll slowly in layers; the father and son figurines stand and watch, almost still."),
    "ciel": (6, "the footballer figurine slowly raises both arms a little higher towards the sky; the golden star pulses and its beam of light grows warmer; the tiny crowd lights twinkle; dust sparkles in the beam."),
    "tireur": (3, "the footballer figurine runs up two quick steps and kicks the white ball hard; the ball flies past the diving wooden goalkeeper into the goal and the string net bulges."),
    "coupe": (5, "a dense rain of golden paper confetti falls; the figurine on the podium lifts the golden cup higher again and again; the teammates jump up and down with raised arms; the lights sweep and sparkle."),
    "deux": (5, "the two golden stars twinkle softly side by side, their light slowly spreads down over the tiny pitch; small warm lights come on in some of the cardboard houses; a very slow and peaceful night."),
}
verrou = threading.Lock()


def notes():
    return json.loads(COUTS.read_text()) if COUTS.exists() else []


def requete(chemin, corps=None, essais=1):
    r = urllib.request.Request(chemin if chemin.startswith("http") else API + chemin, data=None if corps is None else json.dumps(corps).encode(),
                               headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"].strip(), "Content-Type": "application/json"})
    return urllib.request.urlopen(r, timeout=400).read()


def trouver(x):
    """Le premier bloc vidéo de la réponse."""
    if isinstance(x, dict):
        if x.get("type") == "video" and (x.get("data") or x.get("uri")): return x
        x = list(x.values())
    if isinstance(x, list):
        for y in x:
            v = trouver(y)
            if v: return v


def anime(nom):
    s, geste = PLANS[nom]
    im = Image.open(PHOTOS / f"{nom}.jpg").convert("RGB"); w, h = im.size; k = min(w / 16, h / 9)
    im = im.crop((round((w - 16 * k) / 2), round((h - 9 * k) / 2), round((w + 16 * k) / 2), round((h + 9 * k) / 2))).resize((1920, 1080), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=94)
    corps = {"model": MODELE, "input": [{"type": "image", "mime_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}, {"type": "text", "text": REGLE + geste}],
             "response_format": {"type": "video", "aspect_ratio": "16:9", "resolution": "720p", "duration": f"{s}s"}, "generation_config": {"video_config": {"task": "image_to_video"}}}
    t = time.time()
    try:
        r = json.loads(requete("interactions", corps))
        while r.get("status") in ("in_progress", "queued", "pending") and time.time() - t < 600:
            time.sleep(6); r = json.loads(requete("interactions/" + r["id"]))
    except urllib.error.HTTPError as e:
        return f"{nom} : HTTP {e.code} {e.read()[:600].decode(errors='replace')}"
    v = trouver(r)
    if not v:
        return f"{nom} : pas de vidéo. {json.dumps({a: b for a, b in r.items() if a not in ('input',)})[:900]}"
    brut = base64.b64decode(v["data"]) if v.get("data") else requete(v["uri"])
    with verrou:
        f = next(p for p in (OUT / f"{nom}_{c}.mp4" for c in "abcdefgh") if not p.exists()); f.write_bytes(brut)
        COUTS.write_text(json.dumps(notes() + [{"fichier": f.name, "secondes": s, "dollars": round(s * PRIX, 2), "usage": r.get("usage")}], indent=1))
    return f"{f.name} : {len(brut) // 1024} Ko en {time.time() - t:.0f} s, environ {s * PRIX:.2f} $ {json.dumps(r.get('usage'))[:300]}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("noms", nargs="+", choices=list(PLANS)); ap.add_argument("--plafond", type=float, default=3.0)
    a = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    prevu = sum(n["dollars"] for n in notes()) + sum(PLANS[n][0] * PRIX for n in a.noms)
    if prevu > a.plafond + 1e-6: sys.exit(f"total prévu {prevu:.2f} $ : au-dessus du plafond de {a.plafond:.2f} $")
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(anime, a.noms): print(r, flush=True)
