"""ITER 2020: municipal and state totals by exact total rows (municipal: LOC == "0000" and MUN != "000";
state: MUN == "000" and LOC == "0000"; national: ENTIDAD == "00"). Writes qa/audit2/out/iter_totals.json with
POBTOT, VPH_INTER, TVIVPARHAB per municipality and state. Suppressed cells ('*') are kept as None."""
import csv, io, json, zipfile, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
z = zipfile.ZipFile(ROOT / "data/raw/inegi/censo2020/iter_00_cpv2020_csv.zip")
f = io.TextIOWrapper(z.open("iter_00_cpv2020/conjunto_de_datos/conjunto_de_datos_iter_00CSV20.csv"), encoding="utf-8-sig")
def num(x):
    x = x.strip()
    if x in ("", "*", "N/D"):
        return None
    return float(x) if "." in x else int(x)
mun, ent, nat = {}, {}, None
names = {}
for row in csv.DictReader(f):
    if row["LOC"] != "0000":
        continue
    rec = {k: num(row[k]) for k in ("POBTOT", "VPH_INTER", "TVIVPARHAB")}
    if row["ENTIDAD"] == "00":
        nat = rec
    elif row["MUN"] == "000":
        ent[row["ENTIDAD"]] = rec
    else:
        mun[row["ENTIDAD"] + row["MUN"]] = rec
        names[row["ENTIDAD"] + row["MUN"]] = row["NOM_MUN"]
json.dump({"national": nat, "state": ent, "mun": mun, "mun_names": names},
          open(ROOT / "qa/audit2/out/iter_totals.json", "w", encoding="utf-8"), ensure_ascii=False)
print("national", nat, "states", len(ent), "muns", len(mun))
print("sum mun POBTOT", sum(v["POBTOT"] for v in mun.values()), "sum state", sum(v["POBTOT"] for v in ent.values()))
print("muns with suppressed VPH_INTER:", sum(1 for v in mun.values() if v["VPH_INTER"] is None))
