"""States, municipalities and metropolises as WGS84 GeoJSON (no network).

Reads the INEGI Marco Geoestadístico 2024 national member (data/raw/inegi/mg2024/mg_2024_integrado.zip,
layers 00ent and 00mun, INEGI Lambert conformal conic) and the metro crosswalk
(data/processed/metro/crosswalk.json). Writes data/processed/boundaries/{state,mun,metro}.geojson.

* Geometry is simplified by 100 m in the source projection (topology-preserving), as the Canadian
  atlas generalized its boundaries to ~100 m; hexes are 10 km (5 km insets).
* Invalid rings are repaired with make_valid; repaired areas must stay within 1% of the original.
* A metropolis is the union of its member municipalities (by CVEGEO). Every member key must exist in
  the MG 2024 municipal layer (2020 keys are a subset of 2024 keys unless a municipality was split;
  any miss stops the build).
* Municipalities created after 2020 (MG 2024 keys with no 2020 census total) are "successors". Each one's
  parent is the 2020 municipality whose census localities (ITER 2020 coordinates) hold most of the 2020
  population inside its 2024 polygon. A successor whose parent is a metro member, with a parent share of at
  least SUCCESSOR_MIN_SHARE, joins that metro's geometry and its 2024+ sums (CE 2024, DENUE, CONAPO): the
  metropolis was delineated on the whole 2020 municipality. Written to data/processed/metro/successors.json
  (MISSING_WORK E16). The published 2020 member list is kept unchanged in ``members``.
* ``has_capital`` marks the metropolis that contains a state capital or Ciudad de México. The capital
  municipalities are named below and checked against the MG names, so a wrong key fails loudly.

Usage:  .venv\\Scripts\\python -m pipeline.builders.mx_boundaries
"""
import io
import json
import os
import re
import unicodedata
import zipfile

from pipeline.sources.fetch import RAW, ROOT

MG = os.path.join(RAW, "inegi", "mg2024", "mg_2024_integrado.zip")
ITER = os.path.join(RAW, "inegi", "censo2020", "iter_00_cpv2020_csv.zip")
SUCCESSORS = os.path.join(ROOT, "data", "processed", "metro", "successors.json")
SUCCESSOR_MIN_SHARE = 0.5
XWALK = os.path.join(ROOT, "data", "processed", "metro", "crosswalk.json")
OUT = os.path.join(ROOT, "data", "processed", "boundaries")
TOLERANCE_M = 100.0

# Capital municipality per state (CVEGEO -> MG 2024 NOMGEO, accents folded). Ciudad de México: every
# demarcación is in the capital, so the Valle de México metropolis is marked through any of them.
CAPITALS = {
    "01001": "aguascalientes", "02002": "mexicali", "03003": "la paz", "04002": "campeche",
    "05030": "saltillo", "06002": "colima", "07101": "tuxtla gutierrez", "08019": "chihuahua",
    "09015": "cuauhtemoc", "10005": "durango", "11015": "guanajuato", "12029": "chilpancingo de los bravo",
    "13048": "pachuca de soto", "14039": "guadalajara", "15106": "toluca", "16053": "morelia",
    "17007": "cuernavaca", "18017": "tepic", "19039": "monterrey", "20067": "oaxaca de juarez",
    "21114": "puebla", "22014": "queretaro", "23004": "othon p. blanco", "24028": "san luis potosi",
    "25006": "culiacan", "26030": "hermosillo", "27004": "centro", "28041": "victoria", "29033": "tlaxcala",
    "30087": "xalapa", "31050": "merida", "32056": "zacatecas",
}


def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


CPG = {"88591": "latin-1", "UTF-8": "utf-8", "UTF8": "utf-8"}  # ESRI code page tags -> Python codecs


def read_layer(z, name):
    import shapefile

    base = f"conjunto_de_datos/{name}"
    r = shapefile.Reader(shp=io.BytesIO(z.read(base + ".shp")), dbf=io.BytesIO(z.read(base + ".dbf")),
                         shx=io.BytesIO(z.read(base + ".shx")),
                         encoding=CPG.get(z.read(base + ".cpg").decode("ascii").strip(), "latin-1"))
    prj = z.read(base + ".prj").decode("utf-8", "replace")
    fields = [f[0] for f in r.fields[1:]]
    return [(dict(zip(fields, rec.record)), rec.shape.__geo_interface__) for rec in r.iterShapeRecords()], prj


def to_wgs84(geom_proj, transformer):
    from shapely.ops import transform

    return transform(lambda x, y, z=None: transformer.transform(x, y), geom_proj)


def clean(geom):
    from shapely.validation import make_valid

    if geom.is_valid:
        return geom, False
    fixed = make_valid(geom)
    if fixed.geom_type == "GeometryCollection":
        from shapely.geometry import MultiPolygon

        fixed = MultiPolygon([g for g in getattr(fixed, "geoms", []) if g.geom_type in ("Polygon", "MultiPolygon")
                              for g in (g.geoms if g.geom_type == "MultiPolygon" else [g])])
    if abs(fixed.area - geom.area) > 0.01 * geom.area:
        raise RuntimeError("repair changed area by more than 1%")
    return fixed, True


def feature(props, geom):
    from shapely.geometry import mapping

    return {"type": "Feature", "properties": props, "geometry": mapping(geom)}


def write(name, feats):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"{name}.geojson"), "w", encoding="utf-8") as fh:
        json.dump({"type": "FeatureCollection", "features": feats}, fh, ensure_ascii=False, separators=(",", ":"))


def dms(text):
    """ITER 2020 coordinate such as 102°17'45.768" W -> signed decimal degrees."""
    m = re.match(r"(\d+)°(\d+)'([\d.]+)\" ([NSEW])", text.strip())
    v = int(m[1]) + int(m[2]) / 60 + float(m[3]) / 3600
    return -v if m[4] in "SW" else v


def successors(mun_proj, src):
    """{new key: parent record} for MG 2024 municipalities that have no ITER 2020 municipal total."""
    import csv

    from pyproj import Transformer
    from shapely import prepared
    from shapely.geometry import Point

    z = zipfile.ZipFile(ITER)
    name = next(n for n in z.namelist() if n.endswith("conjunto_de_datos_iter_00CSV20.csv"))
    rows = list(csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig")))
    mun20 = {r["ENTIDAD"] + r["MUN"] for r in rows if r["LOC"] == "0000" and r["MUN"] != "000"}
    new = sorted(k for k in mun_proj if k not in mun20)
    tr = Transformer.from_crs("EPSG:4326", src, always_xy=True)
    polys = {k: prepared.prep(mun_proj[k]) for k in new}
    tally = {k: {} for k in new}
    for r in rows:
        if r["LOC"] in ("0000", "9998", "9999") or r["MUN"] == "000" or not r["LONGITUD"]:
            continue
        cands = [k for k in new if k[:2] == r["ENTIDAD"]]
        if not cands:
            continue
        pt = Point(*tr.transform(dms(r["LONGITUD"]), dms(r["LATITUD"])))
        for k in cands:
            if polys[k].contains(pt):
                t = tally[k].setdefault(r["ENTIDAD"] + r["MUN"], {"localities": 0, "pop_2020": 0})
                t["localities"] += 1
                t["pop_2020"] += int(r["POBTOT"]) if r["POBTOT"].isdigit() else 0
    out = {}
    for k in new:
        if not tally[k]:
            raise RuntimeError(f"no 2020 census locality inside new municipality {k}")
        total = sum(t["pop_2020"] for t in tally[k].values())
        parent = max(tally[k], key=lambda c: tally[k][c]["pop_2020"])
        out[k] = {"parent": parent, "parent_share_pop_2020": round(tally[k][parent]["pop_2020"] / total, 4),
                  "pop_2020_inside": total, "by_2020_municipality": tally[k]}
    return out


def main() -> int:
    from pyproj import CRS, Transformer
    from shapely.geometry import shape
    from shapely.ops import unary_union

    z = zipfile.ZipFile(MG)
    ents, prj = read_layer(z, "00ent")
    muns, prj_m = read_layer(z, "00mun")
    src = CRS.from_wkt(prj)
    if src.is_geographic or CRS.from_wkt(prj_m) != src:
        raise RuntimeError("unexpected MG projection")
    tr = Transformer.from_crs(src, "EPSG:4326", always_xy=True)

    repaired = 0
    mun_proj, mun_feats = {}, []
    for props, g in muns:
        geom, fixed = clean(shape(g))
        repaired += fixed
        cve = props["CVEGEO"]
        mun_proj[cve] = geom
        simp = geom.simplify(TOLERANCE_M, preserve_topology=True)
        mun_feats.append(feature({"mun_id": cve, "state_id": props["CVE_ENT"], "name": props["NOMGEO"],
                                  "area_km2": round(geom.area / 1e6, 3)}, to_wgs84(simp, tr)))
    names = {f["properties"]["mun_id"]: f["properties"]["name"] for f in mun_feats}
    bad = {k: (v, names.get(k)) for k, v in CAPITALS.items() if fold(names.get(k)) != v}
    if bad:
        raise RuntimeError(f"capital keys do not match MG names: {bad}")

    state_feats = []
    for props, g in ents:
        geom, fixed = clean(shape(g))
        repaired += fixed
        state_feats.append(feature({"state_id": props["CVE_ENT"], "name": props["NOMGEO"],
                                    "area_km2": round(geom.area / 1e6, 3)},
                                   to_wgs84(geom.simplify(TOLERANCE_M, preserve_topology=True), tr)))

    succ = successors(mun_proj, src)
    xw = json.load(open(XWALK, encoding="utf-8"))
    parent_metro = {c: m["metro_id"] for m in xw["metros"] for c in m["members"]}
    for k, v in succ.items():
        v["metro_id"] = (parent_metro.get(v["parent"]) if v["parent_share_pop_2020"] >= SUCCESSOR_MIN_SHARE
                         else None)
        v["name"] = names.get(k)
        v["other_metros_losing_territory"] = sorted(
            {parent_metro[c] for c in v["by_2020_municipality"] if c in parent_metro} - {v["metro_id"]})
    with open(SUCCESSORS, "w", encoding="utf-8") as fh:
        json.dump({"method": "ITER 2020 localities (coordinates, POBTOT) placed in MG 2024 municipal polygons; "
                             "parent = 2020 municipality with most of the 2020 population inside; joins the "
                             f"parent's metro when the parent's share is >= {SUCCESSOR_MIN_SHARE}",
                   "sources": ["INEGI, Censo de Población y Vivienda 2020, ITER", "INEGI, Marco Geoestadístico 2024"],
                   "successors": succ}, fh, ensure_ascii=False, indent=1)
    metro_feats, missing = [], []
    for m in xw["metros"]:
        absent = [c for c in m["members"] if c not in mun_proj]
        if absent:
            missing.append((m["metro_id"], absent))
            continue
        extra = sorted(k for k, v in succ.items() if v["metro_id"] == m["metro_id"])
        geom = unary_union([mun_proj[c] for c in m["members"] + extra])
        metro_feats.append(feature({
            "metro_id": m["metro_id"], "name": m["name"], "type": m["type"], "state_ids": m["state_ids"],
            "members": m["members"], "successors": extra, "has_capital": any(c in CAPITALS or c.startswith("09") for c in m["members"]),
            "area_km2": round(geom.area / 1e6, 3)}, to_wgs84(geom.simplify(TOLERANCE_M, preserve_topology=True), tr)))
    if missing:
        raise RuntimeError(f"metro members missing from MG 2024: {missing}")
    if len(state_feats) != 32:
        raise RuntimeError(f"{len(state_feats)} states, expected 32")
    write("state", state_feats)
    write("mun", mun_feats)
    write("metro", metro_feats)
    print(f"boundaries: {len(state_feats)} states, {len(mun_feats)} municipalities, {len(metro_feats)} metros "
          f"({sum(f['properties']['has_capital'] for f in metro_feats)} with a capital); repaired {repaired}; "
          f"successors joined to metros: {sorted((k, v['metro_id']) for k, v in succ.items() if v['metro_id'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
