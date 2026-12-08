"""E15/m11: hex labels against unsimplified MG 2024 municipalities (no pipeline imports).

For every hex centre (x, y in meta.crs) of data/processed/hex/hex_national.json and the four insets:
project to the MG CRS, find every 00mun polygon that covers it (STRtree + covers), and compare with cd.
Check pr == cd[:2], er == pr, cma == metro(cd) where metro() maps published members (crosswalk.json) and the
successors joined in qa/audit3/out/successors_audit.json (independent derivation), and that every one of the
92 metros has at least one hex. Then compare the web bundle columns with the processed labels by (q, r).
"""
import json
import sys
import pathlib
from collections import Counter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import ROOT, OUT, load_geoms, jdump  # noqa: E402

import numpy as np
import shapely
from pyproj import CRS, Transformer
from shapely.strtree import STRtree

muns, prj = load_geoms()
ids = list(muns)
geoms = [muns[k][1] for k in ids]
tree = STRtree(geoms)
xw = json.load(open(ROOT / "data/processed/metro/crosswalk.json", encoding="utf-8"))["metros"]
metro_of = {c: m["metro_id"] for m in xw for c in m["members"]}
mine_succ = json.load(open(OUT / "successors_audit.json", encoding="utf-8"))["successors"]
for k, v in mine_succ.items():
    if v["joined_metro"]:
        metro_of[k] = v["joined_metro"]
all_metros = {m["metro_id"] for m in xw}
print("metros in crosswalk:", len(all_metros), " successor joins used:",
      {k: v["joined_metro"] for k, v in mine_succ.items() if v["joined_metro"]})

report = {}
for fname in ["hex_national.json", "hex_inset_centro.json", "hex_inset_bajio.json", "hex_inset_noreste.json",
              "hex_inset_occidente.json"]:
    d = json.load(open(ROOT / "data/processed/hex" / fname, encoding="utf-8"))
    hx = d["hexes"]
    tr = Transformer.from_crs(CRS.from_proj4(d["meta"]["crs"]), CRS.from_wkt(prj), always_xy=True)
    x, y = tr.transform(np.array([h["x"] for h in hx]), np.array([h["y"] for h in hx]))
    pts = shapely.points(np.asarray(x), np.asarray(y))
    pi, gi = tree.query(pts, predicate="covered_by")  # pts[pi] covered_by geoms[gi]
    hits = [[] for _ in hx]
    for a, b in zip(pi, gi):
        hits[a].append(ids[b])
    outside = [i for i, h in enumerate(hits) if not h]
    multi = [i for i, h in enumerate(hits) if len(h) > 1]
    cd_diff = [i for i, h in enumerate(hits) if h and hx[i]["cd"] not in h]
    cd_diff_unique = [i for i, h in enumerate(hits) if len(h) == 1 and hx[i]["cd"] != h[0]]
    pr_diff = [i for i, h in enumerate(hx) if h["cd"] is None or h["pr"] != h["cd"][:2]]
    er_diff = [i for i, h in enumerate(hx) if h["er"] != h["pr"]]
    cma_diff = [i for i, h in enumerate(hx) if h["cma"] != metro_of.get(h["cd"])]
    # hexes outside every municipality: how far from their labelled municipality?
    out_detail = []
    for i in outside:
        g = muns[hx[i]["cd"]][1] if hx[i]["cd"] in muns else None
        out_detail.append({"q": hx[i]["q"], "r": hx[i]["r"], "cd": hx[i]["cd"], "pr": hx[i]["pr"],
                           "cma": hx[i]["cma"], "dist_to_cd_m": round(g.distance(pts[i]), 1) if g else None})
    cma_count = Counter(h["cma"] for h in hx if h["cma"])
    rep = {"hexes": len(hx), "centres_outside_every_municipality": len(outside),
           "centres_in_more_than_one": len(multi), "cd_differs_from_polygon": len(cd_diff),
           "cd_differs_unique_hit": len(cd_diff_unique), "pr_ne_cd_prefix": len(pr_diff), "er_ne_pr": len(er_diff),
           "cma_ne_metro_of_cd": len(cma_diff),
           "examples_cd_diff": [{"q": hx[i]["q"], "r": hx[i]["r"], "cd": hx[i]["cd"], "polygon": hits[i]} for i in cd_diff[:20]],
           "examples_cma_diff": [{"q": hx[i]["q"], "r": hx[i]["r"], "cd": hx[i]["cd"], "cma": hx[i]["cma"],
                                  "expected": metro_of.get(hx[i]["cd"])} for i in cma_diff[:20]],
           "outside_detail": out_detail, "max_outside_dist_m": max((o["dist_to_cd_m"] or 0 for o in out_detail), default=0),
           "successor_hexes": {k: sum(1 for h in hx if h["cd"] == k) for k in mine_succ}}
    if fname == "hex_national.json":
        rep["metros_with_hex"] = len(set(cma_count))
        rep["metros_without_hex"] = sorted(all_metros - set(cma_count))
        rep["cities_entries"] = len(d["cities"])
        rep["cities_missing"] = sorted(all_metros - set(d["cities"]))
        own = {(h["q"], h["r"]): h["cma"] for h in hx}
        rep["city_hex_not_own_metro"] = sorted(k for k, c in d["cities"].items() if own.get((c["q"], c["r"])) != k)
        # web bundle
        w = json.load(open(ROOT / "web/public/data" / fname, encoding="utf-8"))["columns"]
        wmap = {(q, r): (pr, er, cd, cma) for q, r, pr, er, cd, cma in zip(w["q"], w["r"], w["pr"], w["er"], w["cd"], w["cma"])}
        pmap = {(h["q"], h["r"]): (h["pr"], h["er"], h["cd"], h["cma"]) for h in hx}
        rep["web_hexes"] = len(wmap)
        rep["web_label_mismatches"] = sum(1 for k in pmap if wmap.get(k) != pmap[k])
        rep["web_only"] = len(set(wmap) - set(pmap))
    else:
        w = json.load(open(ROOT / "web/public/data" / fname, encoding="utf-8"))["columns"]
        wmap = {(q, r): (pr, er, cd, cma) for q, r, pr, er, cd, cma in zip(w["q"], w["r"], w["pr"], w["er"], w["cd"], w["cma"])}
        pmap = {(h["q"], h["r"]): (h["pr"], h["er"], h["cd"], h["cma"]) for h in hx}
        rep["web_label_mismatches"] = sum(1 for k in pmap if wmap.get(k) != pmap[k]) + len(set(wmap) - set(pmap))
    report[fname] = rep
    print(fname, {k: v for k, v in rep.items() if not k.startswith(("examples", "outside_detail"))})
    if rep["examples_cd_diff"]:
        print("   cd diff examples:", rep["examples_cd_diff"][:10])
    if rep["examples_cma_diff"]:
        print("   cma diff examples:", rep["examples_cma_diff"][:10])
    if out_detail:
        print("   outside-every-municipality detail (first 10):", out_detail[:10])
jdump(report, "hex_labels_audit.json")
