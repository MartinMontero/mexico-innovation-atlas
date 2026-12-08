"""E16: re-derive the successor-affected metro metrics from raw files (no pipeline imports).

Metros: 02.2.03 Mexicali (+02007), 24.1.01 San Luis Potosí (+24059), 25.2.01 Culiacán (+25019).
  * CE 2024: municipal TOTAL DE SECTOR row with ID_ESTRATO == "" -> UE; KI = UE of sector 51 + sector 54
    (sector rows: SECTOR set, SUBSECTOR empty, ID_ESTRATO "") + subsector 334 (SUBSECTOR 334, RAMA empty,
    ID_ESTRATO ""). Exact CODIGO matching, stripped.
  * CONAPO municipal (raw pobproy_quinq1.csv): sum of HOMBRES + MUJERES POB_TOTAL by CLAVE and ANO.
  * DENUE: PER_OCU in {"101 a 250 personas", "251 y más personas"}, CODIGO_ACT not starting 61/62/93.
  * OpenAlex: metro row distinct_works_2021_2025 / mean CONAPO 2021-2025 * 1e5.
Also: CONAPO partition checks (sum of municipal == state total from ConDem 0_Pob_Mitad), ITER 2020 values
on 2020 members only, OpenAlex institutions geocoded inside successor polygons, and the members-only values.
"""
import csv
import io
import json
import sys
import pathlib
import zipfile
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import ROOT, load_geoms, iter_rows, jdump  # noqa: E402

RAW = ROOT / "data" / "raw"
METROS = {"02.2.03": ("bc", "02"), "24.1.01": ("slp", "24"), "25.2.01": ("sin", "25")}
SUCC = {"02.2.03": ["02007"], "24.1.01": ["24059"], "25.2.01": ["25019"]}
xw = {m["metro_id"]: m for m in json.load(open(ROOT / "data/processed/metro/crosswalk.json", encoding="utf-8"))["metros"]}

# ---- CE 2024
ce = defaultdict(lambda: {"ue": None, "ki": 0, "ki_parts": {}, "ki_blank": []})
for mid, (ab, ent) in METROS.items():
    z = zipfile.ZipFile(RAW / f"inegi/ce2024/conjunto_de_datos_ce_{ab}_2024_csv.zip")
    for r in csv.DictReader(io.TextIOWrapper(z.open(f"conjunto_de_datos/tr_ce_{ab}_2024.csv"), encoding="utf-8-sig")):
        if r["E04"].strip() == "" or r["ID_ESTRATO"].strip() != "":
            continue
        key = r["E03"].strip() + r["E04"].strip()
        cod, sec, sub, rama = (r[k].strip() for k in ("CODIGO", "SECTOR", "SUBSECTOR", "RAMA"))
        a = ce[key]
        if cod == "TOTAL DE SECTOR":
            a["ue"] = int(r["UE"]) if r["UE"].strip() else None
        elif (sec in ("51", "54") and sub == "") or (sub == "334" and rama == ""):
            if r["UE"].strip() == "":
                a["ki_blank"].append(cod)
            else:
                a["ki"] += int(r["UE"])
                a["ki_parts"][cod] = int(r["UE"])

# ---- CONAPO municipal (raw)
con = defaultdict(lambda: defaultdict(int))
for r in csv.DictReader(open(RAW / "conapo/municipal/pobproy_quinq1.csv", encoding="utf-8-sig")):
    con[f"{int(r['CLAVE']):05d}"][int(r["ANO"])] += int(r["POB_TOTAL"])

# ---- CONAPO state (ConDem 0_Pob_Mitad)
import openpyxl  # noqa: E402
z = zipfile.ZipFile(RAW / "conapo/ConDem50a19_ProyPob20a70.zip")
ws = openpyxl.load_workbook(io.BytesIO(z.read("ConDem50a19_ProyPob20a70/0_Pob_Mitad_1950_2070.xlsx")), read_only=True).worksheets[0]
it = ws.iter_rows(values_only=True)
hdr = [str(h) for h in next(it)]
print("ConDem header:", hdr)
iy = next(i for i, h in enumerate(hdr) if h.upper().startswith("A") and "O" in h.upper() and len(h) <= 4)
ic = hdr.index("CVE_GEO")
ip = hdr.index("POBLACION")
st = defaultdict(lambda: defaultdict(float))
for r in it:
    if r[iy] is None:
        continue
    y = int(r[iy])
    if 2019 <= y <= 2027:
        st[f"{int(r[ic]):02d}"][y] += float(r[ip])
partition = {}
for ent in ("02", "24", "25"):
    for y in (2020, 2023, 2025, 2026):
        msum = sum(v[y] for k, v in con.items() if k[:2] == ent)
        partition[f"{ent}-{y}"] = {"municipal_sum": msum, "state": round(st[ent][y], 1), "diff": round(msum - st[ent][y], 1)}
print("CONAPO municipal sum vs state:", partition)

# ---- DENUE
LARGE = {"101 a 250 personas", "251 y más personas"}
denue = defaultdict(int)
denue_keys = defaultdict(int)
for ent in ("02", "24", "25"):
    z = zipfile.ZipFile(RAW / f"inegi/denue/denue_{ent}_csv.zip")
    for n in z.namelist():
        if not (n.startswith("conjunto_de_datos/") and n.endswith(".csv")):
            continue
        raw = z.read(n)
        try:
            txt = raw.decode("utf-8")
            enc = "utf-8"
        except UnicodeDecodeError:
            txt = raw.decode("latin-1")
            enc = "latin-1"
        for r in csv.DictReader(io.StringIO(txt, newline="")):
            k = r["cve_ent"] + r["cve_mun"] if "cve_ent" in r else r["CVE_ENT"] + r["CVE_MUN"]
            per = r.get("per_ocu") or r.get("PER_OCU")
            act = r.get("codigo_act") or r.get("CODIGO_ACT")
            denue_keys[k] += 1
            if per in LARGE and not act.startswith(("61", "62", "93")):
                denue[k] += 1
        print("DENUE", n, "decoded as", enc)

# ---- ITER 2020 members only
it20 = {}
for r in iter_rows():
    if r["LOC"] == "0000" and r["MUN"] != "000" and r["ENTIDAD"] != "00":
        it20[r["ENTIDAD"] + r["MUN"]] = r

oa = {r["metro_id"]: r for r in json.load(open(RAW / "openalex/metro_distinct_works_2021_2025.json", encoding="utf-8"))["metros"]}
pub = {r["id"]: r for r in json.load(open(ROOT / "data/processed/metrics/cma.json", encoding="utf-8"))}


def val(mid, k):
    return pub[mid]["metrics"][k]["value"]


res, findings = {}, []
for mid in METROS:
    mem = xw[mid]["members"]
    keys = mem + SUCC[mid]
    con_keys = [c for c in keys if c in con]
    p23 = sum(con[c][2023] for c in con_keys)
    p26 = sum(con[c][2026] for c in con_keys)
    pmean = sum(sum(con[c][y] for c in con_keys) for y in range(2021, 2026)) / 5
    p25 = sum(con[c][2025] for c in con_keys)
    ue = sum(ce[c]["ue"] for c in keys)
    ki = sum(ce[c]["ki"] for c in keys)
    lg = sum(denue[c] for c in keys)
    w = oa[mid]["distinct_works_2021_2025"]
    # members only (pre-E16)
    m23 = sum(con[c][2023] for c in mem)
    m26 = sum(con[c][2026] for c in mem)
    mmean = sum(sum(con[c][y] for c in mem) for y in range(2021, 2026)) / 5
    pop20 = sum(int(it20[c]["POBTOT"]) for c in mem)
    net20 = sum(int(it20[c]["VPH_INTER"]) for c in mem)
    dw20 = sum(int(it20[c]["TVIVPARHAB"]) for c in mem)
    mine = {
        "business_locations": ue, "business_locations_per_1k": round(1000 * ue / p23, 2),
        "ki_business_locations_per_1k": round(1000 * ki / p23, 3),
        "large_employer_locations_per_10k": round(1e4 * lg / p26, 3), "large_n": lg,
        "science_works_per_100k": round(1e5 * w / pmean, 2), "population_mean_2021_2025": round(pmean, 1),
        "population_2025": p25, "population": pop20, "household_internet_pct": round(100 * net20 / dw20, 2),
    }
    old = {"business_locations_per_1k": round(1000 * sum(ce[c]["ue"] for c in mem) / m23, 2),
           "ki_business_locations_per_1k": round(1000 * sum(ce[c]["ki"] for c in mem) / m23, 3),
           "large_employer_locations_per_10k": round(1e4 * sum(denue[c] for c in mem) / m26, 3),
           "science_works_per_100k": round(1e5 * w / mmean, 2)}
    cmp = {}
    for k, v in mine.items():
        pv = val(mid, k) if k != "large_n" else int(pub[mid]["metrics"]["large_employer_locations_per_10k"]["note"].split()[0])
        cmp[k] = {"mine": v, "published": pv, "match": abs(v - pv) < 1e-9}
        if not cmp[k]["match"]:
            findings.append((mid, k, v, pv))
    res[mid] = {"members": mem, "successors": SUCC[mid], "conapo_keys_used": con_keys,
                "ce": {c: {"ue": ce[c]["ue"], "ki": ce[c]["ki"], "ki_parts": ce[c]["ki_parts"], "ki_blank": ce[c]["ki_blank"]} for c in keys},
                "denue_large": {c: denue[c] for c in keys}, "denue_all_rows": {c: denue_keys[c] for c in keys},
                "conapo": {c: {y: con[c][y] for y in (2020, 2021, 2023, 2025, 2026)} for c in keys if c in con},
                "iter2020_pop": {c: int(it20[c]["POBTOT"]) for c in mem},
                "openalex_works": w, "check": cmp, "members_only_values": old}
    print(mid, json.dumps(cmp, ensure_ascii=False))
    print("   members-only (pre-E16):", old)
    print("   CE:", {c: (ce[c]["ue"], ce[c]["ki"], ce[c]["ki_parts"], ce[c]["ki_blank"]) for c in keys})
    print("   DENUE large:", {c: denue[c] for c in keys}, " DENUE rows:", {c: denue_keys[c] for c in keys})
    print("   CONAPO 2020:", {c: con[c][2020] for c in keys if c in con}, " ITER 2020:", {c: int(it20[c]["POBTOT"]) for c in mem})

# ---- OpenAlex institutions inside successor polygons
from pyproj import CRS, Transformer  # noqa: E402
from shapely.geometry import Point  # noqa: E402
muns, prj = load_geoms()
tr = Transformer.from_crs("EPSG:4326", CRS.from_wkt(prj), always_xy=True)
inst = json.load(open(RAW / "openalex/institutions_mx.json", encoding="utf-8"))
inside = []
for i in inst:
    g = i.get("geo") or {}
    if g.get("latitude") is None:
        continue
    pt = Point(*tr.transform(g["longitude"], g["latitude"]))
    for k in ("02007", "24059", "25019", "25020"):
        if muns[k][1].covers(pt):
            wk = sum(c.get("works_count", 0) for c in i.get("counts_by_year", []) if 2021 <= c.get("year", 0) <= 2025)
            inside.append({"successor": k, "id": i["id"], "name": i["display_name"], "type": i.get("type"),
                           "city": g.get("city"), "works_2021_2025_counts_by_year": wk})
print("OpenAlex institutions geocoded inside successor polygons:", inside or "none")
jdump({"metros": res, "conapo_partition": partition, "mismatches": findings, "openalex_in_successors": inside},
      "successor_metrics_audit.json")
print("mismatches:", findings or "none")
