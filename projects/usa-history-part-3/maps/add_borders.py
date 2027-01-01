"""Civil War border shapes (1861-1865) added to the skill's custom_borders.geojson. Names start with '@'.

State outlines from Natural Earth admin-1; Virginia includes West Virginia until 1863. The 1863 split follows
whole states (Texas, Arkansas and Louisiana west of the Mississippi), so it is approximate.
usage: python3 add_borders.py <ne_50m_admin_1_states_provinces.geojson>
"""
import json, sys
from pathlib import Path
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parents[3] / ".claude/skills/complete-history-studio/assets/geo/custom_borders.geojson"
gj = json.load(open(sys.argv[1]))
ST = {f["properties"]["name"]: shape(f["geometry"]) for f in gj["features"] if f["properties"].get("admin") == "United States of America"}
L48 = unary_union([g for n, g in ST.items() if n not in ("Alaska", "Hawaii")]).buffer(0)
U = lambda names: unary_union([ST[n] for n in names])
CSA11 = ["South Carolina", "Mississippi", "Florida", "Alabama", "Georgia", "Louisiana", "Texas", "Virginia", "West Virginia",
         "Arkansas", "North Carolina", "Tennessee"]
F = {}
F["@CSA11"] = U(CSA11)
F["@BORDER4"] = U(["Delaware", "Maryland", "Kentucky", "Missouri"])
F["@UNION1861B"] = L48 - F["@CSA11"]
F["@WV"] = ST["West Virginia"]
F["@CSA_WEST"] = U(["Texas", "Arkansas", "Louisiana"])
F["@CSA_EAST"] = U(["South Carolina", "Mississippi", "Florida", "Alabama", "Georgia", "Virginia", "North Carolina", "Tennessee"])
F["@UNION1863"] = L48 - F["@CSA_WEST"] - F["@CSA_EAST"]
F["@GEORGIA"] = ST["Georgia"]
F["@VIRGINIA"] = ST["Virginia"]
F["@SOUTH1877"] = U(["South Carolina", "Mississippi", "Florida", "Alabama", "Georgia", "Louisiana", "Texas", "Virginia",
                     "Arkansas", "North Carolina", "Tennessee"])
F["@DISPUTED1876"] = U(["South Carolina", "Florida", "Louisiana"])
F["@L48"] = L48
data = json.loads(OUT.read_text())
data["features"] = [f for f in data["features"] if f["properties"]["NAME"] not in F]
for k, g in F.items():
    g = g.buffer(0.06).buffer(-0.06).simplify(0.03, preserve_topology=True)
    data["features"].append({"type": "Feature", "properties": {"NAME": k}, "geometry": mapping(g)})
    print(k, round(g.area, 1), g.geom_type)
OUT.write_text(json.dumps(data, separators=(",", ":")))
print(OUT, OUT.stat().st_size)
