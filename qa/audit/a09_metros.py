"""Independent metro-level re-derivation for all 92 metros (superset of the 16 canaries + 10 auditor picks) and
comparison with regions.json level cma. Membership from the PDF re-parse (a02), not from the bundle.
Output qa/audit/out/metros_check.json"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
L = lambda n: json.loads((O / n).read_text(encoding="utf-8"))
xw = L("crosswalk_audit.json"); it = L("iter_totals.json"); ce = L("ce_totals.json"); den = L("denue_large.json")
oa = json.loads((ROOT / "data/raw/openalex/metro_distinct_works_2021_2025.json").read_text(encoding="utf-8"))
oa = {m["metro_id"]: m for m in oa["metros"]}
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
pub = {r["id"]: r for r in reg["cma"]}
res, rows = {}, []
for mid, x in xw.items():
    mem = x["final_members"]
    miss_iter = [m for m in mem if m not in it["mun"]]
    miss_ce = [m for m in mem if m not in ce["mun"]]
    pop = sum(it["mun"][m]["POBTOT"] for m in mem if m in it["mun"])
    vi = sum(it["mun"][m]["VPH_INTER"] for m in mem if m in it["mun"])
    tv = sum(it["mun"][m]["TVIVPARHAB"] for m in mem if m in it["mun"])
    ue = sum(ce["mun"][m]["ue"] for m in mem if m in ce["mun"])
    a131 = [ce["mun"][m]["a131a"] for m in mem if m in ce["mun"]]
    h001 = sum(ce["mun"][m]["h001a"] for m in mem if m in ce["mun"])
    ki = sum((ce["mun"][m]["ki"].get(k) or 0) for m in mem if m in ce["mun"] for k in ("51", "54", "334"))
    ki_missing = [(m, k) for m in mem if m in ce["mun"] for k in ("51", "54", "334") if ce["mun"][m]["ki"].get(k) is None]
    large = sum(den["large_excl_61_62_93"].get(m, 0) for m in mem)
    o = oa.get(mid)
    vacb = None if any(a is None for a in a131) else sum(a131)
    d = {"population": pop, "member_municipalities": len(mem),
         "household_internet_pct": 100 * vi / tv,
         "business_locations": ue, "business_locations_per_1k": 1000 * ue / pop,
         "ki_business_locations_per_1k": 1000 * ki / pop,
         "vacb_mmxn": vacb, "vacb_per_worker": (vacb * 1e6 / h001) if vacb is not None else None,
         "large_employer_locations_per_10k": 1e4 * large / pop, "large_count": large,
         "science_works_2021_2025": o["distinct_works_2021_2025"] if o else None,
         "science_top10_share_pct": (100 * o["distinct_top10pct_works_2021_2025"] / o["distinct_works_2021_2025"]) if o and o["distinct_works_2021_2025"] >= 500 else None,
         "ai_works_2021_2025": o["distinct_ai_works_2021_2025"] if o else None,
         "ai_works_share_pct": (100 * o["distinct_ai_works_2021_2025"] / o["distinct_works_2021_2025"]) if o and o["distinct_works_2021_2025"] >= 500 else None,
         "_miss_iter": miss_iter, "_miss_ce": miss_ce, "_ki_rows_absent": ki_missing, "_pdf_pop": None,
         "_oa_coverage": o["coverage_pct"] if o else None}
    res[mid] = d
TOL = {"population": 0, "member_municipalities": 0, "household_internet_pct": 0.005, "business_locations": 0,
       "business_locations_per_1k": 0.005, "ki_business_locations_per_1k": 0.0005, "vacb_mmxn": 0.05,
       "vacb_per_worker": 1, "large_employer_locations_per_10k": 0.0005, "science_works_2021_2025": 0,
       "science_top10_share_pct": 0.005, "ai_works_2021_2025": 0, "ai_works_share_pct": 0.005}
for mid, d in res.items():
    p = pub[mid]
    for k, tol in TOL.items():
        m = p["metrics"].get(k) or {"value": None, "status": "(key absent)", "year": None, "note": None}
        pv, mine = m["value"], d[k]
        if pv is None and mine is None:
            v = "PASS"
        elif pv is None or mine is None:
            v = "FAIL"
        else:
            v = "PASS" if abs(pv - mine) <= tol + 1e-9 else "FAIL"
        rows.append({"id": mid, "name": p["name"], "type": p["metro_type"], "metric": k, "published": pv, "rederived": mine,
                     "verdict": v, "status": m["status"], "year": m["year"], "note": m.get("note")})
json.dump({"derived": res, "rows": rows}, open(O / "metros_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
fails = [r for r in rows if r["verdict"] != "PASS"]
print("metro checks:", len(rows), "fails:", len(fails))
for r in fails: print(r)
print("members missing in ITER:", {k: v["_miss_iter"] for k, v in res.items() if v["_miss_iter"]})
print("members missing in CE:", {k: v["_miss_ce"] for k, v in res.items() if v["_miss_ce"]})
print("metros where a KI row is absent for some member:", sum(1 for v in res.values() if v["_ki_rows_absent"]))
