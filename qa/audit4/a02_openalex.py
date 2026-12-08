"""Government rule (O11/O18) and the 2026-12-08 OpenAlex refresh. Independent of pipeline/.

The raw distinct-works files hold OpenAlex API counts (group queries), not work lists, so a distinct count cannot be
re-counted offline. What this script re-derives from data/raw:
  * each institution's region, by point-in-polygon of its OpenAlex geocode on the raw MG 2024 municipalities and
    the raw SEDATU membership list;
  * each government body's treatment at metro and state level against the register;
  * own works 2021-2025 per institution from counts_by_year, and the bounds a distinct count must respect:
    max(own works of the queried institutions) <= distinct <= sum(own works);
  * the published (processed, web) figures against the raw files, and against the previous build (git HEAD).
"""
import csv
import json
import pathlib
import subprocess
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shapely
from pyproj import CRS, Transformer
from shapely import wkb

from common import PROC, RAW, ROOT, WEB, jdump, jload, mg_municipalities

res = {}
reg = jload(ROOT / "pipeline/reference/government_sites.json")["bodies"]
inst = {i["id"].rsplit("/", 1)[1]: i for i in jload(RAW / "openalex/institutions_mx.json")}
M = jload(RAW / "openalex/metro_distinct_works_2021_2025.json")
S = jload(RAW / "openalex/state_distinct_works_2021_2025.json")


def own(i):
    return sum(c["works_count"] for c in inst[i].get("counts_by_year", []) if 2021 <= c["year"] <= 2025)


# --- place every institution from its geocode -----------------------------------------------------------
muns, prj = mg_municipalities()
ids = list(muns)
geoms = [wkb.loads(muns[k][1]) for k in ids]
tree = shapely.STRtree(geoms)
to_mg = Transformer.from_crs("EPSG:4326", CRS.from_wkt(prj), always_xy=True)
members = {}
for r in csv.DictReader(open(RAW / "sedatu/metropolis2020/municipios_tipologia.csv", encoding="utf-8-sig")):
    members[f"{int(r['clave_compuesta_municipio']):05d}"] = r["clave_metropoli"]
succ = {c: f["properties"]["metro_id"] for f in jload(PROC / "boundaries/metro.geojson")["features"]
        for c in f["properties"].get("successors", [])}
place = {}
for k, i in inst.items():
    g = i.get("geo") or {}
    if g.get("latitude") is None:
        place[k] = (None, None)
        continue
    x, y = to_mg.transform(g["longitude"], g["latitude"])
    hit = tree.query(shapely.Point(x, y), predicate="within")
    cd = ids[hit[0]] if len(hit) else None
    place[k] = (cd, members.get(cd) or succ.get(cd) if cd else None)

m_queried = {r["metro_id"]: set(r["queried_ids"]) for r in M["metros"]}
s_queried = {r["state_id"]: set(r["queried_ids"]) for r in S["states"]}
where_m = defaultdict(set)
for m, q in m_queried.items():
    for i in q:
        where_m[i].add(m)
where_s = defaultdict(set)
for s, q in s_queried.items():
    for i in q:
        where_s[i].add(s)

# --- register: each body's treatment --------------------------------------------------------------------
rows = []
for k, b in reg.items():
    cd, metro = place.get(k, (None, None))
    i = inst.get(k)
    rows.append({
        "id": k, "name": b["name"], "rule": b["rule"], "evidence": b["evidence"][:90],
        "openalex_type": i and i["type"], "geo_city": i and (i.get("geo") or {}).get("city"),
        "geo_mun": cd, "geo_state": cd[:2] if cd else None, "geo_metro": metro, "own_2021_2025": own(k) if i else None,
        "in_metro_queried": sorted(where_m.get(k, [])), "in_state_queried": sorted(where_s.get(k, [])),
        "metro_file": "excluded" if k in M["government_excluded"] else "credited" if k in M["government_credited"] else "-",
        "state_file": "excluded" if k in S["government_excluded"] else "credited" if k in S["government_credited"] else "-",
    })
problems = []
for r in rows:
    if r["rule"] == "metro":
        ok = r["in_metro_queried"] == [r["geo_metro"]] and r["in_state_queried"] == [r["geo_state"]]
    elif r["rule"] == "state":
        ok = not r["in_metro_queried"] and (r["in_state_queried"] == [r["geo_state"]] or (r["own_2021_2025"] or 0) == 0)
    else:
        ok = not r["in_metro_queried"] and not r["in_state_queried"]
    r["treatment_matches_rule"] = ok
    if not ok:
        problems.append(r)
res["register_bodies"] = len(rows)
res["register_by_rule"] = {k: sum(1 for r in rows if r["rule"] == k) for k in ("metro", "state", "national")}
res["register_rows"] = rows
res["register_treatment_problems"] = problems
res["state_rule_evidence_is_name_only"] = sum(1 for r in rows if r["rule"] == "state" and "(name)" in r["evidence"])

# --- every government-typed record: where is it counted? -------------------------------------------------
gov = [k for k, i in inst.items() if i["type"] == "government"]
counted_gov = []
for k in gov:
    if k in reg:
        continue
    if where_m.get(k) or where_s.get(k):
        counted_gov.append({"id": k, "name": inst[k]["display_name"], "own": own(k), "metro": sorted(where_m.get(k, [])),
                            "state": sorted(where_s.get(k, [])), "geo_metro": place[k][1]})
res["government_records"] = len(gov)
res["government_not_in_register_but_counted"] = sorted(counted_gov, key=lambda r: -r["own"])
for lvl, F, W in (("metro", M, where_m), ("state", S, where_s)):
    ex = F["government_excluded"]
    res[f"{lvl}_excluded_n"] = len(ex)
    res[f"{lvl}_excluded_total_published"] = F["government_excluded_total_works_2021_2025"]
    res[f"{lvl}_excluded_total_recomputed_own"] = sum(own(k) for k in ex)
    res[f"{lvl}_excluded_own_field_sum"] = sum(v["own_works_2021_2025"] for v in ex.values())
    res[f"{lvl}_excluded_but_queried"] = sorted(k for k in ex if W.get(k))
    res[f"{lvl}_credited_n"] = len(F["government_credited"])
    res[f"{lvl}_credited_not_queried"] = sorted(k for k in F["government_credited"] if not W.get(k) and own(k) > 0)
# national (rule national) totals at both levels
nat = [k for k, b in reg.items() if b["rule"] == "national"]
res["register_national_in_both_excluded_lists"] = all(k in M["government_excluded"] and k in S["government_excluded"] for k in nat)

# --- queried ids vs geocode placement (metro membership and state) ---------------------------------------
mis_m = [(k, m, place.get(k)) for k, ms in where_m.items() for m in ms if place.get(k, (None, None))[1] != m]
mis_s = [(k, s, place.get(k)) for k, ss in where_s.items() for s in ss if (place.get(k, (None, None))[0] or "")[:2] != s]
res["metro_queried_not_in_own_metro"] = mis_m
res["state_queried_not_in_own_state"] = mis_s

# --- bounds and published values --------------------------------------------------------------------------
cma = {r["id"]: r for r in jload(PROC / "metrics/cma.json")}
er = {r["id"]: r for r in jload(PROC / "metrics/er.json")}
webr = jload(WEB / "regions.json")
wc = {r["id"]: r for r in webr["cma"]}
we = {r["id"]: r for r in webr["er"]}


def head_json(path):
    out = subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{path}"], capture_output=True)
    return json.loads(out.stdout.decode("utf-8"))


h_cma = {r["id"]: r for r in head_json("data/processed/metrics/cma.json")}
h_er = {r["id"]: r for r in head_json("data/processed/metrics/er.json")}
bounds, compare = [], []
for lvl, F, key, P, Wb, H in (("metro", M["metros"], "metro_id", cma, wc, h_cma), ("state", S["states"], "state_id", er, we, h_er)):
    for r in F:
        q = r["queried_ids"]
        owns = [own(k) for k in q]
        lo, hi = max(owns) if owns else 0, sum(owns)
        d = r["distinct_works_2021_2025"]
        if not (lo <= d <= hi):
            bounds.append({"level": lvl, "id": r[key], "name": r["name"], "distinct": d, "max_own": lo, "sum_own": hi,
                           "max_own_inst": inst[q[owns.index(lo)]]["display_name"] if owns else None})
        pid = r[key]
        pv = (P.get(pid, {}).get("metrics", {}).get("science_works_2021_2025") or {}).get("value")
        wv = (Wb.get(pid, {}).get("metrics", {}).get("science_works_2021_2025") or {}).get("value")
        hv = (H.get(pid, {}).get("metrics", {}).get("science_works_2021_2025") or {}).get("value")
        compare.append({"level": lvl, "id": pid, "raw": d, "processed": pv, "web": wv, "head_processed": hv})
res["distinct_outside_bounds"] = bounds
res["raw_vs_processed_mismatch"] = [c for c in compare if c["raw"] != c["processed"] or (c["web"] is not None and c["web"] != c["raw"])]
res["changed_since_head"] = sum(1 for c in compare if c["head_processed"] != c["raw"])
res["unchanged_since_head"] = sum(1 for c in compare if c["head_processed"] == c["raw"])
big = sorted((c for c in compare if c["head_processed"]), key=lambda c: -abs(c["raw"] - c["head_processed"]) / c["head_processed"])
res["largest_relative_changes"] = big[:12]
res["totals"] = {"metro_sum_raw": sum(c["raw"] for c in compare if c["level"] == "metro"),
                 "metro_sum_head": sum(c["head_processed"] or 0 for c in compare if c["level"] == "metro"),
                 "state_sum_raw": sum(c["raw"] for c in compare if c["level"] == "state"),
                 "state_sum_head": sum(c["head_processed"] or 0 for c in compare if c["level"] == "state")}
# per-100k recompute for 2 metros and 2 states
pick = {"metro": ["09.1.01", "14.1.01"], "state": ["09", "19"]}
chk = []
for lvl, ids_ in pick.items():
    for pid in ids_:
        P = cma if lvl == "metro" else er
        m = P[pid]["metrics"]
        d = m["science_works_2021_2025"]["value"]
        pop = m["population_mean_2021_2025"]["value"]
        chk.append({"level": lvl, "id": pid, "name": P[pid]["name"], "distinct": d, "pop_mean": pop,
                    "per100k_recomputed": round(d / pop * 1e5, 2), "per100k_published": m["science_works_per_100k"]["value"]})
res["per100k_checks"] = chk
res["method_text_has_works_filter"] = "authorships.institutions.id" in M["method"] and "DISTINCT" in M["method"]
res["generated_at"] = {"metro": M["generated_at"], "state": S["generated_at"]}

for k, v in res.items():
    if k == "register_rows":
        continue
    print(k, ":", json.dumps(v, ensure_ascii=False, default=str)[:900])
jdump(res, "a02_openalex.json")
