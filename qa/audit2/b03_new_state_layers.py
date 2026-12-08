"""Audit 2, step 3: compare the published intl_patents and research_chairs state values with the auditor's own counts.

Inputs (auditor outputs only): qa/audit2/out/regpat_counts.json (b01), snii_counts.json (b02), conapo_state_year.json
(b00_a07). The state-code mapping for REGPAT is checked against REGPAT_REGIONS.txt labels; the SNII state names are
mapped by the auditor's own table (normalised names).
Output: qa/audit2/out/new_layers_check.json
Run: .venv/Scripts/python -I -X utf8 qa/audit2/b03_new_state_layers.py
"""
import csv, json, pathlib, re, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit2/out"
L = lambda n: json.loads((O / n).read_text(encoding="utf-8"))
rp, sn, cp = L("regpat_counts.json"), L("snii_counts.json"), L("conapo_state_year.json")
pop = lambda s, y: cp["pop"][f"{int(s)}|{y}"]
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
er = {r["id"]: r for r in reg["er"]}
pr = {r["id"]: r for r in reg["pr"]}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


# --- REGPAT label mapping: ME<ss> label vs bundle state name
labels = {}
with open(ROOT / "data/raw/oecd/OECD_REGPAT_202608/REGPAT_REGIONS.txt", encoding="utf-8-sig", newline="") as f:
    for r in csv.reader(f, delimiter="|"):
        if r and r[0] == "MX":
            labels[r[3]] = r[4]
LBL_ALIAS = {"bajacalifornianorte": "bajacalifornia", "federaldistrictmx": "ciudaddemexico", "mexico": "mexico",
             "coahuila": "coahuiladezaragoza", "michoacan": "michoacandeocampo", "veracruz": "veracruzdeignaciodelallave"}
NAME_ALIAS = {"coahuiladezaragoza": "coahuila", "michoacandeocampo": "michoacan", "veracruzdeignaciodelallave": "veracruz",
              "estadodemexico": "mexico"}
mapping_rows = []
for s in sorted(er):
    lab = labels.get("ME" + s)
    a, b = norm(lab), norm(er[s]["name"])
    ok = a == b or LBL_ALIAS.get(a) == b or NAME_ALIAS.get(b) == a or (a == "bajacalifornianorte" and b == "bajacalifornia") \
        or (a == "federaldistrictmx" and b == "ciudaddemexico")
    mapping_rows.append({"code": "ME" + s, "regpat_label": lab, "bundle_name": er[s]["name"], "match": ok})

rows = []


def cmp(level, sid, metric, mine, tol):
    m = (er if level == "er" else pr)[sid]["metrics"].get(metric)
    pv = m["value"] if m else None
    if pv is None and mine is None:
        v = "PASS"
    elif pv is None or mine is None:
        v = "FAIL"
    else:
        v = "PASS" if abs(pv - mine) <= tol + 1e-9 else "FAIL"
    rows.append({"level": level, "id": sid, "name": er[sid]["name"], "metric": metric, "published": pv,
                 "rederived": mine, "verdict": v, "status": m["status"] if m else "(absent)", "year": m["year"] if m else None})


derived = {}
for kind, metric, (lo, hi) in (("pct", "pct_patents_per_100k", (2019, 2023)), ("epo", "epo_patents_per_100k", (2018, 2022))):
    sy = rp[kind]["state_year_weight"]
    for s in sorted(er):
        yrs = range(lo, hi + 1)
        annual = sum(sy[s].get(str(y), 0.0) for y in yrs) / len(yrs)
        mpop = sum(pop(s, y) for y in yrs) / len(yrs)
        val = round(1e5 * annual / mpop, 3)
        derived.setdefault(s, {})[kind] = {"annual_mean_fractional": annual, "mean_pop": mpop, "per_100k": val,
                                          "window_rows": rp[kind]["rows_by_state_window"].get(s, 0)}
        cmp("er", s, metric, val, 0.0005)  # pr records carry only 6 PIBE/CONAPO metrics by design; lens reads er

SN_ALIAS = {"estadodemexico": "mexico", "coahuila": "coahuiladezaragoza", "michoacan": "michoacandeocampo",
            "veracruz": "veracruzdeignaciodelallave"}
name2id = {norm(r["name"]): k for k, r in er.items()}
for k, v in list(name2id.items()):
    for a, b in SN_ALIAS.items():
        if k == b:
            name2id[a] = v
snii = {}
unmapped = {}
for ent, c in sn["entidad"].items():
    k = name2id.get(norm(ent))
    if k is None:
        unmapped[ent] = c
    else:
        snii[k] = snii.get(k, 0) + c
for s in sorted(er):
    cnt = snii.get(s, 0)
    p26 = pop(s, 2026)
    derived[s]["snii"] = {"count": cnt, "pop2026": p26, "per_100k": round(1e5 * cnt / p26, 2)}
    cmp("er", s, "research_chairs", cnt, 0)
    cmp("er", s, "research_chairs_per_100k", round(1e5 * cnt / p26, 2), 0.005)

# national checks
tot = {k: {"mx_window": sum(float(v) for y, v in rp[k]["mx_weight_by_year"].items() if lo <= int(y) <= hi),
           "unplaced_window": sum(float(v) for y, v in rp[k]["unplaced_weight_by_year"].items() if lo <= int(y) <= hi)}
       for k, (lo, hi) in (("pct", (2019, 2023)), ("epo", (2018, 2022)))}
for k in tot:
    tot[k]["unplaced_share_pct"] = 100 * tot[k]["unplaced_window"] / tot[k]["mx_window"]

# metros must be N/A with a reason
metro_rows = []
for r in reg["cma"]:
    for mkey in ("pct_patents_per_100k", "epo_patents_per_100k", "research_chairs_per_100k", "research_chairs"):
        m = r["metrics"].get(mkey)
        ok = m is not None and m["value"] is None and m["status"] == "na" and bool(m.get("note"))
        metro_rows.append({"id": r["id"], "metric": mkey, "ok": ok, "status": m["status"] if m else None})

out_pr_keys = sorted(reg["pr"][0]["metrics"])
zeros = [r for r in rows if r["published"] == 0 and r["level"] == "er"]
out = {"mapping": mapping_rows, "rows": rows, "derived": derived, "snii_unmapped": unmapped, "national": tot,
       "metro_na": {"checks": len(metro_rows), "fail": [r for r in metro_rows if not r["ok"]]},
       "published_zeros": zeros, "pr_metric_keys": out_pr_keys,
       "is_estimated_true": [(r["id"], k) for lvl in ("er", "pr", "cma") for r in reg[lvl] for k, m in r["metrics"].items()
                             if m.get("is_estimated")]}
(O / "new_layers_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("mapping mismatches:", [m for m in mapping_rows if not m["match"]])
f = [r for r in rows if r["verdict"] != "PASS"]
print("checks", len(rows), "fails", len(f))
for r in f[:40]:
    print(r)
print("SNII unmapped:", unmapped)
print("national:", tot)
print("metro na checks", len(metro_rows), "fail", len(out["metro_na"]["fail"]))
print("zeros:", [(r["id"], r["name"], r["metric"], derived[r["id"]].get("pct" if "pct" in r["metric"] else "epo", {}).get("window_rows")) for r in zeros])
print("is_estimated true:", out["is_estimated_true"][:5])
for s in sorted(er):
    d = derived[s]
    print(s, er[s]["name"], d["pct"]["per_100k"], d["epo"]["per_100k"], d["snii"]["count"], d["snii"]["per_100k"])
