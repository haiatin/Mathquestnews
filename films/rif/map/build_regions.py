"""Build map/rif.geojson: Morocco, its neighbours and the approximate extent of the Rif Republic.

Usage: python map/build_regions.py countries-10m.json   (from the npm package world-atlas@2, Natural Earth)
The Republic never had an agreed border; EXTENT is an approximation drawn for this film.
"""
import json
import pathlib
import sys

from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import unary_union

HERE = pathlib.Path(__file__).resolve().parent
CLIP = box(-5.95, 33.7, -1.95, 36.12)
EXTENT = Polygon([(-5.12, 36.6), (-3.33, 36.6), (-3.31, 35.25), (-3.37, 35.05), (-3.42, 34.86), (-3.75, 34.72), (-4.2, 34.66), (-4.65, 34.64),
                  (-5.0, 34.76), (-5.24, 35.0), (-5.2, 35.3), (-5.12, 35.45)])



def chaikin(poly, n=3):
    """Round the corners of the hand-drawn extent."""
    pts = list(poly.exterior.coords)[:-1]
    for _ in range(n):
        pts = [q for a, b in zip(pts, pts[1:] + pts[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25),
                                                                   (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return Polygon(pts)


def polygons(topo, name):
    sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idx):
        out = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += a if not out else a[1:]
        return out
    out = []
    for g in topo["objects"]["countries"]["geometries"]:
        if g["properties"]["name"] == name:
            for poly in ([g["arcs"]] if g["type"] == "Polygon" else g["arcs"]):
                if len(ring(poly[0])) < 4:
                    continue                      # islet simplified to a point
                out.append(Polygon(ring(poly[0]), [ring(h) for h in poly[1:]]).buffer(0))
    return unary_union(out)


topo = json.loads(pathlib.Path(sys.argv[1]).read_text())
morocco = polygons(topo, "Morocco").intersection(CLIP)
feats = {"Maroc": morocco, "Rif": morocco.intersection(chaikin(EXTENT)),
         "Algérie": polygons(topo, "Algeria").intersection(CLIP), "Espagne": polygons(topo, "Spain").intersection(CLIP)}
json.dump({"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"name": n}, "geometry": mapping(g)} for n, g in feats.items() if not g.is_empty]},
    open(HERE / "rif.geojson", "w"), ensure_ascii=False)
for n, g in feats.items():
    print(n, g.geom_type, [round(v, 2) for v in g.bounds] if not g.is_empty else "empty")
