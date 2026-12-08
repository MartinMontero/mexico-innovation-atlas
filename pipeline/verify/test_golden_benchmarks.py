"""Golden benchmarks for the Mexico atlas: the file's own shape, then each "verified" entry re-derived from the raw
file it names (data/raw/, never the network). Missing raw files fail the test: Phase 2 needs them.
"""
import csv
import io
import json
import os
import zipfile

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = os.path.join(os.path.dirname(__file__), "golden_benchmarks.json")
PROC = os.path.join(ROOT, "data", "processed")


@pytest.fixture(scope="module")
def golden():
    with open(PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def raw(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        pytest.fail(f"missing raw file: {path} (fetch it with the pipeline.sources workers)")
    return full


@pytest.fixture(scope="module")
def crosswalk():
    p = os.path.join(PROC, "metro", "crosswalk.json")
    if not os.path.exists(p):
        pytest.fail("missing data/processed/metro/crosswalk.json (run pipeline.builders.run_phase3)")
    return json.load(open(p, encoding="utf-8"))


# ---------------------------------------------------------------- the file itself

def test_geographic_counts_are_consistent(golden):
    geo = golden["geographic_completeness"]
    assert geo["states"]["expected"] == 32
    zm, mm, zc = (geo[k]["expected"] for k in ("zonas_metropolitanas", "metropolis_municipales", "zonas_conurbadas"))
    assert geo["metros_total"]["expected"] == zm + mm + zc
    assert geo["scored_metros"]["expected"] == zm + mm


def test_verified_claims_cite_raw_evidence(golden):
    # Guard against marking a claim confirmed without saying which raw file confirms it.
    for name, block in golden["geographic_completeness"].items():
        assert isinstance(block["verified"], bool), name
        if block["verified"]:
            assert block.get("evidence", "").startswith("data/raw/"), name
    assert golden["census_2020_population"]["evidence"].startswith("data/raw/")
    assert isinstance(golden["canary_metros_verified"], bool)
    if golden["canary_metros_verified"]:
        assert golden["canary_metros_evidence"].startswith("data/raw/")


def test_sixteen_unique_canary_metros_span_types_and_interstate(golden):
    cities = golden["canary_metros"]
    names = [c["name"] for c in cities]
    assert len(cities) == 16 and len(set(names)) == 16
    assert {c["type"] for c in cities} == {"ZM", "MM"}
    assert sum(1 for c in cities if len(c["state_ids"]) > 1) >= 3
    for c in cities:
        assert all(len(s) == 2 and 1 <= int(s) <= 32 for s in c["state_ids"]), c["name"]


def test_no_imputation_in_this_build(golden):
    rules = golden["imputation_rules"]
    assert rules["metro_value_added_is_estimated"] is False and rules["state_gdp_is_estimated"] is False


# ---------------------------------------------------------------- re-derived from raw

def _dbf_count(z, layer):
    import shapefile

    r = shapefile.Reader(dbf=io.BytesIO(z.read(f"conjunto_de_datos/{layer}.dbf")))
    return len(r)


def test_states_and_municipalities_from_marco_geoestadistico(golden):
    geo = golden["geographic_completeness"]
    z = zipfile.ZipFile(raw(geo["states"]["evidence"]))
    assert _dbf_count(z, "00ent") == geo["states"]["expected"]
    assert _dbf_count(z, "00mun") == geo["municipalities"]["expected"]


def test_metro_counts_from_metropolis_de_mexico(golden, crosswalk):
    """The crosswalk is parsed from the official PDF; its hash must match the raw file it names."""
    import hashlib

    geo = golden["geographic_completeness"]
    pdf = raw(geo["metros_total"]["evidence"])
    assert crosswalk["source_file"].replace("\\", "/") == geo["metros_total"]["evidence"]
    assert hashlib.sha256(open(pdf, "rb").read()).hexdigest() == crosswalk["source_sha256"]
    metros = crosswalk["metros"]
    by_type = {t: sum(1 for m in metros if m["type"] == t) for t in ("ZM", "MM", "ZC")}
    assert by_type == {"ZM": geo["zonas_metropolitanas"]["expected"], "MM": geo["metropolis_municipales"]["expected"],
                       "ZC": geo["zonas_conurbadas"]["expected"]}
    assert len(metros) == geo["metros_total"]["expected"]
    members = [mun for m in metros for mun in m["members"]]
    assert len(members) == len(set(members)) == geo["metro_member_municipalities"]["expected"]
    assert sum(1 for m in metros if len(m["state_ids"]) > 1) == geo["interstate_metros"]["expected"]


def test_metro_members_are_real_municipalities(crosswalk):
    """Metros are unions of whole municipalities, joined by CVEGEO, never by name."""
    import shapefile

    z = zipfile.ZipFile(raw("data/raw/inegi/mg2024/mg_2024_integrado.zip"))
    r = shapefile.Reader(dbf=io.BytesIO(z.read("conjunto_de_datos/00mun.dbf")), encoding="latin-1")
    fields = [f[0] for f in r.fields[1:]]
    codes = {str(rec[fields.index("CVEGEO")]) for rec in r.records()}
    for m in crosswalk["metros"]:
        for mun in m["members"]:
            assert mun in codes, (m["metro_id"], mun)
            assert mun[:2] in m["state_ids"], (m["metro_id"], mun)


def test_canary_metros_match_the_publication(golden, crosswalk):
    by = {m["name"]: m for m in crosswalk["metros"]}
    for c in golden["canary_metros"]:
        m = by.get(c["name"])
        assert m is not None, c["name"]
        assert m["type"] == c["type"], c["name"]
        assert sorted(m["state_ids"]) == sorted(c["state_ids"]), c["name"]


def test_census_2020_population_from_iter(golden):
    block = golden["census_2020_population"]
    z = zipfile.ZipFile(raw(block["evidence"]))
    name = next(n for n in z.namelist() if "/conjunto_de_datos/" in n and n.lower().endswith(".csv"))
    with z.open(name) as fh:
        rows = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig"))
        national = next(r for r in rows if r["ENTIDAD"] == "00" and r["MUN"] == "000" and r["LOC"] == "0000")
    assert int(national["POBTOT"]) == block["expected"]


def test_world_bank_series_are_context_only(golden):
    """Registered and labelled; no subnational metric may cite them."""
    ctx = golden["context_only_series"]
    for sid in ctx["series"]:
        raw(f"data/raw/worldbank/{sid}.json")
    regions = os.path.join(ROOT, "web", "public", "data", "regions.json")
    if os.path.exists(regions):
        data = json.load(open(regions, encoding="utf-8"))
        for level in ("cma", "er", "pr"):
            for r in data[level]:
                for k, m in r["metrics"].items():
                    if isinstance(m, dict) and m.get("value") is not None:
                        assert "World Bank" not in str(m.get("source")), (r["id"], k)
