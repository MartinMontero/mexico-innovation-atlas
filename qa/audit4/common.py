"""Audit 4 helpers. Independent of pipeline/ (imports nothing from it). Reads data/raw only, except the
explicit compare_* helpers that read data/processed and web/public/data for comparison."""
import csv
import io
import json
import pathlib
import pickle
import unicodedata
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
WEB = ROOT / "web" / "public" / "data"
OUT = ROOT / "qa" / "audit4" / "out"
OUT.mkdir(parents=True, exist_ok=True)


def jload(p):
    return json.load(open(p, encoding="utf-8"))


def jdump(obj, name):
    json.dump(obj, open(OUT / name, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)


def fold(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower().strip()
    return " ".join(s.split())


def cpg(z, b):
    try:
        e = z.read(b + ".cpg").decode("ascii").strip().upper()
    except KeyError:
        return "latin-1"
    return "utf-8" if e in ("UTF-8", "UTF8") else "latin-1"


# INEGI state keys and official names (MG 2024 00ent is read to confirm them in state_names()).
def state_names():
    cache = OUT / "states.json"
    if cache.exists():
        return jload(cache)
    import shapefile

    z = zipfile.ZipFile(RAW / "inegi/mg2024/mg_2024_integrado.zip")
    b = "conjunto_de_datos/00ent"
    r = shapefile.Reader(dbf=io.BytesIO(z.read(b + ".dbf")), encoding=cpg(z, b))
    flds = [f[0] for f in r.fields[1:]]
    out = {}
    for rec in r.iterRecords():
        d = dict(zip(flds, rec))
        out[d["CVE_ENT"]] = d["NOMGEO"]
    json.dump(out, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    return out


def conapo_state_pop():
    """{(cve '01'..'32', year): mid-year population} from CONAPO 0_Pob_Mitad (sum over age and sex)."""
    cache = OUT / "conapo_state.pkl"
    if cache.exists():
        return pickle.load(open(cache, "rb"))
    import openpyxl

    z = zipfile.ZipFile(RAW / "conapo/ConDem50a19_ProyPob20a70.zip")
    wb = openpyxl.load_workbook(io.BytesIO(z.read("ConDem50a19_ProyPob20a70/0_Pob_Mitad_1950_2070.xlsx")),
                                read_only=True)
    ws = wb["Hoja1"]
    out = {}
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 0:
            continue
        _, y, _, cve, _, _, p = r
        if y is None or not (2015 <= int(y) <= 2030):
            continue
        k = (f"{int(cve):02d}", int(y))
        out[k] = out.get(k, 0) + int(p)
    pickle.dump(out, open(cache, "wb"))
    return out


def mean_pop(cve, y0, y1):
    p = conapo_state_pop()
    return sum(p[(cve, y)] for y in range(y0, y1 + 1)) / (y1 - y0 + 1)


def mg_municipalities():
    """{CVEGEO: (NOMGEO, wkb)} in the MG projection, plus the prj WKT. Cached."""
    cache = OUT / "mg00mun.pkl"
    if cache.exists():
        return pickle.load(open(cache, "rb"))
    import shapefile
    from shapely import make_valid
    from shapely.geometry import shape

    z = zipfile.ZipFile(RAW / "inegi/mg2024/mg_2024_integrado.zip")
    b = "conjunto_de_datos/00mun"
    r = shapefile.Reader(shp=io.BytesIO(z.read(b + ".shp")), dbf=io.BytesIO(z.read(b + ".dbf")),
                         shx=io.BytesIO(z.read(b + ".shx")), encoding=cpg(z, b))
    flds = [f[0] for f in r.fields[1:]]
    out = {}
    for sr in r.iterShapeRecords():
        rec = dict(zip(flds, sr.record))
        g = shape(sr.shape.__geo_interface__)
        if not g.is_valid:
            g = make_valid(g)
        out[rec["CVEGEO"]] = (rec["NOMGEO"], g.wkb)
    prj = z.read(b + ".prj").decode("utf-8", "replace")
    res = (out, prj)
    pickle.dump(res, open(cache, "wb"))
    return res


def iter_rows():
    z = zipfile.ZipFile(RAW / "inegi/censo2020/iter_00_cpv2020_csv.zip")
    name = next(n for n in z.namelist() if n.lower().endswith(".csv") and "conjunto_de_datos_iter" in n.lower())
    return csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))
