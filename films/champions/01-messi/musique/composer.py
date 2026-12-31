#!/usr/bin/env python3
"""Musique de l'épisode avec ElevenLabs Music, section par section, calée sur audio/timing.json.

  python composer.py --sortie audio/musique --versions 3
  python composer.py --sortie audio/final --versions 3 --final     seulement l'explosion, à poser sur « Lionel »

L'explosion tombe sur « Lionel Messi ». La clé est ajoutée par le réglage réseau de l'environnement.
"""
import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[2] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402

doc = Doc(HERE)
CUTS = [0, doc.L(4), doc.L(8), doc.L(12), doc.W(15, "Lionel"), doc.duration]
STYLE = [
    ("Hook", ["starts at full presence immediately", "mysterious driving pulse", "ticking clock", "low strings", "curious piano motif"],
     ["silence", "slow fade in"]),
    ("Childhood", ["tender felt piano melody", "soft cello", "nostalgic", "gentle nylon guitar", "melancholic"], ["drums", "loud"]),
    ("Waiting", ["tension", "staccato string ostinato", "ticking clock", "growing low drums", "uncertainty"], ["silence"]),
    ("The napkin", ["long continuous crescendo", "heartbeat drum", "strings climbing higher and higher", "anticipation until the last beat"],
     ["climax", "resolution"]),
    ("Reveal", ["huge emotional climax on the very first beat", "full orchestra", "triumphant brass", "big cinematic drums", "major key",
                "short ending with one final sustained chord"], ["quiet start", "fade in"]),
]


def make(args):
    k, out, last = args
    ms = [round(c * 1000) for c in CUTS]
    plan = {
        "positive_global_styles": ["instrumental cinematic documentary score", "emotional", "felt piano, warm strings, soft percussion",
                                   "D minor to D major", "92 bpm", "leaves room for a narrator"],
        "negative_global_styles": ["vocals", "choir words", "EDM", "harsh synths", "ukulele"],
        "sections": [{"section_name": n, "duration_ms": b - a, "positive_local_styles": p, "negative_local_styles": q, "lines": []}
                     for (n, p, q), a, b in list(zip(STYLE, ms, ms[1:]))[-1 if last else 0:]]}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
                                 data=json.dumps({"composition_plan": plan, "model_id": "music_v1"}).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=170) as r:
            f = out / f"version_{k}.mp3"
            f.write_bytes(r.read())
            return str(f)
    except urllib.error.HTTPError as e:
        return f"échec {k} : HTTP {e.code} {e.read()[:300].decode(errors='replace')}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sortie", default="audio/musique")
    ap.add_argument("--versions", type=int, default=1)
    ap.add_argument("--final", action="store_true")
    a = ap.parse_args()
    out = HERE / a.sortie
    out.mkdir(parents=True, exist_ok=True)
    print("coupes :", [round(c, 2) for c in CUTS])
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(make, [(k, out, a.final) for k in range(1, a.versions + 1)]):
            print(r)
