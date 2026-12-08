"""Queried OpenAlex institutions whose coordinates fall in a different state from their own geo.region text."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shapely
from pyproj import CRS, Transformer
from shapely import wkb

from common import RAW, fold, jdump, jload, mg_municipalities, state_names

inst = {i["id"].rsplit("/", 1)[1]: i for i in jload(RAW / "openalex/institutions_mx.json")}
M = jload(RAW / "openalex/metro_distinct_works_2021_2025.json")
S = jload(RAW / "openalex/state_distinct_works_2021_2025.json")
queried = {}
for r in M["metros"]:
    for k in r["queried_ids"]:
        queried.setdefault(k, set()).add(("metro", r["metro_id"], r["name"], r["distinct_works_2021_2025"]))
for r in S["states"]:
    for k in r["queried_ids"]:
        queried.setdefault(k, set()).add(("state", r["state_id"], r["name"], r["distinct_works_2021_2025"]))
names = state_names()
by_fold = {fold(v): k for k, v in names.items()}
by_fold.update({"mexico city": "09", "state of mexico": "15", "mexico": "15", "michoacan": "16", "veracruz": "30",
                "coahuila": "05", "nuevo leon": "19", "queretaro": "22", "san luis potosi": "24", "yucatan": "31",
                "baja california sur": "03", "distrito federal": "09", "ciudad de mexico": "09"})
muns, prj = mg_municipalities()
ids = list(muns)
geoms = [wkb.loads(muns[k][1]) for k in ids]
tree = shapely.STRtree(geoms)
to_mg = Transformer.from_crs("EPSG:4326", CRS.from_wkt(prj), always_xy=True)
out, unknown = [], set()
for k, where in queried.items():
    g = inst[k]["geo"]
    x, y = to_mg.transform(g["longitude"], g["latitude"])
    hit = tree.query(shapely.Point(x, y), predicate="within")
    st = ids[hit[0]][:2] if len(hit) else None
    rs = by_fold.get(fold(g.get("region")))
    if rs is None:
        unknown.add(g.get("region"))
        continue
    if rs != st:
        own = sum(c["works_count"] for c in inst[k]["counts_by_year"] if 2021 <= c["year"] <= 2025)
        out.append({"id": k, "name": inst[k]["display_name"], "type": inst[k]["type"], "geo_city": g.get("city"),
                    "geo_region_text": g.get("region"), "region_state": rs, "coordinate_state": st,
                    "own_2021_2025": own, "counted_in": sorted(where)})
out.sort(key=lambda r: -r["own_2021_2025"])
for r in out:
    print(json.dumps(r, ensure_ascii=False))
print("unknown region strings:", unknown)
jdump({"mismatches": out, "unknown_regions": sorted(map(str, unknown))}, "a02b_geocode_region.json")
