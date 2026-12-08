"""DENUE 11/2026: establishments with PER_OCU in {"101 a 250 personas", "251 y más personas"}, excluding SCIAN
sectors 61, 62, 93 (first two digits of CODIGO_ACT), counted per municipality (CVE_ENT+CVE_MUN). Checks duplicate IDs
across the 33 files. Output qa/audit2/out/denue_large.json"""
import csv, io, json, zipfile, pathlib, glob, collections, sys
csv.field_size_limit(10**8)
ROOT = pathlib.Path(__file__).resolve().parents[2]
large = collections.Counter(); large_incl = collections.Counter(); total = collections.Counter()
per_ocu = collections.Counter(); ids = set(); dups = 0; nrows = 0
for p in sorted(glob.glob(str(ROOT / "data/raw/inegi/denue/*.zip"))):
    z = zipfile.ZipFile(p)
    name = [n for n in z.namelist() if n.startswith("conjunto_de_datos/") and n.endswith(".csv")][0]
    for row in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1", newline="")):
        nrows += 1
        if row["ID"] in ids:
            dups += 1
        ids.add(row["ID"])
        k = row["CVE_ENT"] + row["CVE_MUN"]
        po = row["PER_OCU"].strip()
        per_ocu[po] += 1
        total[k] += 1
        if po in ("101 a 250 personas", "251 y más personas"):
            large_incl[k] += 1
            if row["CODIGO_ACT"][:2] not in ("61", "62", "93"):
                large[k] += 1
json.dump({"large_excl_61_62_93": large, "large_all": large_incl, "all": total},
          open(ROOT / "qa/audit2/out/denue_large.json", "w", encoding="utf-8"))
print("rows", nrows, "dup ids", dups, "muns", len(total))
print(per_ocu)
print("national large excl", sum(large.values()), "incl", sum(large_incl.values()))
