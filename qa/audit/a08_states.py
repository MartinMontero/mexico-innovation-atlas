"""Independent state-level re-derivation for all 32 states and comparison with regions.json (levels er and pr).
Inputs: PIBE (zip, read in memory), qa/audit/out/{conapo_state_year,iter_totals,ce_totals,denue_large}.json,
data/raw/openalex/state_distinct_works_2021_2025.json. Output qa/audit/out/states_check.json"""
import csv, io, json, zipfile, pathlib, unicodedata, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)
iter_ = json.loads((O / "iter_totals.json").read_text(encoding="utf-8"))
conapo = json.loads((O / "conapo_state_year.json").read_text(encoding="utf-8"))["pop"]
ce = json.loads((O / "ce_totals.json").read_text(encoding="utf-8"))
den = json.loads((O / "denue_large.json").read_text(encoding="utf-8"))
oa = json.loads((ROOT / "data/raw/openalex/state_distinct_works_2021_2025.json").read_text(encoding="utf-8"))["states"]
oa = {s["state_id"]: s for s in oa}
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
NAMES = {r["id"]: r["name"] for r in reg["er"]}
ALIAS = {"coahuila": "05", "coahuiladezaragoza": "05", "michoacan": "16", "michoacandeocampo": "16",
         "veracruz": "30", "veracruzdeignaciodelallave": "30", "mexico": "15", "estadodemexico": "15", "ciudaddemexico": "09"}
name2id = {norm(v): k for k, v in NAMES.items()}; name2id.update(ALIAS)
z = zipfile.ZipFile(ROOT / "data/raw/inegi/pibe/conjunto_de_datos_pibe_csv.zip")
def pibe(fname):
    t = z.read("conjunto_de_datos/" + fname).decode("utf-8-sig")
    rd = list(csv.reader(io.StringIO(t)))
    hdr = rd[0]
    out = {}
    for r in rd[1:]:
        if len(r) < 2 or "|" not in r[0]:
            continue
        if r[0].split("|")[0] != "Millones de pesos a precios de 2018":
            continue  # only constant-2018-peso levels (the files also hold growth rates, shares, current pesos)
        place = r[0].split("|")[-1].replace("<C1>", "").strip()
        k = name2id.get(norm(place))
        if k is None:
            if norm(place) != "estadosunidosmexicanos":
                print("UNMAPPED", place)
            continue
        out[k] = {hdr[i]: (float(r[i]) if r[i] not in ("", "NA") else None) for i in range(1, len(hdr))}
    return out, hdr
pib, hdr = pibe("conjunto_de_datos_pibe_actividad_pibe2025_p.csv")
vab, _ = pibe("conjunto_de_datos_pibe_actividad_b.1bv2025_p.csv")
min21, _ = pibe("conjunto_de_datos_pibe_actividad_212025_p.csv")
print("PIBE year columns:", hdr[-3:])
Y = "2024<R>"
res = {}
def pub(level, sid, key):
    for r in reg[level]:
        if r["id"] == sid:
            m = r["metrics"].get(key)
            return m
for sid in sorted(NAMES):
    c = lambda y: conapo[f"{int(sid)}|{y}"]
    pop24 = c(2024)
    mean2125 = sum(c(y) for y in range(2021, 2026)) / 5
    st_ce = ce["state"][sid]
    ki = sum((st_ce["ki"].get(k) or 0) for k in ("51", "54", "334"))
    large = sum(v for k, v in den["large_excl_61_62_93"].items() if k[:2] == sid)
    o = oa[sid]
    d = {
        "name": NAMES[sid],
        "gdp_mmxn_2024": pib[sid][Y], "gdp_mmxn_2025P": pib[sid]["2025<P>"],
        "conapo_2024": pop24, "conapo_2025": c(2025), "conapo_2026": c(2026), "conapo_mean_2021_2025": mean2125,
        "gdp_per_capita": pib[sid][Y] * 1e6 / pop24,
        "mining_share_vab_pct": 100 * min21[sid][Y] / vab[sid][Y],
        "household_internet_pct": 100 * iter_["state"][sid]["VPH_INTER"] / iter_["state"][sid]["TVIVPARHAB"],
        "business_locations": st_ce["ue"], "business_locations_per_1k": 1000 * st_ce["ue"] / pop24,
        "ki_business_locations_per_1k": 1000 * ki / pop24, "ki_units": ki,
        "vacb_mmxn": st_ce["a131a"], "vacb_per_worker": st_ce["a131a"] * 1e6 / st_ce["h001a"],
        "large_employers": large, "large_employer_locations_per_10k_pop2026": 1e4 * large / c(2026),
        "science_works_2021_2025": o["distinct_works_2021_2025"],
        "science_works_per_100k": 1e5 * o["distinct_works_2021_2025"] / mean2125,
        "science_top10_share_pct": (100 * o["distinct_top10pct_works_2021_2025"] / o["distinct_works_2021_2025"]) if o["distinct_works_2021_2025"] >= 500 else None,
        "ai_works_2021_2025": o["distinct_ai_works_2021_2025"],
        "ai_works_share_pct": (100 * o["distinct_ai_works_2021_2025"] / o["distinct_works_2021_2025"]) if o["distinct_works_2021_2025"] >= 500 else None,
        "oa_coverage_pct": o["coverage_pct"],
    }
    res[sid] = d
# compare
TOL = {"gdp_per_capita": 1, "mining_share_vab_pct": 0.05, "household_internet_pct": 0.005, "business_locations": 0,
       "business_locations_per_1k": 0.005, "ki_business_locations_per_1k": 0.0005, "vacb_mmxn": 0.05, "vacb_per_worker": 1,
       "science_works_2021_2025": 0, "science_works_per_100k": 0.005, "science_top10_share_pct": 0.005,
       "ai_works_2021_2025": 0, "ai_works_share_pct": 0.005}
rows = []
for sid, d in res.items():
    for key, tol in TOL.items():
        m = pub("er", sid, key)
        pv = m["value"] if m else None
        mine = d[key]
        verdict = "PASS" if (pv is None and mine is None) or (pv is not None and mine is not None and abs(pv - mine) <= tol + 1e-9) else "FAIL"
        rows.append({"level": "er", "id": sid, "name": d["name"], "metric": key, "published": pv, "rederived": mine, "verdict": verdict,
                     "status": m["status"] if m else None, "year": m["year"] if m else None})
    # large employers: published per 10k (check against 2026 pop and say which year it uses)
    m = pub("er", sid, "large_employer_locations_per_10k")
    rows.append({"level": "er", "id": sid, "name": d["name"], "metric": "large_employer_locations_per_10k", "published": m["value"],
                 "rederived": d["large_employer_locations_per_10k_pop2026"],
                 "verdict": "PASS" if abs(m["value"] - d["large_employer_locations_per_10k_pop2026"]) <= 0.0005 + 1e-9 else "FAIL",
                 "status": m["status"], "year": m["year"], "note": m["note"]})
    for key, mine in (("gdp_mmxn", d["gdp_mmxn_2024"]), ("population", d["conapo_2025"]), ("population_mean_2021_2025", d["conapo_mean_2021_2025"])):
        m = pub("er", sid, key)
        rows.append({"level": "er", "id": sid, "name": d["name"], "metric": key, "published": m["value"], "rederived": mine,
                     "verdict": "PASS" if abs(m["value"] - mine) <= 0.05 + 1e-9 else "FAIL", "status": m["status"], "year": m["year"]})
    for key in ("gdp_per_capita", "gdp_mmxn", "mining_share_vab_pct", "population"):
        m = pub("pr", sid, key)
        mine = {"gdp_per_capita": d["gdp_per_capita"], "gdp_mmxn": d["gdp_mmxn_2024"], "mining_share_vab_pct": d["mining_share_vab_pct"], "population": d["conapo_2025"]}[key]
        tol = {"gdp_per_capita": 1, "gdp_mmxn": 0.05, "mining_share_vab_pct": 0.05, "population": 0}[key]
        rows.append({"level": "pr", "id": sid, "name": d["name"], "metric": key, "published": m["value"], "rederived": mine,
                     "verdict": "PASS" if abs(m["value"] - mine) <= tol + 1e-9 else "FAIL", "status": m["status"], "year": m["year"]})
json.dump({"derived": res, "rows": rows}, open(O / "states_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
fails = [r for r in rows if r["verdict"] != "PASS"]
print("state checks:", len(rows), "fails:", len(fails))
for r in fails[:40]:
    print(r)
gpc = sorted(res.items(), key=lambda kv: kv[1]["gdp_per_capita"])
print("GDP pc min", gpc[0][0], gpc[0][1]["name"], round(gpc[0][1]["gdp_per_capita"]), "max", gpc[-1][0], gpc[-1][1]["name"], round(gpc[-1][1]["gdp_per_capita"]), "ratio", gpc[-1][1]["gdp_per_capita"] / gpc[0][1]["gdp_per_capita"])
sc = sorted(res.items(), key=lambda kv: kv[1]["science_works_per_100k"])
print("science min", sc[0][1]["name"], sc[0][1]["science_works_per_100k"], "max", sc[-1][1]["name"], sc[-1][1]["science_works_per_100k"])
it = sorted(res.items(), key=lambda kv: kv[1]["household_internet_pct"])
print("internet min", it[0][1]["name"], it[0][1]["household_internet_pct"], "max", it[-1][1]["name"], it[-1][1]["household_internet_pct"])
print("Campeche mining share", res["04"]["mining_share_vab_pct"])
# 2025 preliminary ranking check
g25 = sorted(res.items(), key=lambda kv: kv[1]["gdp_mmxn_2025P"] * 1e6 / kv[1]["conapo_2025"])
print("2025P min/max:", g25[0][1]["name"], g25[-1][1]["name"])
