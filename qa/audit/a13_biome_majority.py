"""Independent 19-point majority land-cover class per hex (centre, 6 points at 0.45 d, 12 points at 0.85 of the
circumradius on a 30-degree spacing) on a 3,000-hex sample, NALCMS 30 m raster, compared with the published biome.
The builder's own sampling pattern is not used, so exact agreement is not expected; a high agreement rate and no
systematic class confusion is the test. Raster values 0 and nodata are treated as no data."""
import json, math, random, pathlib, collections
import pyproj, rasterio
ROOT = pathlib.Path(__file__).resolve().parents[2]
h = json.loads((ROOT / "web/public/data/hex_national.json").read_text(encoding="utf-8"))
C = h["columns"]; n = len(C["q"]); d = h["meta"]["spacing_m"]; s = d / math.sqrt(3)
MAP = {3: 0, 4: 0, 1: 1, 5: 1, 6: 1, 7: 2, 8: 2, 9: 3, 10: 3, 15: 4, 14: 5, 16: 6, 19: 6, 17: 7, 18: 8}
offs = [(0.0, 0.0)] + [(0.45 * d * math.cos(math.radians(60 * k)), 0.45 * d * math.sin(math.radians(60 * k))) for k in range(6)] \
     + [(0.85 * s * math.cos(math.radians(30 * k)), 0.85 * s * math.sin(math.radians(30 * k))) for k in range(12)]
random.seed(2)
idx = random.sample(range(n), 3000)
aea = pyproj.CRS.from_proj4(h["meta"]["crs"])
conf = collections.Counter(); agree = 0; nodata_pub = 0; nodata_mine = 0
with rasterio.open(ROOT / "data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif") as ds:
    tr = pyproj.Transformer.from_crs(aea, ds.crs, always_xy=True)
    pts, owner = [], []
    for i in idx:
        cx, cy = d * (C["q"][i] + C["r"][i] / 2), 1.5 * s * C["r"][i]
        for ox, oy in offs:
            pts.append(tr.transform(cx + ox, cy + oy)); owner.append(i)
    vals = [int(v[0]) for v in ds.sample(pts)]
cnt = collections.defaultdict(collections.Counter)
for i, v in zip(owner, vals):
    if v in MAP:
        cnt[i][MAP[v]] += 1
for i in idx:
    mine = cnt[i].most_common(1)[0][0] if cnt[i] else -1
    pub = C["biome"][i]
    agree += mine == pub
    if mine != pub:
        conf[(pub, mine)] += 1
out = {"sample": len(idx), "agreement_pct": 100 * agree / len(idx), "top_disagreements_(published,mine)": [[list(k), v] for k, v in conf.most_common(10)]}
json.dump(out, open(ROOT / "qa/audit/out/biome_check.json", "w"), indent=1)
print(out)
