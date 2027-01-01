"""Vérifie que la caméra, une fois posée sur un panneau, ne montre pas son bord."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts")]
from engine import Doc
import scene
from decor import CASES, PH, PW
doc = Doc(HERE); film = scene.build_film(doc); bad = 0; F = [p[0] for p in film.plans[1:]] + [doc.duration]
for (t, go, a, b), fin in zip(film.plans, F):
    nom, (cx, cy) = min(CASES.items(), key=lambda c: math.dist(c[1], a[:2]))
    if abs(a[0] - cx) > PW / 2 or abs(a[1] - cy) > PH / 2 or a[2] < .9:
        continue
    pire = {}
    u = max(t + go, 0)
    while u < fin:
        x, y, z, r = film.camera(u); c, s = abs(math.cos(math.radians(r))), abs(math.sin(math.radians(r))); w, h = (1920 * c + 1080 * s) / z, (1080 * c + 1920 * s) / z
        for n, v in (("gauche", cx - PW / 2 - x + w), ("droite", x + w - cx - PW / 2), ("haut", cy - PH / 2 - y + h), ("bas", y + h - cy - PH / 2)):
            if v > 0: pire[n] = max(pire.get(n, 0), round(v))
        u += .2
    if pire:
        bad += 1; print(f"{t:6.1f}s {nom:<10} {pire}  z {a[2]}->{b[2]}  décalage ({a[0] - cx:.0f},{a[1] - cy:.0f})->({b[0] - cx:.0f},{b[1] - cy:.0f})")
print(len(film.plans), "plans,", bad, "à corriger")
