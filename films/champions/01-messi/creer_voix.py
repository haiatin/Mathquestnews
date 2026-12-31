#!/usr/bin/env python3
"""Crée la narration avec ElevenLabs : une prise par paragraphe de texte_elevenlabs.txt, dans audio/takes/.

  python creer_voix.py --voix IDENTIFIANT [--modele eleven_v4] [--prises 1 4] [--sortie dossier]

La clé est ajoutée par le réglage réseau de l'environnement : ce script ne la connaît pas.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.request

from preparer import HERE, TAKES


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voix", required=True)
    ap.add_argument("--modele", default="eleven_v4")
    ap.add_argument("--prises", nargs="*", type=int, default=[1, 2, 3, 4])
    ap.add_argument("--sortie", default=str(HERE / "audio" / "takes"))
    a = ap.parse_args()
    blocks = re.split(r"\n\s*\n", (HERE / "texte_elevenlabs.txt").read_text().strip())
    assert len(blocks) == len(TAKES)
    out = pathlib.Path(a.sortie)
    out.mkdir(parents=True, exist_ok=True)
    for i in a.prises:
        text = " ".join(l.strip() for l in blocks[i - 1].splitlines())
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{a.voix}?output_format=mp3_44100_128",
                                     data=json.dumps({"text": text, "model_id": a.modele, "language_code": "fr"}).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                mp3 = r.read()
        except urllib.error.HTTPError as e:
            sys.exit(f"prise {i} : HTTP {e.code} {e.read()[:300].decode(errors='replace')}")
        wav = out / f"{TAKES[i - 1]}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-ac", "1", "-ar", "48000", str(wav)], input=mp3, check=True)
        print(f"{wav.name} : {len(text)} caractères", flush=True)


if __name__ == "__main__":
    main()
