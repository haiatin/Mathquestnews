#!/usr/bin/env python3
"""Musique du film avec ElevenLabs Music : six morceaux calés sur audio/timing.json.

  python composer.py --morceaux 1 2 --versions 2     -> audio/musique/m<morceau>_<version>.mp3
"""
import argparse, json, pathlib, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402
doc = Doc(HERE); L, E, W, END = doc.L, doc.E, doc.W, doc.duration
WARM, SAD = ["felt piano", "soft cello", "portuguese guitar far away"], ["drums", "loud"]
MORCEAUX = {
    1: (0, L(13) + .5, [
        ("The back door", 0, ["starts at once", "low drone", "three soft low knocks like on a door", "night alley", "mystery", "sparse piano notes"], ["silence", "fade in", "loud"]),
        ("She is stopped now", L(4) - .1, ["a simple tender piano theme", "pulse grows", "strings rise", "one deep drum at the end"], ["happy"]),
        ("The door closes", E(4) + .49, ["one very deep drum hit", "long dark reverb", "noble piano theme"], ["fast"]),
        ("The island", L(5) + .6, WARM + ["warm childhood memory", "light plucked strings", "sea air", "curious"], ["dark", "loud"]),
        ("Alone at the edge of the pitch", L(10) - .2, ["tender", "a little lonely", "solo cello and piano"], SAD),
        ("A small wave", L(11) - .2, ["wonder", "strings open gently", "very moving", "major key"], ["dark", "drums"]),
    ]),
    2: (L(13) - .5, L(27) + .4, [
        ("Leaving the island", L(13) - .5, ["journey begins", "strings ostinato", "bittersweet"], ["loud"]),
        ("Dark glasses", L(15) - .3, ["restrained grief", "very slow felt piano", "one cello"], SAD),
        ("The dormitory", L(17) - .3, ["lonely", "music box", "cold soft strings"], ["happy", "drums"]),
        ("At night he trains", L(20) - .3, ["quiet determination", "soft pulse", "low strings ostinato"], ["sad"]),
        ("Hungry", L(21) - .3, ["night walk", "sparse plucked notes", "suspense"], ["triumphant"]),
        ("Edna opens", L(24) - .4, ["warm light", "gentle waltz on felt piano", "strings embrace", "portuguese guitar"], ["dark", "drums"]),
        ("The restaurant closes", L(26) - .2, ["the theme breaks off", "single held low note", "empty", "fades to almost nothing"], ["triumphant", "drums"]),
    ]),
    3: (L(27) - .5, L(40) + .5, [
        ("The heart", L(27) - .5, ["fast heartbeat drum", "nervous strings", "ticking", "tense"], ["happy"]),
        ("He runs again", W(29, "Il sort") - .2, ["relief", "driving strings", "rising energy", "drums enter"], ["sad"]),
        ("Manchester", L(31) - .2, ["powerful uplifting climax", "big cinematic drums", "victorious strings", "major key"], ["quiet"]),
        ("The father speaks", L(34) - .3, WARM + ["golden evening light", "nostalgic"], ["dark", "drums"]),
        ("The final is lost", L(35) - .2, ["sorrowful strings", "slow fall"], ["triumphant"]),
        ("Moscow", L(36) - .2, ["cold", "one held string note", "almost silence"], ["melody", "drums"]),
        ("The empty chair", L(37) - .2, ["deep grief", "solo cello", "very slow", "very sparse"], SAD),
        ("Tomorrow I play", L(38) + 1.5, ["quiet courage", "piano and strings", "one slow deep drum"], ["happy", "loud"]),
    ]),
    4: (L(40) - .5, L(53) + .4, [
        ("He wins almost everything", L(40) - .5, ["glorious", "driving drums", "brass and strings", "fast ostinato", "major key"], ["quiet", "sad"]),
        ("Someone is missing", L(44) - .2, ["the music suddenly empties", "solo piano", "one cello"], SAD),
        ("The final in Paris", L(45) - .3, ["suspense", "pulse", "low strings", "stadium night"], ["happy"]),
        ("The moths", L(47) - .2, ["strange and magical", "high tremolo strings", "celesta", "floating"], ["drums", "dark"]),
        ("The tear", L(48) - .2, ["very moving", "slow strings", "felt piano"], ["drums"]),
        ("You will score", L(50) - .2, ["crescendo", "strings climb step by step", "heartbeat drum"], ["resolution"]),
        ("Champions", W(51, "marque") - .1, ["enormous emotional climax on the first beat", "full orchestra", "tears of joy", "major key"], ["fade in", "dark"]),
        ("The airport", L(52) - .2, ["tender piano theme returns", "portuguese guitar", "soft strings"], SAD),
    ]),
    5: (L(53) - .5, L(65) + .5, [
        ("An old video", L(53) - .5, ["soft electric piano", "nostalgic", "suspended"], ["drums", "loud"]),
        ("My father is proud", L(54) + 1.2, ["emotional release", "warm strings rise", "piano"], ["dark", "drums"]),
        ("A dinner", L(56) - .3, ["gentle waltz on felt piano", "hope", "portuguese guitar"], ["dark", "drums"]),
        ("The ashes", L(58) - .3, ["deep grief", "solo cello", "very slow", "almost silence"], SAD),
        ("They say it is over", L(59) - .2, ["low strings", "pulse begins", "defiant", "drums grow"], ["happy"]),
        ("Six World Cups", L(61) - .2, ["victorious", "big drums", "strings"], ["quiet"]),
        ("The last shirt", L(62) - .2, ["the energy falls", "sombre noble strings", "slow farewell"], ["triumphant", "fast"]),
    ]),
    6: (L(65) - .5, END, [
        ("One door is left", L(65) - .5, ["low drone", "three soft low knocks like on a door", "mystery", "the first piano theme returns"], ["loud"]),
        ("She tries to come closer", L(68) - .2, ["tender tension", "strings ostinato", "slowly building"], ["happy", "drums"]),
        ("Now it is her", L(70) - .2, ["suspended", "single held string note", "heartbeat"], ["melody", "drums"]),
        ("The embrace", W(72, "Et il la") - .3, ["huge emotional swell on the first beat", "full warm strings", "major key", "tears of joy"], ["dark", "fade in"]),
        ("Nine hundred and ninety two", L(74) - .3, ["steady pulse", "determined strings", "light drums"], ["sad"]),
        ("All the doors close", L(75) - .4, ["the first simple piano theme", "strings thin out little by little"], ["drums", "loud"]),
        ("One yellow light", E(76) + .3, ["final warm swell", "solo piano then strings", "one last sustained piano chord"], ["abrupt end", "dark"]),
    ]),
}


def make(job):
    m, k, out = job; a, b, secs = MORCEAUX[m]; f = out / f"m{m}_{k}.mp3"
    if f.exists(): return f"{f.name} existe déjà"
    cuts = [round((s[1] - a) * 1000) for s in secs] + [round((b - a) * 1000)]; assert min(y - x for x, y in zip(cuts, cuts[1:])) >= 3000, (m, cuts)
    plan = {"positive_global_styles": ["instrumental cinematic documentary score", "emotional", "felt piano, warm strings, deep soft percussion", "light portuguese fado colour", "D minor to D major", "90 bpm", "leaves room for a narrator"],
            "negative_global_styles": ["vocals", "choir words", "EDM", "harsh synths", "ukulele"],
            "sections": [{"section_name": s[0], "duration_ms": y - x, "positive_local_styles": s[2], "negative_local_styles": s[3], "lines": []} for s, x, y in zip(secs, cuts, cuts[1:])]}
    q = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=json.dumps({"composition_plan": plan, "model_id": "music_v1"}).encode(), headers={"Content-Type": "application/json"})
    try:
        f.write_bytes(urllib.request.urlopen(q, timeout=400).read()); return f"{f.name} : {b - a:.1f} s demandées"
    except urllib.error.HTTPError as e:
        return f"échec {m}_{k} : HTTP {e.code} {e.read()[:300].decode(errors='replace')}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--morceaux", nargs="*", type=int, default=list(MORCEAUX)); ap.add_argument("--versions", type=int, default=2); a = ap.parse_args()
    out = HERE / "audio/musique"; out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(make, [(m, k, out) for k in range(1, a.versions + 1) for m in a.morceaux]): print(r, flush=True)
