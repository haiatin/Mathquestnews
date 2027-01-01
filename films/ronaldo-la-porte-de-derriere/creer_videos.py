#!/usr/bin/env python3
"""Anime les maquettes de Ronaldo : même outil que pour Messi (creer_videos.py), avec les plans de ce film.

  python creer_videos.py porte papillon         un essai par nom : assets/videos/<nom>_a.mp4, _b, …
  python creer_videos.py --plafond 3 …         refuse de dépasser ce total estimé, en dollars
"""
import argparse, importlib.util, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("videos_messi", HERE.parent / "messi-le-doigt-vers-le-ciel/creer_videos.py"); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
v.OUT, v.PHOTOS, v.COUTS = HERE / "assets/videos", HERE / "assets/photos", HERE / "assets/videos/couts.json"
v.PLANS = {   # nom : (secondes, ce qui bouge)
    "porte": (5, "the boy in front of the grey door knocks on it three times with his little wooden fist, then waits; the other boys shift their weight and lean closer; then the strip of yellow light under the door grows wider and brighter and a thin blade of yellow light appears along the edge of the door as it begins to open. The boy in the green and white shirt stays back on the right."),
    "gradins": (4, "the three figurines on the bleachers wave gently with one raised hand, left and right, slowly and tenderly, huddled together; nobody stands up; a light sea breeze moves their woollen hair a little; dust floats in the golden light."),
    "lampadaire": (5, "the little boy figurine in the green and white shirt dribbles the small leather ball quickly between the stones under the street lamp, turns around and dribbles back, full of energy; his long shadow moves on the ground; the lamp flickers very slightly."),
    "camera": (5, "the bearded father figurine on the doorstep speaks proudly to the television camera: he nods, taps his chest gently with one hand, then opens his arm towards the horizon; the camera stays still; the flowers and dry grass move softly in the evening breeze."),
    "papillon": (5, "the grey paper moth on his cheek slowly opens and closes its wings; the seated figurine's shoulders shake softly as if crying and his head sinks a little lower; a few other small moths flutter slowly through the floodlight beams behind him."),
    "civiere": (4, "the four medical figurines in yellow vests walk slowly with small steps from right to left, carrying the stretcher with the lying player; the paper crowd claps and waves; small grey moths fly in the light beams."),
    "etreinte": (5, "the two figurines hug each other tighter and sway very gently from side to side; the warm yellow light from the open door grows brighter and floods the floor; the small wooden children look up and turn their heads towards each other."),
    "seuil": (4, "the small door slowly swings completely open towards us and the flood of warm golden light grows wider and brighter, spreading along the ground until it reaches the foreground; golden dust floats in the light."),
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("noms", nargs="+", choices=list(v.PLANS)); ap.add_argument("--plafond", type=float, default=3.0); a = ap.parse_args()
    prevu = sum(n["dollars"] for n in v.notes()) + sum(v.PLANS[n][0] * v.PRIX for n in a.noms)
    if prevu > a.plafond + 1e-6: sys.exit(f"total prévu {prevu:.2f} $ : au-dessus du plafond de {a.plafond:.2f} $")
    print(f"total prévu {prevu:.2f} $", flush=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(v.anime, a.noms): print(r[:400], flush=True)
