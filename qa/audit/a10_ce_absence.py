"""Is an absent SCIAN sector/subsector row in a municipality a true zero? For every municipality, compare the total
row UE with the sum of UE over sector rows (subsector rows for 31-33 and 48-49, which have no sector row).
If they match everywhere, an absent row 51/54/334 means no units (zero), not suppression."""
import csv, io, zipfile, pathlib, glob, collections
ROOT = pathlib.Path(__file__).resolve().parents[2]
mism, n = [], 0
for p in sorted(glob.glob(str(ROOT / "data/raw/inegi/ce2024/*.zip"))):
    z = zipfile.ZipFile(p)
    name = [x for x in z.namelist() if x.startswith("conjunto_de_datos/tr_ce_")][0]
    tot, parts = {}, collections.Counter()
    for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1")):
        if r["ID_ESTRATO"].strip() != "" or not r["E04"].strip():
            continue
        k = r["E03"] + r["E04"]
        cod, sec, sub = r["CODIGO"].strip(), r["SECTOR"].strip(), r["SUBSECTOR"].strip()
        if cod == "TOTAL DE SECTOR":
            tot[k] = int(r["UE"])
        elif sec in ("31-33", "48-49"):
            if sub and cod == sub:
                parts[k] += int(r["UE"])
        elif sec and not sub and cod == sec:
            parts[k] += int(r["UE"])
    for k, t in tot.items():
        n += 1
        if t != parts[k]:
            mism.append((k, t, parts[k]))
print("municipalities", n, "total UE != sum of sector UE:", len(mism), mism[:15])
