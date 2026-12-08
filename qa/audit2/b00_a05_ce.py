"""Censos Económicos 2024 (reference year 2023): per municipality and per state, from the "Suma de Estratos" rows
(ID_ESTRATO == "") only. Totals use the exact row CODIGO == "TOTAL DE SECTOR". Knowledge-intensive units = UE of the
sector rows CODIGO 51 and 54 plus the subsector row 334. Also records the sum over strata rows (1-4, 99) of the total
row, to detect whether a builder that ignored ID_ESTRATO would double count. Output qa/audit2/out/ce_totals.json"""
import csv, io, json, zipfile, pathlib, glob
ROOT = pathlib.Path(__file__).resolve().parents[2]
def f(x):
    x = x.strip()
    return None if x == "" else float(x)
mun, ent = {}, {}
for p in sorted(glob.glob(str(ROOT / "data/raw/inegi/ce2024/*.zip"))):
    z = zipfile.ZipFile(p)
    name = [n for n in z.namelist() if n.startswith("conjunto_de_datos/tr_ce_") and n.endswith(".csv")][0]
    rd = csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1"))
    for row in rd:
        e, m, cod, est = row["E03"].strip(), row["E04"].strip(), row["CODIGO"].strip(), row["ID_ESTRATO"].strip()
        key = e + m if m else e
        tgt = (mun if m else ent).setdefault(key, {"ue": None, "h001a": None, "a131a": None, "ki": {}, "strata_sum_ue": 0, "strata_sum_a131a": 0.0, "n_total_rows_blank": 0})
        if cod == "TOTAL DE SECTOR":
            if est == "":
                tgt["n_total_rows_blank"] += 1
                tgt["ue"], tgt["h001a"], tgt["a131a"] = f(row["UE"]), f(row["H001A"]), f(row["A131A"])
            else:
                tgt["strata_sum_ue"] += f(row["UE"]) or 0
                tgt["strata_sum_a131a"] += f(row["A131A"]) or 0
        elif est == "" and cod in ("51", "54", "334"):
            tgt["ki"][cod] = f(row["UE"])
json.dump({"mun": mun, "state": ent}, open(ROOT / "qa/audit2/out/ce_totals.json", "w", encoding="utf-8"))
print("states", len(ent), "muns", len(mun))
print("muns with !=1 blank total row:", [k for k, v in mun.items() if v["n_total_rows_blank"] != 1][:20])
print("muns with missing A131A:", [k for k, v in mun.items() if v["a131a"] is None][:50])
print("state sum of mun UE vs state UE (first mismatches):",
      [(s, v["ue"], sum(m["ue"] or 0 for k, m in mun.items() if k[:2] == s)) for s, v in ent.items()
       if abs((v["ue"] or 0) - sum(m["ue"] or 0 for k, m in mun.items() if k[:2] == s)) > 0][:5])
