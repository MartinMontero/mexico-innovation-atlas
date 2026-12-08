"""E5: ENDUTIH 2024 households with internet by state, re-derived from the raw xlsx (no pipeline imports).

Locates the second block (title "Indicadores de precisión del porcentaje ..."), the "Internet" header column,
reads estimate, SE, CV %, lower, upper for each state row. Matches state names to MG 2024 00ent NOMGEO by an
explicit table of the 32 INEGI keys (no folding), reports which names differ textually. Compares value
(round 1), note text (CV and 90% interval at 1 decimal) for er.json, pr.json and web regions.json; checks
metros are N/A with a reason; checks the manifest sha256 against the files.
"""
import hashlib
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import ROOT, jdump  # noqa: E402

import openpyxl

# INEGI state keys (Catálogo Único de Claves Geoestadísticas), names as written in the ENDUTIH table.
KEYS = {"01": "Aguascalientes", "02": "Baja California", "03": "Baja California Sur", "04": "Campeche",
        "05": "Coahuila de Zaragoza", "06": "Colima", "07": "Chiapas", "08": "Chihuahua", "09": "Ciudad de México",
        "10": "Durango", "11": "Guanajuato", "12": "Guerrero", "13": "Hidalgo", "14": "Jalisco", "15": "México",
        "16": "Michoacán de Ocampo", "17": "Morelos", "18": "Nayarit", "19": "Nuevo León", "20": "Oaxaca",
        "21": "Puebla", "22": "Querétaro", "23": "Quintana Roo", "24": "San Luis Potosí", "25": "Sinaloa",
        "26": "Sonora", "27": "Tabasco", "28": "Tamaulipas", "29": "Tlaxcala",
        "30": "Veracruz de Ignacio de la Llave", "31": "Yucatán", "32": "Zacatecas"}

path = ROOT / "data/raw/inegi/endutih2024/2024_h2ed110.xlsx"
ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["Indicadores"]
rows = list(ws.iter_rows(values_only=True))
start = next(i for i, r in enumerate(rows) if r[0] and str(r[0]).startswith("Indicadores de precisión del porcentaje"))
hdr = rows[start + 2]
col = list(hdr).index("Internet")
sub = rows[start + 3][col:col + 4]
assert sub == ("Estimación", "Error estándar", "Coeficiente de variación (%)", "Intervalo de confianza al 90 %"), sub
assert rows[start + 4][col + 3:col + 5] == ("Límite inferior", "Límite superior")
block = {}
for r in rows[start + 5:]:
    if not r[0] or r[0] in ("Nota:",):
        break
    block[r[0]] = r[col:col + 5]
print("percentage block rows:", len(block), " national:", [round(v, 3) for v in block["Estados Unidos Mexicanos"]])

# MG 2024 state names (bundle) vs ENDUTIH names
st = json.load(open(ROOT / "data/processed/boundaries/state.geojson", encoding="utf-8"))["features"]
mg_names = {f["properties"]["state_id"]: f["properties"]["name"] for f in st}
name_diffs = {k: (mg_names[k], v) for k, v in KEYS.items() if mg_names.get(k) != v}
print("MG 2024 vs ENDUTIH names that differ textually:", name_diffs or "none")
missing = [v for v in KEYS.values() if v not in block]
print("ENDUTIH names missing from block:", missing or "none")

er = {r["id"]: r for r in json.load(open(ROOT / "data/processed/metrics/er.json", encoding="utf-8"))}
pr = {r["id"]: r for r in json.load(open(ROOT / "data/processed/metrics/pr.json", encoding="utf-8"))}
web = json.load(open(ROOT / "web/public/data/regions.json", encoding="utf-8"))
web_er = {r["id"]: r for r in web["er"]} if isinstance(web["er"], list) else web["er"]

res, bad, near_half = {}, [], []
for k, nm in KEYS.items():
    est, se, cv, lo, hi = (float(v) for v in block[nm])
    val = round(est, 1)
    note = (f"survey estimate of households with internet; CV {cv:.1f}%, 90% interval {lo:.1f}-{hi:.1f}%; "
            "a different instrument from the 2020 census share")
    pub = er[k]["metrics"].get("household_internet_pct_2024")
    wpub = (web_er.get(k) or {}).get("metrics", {}).get("household_internet_pct_2024")
    ok = pub and pub["value"] == val and pub["note"] == note and pub["status"] == "ok" and pub["year"] == "2024" \
        and pub["is_estimated"] is False
    wok = wpub == pub
    if abs((est * 10) % 1 - 0.5) < 0.02:
        near_half.append((k, est))
    # interval sanity: symmetric, est +- 1.645 SE
    sym = abs((hi - est) - (est - lo)) < 1e-6 and abs((hi - est) - 1.6449 * se) < 0.01 * se + 1e-6
    res[k] = {"name": nm, "estimate": est, "se": se, "cv": cv, "lo": lo, "hi": hi, "value": val, "note_expected": note,
              "published": pub, "match": bool(ok), "web_match": wok, "interval_is_est_pm_1645se": sym,
              "pr_has_metric": "household_internet_pct_2024" in pr[k]["metrics"]}
    if not ok or not wok:
        bad.append((k, nm, val, pub, wok))
print("states checked:", len(res), " mismatches:", bad or "none")
print("estimates within 0.002 of a rounding half:", near_half or "none")
print("interval = est +/- 1.645 SE for all:", all(v["interval_is_est_pm_1645se"] for v in res.values()))
print("pr.json carries the metric:", sum(v["pr_has_metric"] for v in res.values()), "of 32")
print("CV range %.2f-%.2f; value range %.1f-%.1f" % (min(v["cv"] for v in res.values()), max(v["cv"] for v in res.values()),
                                                   min(v["value"] for v in res.values()), max(v["value"] for v in res.values())))
for k in ("05", "15", "16", "30", "09", "24"):
    print("  ", k, res[k]["name"], res[k]["value"], res[k]["published"]["note"])

# metros N/A
cma = json.load(open(ROOT / "data/processed/metrics/cma.json", encoding="utf-8"))
st_na = {(r["metrics"]["household_internet_pct_2024"]["status"], r["metrics"]["household_internet_pct_2024"]["value"],
          r["metrics"]["household_internet_pct_2024"]["note"]) for r in cma}
print("metros:", len(cma), " distinct (status, value, note):", st_na)

# manifest
man = json.load(open(ROOT / "data/manifest.json", encoding="utf-8"))["datasets"]
mres = {}
for fn in ("2024_h2ed110.xlsx", "2024_h2ed220.xlsx"):
    p = ROOT / "data/raw/inegi/endutih2024" / fn
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    ents = [e for e in man if e.get("local_path", "").endswith(fn)]
    mres[fn] = {"sha256_file": sha, "bytes": p.stat().st_size,
                "entries": [{k: e.get(k) for k in ("source_url", "sha256", "bytes", "data_year", "fetched_at", "is_estimated",
                                                     "table_id", "http_status")} for e in ents],
                "sha_match": all(e.get("sha256") == sha for e in ents) and bool(ents),
                "bytes_match": all(e.get("bytes") == p.stat().st_size for e in ents)}
    print(fn, json.dumps(mres[fn], ensure_ascii=False))

# layer caveat
lay = json.load(open(ROOT / "web/public/data/layers.json", encoding="utf-8"))["digital_access"]
print("digital_access layer:", json.dumps(lay, ensure_ascii=False))
jdump({"states": res, "mismatches": bad, "name_diffs_mg_vs_endutih": name_diffs, "metros_na": [list(x) for x in st_na],
       "manifest": mres, "layer": lay}, "endutih_audit.json")
