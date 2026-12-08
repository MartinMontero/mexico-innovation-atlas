"""E15/m10: the stated population year is the actual denominator (no pipeline imports).

gdp_per_capita (er.json, pr.json, web regions.json): value == round(1e6 * PIBPM[label] / CONAPO_state[Y]) for the
stated "YYYY / pop YYYY"; and no other year's CONAPO population gives the same value.
research_chairs_per_100k: value == round(1e5 * research_chairs / CONAPO_state[2026], 2), stated "2026 / pop 2026";
other years tested.
CONAPO state = sum of 0_Pob_Mitad_1950_2070.xlsx POBLACION over ages and sexes by CVE_GEO and AÑO.
"""
import csv
import io
import json
import sys
import pathlib
import zipfile
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import ROOT, jdump  # noqa: E402

import openpyxl

RAW = ROOT / "data/raw"
z = zipfile.ZipFile(RAW / "conapo/ConDem50a19_ProyPob20a70.zip")
ws = openpyxl.load_workbook(io.BytesIO(z.read("ConDem50a19_ProyPob20a70/0_Pob_Mitad_1950_2070.xlsx")), read_only=True).worksheets[0]
it = ws.iter_rows(values_only=True)
hdr = list(next(it))
iy, ic, ip = hdr.index("AÑO"), hdr.index("CVE_GEO"), hdr.index("POBLACION")
pop = defaultdict(lambda: defaultdict(float))
for r in it:
    if r[iy] is not None and 2018 <= int(r[iy]) <= 2028:
        pop[f"{int(r[ic]):02d}"][int(r[iy])] += float(r[ip])

z = zipfile.ZipFile(RAW / "inegi/pibe/conjunto_de_datos_pibe_csv.zip")
n = next(x for x in z.namelist() if x.endswith("conjunto_de_datos_pibe_actividad_pibe2025_p.csv"))
rd = csv.reader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig"))
hdr = next(rd)
gdp = {}
for r in rd:
    a, b, c = r[0].split("|")
    if a == "Millones de pesos a precios de 2018" and b.startswith("PIBPM---"):
        gdp[c.split("<")[0].strip()] = {hdr[i]: float(v) for i, v in enumerate(r) if i and v}
print("PIBE year headers (tail):", hdr[-4:])

er = json.load(open(ROOT / "data/processed/metrics/er.json", encoding="utf-8"))
pr = {r["id"]: r for r in json.load(open(ROOT / "data/processed/metrics/pr.json", encoding="utf-8"))}
web = json.load(open(ROOT / "web/public/data/regions.json", encoding="utf-8"))
web_er = {r["id"]: r for r in web["er"]}
web_pr = {r["id"]: r for r in web["pr"]}
bad, res = [], {}
for r in er:
    k, mt = r["id"], r["metrics"]
    g = mt["gdp_per_capita"]
    y, py = [s.strip() for s in g["year"].split("/ pop")]
    lab = next(h for h in gdp[r["name"]] if h.startswith(y))
    mine = round(1e6 * gdp[r["name"]][lab] / pop[k][int(py)])
    alts = {yy: round(1e6 * gdp[r["name"]][lab] / pop[k][yy]) for yy in range(2019, 2027) if yy != int(py)}
    other_match = [yy for yy, v in alts.items() if v == g["value"]]
    c = mt["research_chairs_per_100k"]
    cy, cpy = [s.strip() for s in c["year"].split("/ pop")]
    n_ch = mt["research_chairs"]["value"]
    cmine = round(1e5 * n_ch / pop[k][int(cpy)], 2)
    calts = [yy for yy in range(2019, 2027) if yy != int(cpy) and round(1e5 * n_ch / pop[k][yy], 2) == c["value"]]
    same = (pr[k]["metrics"]["gdp_per_capita"] == g and web_er[k]["metrics"]["gdp_per_capita"] == g
            and web_pr[k]["metrics"]["gdp_per_capita"] == g and web_er[k]["metrics"]["research_chairs_per_100k"] == c)
    res[k] = {"gdp_label": lab, "gdp_year": g["year"], "gdp_pc": g["value"], "mine": mine, "other_years_matching": other_match,
              "chairs_year": c["year"], "chairs": n_ch, "chairs_per_100k": c["value"], "chairs_mine": cmine,
              "chairs_other_years_matching": calts, "bundle_same": same}
    if mine != g["value"] or other_match or cmine != c["value"] or calts or not same or y != py or cpy != "2026":
        bad.append((k, res[k]))
print("states:", len(res), " years:", {v["gdp_year"] for v in res.values()}, {v["chairs_year"] for v in res.values()},
      " PIBE label used:", {v["gdp_label"] for v in res.values()})
print("problems:", bad or "none")
jdump({"states": res, "problems": bad}, "year_labels_audit.json")
