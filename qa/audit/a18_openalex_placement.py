"""OpenAlex attribution check (no network): each institution id that a metro/state query used (queried_ids in the raw
files) is placed by its OpenAlex geocode with the auditor's own point-in-polygon on MG 2024 municipalities and the
auditor's PDF metro membership. Checks: queried ids sit inside the region; no government/umbrella/unlocated id is
queried; the 14 'no institutions located here' metros really have no eligible geocoded institution; the 100-id cap."""
import io, json, zipfile, pathlib, collections
import shapefile, pyproj
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
xw = json.loads((O / "crosswalk_audit.json").read_text(encoding="utf-8"))
mun2metro = {m: mid for mid, x in xw.items() for m in x["final_members"]}
inst = json.loads((ROOT / "data/raw/openalex/institutions_mx.json").read_text(encoding="utf-8"))
mw = json.loads((ROOT / "data/raw/openalex/metro_distinct_works_2021_2025.json").read_text(encoding="utf-8"))
sw = json.loads((ROOT / "data/raw/openalex/state_distinct_works_2021_2025.json").read_text(encoding="utf-8"))
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
z = zipfile.ZipFile(ROOT / "data/raw/inegi/mg2024/mg_2024_integrado.zip")
sf = shapefile.Reader(shp=io.BytesIO(z.read("conjunto_de_datos/00mun.shp")), shx=io.BytesIO(z.read("conjunto_de_datos/00mun.shx")),
                      dbf=io.BytesIO(z.read("conjunto_de_datos/00mun.dbf")), encoding="latin-1")
fields = [f[0] for f in sf.fields[1:]]
geoms, codes = [], []
for s in sf.iterShapeRecords():
    geoms.append(shape(s.shape.__geo_interface__)); codes.append(dict(zip(fields, s.record))["CVEGEO"])
tree = STRtree(geoms)
tr = pyproj.Transformer.from_crs("EPSG:4326", pyproj.CRS.from_wkt(z.read("conjunto_de_datos/00mun.prj").decode("latin-1")), always_xy=True)
place = {}
for i in inst:
    iid = i["id"].rsplit("/", 1)[-1]; g = i.get("geo") or {}
    if g.get("latitude") is None:
        place[iid] = None; continue
    X, Y = tr.transform(g["longitude"], g["latitude"])
    hit = [codes[j] for j in tree.query(Point(X, Y), predicate="within")]
    place[iid] = hit[0] if hit else None
excluded = set(mw["umbrellas_excluded"]) | set(mw["government_excluded"]) | set(mw["unlocated_excluded"])
res = {"institutions": len(inst), "placed_in_a_municipality": sum(1 for v in place.values() if v)}
bad_m, excl_q, cap = [], [], []
for m in mw["metros"]:
    for q in m["queried_ids"]:
        mm = mun2metro.get(place.get(q)) if place.get(q) else None
        if mm != m["metro_id"]:
            bad_m.append((m["metro_id"], q, place.get(q), mm))
        if q in excluded:
            excl_q.append((m["metro_id"], q))
    if m["institutions"] > m["institutions_queried"]:
        cap.append((m["metro_id"], m["name"], m["institutions"], m["institutions_queried"], m["coverage_pct"]))
bad_s = []
for s in sw["states"]:
    for q in s["queried_ids"]:
        if not place.get(q) or place[q][:2] != s["state_id"]:
            bad_s.append((s["state_id"], q, place.get(q)))
        if q in excluded:
            excl_q.append((s["state_id"], q))
    if s["institutions"] > s["institutions_queried"]:
        cap.append((s["state_id"], s["name"], s["institutions"], s["institutions_queried"], s["coverage_pct"]))
res["metro_queried_ids_outside_metro"] = bad_m
res["state_queried_ids_outside_state"] = bad_s
res["excluded_ids_that_were_queried"] = excl_q
res["regions_hitting_100_id_cap"] = cap
# metros with N/A science: any eligible institution geocoded inside?
eligible_by_metro = collections.defaultdict(list)
for i in inst:
    iid = i["id"].rsplit("/", 1)[-1]
    if iid in excluded or not place.get(iid):
        continue
    mm = mun2metro.get(place[iid])
    if mm:
        eligible_by_metro[mm].append((iid, i["display_name"], i.get("type")))
na_metros = [r["id"] for r in reg["cma"] if "science_works_2021_2025" not in r["metrics"]]
res["na_metros_with_eligible_institution"] = {m: eligible_by_metro.get(m) for m in na_metros if eligible_by_metro.get(m)}
res["metros_with_institutions_but_not_in_raw"] = sorted(set(eligible_by_metro) - {m["metro_id"] for m in mw["metros"]})
gov_out_of_capital = [(k, v["display_name"], v["own_works_2021_2025"], v.get("geocoded_metro")) for k, v in mw["government_excluded"].items()]
res["government_excluded_count"] = len(gov_out_of_capital)
res["government_excluded_top_research_bodies"] = sorted(gov_out_of_capital, key=lambda t: -t[2])[:15]
json.dump(res, open(O / "openalex_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items()}, ensure_ascii=False, indent=1)[:5000])
