"""Hand-made US border shapes 1783-1861 for the atlas (the historical-basemaps snapshots jump from 1815 to 1878).

Outlines come from Natural Earth admin-1 (US states); the treaty lines between acquisitions are traced by hand
(approximate: Mississippi River, the 49th parallel, the Continental Divide, the Adams-Onis line of 1819,
the Rio Grande and the Gila). Writes assets/geo/custom_borders.geojson. Names start with '@'.
usage: python3 make_borders.py <ne_50m_admin_1_states_provinces.geojson>
"""
import json, sys
from pathlib import Path
from shapely.geometry import shape, Polygon, mapping
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parents[3] / ".claude/skills/complete-history-studio/assets/geo/custom_borders.geojson"
gj = json.load(open(sys.argv[1]))
ST = {f["properties"]["name"]: shape(f["geometry"]) for f in gj["features"] if f["properties"].get("admin") == "United States of America"}
L48 = unary_union([g for n, g in ST.items() if n not in ("Alaska", "Hawaii")]).buffer(0)

# Mississippi River, mouth to source, then due north to the 49th parallel (1783/1818 line)
MISS = [(-89.2, 29.0), (-90.07, 29.95), (-91.15, 30.45), (-91.6, 31.0), (-91.4, 31.5), (-91.05, 32.3), (-91.15, 33.4), (-90.6, 34.6),
        (-90.05, 35.15), (-89.5, 36.5), (-89.15, 37.0), (-90.2, 38.6), (-91.4, 40.4), (-90.6, 41.5), (-91.2, 43.0), (-91.8, 44.4),
        (-93.2, 44.95), (-94.3, 46.3), (-95.2, 47.24), (-95.2, 49.0)]
EAST = Polygon(MISS + [(-95.2, 50), (-60, 50), (-60, 24), (-89.2, 24)])
# Adams-Onis line (1819): Sabine, Red River, 100th meridian, Arkansas River, north to 42N
AO = [(-93.85, 29.6), (-93.7, 31.0), (-94.04, 32.0), (-94.04, 33.55), (-95.5, 33.9), (-97.0, 33.75), (-98.5, 34.1), (-100.0, 34.56),
      (-100.0, 37.8), (-101.5, 37.95), (-103.0, 38.1), (-104.6, 38.25), (-105.3, 38.45), (-106.3, 39.2), (-106.3, 42.0)]
# Continental Divide, 49N down to 42N
DIV = [(-113.9, 49.0), (-112.8, 47.5), (-112.4, 46.0), (-111.0, 44.6), (-109.8, 43.6), (-109.0, 42.0)]
LP = Polygon(MISS + [(-113.9, 49.0)] + DIV[1:] + [(-106.3, 42.0)] + AO[::-1] + [(-93.85, 28.0), (-89.2, 28.0)]).buffer(0)
# Rio Grande, mouth to source
RIO = [(-97.15, 25.95), (-99.5, 27.5), (-100.9, 29.35), (-102.7, 29.8), (-104.4, 29.6), (-106.45, 31.75), (-106.8, 32.5),
       (-106.65, 35.1), (-106.1, 36.1), (-105.7, 37.0), (-106.9, 37.8)]
TXP = Polygon(AO + [(-106.9, 42.0)] + RIO[::-1] + [(-97.0, 25.0), (-93.85, 25.0)]).buffer(0)
ORP = Polygon([(-126, 49.0)] + DIV + [(-126, 42.0)]).buffer(0)
# Gadsden Purchase (1853): south of the Gila, west of the Rio Grande; the real border comes from the state outlines
GADS = Polygon([(-114.6, 32.72), (-113.5, 32.95), (-112.3, 33.2), (-110.8, 33.0), (-109.3, 32.75), (-108.6, 33.0), (-106.8, 32.5),
                (-106.45, 31.75), (-106.45, 30.0), (-115.5, 30.0), (-115.5, 32.72)]).buffer(0)

F = {}
F["@US1783"] = (L48 & EAST) - ST["Florida"]
F["@FLORIDA"] = ST["Florida"]
F["@LOUISIANA"] = (L48 & LP) - EAST
F["@TEXAS"] = (L48 & (TXP | ST["Texas"])) - F["@LOUISIANA"]
F["@OREGON"] = L48 & ORP
F["@GADSDEN"] = L48 & GADS
F["@CESSION"] = L48 - unary_union([F[k] for k in ("@US1783", "@FLORIDA", "@LOUISIANA", "@TEXAS", "@OREGON", "@GADSDEN")])
F["@US1803"] = unary_union([F["@US1783"], F["@LOUISIANA"]])
F["@US1819"] = unary_union([F["@US1803"], F["@FLORIDA"]])
F["@US1845"] = unary_union([F["@US1819"], F["@TEXAS"]])
F["@US1846"] = unary_union([F["@US1845"], F["@OREGON"]])
F["@US1848"] = unary_union([F["@US1846"], F["@CESSION"]])
F["@US1861"] = L48
# Mexico: 1836-48 = modern Mexico (1880 snapshot) + the Cession + the Gadsden strip; 1821-36 also Texas
mx = unary_union([shape(f["geometry"]) for f in json.load(open(Path.home() / ".hds/borders/world_1880.geojson"))["features"]
                  if f["properties"].get("NAME") == "Mexico"]).buffer(0)
F["@MEXICO1836"] = unary_union([mx, F["@CESSION"], F["@GADSDEN"]]) - F["@TEXAS"]
F["@MEXICO1821"] = unary_union([F["@MEXICO1836"], F["@TEXAS"]])
F["@MEXICO1848"] = unary_union([mx, F["@GADSDEN"]])
# free, slave, seceded (1860-61)
SLAVE = ["Delaware", "Maryland", "Virginia", "West Virginia", "North Carolina", "South Carolina", "Georgia", "Florida", "Alabama",
         "Mississippi", "Louisiana", "Texas", "Arkansas", "Tennessee", "Kentucky", "Missouri"]
FREE = ["California", "Oregon", "Maine", "New Hampshire", "Vermont", "Massachusetts", "Rhode Island", "Connecticut", "New York",
        "New Jersey", "Pennsylvania", "Ohio", "Indiana", "Illinois", "Michigan", "Wisconsin", "Minnesota", "Iowa"]  # Kansas: January 1861
CSA7 = ["South Carolina", "Mississippi", "Florida", "Alabama", "Georgia", "Louisiana", "Texas"]
F["@SLAVE1860"] = unary_union([ST[n] for n in SLAVE])
F["@FREE1860"] = unary_union([ST[n] for n in FREE])
F["@CSA1861"] = unary_union([ST[n] for n in CSA7])
F["@UNION1861"] = L48 - F["@CSA1861"]
F["@KANSAS"] = ST["Kansas"]
F["@SC"] = ST["South Carolina"]
# Missouri Compromise (1820): free and slave parts of the Louisiana Purchase, split at 36 30' (Missouri itself slave)
F["@MO_SLAVE"] = unary_union([F["@US1819"] & Polygon([(-120, 36.5), (-80, 36.5), (-80, 20), (-120, 20)]) - EAST, ST["Missouri"]])
for k in list(F):
    # closing (grow, then shrink) seals the hairline gaps between pieces from different sources
    F[k] = F[k].buffer(0.06).buffer(-0.06).simplify(0.03, preserve_topology=True)
OUT.write_text(json.dumps({"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"NAME": k}, "geometry": mapping(g)} for k, g in F.items()]}, separators=(",", ":")))
for k, g in F.items(): print(k, round(g.area, 1), g.geom_type)
print(OUT, OUT.stat().st_size)
