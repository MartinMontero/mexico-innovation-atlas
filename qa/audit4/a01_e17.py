"""E17: Atitalaquia (13.3.03) and the 10 km national grid. Independent of pipeline.builders.

Grid definition (re-implemented from the published meta, not imported): Mexico Albers (meta.crs), pointy-top,
spacing d = 10 000 m, axial (q, r) -> x = d (q + r/2), y = 1.5 (d / sqrt 3) r.
"""
import csv
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from collections import Counter, defaultdict

import numpy as np
import shapely
from pyproj import CRS, Transformer
from shapely import wkb
from shapely.ops import transform as shp_transform

from common import OUT, PROC, RAW, WEB, iter_rows, jdump, jload, mg_municipalities

grid = jload(WEB / "hex_national.json")
meta, cols = grid["meta"], grid["columns"]
D = meta["spacing_m"]
S = D / math.sqrt(3)
ALB = CRS.from_proj4(meta["crs"])
res = {}

# --- raw geometry -------------------------------------------------------------------------------------
muns, prj = mg_municipalities()
MG = CRS.from_wkt(prj)
alb_to_mg = Transformer.from_crs(ALB, MG, always_xy=True)
mg_to_alb = Transformer.from_crs(MG, ALB, always_xy=True)
ids = list(muns)
geoms = [wkb.loads(muns[k][1]) for k in ids]
tree = shapely.STRtree(geoms)

# Metro membership from the raw SEDATU list (Metrópolis de México 2020)
members = defaultdict(list)
for r in csv.DictReader(open(RAW / "sedatu/metropolis2020/municipios_tipologia.csv", encoding="utf-8-sig")):
    members[r["clave_metropoli"]].append(f"{int(r['clave_compuesta_municipio']):05d}")
metro_of = {m: k for k, v in members.items() for m in v}
res["metros_in_sedatu"] = len(members)
# Municipalities created after 2020 (in MG 2024, not in ITER 2020's municipal list) are reported, not guessed.
iter_muns = set()
for r in iter_rows():
    if r["MUN"] != "000" and r["LOC"] == "0000":
        iter_muns.add(r["ENTIDAD"].zfill(2) + r["MUN"].zfill(3))
new_muns = sorted(set(ids) - iter_muns)
res["mg2024_municipalities_not_in_iter2020"] = new_muns

# --- check 1: no hex centre inside 13010 or 13074 -----------------------------------------------------
target = ["13010", "13074"]
union_mg = shapely.union_all([geoms[ids.index(k)] for k in target])
union_alb = shp_transform(lambda x, y, z=None: mg_to_alb.transform(x, y), union_mg)
minx, miny, maxx, maxy = union_alb.bounds
cand = []
for r in range(math.floor(miny / (1.5 * S)) - 2, math.ceil(maxy / (1.5 * S)) + 3):
    for q in range(math.floor(minx / D - r / 2) - 2, math.ceil(maxx / D - r / 2) + 3):
        cand.append((q, r, D * (q + r / 2), 1.5 * S * r))
cx = np.array([c[2] for c in cand]); cy = np.array([c[3] for c in cand])
mx, my = alb_to_mg.transform(cx, cy)
inside = [cand[i][:2] for i in range(len(cand)) if union_mg.contains(shapely.Point(mx[i], my[i]))]
res["check1_lattice_points_tested"] = len(cand)
res["check1_centres_inside_13010_13074"] = inside
res["check1_area_km2"] = round(union_alb.area / 1e6, 2)

# --- label every published hex from raw polygons -----------------------------------------------------
q = np.array(cols["q"]); r_ = np.array(cols["r"])
x = D * (q + r_ / 2.0); y = 1.5 * S * r_
hx, hy = (np.asarray(v) for v in alb_to_mg.transform(x, y))
pts = shapely.points(hx, hy)
pi, gi = tree.query(pts, predicate="within")
cd_raw = np.full(len(q), None, dtype=object)
for a, b in zip(pi, gi):
    cd_raw[a] = ids[b]
pub_cd = np.array(cols["cd"], dtype=object)
pub_cma = np.array([c if c else None for c in cols["cma"]], dtype=object)
res["hexes"] = len(q)
res["hex_centre_in_no_raw_polygon"] = int(sum(1 for v in cd_raw if v is None))
res["cd_mismatch_where_raw_has_label"] = int(sum(1 for a, b in zip(cd_raw, pub_cd) if a is not None and a != b))

# successors: post-2020 municipalities take the metro of the municipality they were split from (audit 3);
# read the published successor list only to explain differences, and report it.
succ = {}
for f in jload(PROC / "boundaries" / "metro.geojson")["features"]:
    p = f["properties"]
    for c in p.get("successors", []):
        succ[c] = p["metro_id"]
res["published_successors"] = succ
lab = pub_cd  # municipality label per hex (published; raw agreement measured above)
cma_mine = np.array([metro_of.get(c) or succ.get(c) for c in lab], dtype=object)
diff = [(int(q[i]), int(r_[i]), lab[i], cma_mine[i], pub_cma[i]) for i in range(len(q)) if cma_mine[i] != pub_cma[i]]
res["cma_label_differences"] = diff
own_mine = Counter(c for c in cma_mine if c)
own_pub = Counter(c for c in pub_cma if c)
res["metros_owning_a_hex_by_membership"] = len(own_mine)
res["metros_owning_a_hex_published"] = len(own_pub)
res["metros_without_member_hex"] = sorted(set(members) - set(own_mine))
res["metros_without_any_published_hex"] = sorted(set(members) - set(own_pub))
res["metros_whose_hex_count_changed"] = {k: (own_mine.get(k, 0), own_pub.get(k, 0)) for k in set(own_mine) | set(own_pub)
                                         if own_mine.get(k, 0) != own_pub.get(k, 0)}

# --- check 2: the given hex is the nearest free hex to the representative point ----------------------
largest = max(getattr(union_alb, "geoms", [union_alb]), key=lambda p: p.area)
rp = largest.representative_point()
free = np.array([c is None for c in cma_mine])  # outside every metro by membership
d2 = np.where(free, (x - rp.x) ** 2 + (y - rp.y) ** 2, np.inf)
order = np.argsort(d2)[:5]
res["rep_point_alb_raw_polygons"] = [round(rp.x, 1), round(rp.y, 1)]
res["nearest_free_hexes"] = [{"q": int(q[i]), "r": int(r_[i]), "cd": lab[i], "cd_raw": cd_raw[i],
                              "dist_km": round(math.sqrt(d2[i]) / 1000, 3)} for i in order]
# Also with the published simplified metro polygon's representative point (what the builder uses)
from pyproj import Transformer as T2
from shapely.geometry import shape

ll_to_alb = T2.from_crs("EPSG:4326", ALB, always_xy=True)
for f in jload(PROC / "boundaries" / "metro.geojson")["features"]:
    if f["properties"]["metro_id"] == "13.3.03":
        g = shp_transform(lambda a, b, z=None: ll_to_alb.transform(a, b), shape(f["geometry"]))
        lg = max(getattr(g, "geoms", [g]), key=lambda p: p.area)
        rp2 = lg.representative_point()
        d22 = np.where(free, (x - rp2.x) ** 2 + (y - rp2.y) ** 2, np.inf)
        i = int(np.argmin(d22))
        res["nearest_free_from_published_polygon"] = {"q": int(q[i]), "r": int(r_[i]), "cd": lab[i],
                                                      "dist_km": round(math.sqrt(d22[i]) / 1000, 3)}
res["meta_metro_nearest_hex"] = meta.get("metro_nearest_hex")

# --- check 3: Atitalaquia's figures are member sums only ---------------------------------------------
pop = {}
for row in iter_rows():
    if row["LOC"] == "0000" and row["MUN"] != "000":
        pop[row["ENTIDAD"].zfill(2) + row["MUN"].zfill(3)] = int(row["POBTOT"])
cma_proc = {c["id"]: c for c in jload(PROC / "metrics" / "cma.json")}
reg_web = {c["id"]: c for c in jload(WEB / "regions.json")["cma"]}
a = cma_proc["13.3.03"]["metrics"]; w = reg_web["13.3.03"]["metrics"]
res["atitalaquia_pop_iter_members"] = pop["13010"] + pop["13074"]
res["atitalaquia_pop_iter_with_13005"] = pop["13010"] + pop["13074"] + pop["13005"]
res["atitalaquia_pop_processed"] = a["population"]["value"]
res["atitalaquia_pop_web"] = w["population"]["value"]
res["atitalaquia_members_web"] = (reg_web["13.3.03"].get("members") or w.get("member_municipalities", {}).get("value"))
res["atitalaquia_metric_values"] = {k: v.get("value") for k, v in a.items()}

for k, v in res.items():
    s = str(v)
    print(k, ":", s[:600])
jdump(res, "a01_e17.json")
