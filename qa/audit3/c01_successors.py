"""E16: re-derive post-2020 municipalities ("successors") and their 2020 parents from raw ITER 2020 + MG 2024.

Independent method: successor set = MG 2024 00mun CVEGEO not among ITER 2020 municipal totals (LOC == "0000",
MUN != "000", ENTIDAD != "00"). Every ITER locality row (LOC not 0000/9998/9999) with coordinates is projected
to the MG CRS and tested with `covers` (boundary inclusive) against ALL successor polygons (any state, STRtree).
Parent = 2020 municipality with most POBTOT inside. Join when share >= 0.5 and parent is a published member.
Writes out/successors_audit.json and compares with data/processed/metro/successors.json.
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import ROOT, load_geoms, iter_rows, dms_to_deg, jdump  # noqa: E402

import numpy as np
import shapely
from pyproj import CRS, Transformer

muns, prj = load_geoms()
rows = list(iter_rows())
mun20 = {r["ENTIDAD"] + r["MUN"]: r for r in rows if r["LOC"] == "0000" and r["MUN"] != "000" and r["ENTIDAD"] != "00"}
mg_keys = set(muns)
new = sorted(mg_keys - set(mun20))
gone = sorted(set(mun20) - mg_keys)
print("MG 2024 municipalities:", len(mg_keys), " ITER 2020 municipal totals:", len(mun20))
print("successors (in MG 2024, no ITER total):", new)
print("ITER 2020 municipalities absent from MG 2024:", gone)

tr = Transformer.from_crs("EPSG:4326", CRS.from_wkt(prj), always_xy=True)
loc = [r for r in rows if r["LOC"] not in ("0000", "9998", "9999") and r["MUN"] != "000" and r["ENTIDAD"] != "00"]
lon = np.array([dms_to_deg(r["LONGITUD"]) if r["LONGITUD"] else np.nan for r in loc], dtype=float)
lat = np.array([dms_to_deg(r["LATITUD"]) if r["LATITUD"] else np.nan for r in loc], dtype=float)
bad = int(np.isnan(lon).sum() + np.isnan(lat).sum())
print("locality rows:", len(loc), " missing/unparsed coordinate fields:", bad)
x, y = tr.transform(lon, lat)
x, y = np.asarray(x), np.asarray(y)

tally = {k: {} for k in new}
nostar = 0
for k in new:
    g = muns[k][1]
    shapely.prepare(g)
    minx, miny, maxx, maxy = g.bounds
    idx = np.nonzero((x >= minx) & (x <= maxx) & (y >= miny) & (y <= maxy))[0]
    inside = idx[shapely.covers(g, shapely.points(x[idx], y[idx]))]
    for i in inside:
        r = loc[i]
        p = r["POBTOT"]
        if not p.isdigit():
            nostar += 1
            continue
        t = tally[k].setdefault(r["ENTIDAD"] + r["MUN"], [0, 0])
        t[0] += 1
        t[1] += int(p)
print("localities inside successors with non-numeric POBTOT:", nostar)

xw = json.load(open(ROOT / "data/processed/metro/crosswalk.json", encoding="utf-8"))
member_metro = {c: m["metro_id"] for m in xw["metros"] for c in m["members"]}
pub = json.load(open(ROOT / "data/processed/metro/successors.json", encoding="utf-8"))["successors"]
res, diffs = {}, []
for k in new:
    tot = sum(v[1] for v in tally[k].values())
    parent = max(tally[k], key=lambda c: tally[k][c][1]) if tally[k] else None
    share = round(tally[k][parent][1] / tot, 4) if tot else None
    metro = member_metro.get(parent) if share is not None and share >= 0.5 else None
    res[k] = {"name": muns[k][0], "parent": parent, "parent_name": mun20[parent]["NOM_MUN"] if parent else None,
              "share": share, "pop_2020_inside": tot, "by_2020_mun": tally[k],
              "parent_metro": member_metro.get(parent), "joined_metro": metro,
              "other_member_metros_in_polygon": sorted({member_metro[c] for c in tally[k] if c in member_metro} - {metro})}
    p = pub.get(k)
    if p is None:
        diffs.append((k, "missing from published successors.json"))
        continue
    for a, b, lab in ((parent, p["parent"], "parent"), (share, p["parent_share_pop_2020"], "share"),
                      (tot, p["pop_2020_inside"], "pop_inside"), (metro, p["metro_id"], "metro_id")):
        if a != b:
            diffs.append((k, lab, a, b))
    for c, (n, pp) in tally[k].items():
        q = p["by_2020_municipality"].get(c)
        if not q or q["localities"] != n or q["pop_2020"] != pp:
            diffs.append((k, "by_mun", c, (n, pp), q))
for k in pub:
    if k not in res:
        diffs.append((k, "published but not derived"))
for k, v in res.items():
    print(k, v["name"], "parent", v["parent"], v["parent_name"], "share", v["share"], "inside", v["pop_2020_inside"],
          "parent metro", v["parent_metro"], "joined", v["joined_metro"], "other metros", v["other_member_metros_in_polygon"])
print("differences vs published:", diffs or "none")
jdump({"successors": res, "differences": diffs, "iter_missing_from_mg": gone}, "successors_audit.json")
