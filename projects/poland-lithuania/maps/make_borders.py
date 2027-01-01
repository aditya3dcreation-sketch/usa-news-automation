"""Hand-made border shapes for the Poland-Lithuania film, merged into assets/geo/custom_borders.geojson
(other films' '@' shapes in that file are kept).

@PL_1793      what was left of the Commonwealth after the Second Partition (approximate lines:
              Russia's new border Druya - Pinsk - Zbruch, Prussia's Częstochowa - Rawa - Płock).
@PL_TAKEN1793 what Russia and Prussia took in 1793 (1783 Poland minus @PL_1793).
@PL_TAKEN1772 what the three powers took in 1772 (1715 Commonwealth minus 1783 Poland).
Base shapes: historical-basemaps 1715 'Polish–Lithuanian Commonwealth' and 1783 'Poland'.
"""
import json, sys
from pathlib import Path
from shapely.geometry import shape, mapping, Polygon
from shapely.ops import unary_union
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".claude/skills/complete-history-studio/engine"))
from history import border_file
OUT = Path(__file__).resolve().parents[3] / ".claude/skills/complete-history-studio/assets/geo/custom_borders.geojson"
def state(year, name):
    gj = json.load(open(border_file(year)))
    return unary_union([shape(f["geometry"]).buffer(0) for f in gj["features"] if f["properties"].get("NAME") == name])
PL1715 = state(1715, "Polish–Lithuanian Commonwealth")
PL1783 = state(1783, "Poland")
EAST = [(27.3, 56.6), (26.8, 54.5), (26.1, 52.1), (25.9, 50.5), (26.2, 48.5)]           # Druya - Pinsk - Zbruch
WEST = [(19.2, 50.3), (19.6, 51.0), (20.2, 51.8), (20.3, 52.4), (20.8, 52.8), (21.0, 53.6)]  # Częstochowa - Rawa - Płock
KEEP = Polygon(WEST + [(21.0, 58.0), (27.3, 58.0)] + EAST + [(19.2, 48.5)])
F = {"@PL_1793": PL1783 & KEEP}
F["@PL_TAKEN1793"] = PL1783 - F["@PL_1793"]
F["@PL_TAKEN1772"] = PL1715 - PL1783
for k in list(F):
    F[k] = F[k].buffer(0.05).buffer(-0.05).simplify(0.02, preserve_topology=True)
old = json.loads(OUT.read_text()) if OUT.exists() else {"type": "FeatureCollection", "features": []}
feats = [f for f in old["features"] if f["properties"]["NAME"] not in F]
feats += [{"type": "Feature", "properties": {"NAME": k}, "geometry": mapping(g)} for k, g in F.items()]
OUT.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")))
for k, g in F.items(): print(k, round(g.area, 2), g.geom_type)
print(len(feats), "shapes in", OUT)
