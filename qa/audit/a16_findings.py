"""Re-derive every number, name and ratio in web/public/data/findings.json from the auditor's own outputs
(states_check.json, metros_check.json, crosswalk/peer sets) and print the comparison."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
st = json.loads((O / "states_check.json").read_text(encoding="utf-8"))["derived"]
me = json.loads((O / "metros_check.json").read_text(encoding="utf-8"))["derived"]
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
names = {r["id"]: r["name"] for r in reg["cma"]}
mtype = {r["id"]: r["metro_type"] for r in reg["cma"]}
fd = json.loads((ROOT / "web/public/data/findings.json").read_text(encoding="utf-8"))
out = {}
def ext(key, peers):
    vals = {k: v[key] for k, v in peers.items() if v.get(key) is not None}
    lo = min(vals, key=vals.get); hi = max(vals, key=vals.get)
    return hi, vals[hi], lo, vals[lo], vals[hi] / vals[lo]
out["gdp_per_capita_range"] = ext("gdp_per_capita", st) + (st["04"]["mining_share_vab_pct"],)
out["science_range"] = ext("science_works_per_100k", st)
out["internet_range"] = ext("household_internet_pct", st)
peer = {k: v for k, v in me.items() if mtype[k] != "ZC"}
out["ki_density_range_peer70"] = ext("ki_business_locations_per_1k", peer)
out["ki_density_range_all92"] = ext("ki_business_locations_per_1k", me)
for k, v in out.items():
    print(k, [(names.get(x, st.get(x, {}).get("name", x)) if isinstance(x, str) else round(x, 4)) for x in v])
for f in fd:
    print("--", f["id"], f["highlight"], f["year"]); print("  es:", f["text"]["es"]); print("  en:", f["text"]["en"])
    print("  numbers es:", re.findall(r"\d[\d,]*\.?\d*", f["text"]["es"] + " | " + f["caveat"]["es"]))
    print("  numbers en:", re.findall(r"\d[\d,]*\.?\d*", f["text"]["en"] + " | " + f["caveat"]["en"]))
json.dump({k: list(v) for k, v in out.items()}, open(O / "findings_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
