"""La Russie et les Fidji passent la ligne des 180° : sans correction, leurs contours traversent toute la carte. On déplie ces contours."""
import json, pathlib
P = pathlib.Path(__file__).parent / "assets/prep/map_monde.json"; d = json.loads(P.read_text()); n = 0


def deplier(ring):
    global n
    out, dec = [list(ring[0])], 0
    for a, b in zip(ring, ring[1:]):
        if abs(b[0] - a[0]) > TOUR / 2:
            dec += TOUR if b[0] < a[0] else -TOUR; n += 1
        out.append([b[0] + dec, *b[1:]])
    if min(p[0] for p in out) < -TOUR / 2 + d["_ox"]:                      # le bout de la Sibérie reste à droite de la carte
        out = [[p[0] + TOUR, *p[1:]] for p in out]
    return out


def visiter(o):
    if isinstance(o, list) and o and isinstance(o[0], list) and o[0] and isinstance(o[0][0], (int, float)):
        return deplier(o) if max(p[0] for p in o) - min(p[0] for p in o) > TOUR / 2 else o
    if isinstance(o, list): return [visiter(x) for x in o]
    if isinstance(o, dict): return {k: visiter(v) for k, v in o.items()}
    return o


if __name__ == "__main__":
    pr = d["projection"]; print(pr, d["frame"]); 
    xs = []
    def lire(o):
        if isinstance(o, list) and o and isinstance(o[0], (int, float)) and len(o) == 2: xs.append(o[0])
        elif isinstance(o, (list, dict)): [lire(v) for v in (o.values() if isinstance(o, dict) else o)]
    lire(d["regions"]); TOUR = max(xs) - min(xs); d["_ox"] = (max(xs) + min(xs)) / 2; print("tour de la Terre :", TOUR)
    d["regions"] = visiter(d["regions"]); d.pop("_ox"); P.write_text(json.dumps(d)); print(n, "sauts dépliés")
