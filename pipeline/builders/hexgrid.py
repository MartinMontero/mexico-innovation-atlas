"""Phase 3: equal-area hex grids (national 10 km base + 5 km corridor insets), Mexico.

Reads only data/raw/ and data/processed/ (no network).

Geometry
  * CRS: Mexico Albers equal-area conic (MEXICO_ALBERS below). INEGI's EPSG:6372 is Lambert
    *conformal* and so not allowed for tessellation (the Canadian SPEC §4 rule).
  * Pointy-top regular hexagons with flat-to-flat spacing d. Side s = d/sqrt(3),
    area = (sqrt(3)/2) d^2 (86.60 km^2 at 10 km; 21.65 km^2 at 5 km). Mexico is 4.6 times smaller
    than Canada, so the grid is twice as fine to keep a comparable hex count and city detail.
    Axial (q, r): x = d (q + r/2), y = 1.5 s r.
  * A hex is land when its centre falls inside a state polygon (INEGI MG 2024, land-only).
  * Slot names kept from the Canadian bundle: pr = state (CVE_ENT), er = state (the scored state
    peer set), cd = municipality (CVEGEO), cma = metropolis (Metrópolis de México 2020 key).
  * Every metropolis also gets a "city hex", so metropolises smaller than one hex still appear.

Terrain
  * CEC NALCMS Land Cover 2020 v2, Mexico, 30 m (Lambert azimuthal equal-area), read through its
    1:16 overview (~480 m); majority of 19 sample points per hex, mapped to biomes with BIOMES.
    Class codes are the NALCMS legend (data/raw/cec/nalcms2020/NALCMS_Class_Definitions_en.doc).

Usage:  .venv\\Scripts\\python -m pipeline.builders.hexgrid
"""
import json
import math
import os
import sys
from collections import Counter

import numpy as np
import shapely
from pyproj import Geod, Transformer
from shapely.geometry import shape

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROC = os.path.join(ROOT, "data", "processed")
RAW = os.path.join(ROOT, "data", "raw")
MEXICO_ALBERS = "+proj=aea +lat_0=12 +lat_1=17.5 +lat_2=29.5 +lon_0=-102 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs"
CRS = MEXICO_ALBERS
NATIONAL_M, INSET_M = 10000, 5000
LANDCOVER = os.path.join(RAW, "cec", "nalcms2020", "MEX_NALCMS_landcover_2020v2_30m.tif")
OVERVIEW_FACTOR = 16

# NALCMS 2020 class -> biome (NALCMS Level II legend; classes 2, 11-13 do not occur in Mexico).
BIOMES = {
    1: "temperate_forest",   # Temperate or sub-polar needleleaf forest (pine, fir)
    3: "tropical_forest",    # Tropical or sub-tropical broadleaf evergreen forest
    4: "tropical_forest",    # Tropical or sub-tropical broadleaf deciduous forest
    5: "temperate_forest",   # Temperate or sub-polar broadleaf deciduous forest (oak)
    6: "temperate_forest",   # Mixed forest
    7: "shrubland",          # Tropical or sub-tropical shrubland (incl. desert scrub)
    8: "shrubland",          # Temperate or sub-polar shrubland
    9: "grassland",          # Tropical or sub-tropical grassland
    10: "grassland",         # Temperate or sub-polar grassland
    14: "wetland",           # Wetland
    15: "cropland",          # Cropland
    16: "barren",            # Barren land
    17: "urban",             # Urban and built-up
    18: "water",             # Water
    19: "barren",            # Snow and ice (volcano summits)
}

# Corridor insets (5 km). Members are metropolis names from the Metrópolis de México 2020 crosswalk;
# the inset covers their convex hull buffered by BUFFER_KM, clipped to land.
CORRIDORS = {
    "centro": ["Ciudad de México", "Toluca", "Tianguistenco", "Pachuca", "Tulancingo", "Atitalaquia", "Cuernavaca",
               "Cuautla", "Ozumba", "Puebla-Tlaxcala", "San Martín Texmelucan", "Tlaxcala-Apizaco", "Huamantla",
               "Querétaro"],
    "bajio": ["León", "Silao", "Guanajuato", "Irapuato", "Celaya", "Aguascalientes", "San Luis Potosí",
              "Moroleón-Uriangato", "La Piedad-Pénjamo"],
    "noreste": ["Monterrey", "Saltillo"],
    "occidente": ["Guadalajara", "Ocotlán"],
}
BUFFER_KM = 15


def to_albers():
    t = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
    return lambda xy: np.column_stack(t.transform(xy[:, 0], xy[:, 1]))


def load_layer(name, key):
    path = os.path.join(PROC, "boundaries", f"{name}.geojson")
    feats = json.load(open(path, encoding="utf-8"))["features"]
    fwd = to_albers()
    geoms = [shapely.transform(shape(f["geometry"]), fwd) for f in feats]
    return [f["properties"][key] for f in feats], geoms, feats


_FULL_MUN = None


def full_municipalities():
    """Unsimplified MG 2024 municipal polygons (MG projection) and a Mexico Albers -> MG transformer.

    Municipality labels come from these, not from the 100 m simplified layer: the first audit (m11) found 29
    hexes labelled with a neighbouring municipality from the simplified polygons."""
    global _FULL_MUN
    if _FULL_MUN is None:
        import zipfile

        from pyproj import CRS as ProjCRS

        from pipeline.builders import mx_boundaries as mb

        muns, prj = mb.read_layer(zipfile.ZipFile(mb.MG), "00mun")
        ids, geoms = [], []
        for props, g in muns:
            ids.append(props["CVEGEO"])
            geoms.append(mb.clean(shape(g))[0])
        _FULL_MUN = (ids, geoms, Transformer.from_crs(MEXICO_ALBERS, ProjCRS.from_wkt(prj), always_xy=True))
    return _FULL_MUN


def metro_of_municipality():
    """{municipality key: metro_id} over published members and successors (metro.geojson)."""
    out = {}
    for f in json.load(open(os.path.join(PROC, "boundaries", "metro.geojson"), encoding="utf-8"))["features"]:
        p = f["properties"]
        for c in p["members"] + p.get("successors", []):
            out[c] = p["metro_id"]
    return out


def lattice(bounds, d):
    s = d / math.sqrt(3)
    minx, miny, maxx, maxy = bounds
    r0, r1 = math.floor(miny / (1.5 * s)) - 1, math.ceil(maxy / (1.5 * s)) + 1
    qs, rs = [], []
    for r in range(r0, r1 + 1):
        q0 = math.floor(minx / d - r / 2) - 1
        q1 = math.ceil(maxx / d - r / 2) + 1
        q = np.arange(q0, q1 + 1)
        qs.append(q)
        rs.append(np.full(q.shape, r))
    q, r = np.concatenate(qs), np.concatenate(rs)
    return q, r, d * (q + r / 2.0), 1.5 * s * r


def label_points(x, y, ids, geoms, fill=None):
    out = np.full(x.shape, fill, dtype=object)
    for uid, g in zip(ids, geoms):
        shapely.prepare(g)
        minx, miny, maxx, maxy = g.bounds
        m = (x >= minx) & (x <= maxx) & (y >= miny) & (y <= maxy)
        idx = np.nonzero(m)[0]
        if idx.size:
            inside = shapely.contains_xy(g, x[idx], y[idx])
            out[idx[inside]] = uid
    return out


def fill_nearest(x, y, labels, ids, geoms, max_km=10):
    """Assign unlabeled points to the nearest region within max_km.

    The ER/CD layers were generalized independently of the PR layer, so a few hex
    centres inside a province fall in slivers between ER/CD polygons.
    """
    from shapely.strtree import STRtree

    tree = STRtree(geoms)
    filled = 0
    for i in np.nonzero(labels == None)[0]:  # noqa: E711
        pt = shapely.Point(x[i], y[i])
        j = tree.nearest(pt)
        if geoms[j].distance(pt) <= max_km * 1000:
            labels[i] = ids[j]
            filled += 1
    return filled


def fix_province(x, y, pr, labels, ids, geoms):
    """Where a label's province prefix differs from the hex province, use the nearest same-province polygon."""
    fixed = 0
    by_pr = {}
    for uid, g in zip(ids, geoms):
        by_pr.setdefault(uid[:2], []).append((uid, g))
    for i in range(len(labels)):
        if labels[i] is not None and labels[i][:2] == pr[i]:
            continue
        pt = shapely.Point(x[i], y[i])
        cands = by_pr.get(pr[i], [])
        if cands:
            labels[i] = min(cands, key=lambda c: c[1].distance(pt))[0]
            fixed += 1
    return fixed


def hex_offsets(d, n_ring=(6, 12)):
    """Sample offsets inside a pointy-top hexagon: centre + rings at 0.45 and 0.85 of the apothem."""
    a = d / 2.0
    pts = [(0.0, 0.0)]
    for frac, n in zip((0.45, 0.85), n_ring):
        for k in range(n):
            ang = 2 * math.pi * k / n
            pts.append((frac * a * math.cos(ang), frac * a * math.sin(ang)))
    return np.array(pts)


_LC = {}


def _landcover():
    """The 1:16 overview of the 30 m raster (read once; rasterio uses the external .ovr)."""
    if not _LC:
        import rasterio
        from rasterio.enums import Resampling

        with rasterio.open(LANDCOVER) as src:
            h, w = src.height // OVERVIEW_FACTOR, src.width // OVERVIEW_FACTOR
            arr = src.read(1, out_shape=(h, w), resampling=Resampling.nearest)
            arr[arr == (src.nodata if src.nodata is not None else 0)] = 0
            tr = src.transform * src.transform.scale(src.width / w, src.height / h)
            _LC.update(arr=arr, inv=~tr, crs=src.crs.to_wkt())
    return _LC


def terrain(x, y, d):
    lc = _landcover()
    arr, inv = lc["arr"], lc["inv"]
    t = Transformer.from_crs(CRS, lc["crs"], always_xy=True)
    off = hex_offsets(d)
    sx = (x[:, None] + off[None, :, 0]).ravel()
    sy = (y[:, None] + off[None, :, 1]).ravel()
    lx, ly = t.transform(sx, sy)
    col, row = inv * (np.asarray(lx), np.asarray(ly))
    col, row = np.floor(col).astype(int), np.floor(row).astype(int)
    ok = (row >= 0) & (row < arr.shape[0]) & (col >= 0) & (col < arr.shape[1])
    vals = np.zeros(sx.shape, dtype=int)
    vals[ok] = arr[row[ok], col[ok]]
    vals = vals.reshape(len(x), len(off))
    classes, biomes = [], []
    for v in vals:
        c = Counter(int(k) for k in v if k != 0)
        if not c:
            classes.append(None)
            biomes.append(None)
            continue
        cls = c.most_common(1)[0][0]
        classes.append(cls)
        biomes.append(BIOMES.get(cls))
    return classes, biomes


def hex_polygon_lonlat(x, y, d):
    s = d / math.sqrt(3)
    inv = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True)
    angles = [math.radians(30 + 60 * k) for k in range(6)]  # pointy-top vertices
    vx = [x + s * math.cos(a) for a in angles]
    vy = [y + s * math.sin(a) for a in angles]
    return inv.transform(vx, vy)


def area_check(x, y, d, n=600, seed=7):
    """Geodesic (ellipsoidal) area of a sample of hexes vs the planar target."""
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(x), size=min(n, len(x)), replace=False)
    geod = Geod(ellps="GRS80")
    target = math.sqrt(3) / 2 * d * d
    areas = []
    for i in idx:
        lon, lat = hex_polygon_lonlat(x[i], y[i], d)
        a, _ = geod.polygon_area_perimeter(lon, lat)
        areas.append(abs(a))
    areas = np.array(areas)
    return {
        "target_km2": round(target / 1e6, 4),
        "sampled": int(len(areas)),
        "mean_km2": round(float(areas.mean()) / 1e6, 4),
        "max_rel_dev_pct": round(float(np.max(np.abs(areas - target)) / target * 100), 5),
        "cv_pct": round(float(areas.std() / areas.mean() * 100), 5),
    }


def build_grid(d, clip=None, label="national"):
    pr_ids, pr_geoms, _ = load_layer("state", "state_id")
    land = shapely.union_all(pr_geoms) if clip is None else clip
    q, r, x, y = lattice(land.bounds, d)
    pr = label_points(x, y, pr_ids, pr_geoms)
    keep = pr != None  # noqa: E711  (object array)
    if clip is not None:
        shapely.prepare(clip)
        keep &= shapely.contains_xy(clip, x, y)
    q, r, x, y, pr = q[keep], r[keep], x[keep], y[keep], pr[keep]
    cd_ids, cd_geoms, to_mg = full_municipalities()
    mx, my = (np.asarray(v) for v in to_mg.transform(x, y))
    cd = label_points(mx, my, cd_ids, cd_geoms)
    # A centre inside an unsimplified municipality takes that municipality's state; the simplified state
    # layer only decides which hexes are land and labels centres that fall in no municipality.
    moved = 0
    for i in np.nonzero(cd != None)[0]:  # noqa: E711
        if pr[i] != cd[i][:2]:
            pr[i] = cd[i][:2]
            moved += 1
    if moved:
        print(f"  {label}: took the state of the unsimplified municipality for {moved} border hexes")
    er = pr.copy()  # the scored peer set is the state itself
    n_cd = fill_nearest(mx, my, cd, cd_ids, cd_geoms)
    if n_cd:
        print(f"  {label}: filled {n_cd} municipality labels from the nearest polygon (<= 10 km)")
    # The state layer is simplified: a municipality must nest in the hex's state.
    f_cd = fix_province(mx, my, pr, cd, cd_ids, cd_geoms)
    if f_cd:
        print(f"  {label}: re-assigned {f_cd} municipality labels to their own state")
    m_of = metro_of_municipality()
    cma = [m_of.get(c) for c in cd]  # None is valid: outside every metropolis
    lc, biome = terrain(x, y, d)
    hexes = [{"q": int(q[i]), "r": int(r[i]), "x": round(float(x[i]), 1), "y": round(float(y[i]), 1),
              "pr": pr[i], "er": er[i], "cd": cd[i], "cma": cma[i], "lc": lc[i], "biome": biome[i]}
             for i in range(len(q))]
    print(f"  {label}: {len(hexes)} land hexes at {d / 1000:.0f} km")
    return hexes, (x, y)


def city_hexes(hexes, d):
    """Nearest land hex to each metropolis's representative point (one per metro_id)."""
    _, geoms, feats = load_layer("metro", "metro_id")
    by_uid = {}
    for g, f in zip(geoms, feats):
        by_uid.setdefault(f["properties"]["metro_id"], []).append((g, f["properties"]))
    xs = np.array([h["x"] for h in hexes])
    ys = np.array([h["y"] for h in hexes])
    cmas = np.array([h["cma"] or "" for h in hexes])
    out = {}
    for uid, parts in by_uid.items():
        g = shapely.union_all([p[0] for p in parts])
        largest = max(getattr(g, "geoms", [g]), key=lambda p: p.area)
        pt = largest.representative_point()
        d2 = (xs - pt.x) ** 2 + (ys - pt.y) ** 2
        # Prefer the nearest hex that belongs to this CMA/CA (Phase 5: Montréal's marker sat on a
        # non-CMA hex); CAs smaller than a hex have no own hex, so fall back to the nearest land hex.
        own = np.nonzero(cmas == uid)[0]
        i = int(own[np.argmin(d2[own])]) if own.size else int(np.argmin(d2))
        dist_km = math.hypot(xs[i] - pt.x, ys[i] - pt.y) / 1000
        out[uid] = {"q": hexes[i]["q"], "r": hexes[i]["r"], "metrotype": parts[0][1]["type"],
                    "cmatype": "CA" if parts[0][1]["type"] == "ZC" else "B",
                    "pruids": parts[0][1]["state_ids"], "dist_km": round(dist_km, 2)}
    return out


def give_hexless_metros_a_hex(hexes):
    """A metro whose member municipalities contain no hex centre takes the nearest hex outside every metro.

    The hex keeps its true municipality (cd); only its metro label changes, and the change is listed in the grid
    meta so the map and the data say so. A hex already labelled with another metro is never taken.
    """
    _, geoms, feats = load_layer("metro", "metro_id")
    by_uid = {}
    for g, f in zip(geoms, feats):
        by_uid.setdefault(f["properties"]["metro_id"], []).append(g)
    owners = {h["cma"] for h in hexes if h["cma"]}
    xs = np.array([h["x"] for h in hexes])
    ys = np.array([h["y"] for h in hexes])
    free = np.array([h["cma"] is None for h in hexes])
    given = {}
    for uid in sorted(by_uid):
        if uid in owners:
            continue
        g = shapely.union_all(by_uid[uid])
        largest = max(getattr(g, "geoms", [g]), key=lambda p: p.area)
        pt = largest.representative_point()
        d2 = np.where(free, (xs - pt.x) ** 2 + (ys - pt.y) ** 2, np.inf)
        i = int(np.argmin(d2))
        hexes[i]["cma"] = uid
        free[i] = False
        given[uid] = {"q": hexes[i]["q"], "r": hexes[i]["r"], "cd": hexes[i]["cd"],
                      "dist_km": round(math.sqrt(float(d2[i])) / 1000, 2),
                      "rule": "no hex centre falls in the metro's municipalities; nearest hex outside every metro"}
        print(f"  national: metro {uid} has no hex centre; gave it hex ({hexes[i]['q']},{hexes[i]['r']}) "
              f"in {hexes[i]['cd']}, {given[uid]['dist_km']} km from its point")
    return given


def corridor_clip(names):
    _, geoms, feats = load_layer("metro", "metro_id")
    wanted = set(names)
    members = [g for g, f in zip(geoms, feats) if f["properties"]["name"] in wanted]
    found = {f["properties"]["name"] for f in feats if f["properties"]["name"] in wanted}
    missing = wanted - found
    if missing:
        raise RuntimeError(f"corridor members not found in the metro layer: {sorted(missing)}")
    hull = shapely.union_all(members).convex_hull.buffer(BUFFER_KM * 1000)
    return hull, sorted(found)


def write(name, obj):
    os.makedirs(os.path.join(PROC, "hex"), exist_ok=True)
    path = os.path.join(PROC, "hex", name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"  wrote data/processed/hex/{name} ({os.path.getsize(path) / 1e6:.2f} MB)")


def main() -> int:
    d = NATIONAL_M
    hexes, (x, y) = build_grid(d)
    meta = {"crs": CRS, "orientation": "pointy-top", "spacing_m": d,
            "hex_area_km2": round(math.sqrt(3) / 2 * d * d / 1e6, 4), "count": len(hexes),
            "area_check": area_check(x, y, d), "biomes": BIOMES,
            "biome_source": "CEC NALCMS 2020 v2 legend (data/raw/cec/nalcms2020/)",
            "land_rule": "hex centre inside an INEGI MG 2024 state polygon"}
    given = give_hexless_metros_a_hex(hexes)
    if given:
        meta["metro_nearest_hex"] = given
    cities = city_hexes(hexes, d)
    write("hex_national.json", {"meta": meta, "cities": cities, "hexes": hexes})

    for key, names in CORRIDORS.items():
        clip, members = corridor_clip(names)
        sub, (sx, sy) = build_grid(INSET_M, clip=clip, label=f"inset {key}")
        write(f"hex_inset_{key}.json", {"meta": {"crs": CRS, "orientation": "pointy-top", "spacing_m": INSET_M,
                                                 "hex_area_km2": round(math.sqrt(3) / 2 * INSET_M ** 2 / 1e6, 4),
                                                 "count": len(sub), "members": members, "buffer_km": BUFFER_KM,
                                                 "area_check": area_check(sx, sy, INSET_M, n=200)},
                                        "hexes": sub})
    print("  area check:", meta["area_check"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
