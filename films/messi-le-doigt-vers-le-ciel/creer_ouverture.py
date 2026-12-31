#!/usr/bin/env python3
"""L'accroche : cinq phrases de plus avec la même voix, en plusieurs prises. -> audio/takes/accroche_<n>_<prise>.mp3 et leur durée."""
import json, pathlib, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / "audio/takes"; VOIX, MODELE = "5l4ttmr4SKNgi0HnOelT", "eleven_v4"
ACCROCHE = {   # numéro de phrase : (ce qui est dit, sous-titre)
    101: ("Un seul penalty. Et l'Argentine est championne du monde.", None),
    102: ("À cet instant, Messi lève les yeux au ciel. Et il murmure quelque chose.", None),
    103: ("À qui parle-t-il ?", None),
    104: ("Et elle a changé sa vie avec deux mots.", None),
}


def prise(job):
    k, n = job; f = OUT / f"accroche_{k}_{n}.mp3"
    q = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOIX}?output_format=mp3_44100_128", headers={"Content-Type": "application/json"},
                               data=json.dumps({"text": ACCROCHE[k][0], "model_id": MODELE, "language_code": "fr"}).encode())
    if not f.exists(): f.write_bytes(urllib.request.urlopen(q, timeout=120).read())
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
    return f"{f.name} {d:.2f} s"


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(prise, [(k, n) for k in ACCROCHE for n in "abc"]): print(r)
