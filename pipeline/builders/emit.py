"""Phase 3: emit the static web bundle (web/public/data/) and validate it.

Inputs: data/processed/{hex,metrics,scores}/ and data/raw/openalex (Wonders).
Outputs (compact JSON, no NaN/Infinity):
  hex_national.json        national 10 km grid: columns q, r, biome, pr, er, cd, cma
  hex_inset_<corridor>.json 5 km corridor insets (same columns)
  regions.json             metropolis ("cma"), state ("er" scored, "pr" macro) records with metric records
  scores.json              Track 1 / Track 2 results for metropolises and states
  map_features.json        city hexes + 4X yields, University Wonders, Cluster Beacons, AI compute
  layers.json              which lenses may display, and why not (SPEC §5.8)
  provenance.json          every input file with its manifest sha256, and build info

Usage:  .venv\\Scripts\\python -m pipeline.builders.emit
"""
import json
import math
import os
import sys
from datetime import datetime, timezone

import numpy as np
from pyproj import Transformer

from pipeline.builders.hexgrid import MEXICO_ALBERS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROC = os.path.join(ROOT, "data", "processed")
RAW = os.path.join(ROOT, "data", "raw")
WEB = os.path.join(ROOT, "web", "public", "data")
MAX_INITIAL_BYTES = 15 * 1024 * 1024
INITIAL = ["hex_national.json", "regions.json", "scores.json", "map_features.json", "layers.json",
           "findings.json", "provenance.json", "science_context.json"]  # insets load on demand
WONDERS = 25
BIOME_ORDER = ["tropical_forest", "temperate_forest", "shrubland", "grassland", "cropland", "wetland", "barren",
               "urban", "water"]

NEW_LAYER = "new in this build: checked by the pipeline tests; independent re-audit pending"
# Independent re-audit of the rebuilt bundle, 2026-12-08 (qa/VERIFICATION_REPORT_2.md, per-layer verdicts).
AUDIT_2 = "qa/VERIFICATION_REPORT_2.md (2026-12-08)"
AUDIT_3 = "qa/VERIFICATION_REPORT_3.md (2026-12-08: ENDUTIH 2024, post-2020 municipalities, hex labels)"
AUDIT_4 = ("qa/VERIFICATION_REPORT_4.md (2026-12-08: government rule O11/O18, SECIHTI funding, IMPI patents, "
           "chain by state, E17; M1-M3 fixed after the audit)")
AUDITED = "independently audited: re-derived from the raw files (" + AUDIT_2 + ")"
AUDIT_VERDICTS = {
    "economy_gdp": AUDIT_2 + "; " + AUDIT_3, "business_density": AUDIT_2 + "; " + AUDIT_3,
    "digital_access": AUDIT_2 + "; " + AUDIT_3, "terrain": AUDIT_2 + "; " + AUDIT_3,
    # may display with the government-rule caveat kept visible while the owner ruling (MISSING_WORK O11) is open
    "science": AUDIT_2 + "; " + AUDIT_3 + "; " + AUDIT_4 + "; funding by state only",
    "ai_talent": AUDIT_2 + "; government-rule caveat required",
    # by state only; displays after MJ1 (3-decimal display) was fixed
    "intl_patents": AUDIT_2 + "; by state only", "research_chairs": AUDIT_2 + "; by state only",
    "patents_ip": AUDIT_4 + "; by state only", "innovation_chain": AUDIT_4 + "; by state only",
}
OWNER_DOWNLOAD = ("served only from repodatos.atdt.gob.mx (datos.gob.mx), which refuses scripted clients; the "
                  "owner can download it in a browser and register it (data/ISSUES.md)")

# Data conditions a blocked layer waits for, and the processed file whose presence closes each one.
CONDITION_FILES = {"SNII": "inputs/snii.json", "SECIHTI-FUNDING": "inputs/secihti_funding.json",
                   "IMPI": "inputs/patents.json", "REGPAT": "inputs/regpat.json", "EDN": "inputs/edn.json",
                   "CONAPO-MUN": "inputs/conapo_municipal.json"}

# SPEC §5.8 display gating. A layer displays only when every condition is closed AND verified.
LAYERS = {
    "economy_gdp": {"display": True, "conditions": [],
                    "caveats": ["States: GDP at market prices (INEGI PIBE, base 2018), constant 2018 pesos, per person "
                                "with CONAPO population of the same year",
                                "PIBE is not published below the state: a metropolis shows census gross value added "
                                "(Censos Económicos 2024, reference year 2023) and value added per person employed",
                                NEW_LAYER]},
    "business_density": {"display": True, "conditions": [],
                         "caveats": ["economic units (establishments), not firms (F11), Censos Económicos 2024",
                                     "per 1,000 residents, CONAPO 2023 projections, the census's reference year (F12; "
                                     "metropolises: the sum of their member municipalities)",
                                     NEW_LAYER]},
    "science": {"display": True, "conditions": [],
                "caveats": ["Government bodies (owner ruling O11/O18, 2026-12-08): a body with one site, or all its "
                            "sites in one metropolis, is credited to that metropolis (for example the national cancer "
                            "and genomic medicine institutes in Ciudad de México); a state government body is credited "
                            "to its state only; ministries, national networks and institutes with sites in more than "
                            "one state (for example INSP, CIAD, CIATEJ, CentroGeo) are reported as national "
                            "government totals. Register with sources: pipeline/reference/government_sites.json",
                            "distinct works 2021-2025; per 100k mean 2021-2025 CONAPO population (metropolises: "
                            "municipal projections summed over members); top-10% share needs >= 500 works",
                            "multi-campus systems recorded under one head office (for example Tecnológico de "
                            "Monterrey) are credited to the head office's city",
                            "in the largest regions only the 100 most active institutions are counted",
                            "States: SECIHTI project funding (F002/F003 open data, owner ruling O7) is current pesos, annual "
                            "mean 2021-2023 per person: 2021-2022 the amount paid in the fiscal year, 2023 the amount "
                            "paid for the stage carried out in 2023; 2021-2022 by the "
                            "state where the project is carried out, 2023 by the beneficiary's state. Projects listed "
                            "under several states, without a state or abroad are left out (about 22% of the 2021 "
                            "and 2022 amounts, 5% of 2023). 2024 is not used: its table repeats most 2023 rows. "
                            "Metropolises: not computable (the tables give no municipality)",
                            NEW_LAYER]},
    "innovation_chain": {"display": False, "conditions": ["IMPI", "SNII", "SECIHTI-FUNDING"],
                         "scope": "state only",
                         "reason": "by state only; metropolises are not computable at the Patents stage (independent "
                                   "audit 4)",
                         "caveats": ["Patents stage: IMPI patent applications by Mexican applicants per 100k, by "
                                     "the applicant's state (IMPI en cifras, Inv 3, 2021-2025), as the Canadian atlas "
                                     "uses CIPO applications. If a state had no IMPI value, OECD REGPAT PCT "
                                     "applications would stand in (owner ruling O17, 2026-12-08); today none needs it",
                                     "by state only: IMPI and PCT place applications by state, so every metropolis is "
                                     "'not computable' at the Patents stage",
                                     "startups: knowledge-intensive economic units; business births (EDN 2019-2023) are published for Mexico as a whole only",
                                     "scale-up: establishments with 101+ people excluding education, health and public "
                                     "administration (DENUE); VC by place is not published",
                                     "the 'Patents leaking abroad' diagnosis cannot be assessed"]},
    "federal_reach": {"display": False, "conditions": ["FEDERAL-REGISTER"],
                      "reason": "there is no geocoded register of federal innovation programme recipients"},
    "patents_ip": {"display": False, "conditions": ["IMPI"], "scope": "state only",
                   "reason": "built from IMPI en cifras (Inv 3); by state only (independent audit 4)",
                   "caveats": ["IMPI en cifras (1993 - 3T 2026), sheet Inv 3: patent applications filed by Mexican "
                               "applicants, by the applicant's state, annual mean 2021-2025 per 100k mean CONAPO "
                               "population 2021-2025",
                               "every year is checked: the 32 states plus Mexicans living abroad sum exactly to "
                               "IMPI's published total; IMPI's '-' means no applications and counts as 0",
                               "by state only: IMPI does not publish applications by municipality",
                               "applications by Mexican applicants only; foreign applicants filing in Mexico are not "
                               "placed by state",
                               "eight states average fewer than 5 applications a year and four have a year with none, "
                               "so the order among low values is noise", NEW_LAYER]},
    "intl_patents": {"display": False, "conditions": ["REGPAT"], "scope": "state only",
                     "reason": "needs the OECD REGPAT archives (the OECD server answers 403 to scripts; owner "
                               "download, pipeline.sources.oecd_files)",
                     "caveats": ["OECD REGPAT, August 2026: PCT priority years 2019-2023 (EPO 2018-2022), "
                                 "fractional by inventor, annual mean per 100k mean CONAPO population of the same years",
                                 "by state only: REGPAT's Mexican sub-state regions are not metropolitan areas",
                                 "a state where REGPAT placed no inventor in the window shows a measured 0",
                                 "many states rest on few inventor records (often 10 or fewer in the window), so the "
                                 "order among low values is noise",
                                 NEW_LAYER]},
    "tech_funding": {"display": False, "conditions": ["FEDERAL-REGISTER"],
                     "reason": "there is no geocoded register of federal technology funding"},
    "stem_workforce": {"display": False, "conditions": ["CENSUS-SAMPLE"],
                       "reason": "field of study is in the 2020 Census sample microdata, not in ITER; not built"},
    "research_chairs": {"display": False, "conditions": ["SNII"], "scope": "state only",
                        "reason": "the SNII researcher register (SECIHTI) is " + OWNER_DOWNLOAD,
                        "caveats": ["SNII register, first semester 2026: members at every level (candidates, I-III, "
                                    "emeritus) by the state of their accrediting institution, per 100k CONAPO 2026",
                                    "by state only: the register gives no municipality",
                                    "counts only; names in the register are never stored", NEW_LAYER]},
    "venture_capital": {"display": False, "conditions": ["VC-SOURCE"],
                        "reason": "no public venture-capital series by state (AMEXCAP publishes national totals)"},
    "cluster_beacons": {"display": False, "conditions": ["CLUSTER-LIST"],
                        "reason": "there is no official national list of innovation clusters with verified "
                                  "head-office locations"},
    "terrain": {"display": True, "conditions": [],
                "caveats": ["CEC NALCMS Land Cover 2020 v2 (30 m), majority class per hex",
                            "a few coastal hexes whose every sample falls on the raster's no-data area are shown as "
                            "no data, not given a guessed class"]},
    "ai_compute": {"display": False, "conditions": ["AI-COMPUTE-LIST"],
                   "reason": "no verified list of AI compute and infrastructure organizations in Mexico"},
    "ai_talent": {"display": True, "conditions": [],
                  "caveats": ["share of distinct research works 2021-2025 whose primary topic is in OpenAlex "
                              "subfield 1702 (Artificial Intelligence); OpenAlex's own topic classifier",
                              "needs >= 500 works", NEW_LAYER]},
    "digital_access": {"display": True, "conditions": [],
                       "caveats": ["share of inhabited private dwellings with internet, 2020 Census (ITER)",
                                   "states also show ENDUTIH 2024, a survey estimate with its precision (CV and 90% "
                                   "interval in each value); a different instrument, so the change from 2020 is not "
                                   "a measured trend; metros have no 2024 value (the survey is representative by state)",
                                   "digital access, not AI", NEW_LAYER]},
}
for _name, _verdict in AUDIT_VERDICTS.items():  # SPEC §5.8: the independent verdict lets a layer display
    LAYERS[_name]["audit"] = _verdict
    _reports = " and ".join(r.split(" (")[0] for r in (AUDIT_2, AUDIT_3, AUDIT_4) if r in _verdict)
    LAYERS[_name]["caveats"] = ["independently audited: re-derived from the raw files (" + _reports + ")"
                                if c == NEW_LAYER else c for c in LAYERS[_name].get("caveats", [])]


def load(path):
    return json.load(open(path, encoding="utf-8"))


def reject_constant(name):
    raise ValueError(f"non-finite JSON constant {name}")


def dump(name, obj):
    os.makedirs(WEB, exist_ok=True)
    path = os.path.join(WEB, name)
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def columns(hexes):
    biome_idx = {b: i for i, b in enumerate(BIOME_ORDER)}
    return {
        "q": [h["q"] for h in hexes], "r": [h["r"] for h in hexes],
        "biome": [biome_idx.get(h["biome"], -1) for h in hexes],
        "pr": [h["pr"] for h in hexes], "er": [h["er"] for h in hexes],
        "cd": [h["cd"] for h in hexes], "cma": [h["cma"] for h in hexes],
    }


def grid_bundle(src):
    d = load(os.path.join(PROC, "hex", src))
    meta = dict(d["meta"])
    meta.pop("biomes", None)
    meta["biome_order"] = BIOME_ORDER
    meta["biome_missing"] = -1
    return {"meta": meta, "columns": columns(d["hexes"])}, d


def yields(metrics):
    def take(key, label):
        v = metrics.get(key) or {"value": None, "status": "na"}
        return {"metric": key, "label": label, "value": v["value"], "status": v["status"],
                "is_estimated": v.get("is_estimated", False), "year": v.get("year")}
    return {"gold": take("vacb_mmxn", "Census gross value added (millions of pesos)"),
            "science": take("science_works_2021_2025", "Distinct research works 2021-25"),
            "industry": take("business_locations_per_1k", "Economic units per 1,000"),
            "growth": take("large_employer_locations_per_10k", "Establishments with 101+ people per 10,000")}


def _nearest(national):
    t = Transformer.from_crs("EPSG:4326", MEXICO_ALBERS, always_xy=True)
    xs = np.array([h["x"] for h in national["hexes"]])
    ys = np.array([h["y"] for h in national["hexes"]])

    def at(lon, lat):
        x, y = t.transform(lon, lat)
        k = int(np.argmin((xs - x) ** 2 + (ys - y) ** 2))
        return national["hexes"][k], round(math.hypot(xs[k] - x, ys[k] - y) / 1000, 2)
    return at


def wonders(national):
    inst = load(os.path.join(RAW, "openalex", "institutions_mx.json"))
    excluded = load(os.path.join(RAW, "openalex", "metro_distinct_works_2021_2025.json"))
    skip = set(excluded["umbrellas_excluded"]) | set(excluded["government_excluded"]) | set(excluded["unlocated_excluded"])

    def cites(i):
        return sum(c.get("cited_by_count", 0) for c in i.get("counts_by_year", []) if 2021 <= c["year"] <= 2025)

    unis = [i for i in inst if i.get("type") == "education" and i["id"].rsplit("/", 1)[-1] not in skip
            and (i.get("geo") or {}).get("latitude") is not None]
    unis.sort(key=lambda i: (-cites(i), i["id"]))
    at = _nearest(national)
    out = []
    for rank, i in enumerate(unis[:WONDERS], 1):
        g = i["geo"]
        hx, dist = at(g["longitude"], g["latitude"])
        out.append({"rank": rank, "openalex_id": i["id"].rsplit("/", 1)[-1], "name": i["display_name"],
                    "city": g.get("city"), "citations_received_2021_2025": cites(i),
                    "q": hx["q"], "r": hx["r"], "dist_km": dist})
    return {"source": "OpenAlex counts_by_year.cited_by_count, 2021-2025 (citations received)",
            "rule": f"top {WONDERS} education institutions; umbrella, government and unlocated records excluded",
            "items": out}


def beacons():
    return {"status": "not_covered", "reason": LAYERS["cluster_beacons"]["reason"], "items": []}


def ai_compute():
    return {"status": "not_covered", "scope": "none", "reason": LAYERS["ai_compute"]["reason"], "items": []}


def science_context():
    """Disclosures the science layer depends on (re-audit M1, m2): what was excluded and why."""
    from pipeline.sources.mx_openalex import _assign

    d = load(os.path.join(RAW, "openalex", "metro_distinct_works_2021_2025.json"))
    st = load(os.path.join(RAW, "openalex", "state_distinct_works_2021_2025.json"))
    gov, umb, unloc = d["government_excluded"], d["umbrellas_excluded"], d.get("unlocated_excluded", {})
    per_cma, per_er = {}, {}
    for v in gov.values():
        c = v.get("geocoded_metro")
        if c:
            e = per_cma.setdefault(c, {"government_records": 0, "government_own_works": 0})
            e["government_records"] += 1
            e["government_own_works"] += v["own_works_2021_2025"]
    for r in d["metros"]:
        e = per_cma.setdefault(r["metro_id"], {"government_records": 0, "government_own_works": 0})
        e.update(coverage_pct=r["coverage_pct"], institutions=r["institutions"],
                 institutions_queried=r["institutions_queried"])
    inst = load(os.path.join(RAW, "openalex", "institutions_mx.json"))
    state_of, _ = _assign(inst, "state", "state_id")
    for iid, v in st["government_excluded"].items():  # the state level excludes fewer bodies (O11/O18)
        s = state_of.get(iid)
        if s:
            e = per_er.setdefault(s, {"government_records": 0, "government_own_works": 0})
            e["government_records"] += 1
            e["government_own_works"] += v["own_works_2021_2025"]
    for r in st["states"]:
        e = per_er.setdefault(r["state_id"], {"government_records": 0, "government_own_works": 0})
        e.update(coverage_pct=r["coverage_pct"], institutions=r["institutions"],
                 institutions_queried=r["institutions_queried"])
    top = lambda m, n: sorted(({"name": v["display_name"], "own_works_2021_2025": v["own_works_2021_2025"],
                                "cmauid": v.get("geocoded_metro")} for v in m.values()),
                              key=lambda x: -x["own_works_2021_2025"])[:n]
    return {
        "rule_government": "Government bodies that are a jurisdiction root or are located in a metropolis with a "
                           "state capital are reported as government totals, not credited to a city.",
        "government": {"records": len(gov), "own_works_2021_2025": sum(v["own_works_2021_2025"] for v in gov.values()),
                       "top": top(gov, 15)},
        "umbrellas": {"records": len(umb), "own_works_2021_2025": sum(v["own_works_2021_2025"] for v in umb.values()),
                      "top": top(umb, 15)},
        "unlocated": {"records": len(unloc), "own_works_2021_2025": sum(v["own_works_2021_2025"] for v in unloc.values()),
                      "top": top(unloc, 15)},
        "top_n_cap": 100,
        "by_cma": per_cma,
        "by_er": per_er,
        "note_own_works": "Excluded totals count each body's own works; they overlap with city counts through co-authorship.",
    }


def provenance(inputs):
    man = {d["local_path"]: d for d in load(os.path.join(ROOT, "data", "manifest.json"))["datasets"]}
    rows = []
    for p in inputs:
        d = man.get(p)
        rows.append({"path": p, "source": d and d.get("source"), "source_url": d and d.get("source_url"),
                     "table_id": d and d.get("table_id"), "data_year": d and d.get("data_year"),
                     "sha256": d and d.get("sha256"), "fetched_at": d and d.get("fetched_at"),
                     "in_manifest": d is not None})
    return rows


def raw_inputs():
    from pipeline.builders.metrics import CE_ABBR, DENUE_PARTS

    fixed = ["data/raw/inegi/mg2024/mg_2024_integrado.zip", "data/raw/sedatu/MM2020_06022024.pdf",
             "data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif",
             "data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif.ovr",
             "data/raw/cec/nalcms2020/NALCMS_Class_Definitions_en.doc",
             "data/raw/conapo/ConDem50a19_ProyPob20a70.zip", "data/raw/inegi/censo2020/iter_00_cpv2020_csv.zip",
             "data/raw/inegi/pibe/conjunto_de_datos_pibe_csv.zip", "data/raw/inegi/endutih2024/2024_h2ed110.xlsx",
             "data/raw/impi/impi_en_cifras_3T2026.xlsx",
             "data/raw/secihti/pdf/Proyectos_CRIP_2022-2024.pdf", "data/raw/secihti/pdf/Proyectos_DGSNIC_2026.pdf",
             "data/raw/openalex/institutions_mx.json", "data/raw/openalex/metro_distinct_works_2021_2025.json",
             "data/raw/openalex/state_distinct_works_2021_2025.json"]
    ce = [f"data/raw/inegi/ce2024/conjunto_de_datos_ce_{a}_2024_csv.zip" for a in CE_ABBR]
    denue = [f"data/raw/inegi/denue/denue_{p}_csv.zip" for p in DENUE_PARTS]
    # Owner downloads (optional): used only when registered.
    owner = ["data/raw/secihti/snii/s191_snii_01s_2026.csv", "data/raw/secihti/snii/base_snii-s191_2025.csv",
             "data/raw/conapo/municipal/pobproy_quinq1.csv"] + [
        f"data/raw/secihti/funding/{f}" for f in ("base_pp-f002-f003_2024.csv", "base_pp-f002-f003_2023.csv",
                                                  "programa_presupuestario_f002_y_f003_2022_c.csv",
                                                  "programa_presupuestario_f002_y_f003_2021_c.csv")] + [
        f"data/raw/oecd/OECD_REGPAT_202608/{f}" for f in ("202608_PCT_Inv_reg.7z", "202608_PCT_IPC.7z",
                                                         "202608_EPO_Inv_reg.7z", "202608_EPO_IPC.7z",
                                                         "REGPAT_REGIONS.txt")]
    return fixed + ce + [p for p in denue + owner if os.path.exists(os.path.join(ROOT, p))]


def layer_displays(name):
    """Whether a layer will display: no conditions and display True, or every condition closed and an audit key
    (the rule main() applies to layers.json)."""
    layer = LAYERS[name]
    if not layer["conditions"]:
        return bool(layer["display"])
    return set(layer["conditions"]) <= closed_conditions() and bool(layer.get("audit"))


def add_input_caveats():
    """Caveats whose counts come from the input builders' audit files (never typed in)."""
    rp = os.path.join(PROC, "inputs", "regpat_audit.json")
    if os.path.exists(rp):
        a = load(rp)
        shares = [f"{100 * (1 - a[o]['placed_share']):.0f}% of {o.upper()}" for o in ("pct", "epo") if a.get(o)]
        LAYERS["intl_patents"]["caveats"].insert(
            -1, "not placed: inventor shares REGPAT could not regionalise in Mexico (" + ", ".join(shares) + ")")
    oi = os.path.join(PROC, "inputs", "owner_inputs_audit.json")
    if os.path.exists(oi) and load(oi).get("snii"):
        a = load(oi)["snii"]
        LAYERS["research_chairs"]["caveats"].insert(
            -1, f"not placed: {a['without_institution']:,} of {a['rows']:,} members listed with no institution")


def closed_conditions():
    return {c for c, f in CONDITION_FILES.items() if os.path.exists(os.path.join(PROC, f))}


def main() -> int:
    nat_bundle, national = grid_bundle("hex_national.json")
    dump("hex_national.json", nat_bundle)
    insets = []
    for f in sorted(os.listdir(os.path.join(PROC, "hex"))):
        if f.startswith("hex_inset_"):
            b, _ = grid_bundle(f)
            dump(f, b)
            insets.append(f)

    cma = load(os.path.join(PROC, "metrics", "cma.json"))
    er = load(os.path.join(PROC, "metrics", "er.json"))
    pr = load(os.path.join(PROC, "metrics", "pr.json"))
    # All 2,478 municipalities from the boundary layer (small ones may appear only in the 5 km insets).
    cds = sorted({f["properties"]["mun_id"] for f in load(os.path.join(PROC, "boundaries", "mun.geojson"))["features"]})
    dump("regions.json", {"cma": cma, "er": er, "pr": pr, "cd_ids": cds})

    scores = {lvl: load(os.path.join(PROC, "scores", f"{lvl}.json")) for lvl in ("cma", "er")}
    dump("scores.json", scores)

    cities = []
    for c in cma:
        ch = national["cities"].get(c["id"])
        if ch:
            cities.append({"id": c["id"], "name": c["name"], "cmatype": c["cmatype"], "q": ch["q"], "r": ch["r"],
                           "yields": yields(c["metrics"])})
    dump("map_features.json", {"cities": cities, "wonders": wonders(national), "beacons": beacons(),
                               "ai_compute": ai_compute()})
    dump("science_context.json", science_context())
    add_input_caveats()
    closed = closed_conditions()
    for layer in LAYERS.values():
        if layer["conditions"] and set(layer["conditions"]) <= closed:
            # SPEC §5.8 "closed AND verified": closed data conditions are not enough; the layer also needs an
            # "audit" key naming an independent verdict that it may display.
            if layer.get("audit"):
                layer["display"] = True
                layer.pop("reason", None)
            else:
                layer["display"] = False
                layer["reason"] = "data conditions are met; waiting for an independent audit verdict (SPEC §5.8)"
    dump("layers.json", LAYERS)

    from pipeline.builders import findings as findings_builder
    cards = findings_builder.build()
    hidden = [c["id"] for c in cards if not LAYERS[c["layer"]]["display"]]
    if hidden:
        raise RuntimeError(f"findings use hidden layers: {hidden}")
    dump("findings.json", cards)

    dump("provenance.json", {
        "built_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "phase": int(open(os.path.join(ROOT, "docs", "PHASE.txt")).read().strip()),
        "builders": ["pipeline.builders.metro_crosswalk", "pipeline.builders.mx_boundaries",
                     "pipeline.builders.hexgrid", "pipeline.builders.regpat", "pipeline.builders.owner_inputs",
                     "pipeline.builders.metrics", "pipeline.builders.score_pipeline",
                     "pipeline.builders.findings", "pipeline.builders.emit"],
        "inputs": provenance(raw_inputs()),
        "insets": insets,
    })
    report = validate()
    print(json.dumps({k: v for k, v in report.items() if k != "files"}, indent=1))
    return 0 if report["ok"] else 1


# ------------------------------------------------------------------ validator

def validate():
    problems = []
    sizes = {f: os.path.getsize(os.path.join(WEB, f)) for f in os.listdir(WEB) if f.endswith(".json")}
    initial = sum(sizes[f] for f in INITIAL)
    if initial > MAX_INITIAL_BYTES:
        problems.append(f"initial payload {initial} bytes > {MAX_INITIAL_BYTES}")
    data = {}
    for f in sizes:
        try:
            data[f] = json.load(open(os.path.join(WEB, f), encoding="utf-8"), parse_constant=reject_constant)
        except Exception as exc:
            problems.append(f"{f}: {exc}")

    regions = data["regions.json"]
    ids = {"pr": {r["id"] for r in regions["pr"]}, "er": {r["id"] for r in regions["er"]},
           "cma": {r["id"] for r in regions["cma"]}, "cd": set(regions["cd_ids"])}
    for f in [f for f in sizes if f.startswith("hex")]:
        cols = data[f]["columns"]
        n = len(cols["q"])
        if any(len(v) != n for v in cols.values()):
            problems.append(f"{f}: ragged columns")
        for key in ("pr", "er", "cd"):
            bad = sum(1 for v in cols[key] if v not in ids[key])
            if bad:
                problems.append(f"{f}: {bad} hexes with unknown/missing {key}")
        bad = sum(1 for v in cols["cma"] if v is not None and v not in ids["cma"])
        if bad:
            problems.append(f"{f}: {bad} hexes with unknown cma")
        if len(set(zip(cols["q"], cols["r"]))) != n:
            problems.append(f"{f}: duplicate hex coordinates")

    hexset = set(zip(data["hex_national.json"]["columns"]["q"], data["hex_national.json"]["columns"]["r"]))
    feats = data["map_features.json"]
    for c in feats["cities"]:
        if (c["q"], c["r"]) not in hexset:
            problems.append(f"city {c['id']} not on a land hex")
    if len(feats["cities"]) != len(regions["cma"]):
        problems.append(f"{len(feats['cities'])} city hexes for {len(regions['cma'])} metropolises")
    for w in feats["wonders"]["items"]:
        if (w["q"], w["r"]) not in hexset:
            problems.append(f"wonder {w['name']} not on a land hex")

    for level in ("cma", "er", "pr"):
        for r in regions[level]:
            for k, v in r["metrics"].items():
                st = v["status"]
                if st not in ("ok", "estimated", "na", "blocked"):
                    problems.append(f"{level} {r['id']} {k}: bad status {st}")
                if st in ("ok", "estimated") and v["value"] is None:
                    problems.append(f"{level} {r['id']} {k}: {st} without value")
                if st in ("na", "blocked") and v["value"] is not None:
                    problems.append(f"{level} {r['id']} {k}: {st} with a value")
                if st == "estimated" and not v["is_estimated"]:
                    problems.append(f"{level} {r['id']} {k}: estimated but is_estimated false")
                if st == "ok" and v.get("is_estimated"):
                    problems.append(f"{level} {r['id']} {k}: ok but is_estimated true")

    prov = data["provenance.json"]["inputs"]
    problems += [f"input not in manifest: {p['path']}" for p in prov if not p["in_manifest"]]
    return {"ok": not problems, "problems": problems[:50], "initial_payload_bytes": initial,
            "files": sizes}


if __name__ == "__main__":
    sys.exit(main())
