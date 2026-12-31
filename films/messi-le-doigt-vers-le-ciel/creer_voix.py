#!/usr/bin/env python3
"""Crée la narration avec ElevenLabs : une prise par chapitre de texte.py, dans audio/takes/.

  python creer_voix.py --voix IDENTIFIANT [--prises 1 4]

La clé est ajoutée par le réglage réseau de l'environnement : ce script ne la connaît pas.
"""
import argparse, json, pathlib, subprocess, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from texte import CHAPITRES

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "audio" / "takes"


def take(job):
    i, a = job
    text = " ".join(b or t for t, b, _ in CHAPITRES[i - 1][1])
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{a.voix}?output_format=mp3_44100_128",
                                 data=json.dumps({"text": text, "model_id": a.modele, "language_code": "fr"}).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            mp3 = r.read()
    except urllib.error.HTTPError as e:
        return f"prise {i} : HTTP {e.code} {e.read()[:300].decode(errors='replace')}"
    wav = OUT / f"T{i:02d}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-ac", "1", "-ar", "48000", str(wav)], input=mp3, check=True)
    s = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True).stdout)
    return f"{wav.name} : {len(text)} caractères, {s:.1f} s"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voix", required=True)
    ap.add_argument("--modele", default="eleven_v4")
    ap.add_argument("--prises", nargs="*", type=int, default=list(range(1, len(CHAPITRES) + 1)))
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(take, [(i, a) for i in a.prises]):
            print(r, flush=True)
