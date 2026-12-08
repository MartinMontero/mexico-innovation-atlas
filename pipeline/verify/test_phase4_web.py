"""Phase 4 (Mexico): web app inputs and generated findings (CUSTOM_SPEC C7).

The findings text must be reproducible from the metrics, use only layers that may
display, and the web dependencies must be pinned exactly.
"""
import json
import os
import re

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WEB_DATA = os.path.join(ROOT, "web", "public", "data")
PROC = os.path.join(ROOT, "data", "processed")


def load(path):
    if not os.path.exists(path):
        pytest.fail(f"missing: {path}")
    return json.load(open(path, encoding="utf-8"))


@pytest.fixture(scope="module")
def findings():
    return {f["id"]: f for f in load(os.path.join(WEB_DATA, "findings.json"))}


def test_findings_use_only_displayable_layers(findings):
    layers = load(os.path.join(WEB_DATA, "layers.json"))
    assert findings
    for f in findings.values():
        assert layers[f["layer"]]["display"] is True, f["id"]
        assert f["text"]["es"] and f["text"]["en"] and f["title"]["es"] and f["title"]["en"], f["id"]


def _states():
    return load(os.path.join(PROC, "metrics", "er.json"))


def test_gdp_finding_matches_metrics(findings):
    st = [r for r in _states() if r["metrics"]["gdp_per_capita"]["status"] == "ok"]
    hi = max(st, key=lambda r: r["metrics"]["gdp_per_capita"]["value"])
    lo = min(st, key=lambda r: r["metrics"]["gdp_per_capita"]["value"])
    f = findings["gdp_per_capita_range"]
    for lang in ("es", "en"):
        text = f["text"][lang]
        assert hi["name"] in text and lo["name"] in text
        assert f"{hi['metrics']['gdp_per_capita']['value']:,.0f}" in text
        assert f"{lo['metrics']['gdp_per_capita']['value']:,.0f}" in text
    ratio = hi["metrics"]["gdp_per_capita"]["value"] / lo["metrics"]["gdp_per_capita"]["value"]
    assert f"{ratio:,.1f}" in f["text"]["en"]
    assert f["year"] == hi["metrics"]["gdp_per_capita"]["year"].split(" / pop ")[0]


def test_gdp_finding_discloses_mining_where_it_dominates(findings):
    """A state at the top of GDP per person because of oil says so in the caveat (both languages)."""
    from pipeline.builders.findings import MINING_NOTE_PCT

    st = sorted((r for r in _states() if r["metrics"]["gdp_per_capita"]["status"] == "ok"),
                key=lambda r: -r["metrics"]["gdp_per_capita"]["value"])[:3]
    cav = findings["gdp_per_capita_range"]["caveat"]
    for r in st:
        m = r["metrics"]["mining_share_vab_pct"] if "mining_share_vab_pct" in r["metrics"] else None
        if m is None:
            pr = {x["id"]: x for x in load(os.path.join(PROC, "metrics", "pr.json"))}
            m = pr[r["id"]]["metrics"]["mining_share_vab_pct"]
        if m["status"] == "ok" and m["value"] >= MINING_NOTE_PCT:
            assert r["name"] in cav["es"] and r["name"] in cav["en"], r["name"]
            assert f"{m['value']:,.1f}" in cav["en"]
    for lang in ("es", "en"):
        for sentence in cav[lang].split(". "):
            assert sentence[:1].isupper(), (lang, sentence)


def test_science_finding_matches_metrics(findings):
    st = [r for r in _states() if r["metrics"]["science_works_per_100k"]["status"] == "ok"]
    hi = max(st, key=lambda r: r["metrics"]["science_works_per_100k"]["value"])
    lo = min(st, key=lambda r: r["metrics"]["science_works_per_100k"]["value"])
    text = findings["science_range"]["text"]["en"]
    assert hi["name"] in text and lo["name"] in text
    assert f"{hi['metrics']['science_works_per_100k']['value']:,.0f}" in text


def test_internet_finding_matches_metrics(findings):
    st = [r for r in _states() if r["metrics"]["household_internet_pct"]["status"] == "ok"]
    hi = max(st, key=lambda r: r["metrics"]["household_internet_pct"]["value"])
    lo = min(st, key=lambda r: r["metrics"]["household_internet_pct"]["value"])
    f = findings["internet_range"]
    assert f"{hi['metrics']['household_internet_pct']['value']:,.1f}%" in f["text"]["en"]
    assert f"{lo['metrics']['household_internet_pct']['value']:,.1f} %" in f["text"]["es"]


def test_spanish_findings_use_es_mx_number_format(findings):
    """es-MX groups thousands with a comma and uses a decimal point, like en; percent takes a space."""
    for f in findings.values():
        es = f["text"]["es"]
        assert not re.search(r"\d \d{3}\b", es), es  # no space grouping (fr-CA style)
        assert not re.search(r"\d,\d{1,2}\b(?!\d)", es), es  # no decimal comma
    assert re.search(r"\d\.\d %", findings["internet_range"]["text"]["es"])


def test_web_dependencies_are_pinned_exactly():
    pkg = load(os.path.join(ROOT, "web", "package.json"))
    for section in ("dependencies", "devDependencies"):
        for name, ver in pkg.get(section, {}).items():
            assert re.fullmatch(r"\d+\.\d+\.\d+", ver), f"{name}@{ver} is not an exact version"
    assert os.path.exists(os.path.join(ROOT, "web", "package-lock.json"))


def test_feedback_target_not_faked():
    cfg = open(os.path.join(ROOT, "web", "src", "config.ts"), encoding="utf-8").read()
    m = re.search(r"FEEDBACK_URL: string \| null = (.+);", cfg)
    assert m, "FEEDBACK_URL missing"
    value = m.group(1).strip()
    assert value == "null" or value.startswith(("\"https://", "\"mailto:")), value
