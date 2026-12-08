"""Audit 3 helpers (independent of pipeline.builders). Reads data/raw only."""
import csv
import io
import json
import pathlib
import pickle
import re
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "qa" / "audit3" / "out"
OUT.mkdir(parents=True, exist_ok=True)


def mg_municipalities():
    """{CVEGEO: (NOMGEO, shapely geometry in the MG projection)}, prj WKT. Cached as WKB."""
    cache = OUT / "mg00mun.pkl"
    if cache.exists():
        return pickle.load(open(cache, "rb"))
    import shapefile
    from shapely.geometry import shape
    from shapely import make_valid

    z = zipfile.ZipFile(ROOT / "data/raw/inegi/mg2024/mg_2024_integrado.zip")
    b = "conjunto_de_datos/00mun"
    enc = z.read(b + ".cpg").decode("ascii").strip()
    enc = {"UTF-8": "utf-8", "UTF8": "utf-8", "88591": "latin-1"}.get(enc, "latin-1")
    r = shapefile.Reader(shp=io.BytesIO(z.read(b + ".shp")), dbf=io.BytesIO(z.read(b + ".dbf")),
                         shx=io.BytesIO(z.read(b + ".shx")), encoding=enc)
    flds = [f[0] for f in r.fields[1:]]
    out = {}
    for sr in r.iterShapeRecords():
        rec = dict(zip(flds, sr.record))
        g = shape(sr.shape.__geo_interface__)
        if not g.is_valid:
            g = make_valid(g)
        out[rec["CVEGEO"]] = (rec["NOMGEO"], g.wkb)
    prj = z.read(b + ".prj").decode("utf-8", "replace")
    res = ({k: v for k, v in out.items()}, prj)
    pickle.dump(res, open(cache, "wb"))
    return res


def load_geoms():
    from shapely import wkb
    d, prj = mg_municipalities()
    return {k: (n, wkb.loads(g)) for k, (n, g) in d.items()}, prj


def iter_rows():
    z = zipfile.ZipFile(ROOT / "data/raw/inegi/censo2020/iter_00_cpv2020_csv.zip")
    f = io.TextIOWrapper(z.open("iter_00_cpv2020/conjunto_de_datos/conjunto_de_datos_iter_00CSV20.csv"),
                         encoding="utf-8-sig")
    return csv.DictReader(f)


DMS = re.compile(r"^\s*(\d+)\D+(\d+)\D+([\d.]+)\D*([NSEOW])\s*$")


def dms_to_deg(s):
    m = DMS.match(s)
    if not m:
        return None
    v = int(m.group(1)) + int(m.group(2)) / 60.0 + float(m.group(3)) / 3600.0
    return -v if m.group(4) in ("S", "W", "O") else v


def jdump(obj, name):
    json.dump(obj, open(OUT / name, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
