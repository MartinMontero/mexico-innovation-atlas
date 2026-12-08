"""Audit 2 (adapted from audit-1 a14). map_features.json: (1) every metro has a city hex and its yields equal the regions.json values (no zero for N/A);
(2) wonders = top 25 education institutions by citations received 2021-2025 (OpenAlex counts_by_year.cited_by_count),
umbrella / government / unlocated excluded, recomputed from data/raw/openalex/institutions_mx.json."""
import json, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parents[2]
mf = json.loads((ROOT / "web/public/data/map_features.json").read_text(encoding="utf-8"))
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
pub = {r["id"]: r for r in reg["cma"]}
cities = mf["cities"]
res = {"cities": len(cities), "metros_without_city": sorted(set(pub) - {c["id"] for c in cities})}
bad = []
yield_keys = collections.Counter()
for c in cities:
    for y, v in c["yields"].items():
        yield_keys[(y, v["metric"])] += 1
        m = pub[c["id"]]["metrics"].get(v["metric"])
        pv = m["value"] if m else None
        if pv != v["value"] or (m and m["status"] != v["status"]):
            bad.append((c["id"], y, v["metric"], v["value"], v["status"], pv, m["status"] if m else "(absent)"))
        if v["value"] == 0 and (not m or m["status"] != "ok"):
            bad.append(("ZERO-FOR-NA", c["id"], y))
res["yield_metrics"] = {f"{k[0]}:{k[1]}": n for k, n in yield_keys.items()}
res["yield_mismatches"] = bad
# wonders
inst = json.loads((ROOT / "data/raw/openalex/institutions_mx.json").read_text(encoding="utf-8"))
mw = json.loads((ROOT / "data/raw/openalex/metro_distinct_works_2021_2025.json").read_text(encoding="utf-8"))
excl = set(mw["umbrellas_excluded"]) | set(mw["government_excluded"]) | set(mw["unlocated_excluded"] if isinstance(mw["unlocated_excluded"], (dict, list)) else [])
cands = []
for i in inst:
    iid = i["id"].rsplit("/", 1)[-1]
    if i.get("type") != "education" or iid in excl:
        continue
    cit = sum(y.get("cited_by_count", 0) for y in i.get("counts_by_year", []) if 2021 <= y.get("year", 0) <= 2025)
    cands.append((cit, iid, i["display_name"]))
cands.sort(reverse=True)
mine = [c[1] for c in cands[:25]]
theirs = [w["openalex_id"] for w in mf["wonders"]["items"]]
res["wonders_published"] = len(theirs)
res["wonders_same_order"] = mine == theirs
res["wonders_set_diff"] = {"only_mine": [c for c in cands[:25] if c[1] not in theirs], "only_published": [w for w in mf["wonders"]["items"] if w["openalex_id"] not in mine]}
res["wonder_citation_mismatch"] = [(w["openalex_id"], w["citations_received_2021_2025"], dict((c[1], c[0]) for c in cands).get(w["openalex_id"])) for w in mf["wonders"]["items"] if dict((c[1], c[0]) for c in cands).get(w["openalex_id"]) != w["citations_received_2021_2025"]]
json.dump(res, open(ROOT / "qa/audit2/out/features_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:3000])
