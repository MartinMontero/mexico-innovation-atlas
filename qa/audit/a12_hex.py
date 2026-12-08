"""Hex grid sanity for web/public/data/hex_national.json, independent of the builders.
 - count, unique (q, r), labels present and consistent (pr == er, cd[:2] == pr, cd in regions.cd_ids)
 - biome codes in {-1, 0..8}; count of -1
 - cma label agrees with the PDF membership (a02) of the hex's municipality; every metro has >= 1 hex
 - independent point-in-polygon: hex centre (AEA, x = d(q + r/2), y = 1.5 (d/sqrt3) r) -> MG 2024 00mun polygon
 - hex area of the stated geometry on the ellipsoid for a sample (pyproj Geod), equal-area check
 - biome at the hex centre pixel of NALCMS vs published class (agreement rate; the builder uses a 19-point majority)
Output qa/audit/out/hex_check.json"""
import io, json, math, zipfile, pathlib, collections, random
import shapefile, pyproj
from shapely.geometry import shape, Point, Polygon
from shapely.strtree import STRtree
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
h = json.loads((ROOT / "web/public/data/hex_national.json").read_text(encoding="utf-8"))
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
xw = json.loads((O / "crosswalk_audit.json").read_text(encoding="utf-8"))
C = h["columns"]; n = len(C["q"]); d = h["meta"]["spacing_m"]
res = {"count_meta": h["meta"]["count"], "count_rows": n}
res["unique_qr"] = len(set(zip(C["q"], C["r"])))
cd_ids = set(reg["cd_ids"])
res["missing_labels"] = sum(1 for i in range(n) if not (C["pr"][i] and C["er"][i] and C["cd"][i]))
res["pr_ne_er"] = sum(1 for i in range(n) if C["pr"][i] != C["er"][i])
res["cd_state_mismatch"] = [(C["q"][i], C["r"][i], C["pr"][i], C["cd"][i]) for i in range(n) if C["cd"][i][:2] != C["pr"][i]]
res["cd_not_in_mg"] = sum(1 for i in range(n) if C["cd"][i] not in cd_ids)
res["pr_values"] = len(set(C["pr"]))
bc = collections.Counter(C["biome"]); res["biome_counts"] = dict(bc)
res["biome_invalid"] = sum(v for k, v in bc.items() if k not in range(-1, 9))
mun2metro = {m: mid for mid, x in xw.items() for m in x["final_members"]}
cma_mis = [(C["q"][i], C["r"][i], C["cd"][i], C["cma"][i], mun2metro.get(C["cd"][i])) for i in range(n) if C["cma"][i] != mun2metro.get(C["cd"][i])]
res["cma_label_vs_membership_mismatch"] = len(cma_mis); res["cma_mismatch_sample"] = cma_mis[:20]
res["metros_without_hex"] = sorted(set(xw) - set(c for c in C["cma"] if c))
# independent point-in-polygon on MG 2024 municipalities
z = zipfile.ZipFile(ROOT / "data/raw/inegi/mg2024/mg_2024_integrado.zip")
sf = shapefile.Reader(shp=io.BytesIO(z.read("conjunto_de_datos/00mun.shp")), shx=io.BytesIO(z.read("conjunto_de_datos/00mun.shx")),
                      dbf=io.BytesIO(z.read("conjunto_de_datos/00mun.dbf")), encoding="latin-1")
prj = z.read("conjunto_de_datos/00mun.prj").decode("latin-1")
fields = [f[0] for f in sf.fields[1:]]
geoms, codes = [], []
for sr in sf.iterShapeRecords():
    rec = dict(zip(fields, sr.record))
    geoms.append(shape(sr.shape.__geo_interface__)); codes.append(rec["CVEGEO"])
res["mg_municipalities"] = len(codes)
tree = STRtree(geoms)
aea = pyproj.CRS.from_proj4(h["meta"]["crs"]); mgcrs = pyproj.CRS.from_wkt(prj)
tr = pyproj.Transformer.from_crs(aea, mgcrs, always_xy=True)
to_ll = pyproj.Transformer.from_crs(aea, "EPSG:4326", always_xy=True)
s = d / math.sqrt(3)
pip_mis, outside = [], []
for i in range(n):
    x, y = d * (C["q"][i] + C["r"][i] / 2), 1.5 * s * C["r"][i]
    X, Y = tr.transform(x, y)
    pt = Point(X, Y)
    hits = [codes[j] for j in tree.query(pt, predicate="within")]
    if not hits:
        outside.append((C["q"][i], C["r"][i], C["cd"][i]))
    elif C["cd"][i] not in hits:
        pip_mis.append((C["q"][i], C["r"][i], C["cd"][i], hits))
res["centre_outside_every_municipality"] = len(outside); res["outside_sample"] = outside[:10]
res["centre_in_other_municipality"] = len(pip_mis); res["pip_mismatch_sample"] = pip_mis[:10]
# geodesic area of sample hexes
geod = pyproj.Geod(ellps="WGS84"); random.seed(1); devs = []
for i in random.sample(range(n), 300):
    cx, cy = d * (C["q"][i] + C["r"][i] / 2), 1.5 * s * C["r"][i]
    pts = [to_ll.transform(cx + s * math.cos(math.radians(30 + 60 * k)), cy + s * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    a, _ = geod.polygon_area_perimeter([p[0] for p in pts], [p[1] for p in pts])
    devs.append(abs(abs(a) / 1e6 - h["meta"]["hex_area_km2"]) / h["meta"]["hex_area_km2"] * 100)
res["geodesic_area_max_dev_pct_300_sample"] = max(devs)
# biome at centre pixel
try:
    import rasterio
    MAP = {3: 0, 4: 0, 1: 1, 5: 1, 6: 1, 7: 2, 8: 2, 9: 3, 10: 3, 15: 4, 14: 5, 16: 6, 19: 6, 17: 7, 18: 8}
    with rasterio.open(ROOT / "data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif") as ds:
        rt = pyproj.Transformer.from_crs(aea, ds.crs, always_xy=True)
        sample = random.sample(range(n), 2000)
        pts = [rt.transform(d * (C["q"][i] + C["r"][i] / 2), 1.5 * s * C["r"][i]) for i in sample]
        vals = [v[0] for v in ds.sample(pts)]
        nod = ds.nodata
    agree = sum(1 for i, v in zip(sample, vals) if MAP.get(int(v), -1) == C["biome"][i])
    unk = collections.Counter(int(v) for v in vals if int(v) not in MAP)
    res["biome_centre_pixel_agreement_2000_sample_pct"] = 100 * agree / len(sample)
    res["biome_centre_pixel_unmapped_values"] = dict(unk); res["raster_nodata"] = nod
except Exception as e:
    res["biome_check_error"] = repr(e)
json.dump(res, open(O / "hex_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if "sample" not in k or "pct" in k}, ensure_ascii=False, indent=1)[:4000])
