#!/usr/bin/env python3
"""Anime les maquettes de Djokovic : même outil que pour Messi (creer_videos.py), avec les plans de ce film.

  python creer_videos.py frappe gateau         un essai par nom : assets/videos/<nom>_a.mp4, _b, …
  python creer_videos.py --plafond 3 …         refuse de dépasser ce total estimé, en dollars
"""
import argparse, importlib.util, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("videos_messi", HERE.parent / "messi-le-doigt-vers-le-ciel/creer_videos.py"); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
v.OUT, v.PHOTOS, v.COUTS = HERE / "assets/videos", HERE / "assets/photos", HERE / "assets/videos/couts.json"
v.PLANS = {   # nom : (secondes, ce qui bouge)
    "entree": (5, "the small boy figurine, seen from behind, walks slowly forward onto the damaged clay court with his racket in his hand, step by step, then stops in front of the crater; thin grey smoke rises from the crater; dust floats in the cold light. The buildings stay perfectly still."),
    "grillage": (4, "behind the fence the small wooden players hit a tennis ball back and forth over the net; the little boy holds on to the fence, turns his head left then right to follow the ball and rises on tiptoe."),
    "miroir": (4, "the little boy figurine slowly lifts the homemade paper cup even higher, proudly; his reflection in the mirror does exactly the same movement at the same time with its golden cup; the golden cup in the mirror shines brighter; dust sparkles in the beam of light."),
    "piscine": (5, "the two small figurines play tennis at the bottom of the empty pool: the ball flies over the net from one to the other, they swing their little rackets and hit it back twice; the light from the windows moves softly."),
    "gateau": (4, "the small guests sway happily around the cake; then suddenly the hanging light bulb flickers and goes completely out and all the candle flames blow out at once with thin smoke; the scene becomes dark blue and everybody freezes."),
    "appel": (5, "the old woman figurine with grey hair speaks on the telephone: she nods gently, raises her free hand and makes one slow firm gesture as if giving advice, then lowers it on her knee; the lamp glows warmly; the telephone cord sways a little."),
    "or": (5, "the kneeling player figurine trembles, puts both hands on the clay, lowers his head and his shoulders shake softly as if crying with joy; the gold medal swings on its ribbon; golden paper confetti falls slowly; the paper crowd jumps and waves its arms."),
    "frappe": (5, "the figurine in the grey hoodie swings the racket and hits the yellow tennis ball against the concrete wall; the ball bounces on the wall and comes back to him; he hits it again against the wall and it comes back again, a steady rally; light beams shine through the holes in the wall."),
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("noms", nargs="+", choices=list(v.PLANS)); ap.add_argument("--plafond", type=float, default=3.0); a = ap.parse_args()
    prevu = sum(n["dollars"] for n in v.notes()) + sum(v.PLANS[n][0] * v.PRIX for n in a.noms)
    if prevu > a.plafond + 1e-6: sys.exit(f"total prévu {prevu:.2f} $ : au-dessus du plafond de {a.plafond:.2f} $")
    print(f"total prévu {prevu:.2f} $", flush=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(v.anime, a.noms): print(r[:400], flush=True)
