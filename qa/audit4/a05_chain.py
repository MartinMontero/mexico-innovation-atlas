"""Innovation chain by state (O17). Re-implements SPEC §5.2-5.3 from data/processed/metrics/er.json, without
importing pipeline.builders.score_pipeline."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import PROC, WEB, jdump, jload

STAGES = {"science": ["science_works_per_100k", "science_top10_share_pct", "research_funding_per_capita",
                      "research_chairs_per_100k"],
          "patents": ["patents_per_100k"],
          "startups": ["ki_business_locations_per_1k", "business_opening_rate"],
          "scaleup": ["vc_per_capita", "large_employer_locations_per_10k"]}
ORDER = list(STAGES)


def pct(vals):
    xs = list(vals.values())
    n = len(xs)
    return {k: 100 * (sum(x < v for x in xs) + 0.5 * sum(x == v for x in xs)) / n for k, v in vals.items()}


def run(level):
    regions = [r for r in jload(PROC / f"metrics/{level}.json") if r.get("peer_set")]
    P = {}
    for inds in STAGES.values():
        for i in inds + ["pct_patents_per_100k"]:
            vals = {r["id"]: r["metrics"][i]["value"] for r in regions
                    if i in r["metrics"] and r["metrics"][i]["status"] == "ok" and r["metrics"][i]["value"] is not None}
            P[i] = pct(vals) if len(vals) >= 3 else {}
    out = {}
    for r in regions:
        sc = {}
        for st, inds in STAGES.items():
            used = [P[i][r["id"]] for i in inds if r["id"] in P[i]]
            if st == "patents" and not used and r["id"] in P["pct_patents_per_100k"]:
                used = [P["pct_patents_per_100k"][r["id"]]]
            sc[st] = sum(used) / len(used) if used else None
        breaks = [(a, b, sc[a] - sc[b]) for a, b in zip(ORDER, ORDER[1:])
                  if sc[a] is not None and sc[b] is not None and sc[a] > 50 and sc[a] - sc[b] >= 20]
        missing = [s for s in ORDER if sc[s] is None]
        if missing:
            o = "not computable"
        elif any(b[0] in ("science", "patents") for b in breaks):
            o = "Science ahead of startups"
        elif any(b[0] == "startups" for b in breaks):
            o = "Startups ahead of scaleups"
        elif sc["scaleup"] >= sc["science"] + 20 and sc["science"] <= 50:
            o = "Growth ahead of research"
        elif all(sc[s] > 60 for s in ORDER):
            o = "Chain works"
        else:
            o = "Low across stages / No clear break"
        out[r["id"]] = {"name": r["name"], "scores": {k: (round(v, 2) if v is not None else None) for k, v in sc.items()},
                        "breaks": [(a, b, round(d, 2)) for a, b, d in breaks], "outcome": o, "missing": missing,
                        "pct": {i: round(P[i][r["id"]], 2) for inds in STAGES.values() for i in inds if r["id"] in P[i]}}
    return out


res = {}
pub = {lvl: {r["id"]: r for r in jload(PROC / f"scores/{lvl}.json")["regions"]} for lvl in ("er", "cma")}
web = {lvl: {r["id"]: r for r in jload(WEB / "scores.json")[lvl]["regions"]} for lvl in ("er", "cma")}
for lvl in ("er", "cma"):
    mine = run(lvl)
    mism = []
    for k, m in mine.items():
        p = pub[lvl][k]
        ps = {s: p["stages"][s]["score"] for s in ORDER}
        if any((ps[s] is None) != (m["scores"][s] is None) or (ps[s] is not None and abs(ps[s] - m["scores"][s]) > 0.011) for s in ORDER) \
                or p["track1"]["outcome"]["label"] != m["outcome"] or web[lvl][k]["track1"] != p["track1"]:
            mism.append({"id": k, "mine": m, "published": {"scores": ps, "track1": p["track1"]}})
    res[f"{lvl}_regions"] = len(mine)
    res[f"{lvl}_mismatches"] = mism
    res[f"{lvl}_outcomes"] = {}
    for m in mine.values():
        res[f"{lvl}_outcomes"][m["outcome"]] = res[f"{lvl}_outcomes"].get(m["outcome"], 0) + 1
    if lvl == "er":
        res["detail"] = {k: mine[k] for k in ("01", "14", "09", "07")}
        res["stand_in_used"] = [k for k, p in pub["er"].items() if p["stages"]["patents"].get("stand_in")]
        # sensitivity: outcome without SECIHTI funding, and without patents (as before IMPI)
    else:
        res["cma_patents_stage"] = sorted({json.dumps(pub["cma"][k]["stages"]["patents"]) for k in mine})
        res["cma_missing_stages"] = sorted({json.dumps(pub["cma"][k]["track1"]["outcome"]) for k in mine})
# sensitivity of state outcomes to the funding indicator (owner question: may the science layer keep it?)
saved = STAGES["science"][:]
STAGES["science"] = [i for i in saved if i != "research_funding_per_capita"]
nofund = run("er")
STAGES["science"] = saved
with_f = run("er")
res["outcome_changes_without_funding"] = {k: (with_f[k]["outcome"], nofund[k]["outcome"]) for k in with_f
                                          if with_f[k]["outcome"] != nofund[k]["outcome"]}
for k, v in res.items():
    print(k, ":", json.dumps(v, ensure_ascii=False)[:1500])
jdump(res, "a05_chain.json")
