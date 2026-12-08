"""Phase 3 (Mexico): hex grid, metrics, scoring engine and web bundle.

Grid/metrics/bundle tests read data/processed/, data/raw/ and web/public/data/ (rebuild with the commands in
CLAUDE.md). Scoring-rule tests use synthetic fixtures only; they test the rules, not data, so they never feed a
displayed number.
"""
import csv
import io
import json
import math
import os
import random
import zipfile

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROC = os.path.join(ROOT, "data", "processed")
RAW = os.path.join(ROOT, "data", "raw")
WEB = os.path.join(ROOT, "web", "public", "data")
GOLDEN = json.load(open(os.path.join(os.path.dirname(__file__), "golden_benchmarks.json"), encoding="utf-8"))
STATES = {f"{i:02d}" for i in range(1, 33)}
MEXICO_ALBERS = "+proj=aea +lat_0=12 +lat_1=17.5 +lat_2=29.5 +lon_0=-102 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs"
INSETS = ["centro", "bajio", "noreste", "occidente"]


def need(path):
    if not os.path.exists(path):
        pytest.fail(f"missing build output: {path} (run the Phase 3 builders)")
    return path


def load(path):
    return json.load(open(need(path), encoding="utf-8"))


@pytest.fixture(scope="module")
def national():
    return load(os.path.join(PROC, "hex", "hex_national.json"))


@pytest.fixture(scope="module")
def crosswalk():
    return {m["metro_id"]: m for m in load(os.path.join(PROC, "metro", "crosswalk.json"))["metros"]}


# ---------------------------------------------------------------- grid

def test_hex_geometry_is_equal_area_by_independent_geodesic_check(national):
    """Recompute the ellipsoidal area of random hexes with our own vertex math (not the builder's)."""
    from pyproj import Geod, Transformer

    assert national["meta"]["crs"] == MEXICO_ALBERS
    d = national["meta"]["spacing_m"]
    assert d == GOLDEN["national_bounds"]["hex_grid"]["national_spacing_m"]
    s = d / math.sqrt(3)
    inv = Transformer.from_crs(MEXICO_ALBERS, "EPSG:4326", always_xy=True)
    geod = Geod(ellps="WGS84")
    target = math.sqrt(3) / 2 * d * d
    random.seed(11)
    devs = []
    for h in random.sample(national["hexes"], 300):
        vx = [h["x"] + s * math.sin(math.radians(60 * k)) for k in range(6)]
        vy = [h["y"] + s * math.cos(math.radians(60 * k)) for k in range(6)]
        lon, lat = inv.transform(vx, vy)
        a, _ = geod.polygon_area_perimeter(lon, lat)
        devs.append(abs(abs(a) - target) / target * 100)
    assert max(devs) < GOLDEN["national_bounds"]["hex_grid"]["area_variance_max_pct"]
    assert national["meta"]["area_check"]["max_rel_dev_pct"] < 0.5
    assert abs(national["meta"]["hex_area_km2"] - 86.6025) < 1e-3


def test_hex_count_matches_state_polygon_area(national):
    """Grid sampling: hex count x hex area must equal the area of the state polygons (within 1%)."""
    from pipeline.builders.hexgrid import load_layer

    _, geoms, _ = load_layer("state", "state_id")
    poly_km2 = sum(g.area for g in geoms) / 1e6
    grid_km2 = national["meta"]["count"] * national["meta"]["hex_area_km2"]
    assert abs(grid_km2 - poly_km2) / poly_km2 < 0.01


def test_every_hex_has_state_and_municipality_and_valid_biome(national):
    from pipeline.builders.hexgrid import BIOMES

    biomes = set(BIOMES.values())
    unsampled = 0
    for h in national["hexes"]:
        assert h["pr"] and h["er"] and h["cd"], h
        assert h["er"] == h["pr"] and h["cd"][:2] == h["pr"], f"region outside its state: {h}"
        if h["lc"] is None:
            # Every sample fell on NALCMS no-data (coastal edges): no class is guessed; the hex renders as no data.
            assert h["biome"] is None, h
            unsampled += 1
        else:
            assert h["biome"] in biomes, h
    assert unsampled / len(national["hexes"]) < 0.005, unsampled
    assert {h["pr"] for h in national["hexes"]} == STATES


def test_hex_metro_labels_follow_the_crosswalk(national, crosswalk):
    """A hex labelled with a metro sits in one of that metro's member municipalities."""
    succ = {f["properties"]["metro_id"]: f["properties"].get("successors", [])
            for f in load(os.path.join(PROC, "boundaries", "metro.geojson"))["features"]}
    given = {(v["q"], v["r"]): uid for uid, v in national["meta"].get("metro_nearest_hex", {}).items()}
    bad = [h for h in national["hexes"]
           if h["cma"] and h["cd"] not in crosswalk[h["cma"]]["members"] + succ[h["cma"]]
           and given.get((h["q"], h["r"])) != h["cma"]]
    assert not bad, bad[:5]


def test_every_metro_owns_a_national_hex(national, crosswalk):
    """E17: a metro with no hex centre in its municipalities gets the nearest hex outside every metro, disclosed."""
    owners = {h["cma"] for h in national["hexes"] if h["cma"]}
    assert owners == set(crosswalk), sorted(set(crosswalk) - owners)
    by_q = {(h["q"], h["r"]): h for h in national["hexes"]}
    for uid, v in national["meta"].get("metro_nearest_hex", {}).items():
        h = by_q[(v["q"], v["r"])]
        assert h["cma"] == uid and h["cd"] == v["cd"], uid
        assert h["cd"] not in crosswalk[uid]["members"], uid  # only listed when no member has a centre
        assert v["dist_km"] <= national["meta"]["spacing_m"] / 1000, uid
        assert sum(1 for x in national["hexes"] if x["cma"] == uid) == 1, uid


@pytest.mark.parametrize("city", GOLDEN["canary_metros"], ids=lambda c: c["name"])
def test_canary_metro_city_hex(national, crosswalk, city):
    uid = next(k for k, m in crosswalk.items() if m["name"] == city["name"])
    c = national["cities"][uid]
    h = next(h for h in national["hexes"] if (h["q"], h["r"]) == (c["q"], c["r"]))
    assert h["pr"] in city["state_ids"], f"{city['name']} hex in state {h['pr']}"
    assert sorted(c["pruids"]) == sorted(city["state_ids"])


def test_every_metro_has_a_city_hex(national):
    cities = national["cities"]
    geo = GOLDEN["geographic_completeness"]
    assert len(cities) == geo["metros_total"]["expected"]
    assert sum(1 for c in cities.values() if c["cmatype"] == "B") == geo["scored_metros"]["expected"]
    land = {(h["q"], h["r"]) for h in national["hexes"]}
    by_q = {(h["q"], h["r"]): h for h in national["hexes"]}
    owners = {h["cma"] for h in national["hexes"] if h["cma"]}
    for uid, c in cities.items():
        assert (c["q"], c["r"]) in land, uid
        assert c["dist_km"] <= national["meta"]["spacing_m"] / 1000, uid
        if uid in owners:  # a metro that owns hexes must put its marker on one of them
            assert by_q[(c["q"], c["r"])]["cma"] == uid, f"{uid}: city marker outside its own area"


@pytest.mark.parametrize("name", INSETS)
def test_corridor_insets(name):
    d = load(os.path.join(PROC, "hex", f"hex_inset_{name}.json"))
    assert d["meta"]["spacing_m"] == GOLDEN["national_bounds"]["hex_grid"]["inset_spacing_m"]
    assert d["meta"]["count"] == len(d["hexes"]) > 100
    assert d["meta"]["area_check"]["max_rel_dev_pct"] < 0.5
    assert all(h["pr"] and h["er"] and h["cd"] for h in d["hexes"])


# ---------------------------------------------------------------- metrics

@pytest.fixture(scope="module")
def cma():
    return {r["id"]: r for r in load(os.path.join(PROC, "metrics", "cma.json"))}


@pytest.fixture(scope="module")
def er():
    return {r["id"]: r for r in load(os.path.join(PROC, "metrics", "er.json"))}


def _all_records():
    for level in ("cma", "er", "pr"):
        for r in load(os.path.join(PROC, "metrics", f"{level}.json")):
            for k, m in r["metrics"].items():
                if isinstance(m, dict) and "status" in m:
                    yield level, r, k, m


def test_region_counts(cma, er):
    geo = GOLDEN["geographic_completeness"]
    assert len(cma) == geo["metros_total"]["expected"]
    assert set(er) == STATES
    assert {r["id"] for r in load(os.path.join(PROC, "metrics", "pr.json"))} == STATES


def test_missing_values_are_never_zero_filled():
    """Rule 3: any status other than ok/estimated carries no number."""
    for level, r, k, m in _all_records():
        assert m["status"] in ("ok", "estimated", "na", "blocked"), (level, r["id"], k)
        if m["status"] not in ("ok", "estimated"):
            assert m["value"] is None, (level, r["id"], k)
        if m["status"] == "ok":
            assert isinstance(m["value"], (int, float)) and math.isfinite(m["value"]), (level, r["id"], k)
            assert m["source"] and m["year"], (level, r["id"], k)


def test_nothing_is_imputed_in_this_build():
    """GOLDEN imputation_rules: metro value added and state GDP are observed; no value carries is_estimated."""
    for level, r, k, m in _all_records():
        assert m["status"] != "estimated" and m.get("is_estimated") is False, (level, r["id"], k)


def test_city_vc_is_blocked(cma):
    for r in cma.values():
        vc = r["metrics"]["vc_per_capita"]
        assert vc["status"] == "blocked" and vc["value"] is None


def test_metro_population_is_the_sum_of_its_municipalities(cma, crosswalk):
    """Re-derived from the raw ITER file: municipal totals are LOC 0000 rows (exact match, never a prefix)."""
    z = zipfile.ZipFile(os.path.join(RAW, "inegi", "censo2020", "iter_00_cpv2020_csv.zip"))
    name = next(n for n in z.namelist() if "/conjunto_de_datos/" in n and n.lower().endswith(".csv"))
    pop = {}
    with z.open(name) as fh:
        for row in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig")):
            if row["LOC"] == "0000" and row["MUN"] != "000" and row["ENTIDAD"] != "00":
                pop[row["ENTIDAD"] + row["MUN"]] = int(row["POBTOT"])
    for uid, r in cma.items():
        assert r["metrics"]["population"]["value"] == sum(pop[m] for m in crosswalk[uid]["members"]), r["name"]


def test_state_gdp_uses_same_year_population(er):
    """F12: GDP per person = PIBE GDP / CONAPO population of the GDP's own year."""
    from pipeline.builders.metrics import conapo_states

    pop = conapo_states()
    for sid, r in er.items():
        g, gdp = r["metrics"]["gdp_per_capita"], r["metrics"]["gdp_mmxn"]
        assert g["status"] == "ok" and gdp["status"] == "ok", r["name"]
        year, _, pop_year = g["year"].partition(" / pop ")
        year = int(year)
        assert int(pop_year) == year, r["name"]
        assert str(gdp["year"]).startswith(str(year)), r["name"]
        assert g["value"] == round(1e6 * gdp["value"] / pop[sid][year]), r["name"]


def test_metros_without_research_institutions_are_na_not_zero(cma):
    sci = load(os.path.join(RAW, "openalex", "metro_distinct_works_2021_2025.json"))
    with_rows = {r["metro_id"] for r in sci["metros"]}
    for uid, r in cma.items():
        if uid not in with_rows:
            # N3: "no research institutions located here", never 0 and never a percentile.
            for k in ("science_works_per_100k", "science_top10_share_pct", "ai_works_share_pct"):
                w = r["metrics"][k]
                assert w["status"] == "na" and w["value"] is None, (r["name"], k)
                assert "no research institutions" in w["note"], (r["name"], k)


def test_government_rule_is_applied_uniformly():
    """N1: government bodies excluded as government totals are never queried for a place."""
    for fn, key in (("metro_distinct_works_2021_2025.json", "metros"), ("state_distinct_works_2021_2025.json", "states")):
        d = load(os.path.join(RAW, "openalex", fn))
        gov = d["government_excluded"]
        assert gov and all(v["reason"] for v in gov.values())
        queried = {i for r in d[key] for i in r["queried_ids"]}
        assert not queried & set(gov), fn
        assert d["government_excluded_total_works_2021_2025"] == sum(v["own_works_2021_2025"] for v in gov.values())


def test_top10_share_needs_minimum_works():
    """Re-audit M2: no top-10% or AI share is shown on fewer than MIN_WORKS_FOR_SHARE works."""
    from pipeline.builders.metrics import MIN_WORKS_FOR_SHARE

    for level in ("cma", "er"):
        for r in load(os.path.join(PROC, "metrics", f"{level}.json")):
            works = r["metrics"].get("science_works_2021_2025")
            for k in ("science_top10_share_pct", "ai_works_share_pct"):
                share = r["metrics"].get(k)
                if share and share["status"] == "ok":
                    assert works and works["value"] >= MIN_WORKS_FOR_SHARE, (level, r["name"], k)


def test_unlocated_institutions_are_never_placed():
    """Re-audit M3: institutions located only to a state or country centroid are not attributed."""
    for fn, key in (("metro_distinct_works_2021_2025.json", "metros"), ("state_distinct_works_2021_2025.json", "states")):
        d = load(os.path.join(RAW, "openalex", fn))
        unloc = set(d["unlocated_excluded"])
        assert not unloc & {i for r in d[key] for i in r["queried_ids"]}, fn


def test_science_disclosures_are_in_the_bundle():
    """Re-audit M1: government totals, exclusions and the top-100 cap ship with the site."""
    ctx = load(os.path.join(WEB, "science_context.json"))
    raw = load(os.path.join(RAW, "openalex", "metro_distinct_works_2021_2025.json"))
    assert ctx["government"]["records"] == len(raw["government_excluded"])
    assert ctx["government"]["own_works_2021_2025"] == raw["government_excluded_total_works_2021_2025"]
    assert ctx["unlocated"]["records"] == len(raw["unlocated_excluded"])
    assert ctx["by_cma"]["09.1.01"]["government_records"] > 0, "Ciudad de México HQ note missing"
    assert ctx["top_n_cap"] == 100


def test_state_science_per_100k_for_every_state(er):
    ok = sum(1 for r in er.values() if r["metrics"]["science_works_per_100k"]["status"] == "ok")
    assert ok == 32


def test_metro_science_per_100k_waits_on_municipal_projections(cma):
    """N6: a 2021-2025 flow needs a 2021-2025 population; the 2020 Census is not substituted."""
    registered = os.path.exists(os.path.join(PROC, "inputs", "conapo_municipal.json"))
    for r in cma.values():
        m = r["metrics"]["science_works_per_100k"]
        if not registered:
            assert m["status"] in ("blocked", "na") and m["value"] is None, r["name"]


def test_metro_science_per_100k_uses_municipal_projections(cma, crosswalk):
    """N6 with CONAPO municipal projections registered: works / mean 2021-2025 population of the members."""
    path = os.path.join(PROC, "inputs", "conapo_municipal.json")
    if not os.path.exists(path):
        pytest.skip("CONAPO municipal projections not registered")
    mun = load(path)["mun"]
    for uid, r in cma.items():
        w, s = r["metrics"].get("science_works_2021_2025"), r["metrics"]["science_works_per_100k"]
        if s["status"] != "ok":
            continue
        keys = crosswalk[uid]["members"] + [c for c in r.get("successors", []) if c in mun]
        pm = sum(sum(mun[c][str(y)] for c in keys) for y in range(2021, 2026)) / 5
        assert s["value"] == round(1e5 * w["value"] / pm, 2), r["name"]


def test_owner_inputs_store_no_names():
    """The SNII register names each member; the input keeps counts per state only."""
    path = os.path.join(PROC, "inputs", "snii.json")
    if not os.path.exists(path):
        pytest.skip("SNII register not registered")
    text = open(path, encoding="utf-8").read()
    assert "cvu" not in text and "nombre" not in text and "apellido" not in text
    d = load(path)
    assert set(d) == {"er"} and len(d["er"]) == 32
    assert all(set(v) == {"num", "year", "source", "note", "by_level"} for v in d["er"].values())


def test_regpat_and_snii_are_state_only(cma, er):
    """REGPAT and SNII place people by state: metros are N/A with a reason, never 0 or blocked once registered."""
    for key, f in (("pct_patents_per_100k", "regpat.json"), ("epo_patents_per_100k", "regpat.json"),
                   ("research_chairs_per_100k", "snii.json")):
        if not os.path.exists(os.path.join(PROC, "inputs", f)):
            continue
        for r in cma.values():
            v = r["metrics"][key]
            assert v["status"] == "na" and v["value"] is None and v["note"], (r["name"], key)
        assert all(r["metrics"][key]["status"] == "ok" for r in er.values()), key


def test_regpat_rates_use_window_mean_population(er):
    path = os.path.join(PROC, "inputs", "regpat.json")
    if not os.path.exists(path):
        pytest.skip("REGPAT not registered")
    from pipeline.builders.metrics import conapo_states, mean_pop

    rp, pop = load(path)["er"], conapo_states()
    for sid, r in er.items():
        for office in ("pct", "epo"):
            y0, y1 = rp[sid][f"{office}_window"]
            want = round(1e5 * rp[sid][f"{office}_per_year"] / mean_pop(pop[sid], y0, y1), 3)
            assert r["metrics"][f"{office}_patents_per_100k"]["value"] == want, (r["name"], office)


def test_large_employers_exclude_education_health_and_government():
    from pipeline.builders.metrics import LARGE_EXCLUDED

    assert set(LARGE_EXCLUDED) == {"61", "62", "93"}


# ---------------------------------------------------------------- scoring rules (synthetic fixtures)

from pipeline.builders import emit  # noqa: E402
from pipeline.builders.score_pipeline import percentiles, track1, track2  # noqa: E402


def test_percentiles_median_is_50_and_ties_share_rank():
    p = percentiles({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5})
    assert p["c"] == 50.0
    t = percentiles({"a": 1, "b": 1, "c": 3})
    assert t["a"] == t["b"]


def test_break_rule_needs_prior_stage_above_50_and_drop_of_20():
    r = track1({"science": 80, "patents": 59.9, "startups": 70, "scaleup": 75})
    assert r["breaks"] == [{"from": "science", "to": "patents", "drop": 20.1}]
    assert r["outcome"]["label"] == "Science ahead of startups"
    assert track1({"science": 50, "patents": 20, "startups": 30, "scaleup": 30})["breaks"] == []  # prior not > 50


def test_ip_leakage_and_outcomes(monkeypatch):
    from pipeline.builders import score_pipeline
    # Audit M3: with no ownership source, the leakage warning is never raised.
    r = track1({"science": 70, "patents": 65, "startups": 70, "scaleup": 70}, ip_retention_pct=35)
    assert r["outcome"]["label"] == "Chain works" and r["ip_leakage_warning"] is False
    # The rule itself, for when a source with foreign filings and assignments makes it assessable.
    monkeypatch.setattr(score_pipeline, "IP_LEAKAGE_ASSESSABLE", True)
    assert track1({"science": 70, "patents": 65, "startups": 70, "scaleup": 70}, ip_retention_pct=35)["outcome"]["label"] == "Patents leaking abroad"
    monkeypatch.setattr(score_pipeline, "IP_LEAKAGE_ASSESSABLE", False)
    assert track1({"science": 70, "patents": 65, "startups": 70, "scaleup": 70}, ip_retention_pct=45)["outcome"]["label"] == "Chain works"
    assert track1({"science": 70, "patents": 70, "startups": 75, "scaleup": 50})["outcome"]["label"] == "Startups ahead of scaleups"
    assert track1({"science": 30, "patents": 40, "startups": 45, "scaleup": 60})["outcome"]["label"] == "Growth ahead of research"
    assert track1({"science": 40, "patents": 40, "startups": 40, "scaleup": 40})["outcome"]["label"] == "Low across stages / No clear break"


def test_missing_stages_make_outcome_not_computable():
    r = track1({"science": 80, "patents": None, "startups": 40, "scaleup": None})
    assert r["outcome"] == {"label": "not computable", "missing_stages": ["patents", "scaleup"]}
    assert r["breaks"] == []  # science and startups are not adjacent


def test_track2_categories():
    assert track2({"science": 70, "patents": 70, "startups": 70}, 70)["category"]["label"] == "Strong base, strong reach"
    assert track2({"science": 80, "patents": 70, "startups": 60}, 40)["category"]["label"] == "Base ahead of reach"
    assert track2({"science": 35, "patents": 35, "startups": 35}, 70)["category"]["label"] == "Small base"  # < 3 projects
    assert track2({"science": 40, "patents": 40, "startups": 40}, 50)["category"]["label"] == "In line"  # 40 is not < 40
    assert track2({"science": 50, "patents": 50, "startups": 50}, 80, active_projects=3)["category"]["label"] == "Reach ahead of base"
    assert track2({"science": 50, "patents": None, "startups": 50}, None)["category"]["label"] == "not computable"
    assert track2({"science": 50, "patents": None, "startups": 70}, 55)["base_partial"] is True


def test_chain_patents_stage_uses_pct_only_by_state():
    """O17: PCT stands in for IMPI at state level; metros have no Patents value, so no metro gets a diagnosis."""
    scores = load(os.path.join(WEB, "scores.json"))
    for r in scores["cma"]["regions"]:
        assert r["track1"]["outcome"]["label"] == "not computable", r["id"]
        assert "patents" in r["track1"]["outcome"]["missing_stages"], r["id"]
    if "IMPI" not in emit.closed_conditions():
        for r in scores["er"]["regions"]:
            pat = r["stages"]["patents"]
            assert set(pat["indicators"]) == {"pct_patents_per_100k"}, r["id"]
            assert pat["stand_in"] == {"pct_patents_per_100k": "patents_per_100k"}, r["id"]
            assert pat["missing"]["patents_per_100k"] == "blocked", r["id"]


def test_stand_in_yields_to_the_preferred_indicator():
    from pipeline.builders.score_pipeline import stage_scores
    pct = {"patents_per_100k": {"a": 80.0}, "pct_patents_per_100k": {"a": 20.0, "b": 30.0}}
    scores, detail = stage_scores("a", pct, {})
    assert scores["patents"] == 80.0 and "stand_in" not in detail["patents"]
    scores, detail = stage_scores("b", pct, {})
    assert scores["patents"] == 30.0 and detail["patents"]["stand_in"] == {"pct_patents_per_100k": "patents_per_100k"}


# ---------------------------------------------------------------- bundle

def test_bundle_validates_and_fits_payload_budget():
    from pipeline.builders.emit import MAX_INITIAL_BYTES, validate

    need(os.path.join(WEB, "hex_national.json"))
    report = validate()
    assert report["ok"], report["problems"]
    assert report["initial_payload_bytes"] < MAX_INITIAL_BYTES <= GOLDEN["national_bounds"]["payload_max_bytes"]


def test_layer_gating_follows_spec():
    """SPEC §5.8: a layer displays only when every condition is closed; a hidden layer always states why."""
    layers = load(os.path.join(WEB, "layers.json"))
    closed = emit.closed_conditions()
    assert set(layers) >= set(emit.LAYERS)
    for name, spec in emit.LAYERS.items():
        if not set(spec["conditions"]) <= closed:
            assert layers[name]["display"] is False, name
        if not layers[name]["display"]:
            assert layers[name]["reason"], name
    for shown in ("economy_gdp", "business_density", "science", "terrain", "digital_access"):
        assert layers[shown]["display"] is True, shown


def test_hidden_point_layers_ship_no_points():
    feats = load(os.path.join(WEB, "map_features.json"))
    layers = load(os.path.join(WEB, "layers.json"))
    for k in ("beacons", "ai_compute"):
        layer = "cluster_beacons" if k == "beacons" else "ai_compute"
        if not layers[layer]["display"]:
            assert feats[k]["status"] == "not_covered" and not feats[k].get("items"), k


def test_provenance_inputs_are_hashed_in_manifest():
    prov = load(os.path.join(WEB, "provenance.json"))
    assert prov["inputs"] and all(p["in_manifest"] and p["sha256"] for p in prov["inputs"])


def test_crosswalk_matches_sedatu_published_csvs():
    """E14: the crosswalk read from the PDF annex equals the publication's own CSVs (92 metros, every member)."""
    base = os.path.join(RAW, "sedatu", "metropolis2020")
    tip = os.path.join(base, "municipios_tipologia.csv")
    if not os.path.exists(tip):
        pytest.skip("SEDATU Metrópolis 2020 CSVs not registered")
    published = {}
    with open(tip, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            published.setdefault(row["clave_metropoli"], set()).add(f"{int(row['clave_compuesta_municipio']):05d}")
    with open(os.path.join(base, "metropolis_caracteristicas.csv"), encoding="utf-8-sig", newline="") as fh:
        metro_ids = {row["clave_metropoli"] for row in csv.DictReader(fh)}
    cw = load(os.path.join(PROC, "metro", "crosswalk.json"))
    ours = {m["metro_id"]: set(m["members"]) for m in cw["metros"]}
    assert len(ours) == 92 and set(ours) == set(published) == metro_ids
    diff = {k: (sorted(ours[k] - published[k]), sorted(published[k] - ours[k])) for k in ours if ours[k] != published[k]}
    assert diff == {}


def test_successor_municipalities_join_their_parent_metro():
    """E16: municipalities created after 2020 join the metro of their 2020 parent for 2023-2026 sums."""
    succ = load(os.path.join(PROC, "metro", "successors.json"))["successors"]
    joined = {k: v["metro_id"] for k, v in succ.items() if v["metro_id"]}
    assert joined == {"02007": "02.2.03", "24059": "24.1.01", "25019": "25.2.01"}
    assert succ["02007"]["parent"] == "02002" and succ["25020"]["parent"] == "25011"
    cma = {r["id"]: r for r in load(os.path.join(PROC, "metrics", "cma.json"))}
    for k, mid in joined.items():
        assert k in cma[mid]["successors"] and k not in cma[mid]["members"]


def test_endutih_2024_matches_the_published_state_table(er, cma):
    """E5: the 2024 survey share equals the main sheet's 'Internet / Por ciento' column for all 32 states;
    metros are N/A (the survey is representative by state)."""
    path = os.path.join(RAW, "inegi", "endutih2024", "2024_h2ed110.xlsx")
    if not os.path.exists(path):
        pytest.skip("ENDUTIH 2024 table not downloaded")
    import openpyxl
    import unicodedata

    def fold(s):
        return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower().strip()

    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    col = rows[1].index("Internet") + 1  # (Absolutos, Por ciento) pairs: the percentage follows the count
    pct = {fold(r[0]): r[col] for r in rows[4:36]}
    assert len(pct) == 32
    for sid, r in er.items():
        v = r["metrics"]["household_internet_pct_2024"]
        assert v["status"] == "ok" and v["year"] == "2024", r["name"]
        assert v["value"] == round(pct[fold(r["name"])], 1), r["name"]
        assert "CV" in v["note"] and "90% interval" in v["note"]
    assert all(r["metrics"]["household_internet_pct_2024"]["status"] == "na" for r in cma.values())


def test_impi_state_patents_match_the_published_table():
    """E3: Inv 3 of IMPI en cifras, re-read independently of the builder; totals reconcile every year."""
    import openpyxl

    from pipeline.builders import impi
    if not impi.present():
        pytest.skip("IMPI workbook not downloaded")
    ws = openpyxl.load_workbook(impi.RAW, read_only=True, data_only=True)["Inv 3"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = next(r for r in rows if r and r[1] == "Entidad Federativa /\nState")
    col = {y: hdr.index(y) for y in range(2021, 2026)}
    jal = next(r for r in rows if r and r[1] == "Jalisco")
    num = lambda v: 0 if v == "-" else int(v)
    want = sum(num(jal[c]) for c in col.values()) / 5
    ip = load(os.path.join(PROC, "inputs", "patents.json"))
    assert ip["er"]["14"]["per_year"] == want
    er = {r["id"]: r for r in load(os.path.join(PROC, "metrics", "er.json"))}
    v = er["14"]["metrics"]["patents_per_100k"]
    assert v["status"] == "ok" and v["year"] == "2021-2025"
    audit = load(os.path.join(PROC, "inputs", "patents_audit.json"))
    assert all(c["states_plus_abroad"] == c["published_total"] for c in audit["years"].values())
    cma = load(os.path.join(PROC, "metrics", "cma.json"))
    assert all(r["metrics"]["patents_per_100k"]["status"] == "na" for r in cma)


def test_secihti_funding_matches_the_published_tables():
    """O7: Morelos's paid amounts re-read from the raw F002/F003 tables, independently of the builder."""
    from pipeline.builders import secihti_funding as sf
    if not sf.present():
        pytest.skip("F002/F003 tables not downloaded")
    want = {}
    for y, (name, scol, acol, _, _) in sf.TABLES.items():
        with open(os.path.join(sf.RAW, "funding", name), encoding="utf-8-sig", newline="") as fh:
            want[y] = sum(float(r[acol]) for r in csv.DictReader(fh)
                          if r[scol].strip().upper() in ("MORELOS", "CUERNAVACA") and r[acol].strip())
    fund = load(os.path.join(PROC, "inputs", "secihti_funding.json"))
    assert fund["window"] == [2021, 2023]
    got = fund["er"]["17"]
    for y in (2021, 2022, 2023):
        assert abs(got["paid"][str(y)] - want[y]) < 0.01
    assert abs(got["per_year"] - round((want[2021] + want[2022] + want[2023]) / 3, 2)) < 0.01
    er = {r["id"]: r for r in load(os.path.join(PROC, "metrics", "er.json"))}
    v = er["17"]["metrics"]["research_funding_per_capita"]
    assert v["status"] == "ok" and v["year"] == "2021-2023"
    cma = load(os.path.join(PROC, "metrics", "cma.json"))
    assert all(r["metrics"]["research_funding_per_capita"]["status"] == "na" for r in cma)


def test_secihti_funding_leaves_out_2024_and_multi_state_rows():
    """O7: the 2024 table's repeat of 2023 is recorded; no row naming several states is credited to one."""
    from pipeline.builders import secihti_funding as sf
    if not sf.present():
        pytest.skip("F002/F003 tables not downloaded")
    audit = load(os.path.join(PROC, "inputs", "secihti_funding_audit.json"))
    assert audit["repeats_previous_year"]["2024"]["share_of_amount_pct"] > sf.REPEAT_LIMIT_PCT
    assert all(audit["repeats_previous_year"][y]["share_of_amount_pct"] <= sf.REPEAT_LIMIT_PCT for y in ("2022", "2023"))
    assert "unmatched" not in audit["tables"]["2022"]["paid_left_out"]
    assert audit["tables"]["2021"]["paid_left_out"]["several states"] > 0
    pdf = {p["project"]: p for f in audit["pdf_lists"] for p in f.get("projects", [])}
    assert pdf["C-10/2022"]["in_tables"] == [2022]


def test_geo_corrections_place_cenam_and_coveicydet_in_their_states():
    """Audit 4 M2: CENAM is queried for Querétaro, COVEICYDET for Veracruz, never where OpenAlex's coordinates put them."""
    import json, os
    raw = os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw", "openalex")
    st = json.load(open(os.path.join(raw, "state_distinct_works_2021_2025.json"), encoding="utf-8"))
    mt = json.load(open(os.path.join(raw, "metro_distinct_works_2021_2025.json"), encoding="utf-8"))
    q = {r["state_id"]: set(r["queried_ids"]) for r in st["states"]}
    qm = {r["metro_id"]: set(r["queried_ids"]) for r in mt["metros"]}
    assert "I4387153439" in q["22"] and "I4387153439" not in q["12"]
    assert "I4387153439" in qm["22.1.01"] and "I4387153439" not in qm.get("12.2.02", set())
    assert "I4405259205" in q["30"] and "I4405259205" not in q["08"]
    assert set(st["geo_corrections"]) == {"I4387153439", "I4405259205"}


def test_openalex_unstable_places_carry_a_note():
    """Audit 4 M1: León's count breaks OpenAlex's own institution bound, so its value says so."""
    import json, os
    cma = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "data", "processed", "metrics", "cma.json"),
                         encoding="utf-8"))
    regions = cma["regions"] if isinstance(cma, dict) and "regions" in cma else cma
    leon = next(r for r in (regions.values() if isinstance(regions, dict) else regions)
                if (r.get("id") or r.get("metro_id")) == "11.1.02")
    assert "audit 4 M1" in leon["metrics"]["science_works_per_100k"]["note"]
