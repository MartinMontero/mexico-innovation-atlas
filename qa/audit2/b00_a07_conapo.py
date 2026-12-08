"""CONAPO pry23 mid-year population (0_Pob_Mitad_1950_2070.xlsx) summed by state and year over all ages and sexes.
Reads the xlsx from inside the zip (no extraction to disk; openpyxl reads a file-like object).
Output qa/audit2/out/conapo_state_year.json"""
import io, json, zipfile, pathlib, collections, sys
import openpyxl
ROOT = pathlib.Path(__file__).resolve().parents[2]
z = zipfile.ZipFile(ROOT / "data/raw/conapo/ConDem50a19_ProyPob20a70.zip")
name = [n for n in z.namelist() if n.endswith("0_Pob_Mitad_1950_2070.xlsx")][0]
wb = openpyxl.load_workbook(io.BytesIO(z.read(name)), read_only=True, data_only=True)
print(wb.sheetnames)
ws = wb[wb.sheetnames[0]]
rows = ws.iter_rows(values_only=True)
header = next(rows)
print(header)
first = [next(rows) for _ in range(3)]
print(first)
hi = {h: i for i, h in enumerate(header)}
tot = collections.defaultdict(float)
names = {}
for r in [*first, *rows]:
    if r[0] is None:
        continue
    yr = r[hi["AÑO"]] if "AÑO" in hi else r[1]
    cve = r[hi["CVE_GEO"]] if "CVE_GEO" in hi else None
    ent = r[hi["ENTIDAD"]]
    tot[(str(cve), str(yr))] += r[hi["POBLACION"]]
    names[str(cve)] = ent
out = {f"{k[0]}|{k[1]}": v for k, v in tot.items()}
json.dump({"pop": out, "names": names}, open(ROOT / "qa/audit2/out/conapo_state_year.json", "w", encoding="utf-8"), ensure_ascii=False)
print(names)
print({k: v for k, v in out.items() if k.endswith("|2024")})
