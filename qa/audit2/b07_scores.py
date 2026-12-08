"""Audit 2, step 7 (adapted from audit-1 a15; recomputes percentiles from the bundle values that b03/b05 verified against raw). scores.json: peer sets (70 ZM+MM metros, 32 states; no zona conurbada), mid-rank percentiles
p = 100 * (n_below + 0.5 * n_equal_including_self) / n over regions with status ok, stage = mean of available
indicator percentiles, break rule (stage >= 20 below an adjacent prior stage that is > 50)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
sc = json.loads((ROOT / "web/public/data/scores.json").read_text(encoding="utf-8"))
STAGES = {"science": ["science_works_per_100k", "science_top10_share_pct", "research_funding_per_capita", "research_chairs_per_100k"],
          "patents": ["patents_per_100k"], "startups": ["ki_business_locations_per_1k", "business_opening_rate"],
          "scaleup": ["vc_per_capita", "large_employer_locations_per_10k"]}
out = {}
for lvl in ("cma", "er"):
    peers = [r for r in reg[lvl] if r.get("peer_set")]
    ids_scored = [r["id"] for r in sc[lvl]["regions"]]
    zc_in = [r["id"] for r in reg[lvl] if r.get("metro_type") == "ZC" and r["id"] in ids_scored]
    pct = {}
    for ind in sorted({i for v in STAGES.values() for i in v}):
        vals = {r["id"]: r["metrics"][ind]["value"] for r in peers if r["metrics"].get(ind, {}).get("status") == "ok"}
        n = len(vals)
        for k, v in vals.items():
            below = sum(1 for x in vals.values() if x < v); eq = sum(1 for x in vals.values() if x == v)
            pct[(k, ind)] = round(100 * (below + 0.5 * eq) / n, 2)
    mism, stage_mism, break_mism = [], [], []
    for r in sc[lvl]["regions"]:
        my_stage = {}
        for st, inds in STAGES.items():
            got = r["stages"][st]["indicators"]
            mine = {i: pct[(r["id"], i)] for i in inds if (r["id"], i) in pct}
            for i in set(got) | set(mine):
                if abs((got.get(i) or -999) - (mine.get(i) or -999)) > 0.011:
                    mism.append((r["id"], i, got.get(i), mine.get(i)))
            ms = round(sum(mine.values()) / len(mine), 2) if mine else None
            my_stage[st] = ms
            gs = r["stages"][st]["score"]
            if (gs is None) != (ms is None) or (gs is not None and abs(gs - ms) > 0.011):
                stage_mism.append((r["id"], st, gs, ms))
        order = ["science", "patents", "startups", "scaleup"]
        mybreaks = []
        for a, b in zip(order, order[1:]):
            if my_stage[a] is not None and my_stage[b] is not None and my_stage[a] > 50 and my_stage[a] - my_stage[b] >= 20:
                mybreaks.append((a, b))
        if sorted(mybreaks) != sorted((x["from"], x["to"]) for x in r["track1"]["breaks"]):
            break_mism.append((r["id"], mybreaks, r["track1"]["breaks"]))
    out[lvl] = {"scored": len(ids_scored), "peers": len(peers), "zc_scored": zc_in,
                "indicator_pct_mismatches": mism[:30], "n_indicator_mismatch": len(mism),
                "stage_mismatches": stage_mism[:30], "n_stage_mismatch": len(stage_mism),
                "break_mismatches": break_mism[:30], "n_break_mismatch": len(break_mism),
                "outcomes": sorted({r["track1"]["outcome"]["label"] for r in sc[lvl]["regions"]})}
json.dump(out, open(ROOT / "qa/audit2/out/scores_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])
