"""Cale chaque mot sur les vraies pauses de la voix. Même calcul qu'align_pauses, mais de proche en proche (l'original essaie toutes les combinaisons et ne finit pas sur une longue phrase)."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / ".claude/skills/cinematic-film/scripts"))
import align_pauses
from align_pauses import letters


def caler(seg, ps):
    vo, t0, t1 = seg["vo"], seg["start"], seg["end"]; total = letters(vo); G = [(letters(vo[:i]), vo[i - 1] in ",.;:!?") for i, c in enumerate(vo) if c == " " and letters(vo[:i])]
    rate = total / (t1 - t0 - sum(b - a for a, b in ps)); etats = {(-1, 0, t0): (0., [])}      # (dernier espace utilisé, lettres dites, instant) -> coût, repères
    for a, b in ps:
        suite = {k: (c + .12 + 1.6 * max(0, b - a - .12), r) for k, (c, r) in etats.items()}      # pause ignorée
        for (g0, l, t), (c, r) in etats.items():
            for g in range(g0 + 1, len(G)):
                n, ponctue = G[g]; k = (g, n, b); cout = c + abs((a - t) - (n - l) / rate) + (0. if ponctue else .22)
                if cout < suite.get(k, (1e9,))[0]: suite[k] = (cout, r + [[round(n / total, 5), a, b]])
        etats = suite
    return min((c + abs((t1 - t) - (total - l) / rate), r) for (g, l, t), (c, r) in etats.items())[1]


def main(projet):
    align_pauses.match = caler; sys.argv = ["align_pauses.py", "--project", str(projet)]; align_pauses.main()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else H)
