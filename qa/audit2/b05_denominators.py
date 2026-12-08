"""Audit 2, step 5: CONAPO municipal projections (pobproy_quinq1.csv) and every ratio that now uses them, for all 92
metros and all 32 states, plus the unchanged state/metro metrics (re-run of audit-1 a08/a09 logic on the new bundle).

Own inputs only: data/raw/conapo/municipal/pobproy_quinq1.csv (read here), qa/audit2/out/{conapo_state_year,
crosswalk_audit, iter_totals, ce_totals, denue_large}.json (b00_* re-runs of audit-1 raw readers), PIBE zip, OpenAlex raw.
Output: qa/audit2/out/denominators_check.json
Run: .venv/Scripts/python -I -X utf8 qa/audit2/b05_denominators.py
"""
import collections, csv, io, json, pathlib, re, unicodedata, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit2/out"
L = lambda n: json.loads((O / n).read_text(encoding="utf-8"))
cp = L("conapo_state_year.json")["pop"]
spop = lambda s, y: cp[f"{int(s)}|{y}"]
xw, it, ce, den = L("crosswalk_audit.json"), L("iter_totals.json"), L("ce_totals.json"), L("denue_large.json")
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))

# ---- municipal projections: both sexes summed
mun = collections.defaultdict(float)
sexes = collections.Counter()
with open(ROOT / "data/raw/conapo/municipal/pobproy_quinq1.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        sexes[r["SEXO"]] += 1
        k = f"{int(r['CLAVE']):05d}"
        mun[(k, int(r["ANO"]))] += float(r["POB_TOTAL"])
        if k[:2] != f"{int(r['CLAVE_ENT']):02d}":
            raise SystemExit("CLAVE/CLAVE_ENT mismatch " + k)
munids = sorted({k for k, _ in mun})
years = sorted({y for _, y in mun})
mpop = lambda m, y: mun.get((m, y))

# state reconciliation for every year present in both
recon = []
for y in years:
    for s in range(1, 33):
        ss = f"{s:02d}"
        a = sum(v for (k, yy), v in mun.items() if yy == y and k[:2] == ss)
        b = cp.get(f"{s}|{y}")
        if b is not None:
            recon.append({"state": ss, "year": y, "municipal_sum": a, "state_projection": b, "diff": a - b})
max_abs_diff = max(abs(r["diff"]) for r in recon)
nat = {y: sum(v for (k, yy), v in mun.items() if yy == y) for y in (2020, 2023, 2025, 2026)}

# municipalities in membership / ITER / MG not in CONAPO file
members = {m for x in xw.values() for m in x["final_members"]}
missing_members = sorted(m for m in members if (m, 2025) not in mun)
iter_not_in_conapo = sorted(m for m in it["mun"] if (m, 2025) not in mun)
conapo_not_in_iter = sorted(m for m in munids if m not in it["mun"])

oa_m = {m["metro_id"]: m for m in json.loads((ROOT / "data/raw/openalex/metro_distinct_works_2021_2025.json").read_text(encoding="utf-8"))["metros"]}
oa_s = {s["state_id"]: s for s in json.loads((ROOT / "data/raw/openalex/state_distinct_works_2021_2025.json").read_text(encoding="utf-8"))["states"]}

rows = []


def cmp(level, rid, name, metric, mine, tol, pubrec):
    m = pubrec["metrics"].get(metric)
    pv = m["value"] if m else None
    if pv is None and mine is None:
        v = "PASS"
    elif pv is None or mine is None:
        v = "FAIL"
    else:
        v = "PASS" if abs(pv - mine) <= tol + 1e-9 else "FAIL"
    rows.append({"level": level, "id": rid, "name": name, "metric": metric, "published": pv, "rederived": mine,
                 "verdict": v, "status": m["status"] if m else "(absent)", "year": m["year"] if m else None,
                 "note": (m.get("note") or "")[:160] if m else None})


pubc = {r["id"]: r for r in reg["cma"]}
derived_m = {}
for mid, x in xw.items():
    mem = x["final_members"]
    P = lambda y: sum(mpop(m, y) for m in mem)
    pop2020i = sum(it["mun"][m]["POBTOT"] for m in mem)
    mean = sum(P(y) for y in range(2021, 2026)) / 5
    ue = sum(ce["mun"][m]["ue"] for m in mem)
    ki = sum((ce["mun"][m]["ki"].get(k) or 0) for m in mem for k in ("51", "54", "334"))
    a131 = [ce["mun"][m]["a131a"] for m in mem]
    vacb = None if any(a is None for a in a131) else sum(a131)
    h001 = sum(ce["mun"][m]["h001a"] for m in mem)
    large = sum(den["large_excl_61_62_93"].get(m, 0) for m in mem)
    o = oa_m.get(mid)
    w = o["distinct_works_2021_2025"] if o else None
    d = {"population": pop2020i, "population_mean_2021_2025": mean, "population_2025": P(2025), "member_municipalities": len(mem),
         "household_internet_pct": 100 * sum(it["mun"][m]["VPH_INTER"] for m in mem) / sum(it["mun"][m]["TVIVPARHAB"] for m in mem),
         "business_locations": ue, "business_locations_per_1k": 1000 * ue / P(2023),
         "ki_business_locations_per_1k": 1000 * ki / P(2023), "vacb_mmxn": vacb,
         "vacb_per_worker": vacb * 1e6 / h001 if vacb is not None else None,
         "large_employer_locations_per_10k": 1e4 * large / P(2026),
         "science_works_2021_2025": w, "science_works_per_100k": 1e5 * w / mean if w is not None else None,
         "science_top10_share_pct": 100 * o["distinct_top10pct_works_2021_2025"] / w if o and w >= 500 else None,
         "ai_works_2021_2025": o["distinct_ai_works_2021_2025"] if o else None,
         "ai_works_share_pct": 100 * o["distinct_ai_works_2021_2025"] / w if o and w >= 500 else None,
         "_large": large, "_pop2023": P(2023), "_pop2026": P(2026)}
    derived_m[mid] = d
    TOL = {"population": 0, "population_mean_2021_2025": 0.05, "population_2025": 0.5, "member_municipalities": 0,
           "household_internet_pct": 0.005, "business_locations": 0, "business_locations_per_1k": 0.005,
           "ki_business_locations_per_1k": 0.0005, "vacb_mmxn": 0.05, "vacb_per_worker": 1,
           "large_employer_locations_per_10k": 0.0005, "science_works_2021_2025": 0, "science_works_per_100k": 0.005,
           "science_top10_share_pct": 0.005, "ai_works_2021_2025": 0, "ai_works_share_pct": 0.005}
    for k, tol in TOL.items():
        cmp("cma", mid, pubc[mid]["name"], k, d[k], tol, pubc[mid])
    # year labels of the changed ratios
    for k, want in (("business_locations_per_1k", "pop 2023"), ("ki_business_locations_per_1k", "pop 2023"),
                    ("large_employer_locations_per_10k", "pop 2026")):
        y = (pubc[mid]["metrics"].get(k) or {}).get("year") or ""
        rows.append({"level": "cma", "id": mid, "name": pubc[mid]["name"], "metric": k + ":year_label", "published": y,
                     "rederived": want, "verdict": "PASS" if want in y else "FAIL"})
    lg = pubc[mid]["metrics"].get("large_employer_locations_per_10k") or {}
    note_n = re.match(r"(\d+) establishments", lg.get("note") or "")
    rows.append({"level": "cma", "id": mid, "name": pubc[mid]["name"], "metric": "large_count_in_note",
                 "published": int(note_n.group(1)) if note_n else None, "rederived": large,
                 "verdict": "PASS" if note_n and int(note_n.group(1)) == large else "FAIL"})

# ---- states
def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


pube = {r["id"]: r for r in reg["er"]}
pubp = {r["id"]: r for r in reg["pr"]}
ALIAS = {"coahuila": "05", "coahuiladezaragoza": "05", "michoacan": "16", "michoacandeocampo": "16", "veracruz": "30",
         "veracruzdeignaciodelallave": "30", "mexico": "15", "estadodemexico": "15", "ciudaddemexico": "09"}
name2id = {norm(v["name"]): k for k, v in pube.items()}; name2id.update(ALIAS)
z = zipfile.ZipFile(ROOT / "data/raw/inegi/pibe/conjunto_de_datos_pibe_csv.zip")


def pibe(fname):
    rd = list(csv.reader(io.StringIO(z.read("conjunto_de_datos/" + fname).decode("utf-8-sig"))))
    hdr, out = rd[0], {}
    for r in rd[1:]:
        if len(r) < 2 or "|" not in r[0] or r[0].split("|")[0] != "Millones de pesos a precios de 2018":
            continue
        k = name2id.get(norm(r[0].split("|")[-1].replace("<C1>", "").strip()))
        if k:
            out[k] = {hdr[i]: (float(r[i]) if r[i] not in ("", "NA") else None) for i in range(1, len(hdr))}
    return out


pib = pibe("conjunto_de_datos_pibe_actividad_pibe2025_p.csv")
vab = pibe("conjunto_de_datos_pibe_actividad_b.1bv2025_p.csv")
mi = pibe("conjunto_de_datos_pibe_actividad_212025_p.csv")
Y = "2024<R>"
derived_s = {}
for s in sorted(pube):
    st = ce["state"][s]
    ki = sum((st["ki"].get(k) or 0) for k in ("51", "54", "334"))
    large = sum(v for k, v in den["large_excl_61_62_93"].items() if k[:2] == s)
    mean = sum(spop(s, y) for y in range(2021, 2026)) / 5
    o = oa_s[s]; w = o["distinct_works_2021_2025"]
    d = {"population": spop(s, 2025), "population_mean_2021_2025": mean, "gdp_mmxn": pib[s][Y],
         "gdp_per_capita": pib[s][Y] * 1e6 / spop(s, 2024), "mining_share_vab_pct": 100 * mi[s][Y] / vab[s][Y],
         "household_internet_pct": 100 * it["state"][s]["VPH_INTER"] / it["state"][s]["TVIVPARHAB"],
         "business_locations": st["ue"], "business_locations_per_1k": 1000 * st["ue"] / spop(s, 2023),
         "ki_business_locations_per_1k": 1000 * ki / spop(s, 2023), "vacb_mmxn": st["a131a"],
         "vacb_per_worker": st["a131a"] * 1e6 / st["h001a"], "large_employer_locations_per_10k": 1e4 * large / spop(s, 2026),
         "science_works_2021_2025": w, "science_works_per_100k": 1e5 * w / mean,
         "science_top10_share_pct": 100 * o["distinct_top10pct_works_2021_2025"] / w if w >= 500 else None,
         "ai_works_2021_2025": o["distinct_ai_works_2021_2025"],
         "ai_works_share_pct": 100 * o["distinct_ai_works_2021_2025"] / w if w >= 500 else None,
         "_gdp2025P_pc": pib[s]["2025<P>"] * 1e6 / spop(s, 2025)}
    derived_s[s] = d
    TOL = {"population": 0, "population_mean_2021_2025": 0.05, "gdp_mmxn": 0.05, "gdp_per_capita": 1,
           "mining_share_vab_pct": 0.05, "household_internet_pct": 0.005, "business_locations": 0,
           "business_locations_per_1k": 0.005, "ki_business_locations_per_1k": 0.0005, "vacb_mmxn": 0.05,
           "vacb_per_worker": 1, "large_employer_locations_per_10k": 0.0005, "science_works_2021_2025": 0,
           "science_works_per_100k": 0.005, "science_top10_share_pct": 0.005, "ai_works_2021_2025": 0,
           "ai_works_share_pct": 0.005}
    for k, tol in TOL.items():
        cmp("er", s, pube[s]["name"], k, d[k], tol, pube[s])
    for k in ("gdp_per_capita", "gdp_mmxn", "mining_share_vab_pct", "population"):
        cmp("pr", s, pube[s]["name"], k, d[k], {"population": 0}.get(k, 1 if k == "gdp_per_capita" else 0.05), pubp[s])
    for k, want in (("business_locations_per_1k", "pop 2023"), ("ki_business_locations_per_1k", "pop 2023"),
                    ("large_employer_locations_per_10k", "pop 2026")):
        y = (pube[s]["metrics"].get(k) or {}).get("year") or ""
        rows.append({"level": "er", "id": s, "name": pube[s]["name"], "metric": k + ":year_label", "published": y,
                     "rederived": want, "verdict": "PASS" if want in y else "FAIL"})

out = {"sexes": dict(sexes), "years": [years[0], years[-1]], "municipalities": len(munids),
       "state_reconciliation_max_abs_diff": max_abs_diff,
       "state_reconciliation_nonzero": [r for r in recon if abs(r["diff"]) > 0.5][:50],
       "state_reconciliation_n": len(recon), "national_from_municipal": nat,
       "members_missing_in_conapo": missing_members, "iter_muns_not_in_conapo": iter_not_in_conapo,
       "conapo_muns_not_in_iter": conapo_not_in_iter, "rows": rows,
       "derived_metros": derived_m, "derived_states": derived_s}
(O / "denominators_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print({k: out[k] for k in ("sexes", "years", "municipalities", "state_reconciliation_max_abs_diff", "state_reconciliation_n",
                           "national_from_municipal", "members_missing_in_conapo", "iter_muns_not_in_conapo", "conapo_muns_not_in_iter")})
print("nonzero recon (first):", out["state_reconciliation_nonzero"][:5])
fails = [r for r in rows if r["verdict"] != "PASS"]
by = collections.Counter((r["level"], r["metric"]) for r in rows)
print("checks", len(rows), "fails", len(fails))
print(collections.Counter((r["level"], r["metric"]) for r in fails))
for r in fails[:25]:
    print(r)
