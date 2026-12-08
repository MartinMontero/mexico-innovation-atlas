"""Sensitivity of the state science ranking (works per 100k) to ruling N1: for every state, add back the own works
2021-2025 of government-typed bodies excluded as 'geocoded in a capital metropolis' that sit in that state (an upper
bound: their works may overlap with works already counted). Reports rank changes. Jurisdiction roots stay excluded."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
st = json.loads((O / "states_check.json").read_text(encoding="utf-8"))["derived"]
sw = json.loads((ROOT / "data/raw/openalex/state_distinct_works_2021_2025.json").read_text(encoding="utf-8"))
add = {}
for k, v in sw["government_excluded"].items():
    if v["reason"].startswith("government body") and v.get("geocoded_metro") and v["geocoded_metro"][:2] != "09":
        s = v["geocoded_metro"][:2]
        add.setdefault(s, []).append((v["display_name"], v["own_works_2021_2025"]))
base = {s: d["science_works_per_100k"] for s, d in st.items()}
upper = {s: 1e5 * (d["science_works_2021_2025"] + sum(w for _, w in add.get(s, []))) / d["conapo_mean_2021_2025"] for s, d in st.items()}
rank = lambda m: {s: i + 1 for i, s in enumerate(sorted(m, key=m.get, reverse=True))}
rb, ru = rank(base), rank(upper)
out = [{"state": s, "name": st[s]["name"], "per100k": round(base[s], 1), "upper_bound_per100k": round(upper[s], 1),
        "rank": rb[s], "rank_upper": ru[s], "excluded_bodies": add.get(s, [])} for s in sorted(st, key=lambda s: rb[s]) if add.get(s)]
json.dump(out, open(O / "gov_sensitivity.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in out: print(r)
