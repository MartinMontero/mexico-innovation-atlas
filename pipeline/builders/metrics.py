"""Phase 3: region metrics for metropolises, states (the scored peer set) and states (macro), Mexico.

Reads only data/raw/ and data/processed/ (no network). Every metric is a record:
    {"value", "status", "year", "source", "is_estimated", "note"}
status is one of:
    ok         measured from a primary table/file
    estimated  imputed (is_estimated=true; the UI prefixes the value with ≈)
    na         not published for this geography
    blocked    source not available yet (data/ISSUES.md), never shown as 0

Bundle slots (kept from the Canadian atlas so the web client, the Ask Worker and Godot carry over):
    cma.json  the 92 metropolises of *Metrópolis de México 2020* (ZM and MM are the scored peer set, "B";
              zonas conurbadas are "CA" and are shown but not ranked, as Canada's CAs)
    er.json   the 32 states, the scored regional peer set
    pr.json   the 32 states, macro indicators (GDP, R&D context)

Sources and rulings (docs/SPEC.md §5):
  * Population. States: CONAPO 2023 projections (mid-year, sum of single ages and both sexes).
    Metropolises: CONAPO's municipal projections of the same edition (data/processed/inputs/conapo_municipal.json,
    owner download, summed over member municipalities) for every rate, as for states; the "population" record
    stays the 2020 Census count (ITER). Without the municipal file, metro rates fall back to the 2020 Census and
    metro per-100k science is blocked. The year is stated on every value that uses it.
  * GDP. States: PIBE (base 2018), GDP at market prices in millions of constant 2018 pesos, latest revised
    year, divided by the same-year CONAPO population (F12). PIBE is not published below the state, so a
    metropolis carries census gross value added (Censos Económicos 2024, A131A, reference year 2023) per
    person employed (H001A): observed, not imputed.
  * Business. Censos Económicos 2024: economic units (establishments, "locations", F11) per 1,000 residents;
    knowledge-intensive = SCIAN 51 + 54 + subsector 334.
  * Large employers. DENUE (November 2026 edition, which INEGI keeps current mainly for large establishments):
    establishments with 101 or more people, excluding education (61), health (62) and public administration
    (93), per 10,000 residents; the Canadian measure was locations with 100+ employees with the same exclusions.
    The census's size strata cannot make that exclusion: education and health are published in a confidential
    group in most metropolitan municipalities. Needs all 33 DENUE files; otherwise blocked.
  * Science. OpenAlex distinct works 2021-2025 (pipeline.sources.mx_openalex); per 100k mean 2021-2025
    population (N6), CONAPO for states and metropolises (a 2020 census base would not match the window).
    The top-10% share needs >= 500 works (M2). AI share = works whose primary topic is OpenAlex subfield 1702.
  * SNII researchers (research_chairs_per_100k). SECIHTI's register, first semester 2026, by the state of the
    accrediting institution (pipeline.builders.owner_inputs), per 100k CONAPO 2026 population. States only: the
    register gives no municipality.
  * International patents. OECD REGPAT (pipeline.builders.regpat): PCT priority years 2019-2023 and EPO
    2018-2022, fractional by inventor, annual mean per 100k mean CONAPO population over the same years. States
    only: REGPAT's Mexican regions are states and sub-state regions that are not metropolitan areas.
  * Digital access. Share of inhabited private dwellings with internet (ITER 2020, VPH_INTER / TVIVPARHAB).
  * Blocked with a reason: SECIHTI project funding, IMPI patents, VC, federal reach, technology funding, STEM
    workforce. Business births (EDN 2019-2023) are national only, so N/A.

Usage:  .venv\\Scripts\\python -m pipeline.builders.metrics
"""
import csv
import io
import json
import os
import sys
import unicodedata
import zipfile
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(PROC, "metrics")

MIN_WORKS_FOR_SHARE = 500  # re-audit M2 / m5 (Canada): a share on fewer works is noise
CE_ABBR = ["ags", "bc", "bcs", "camp", "coah", "col", "chis", "chih", "cdmx", "dgo", "gto", "gro", "hgo", "jal",
           "mex", "mich", "mor", "nay", "nl", "oax", "pue", "qro", "qroo", "slp", "sin", "son", "tab", "tamps",
           "tlax", "ver", "yuc", "zac"]
KI_SECTORS, KI_SUBSECTORS = {"51", "54"}, {"334"}
LARGE_BANDS = {"101 a 250 personas", "251 y m\u00e1s personas"}
LARGE_EXCLUDED = ("61", "62", "93")
DENUE_PARTS = [f"{i:02d}" for i in range(1, 33) if i != 15] + ["15_1", "15_2"]
DENUE_SRC = "INEGI, DENUE 11/2026"
CE_SRC = "INEGI, Censos Económicos 2024"
CE_YEAR = "2023 (CE 2024)"
ITER_SRC = "INEGI, Censo de Población y Vivienda 2020 (ITER)"
CONAPO_SRC = "CONAPO, Proyecciones de la Población de México 2020-2070"
CONAPO_MUN_SRC = "CONAPO, municipal population projections (pobproy_quinq1.csv, datos.gob.mx)"
PIBE_SRC = "INEGI, PIB por Entidad Federativa (base 2018)"
OA_SRC = "OpenAlex distinct works (pipeline.sources.mx_openalex)"


def m(value, status="ok", year=None, source=None, is_estimated=False, note=None):
    if value is not None and isinstance(value, float) and value != value:  # NaN guard
        raise ValueError(f"NaN metric from {source}")
    if status in ("ok", "estimated") and value is None:
        raise ValueError(f"status {status!r} with no value ({source}, {note})")
    return {"value": value, "status": status, "year": year, "source": source,
            "is_estimated": is_estimated, "note": note}


def na(source=None, note=None, year=None):
    return m(None, "na", year, source, False, note)


def blocked(note):
    return m(None, "blocked", None, None, False, note)


def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def load(path):
    return json.load(open(path, encoding="utf-8"))


# ---------------------------------------------------------------- population

def conapo_states():
    """{state_id: {year: population}} from CONAPO mid-year projections (state '00' is the national total)."""
    import openpyxl

    z = zipfile.ZipFile(os.path.join(RAW, "conapo", "ConDem50a19_ProyPob20a70.zip"))
    name = next(n for n in z.namelist() if n.endswith("0_Pob_Mitad_1950_2070.xlsx"))
    ws = openpyxl.load_workbook(io.BytesIO(z.read(name)), read_only=True).worksheets[0]
    out = defaultdict(lambda: defaultdict(float))
    rows = ws.iter_rows(values_only=True)
    header = [fold(str(h)) for h in next(rows)]
    iy, ic, ip = header.index("ano") if "ano" in header else 1, header.index("cve_geo"), header.index("poblacion")
    for r in rows:
        y = int(r[iy])
        if 2015 <= y <= 2030:
            out[f"{int(r[ic]):02d}"][y] += float(r[ip])
    return {k: dict(v) for k, v in out.items()}


def mean_pop(series, y0=2021, y1=2025):
    vals = [series.get(y) for y in range(y0, y1 + 1)]
    return sum(vals) / len(vals) if all(v is not None for v in vals) else None


INPUTS = os.path.join(PROC, "inputs")


def load_input(name):
    path = os.path.join(INPUTS, name)
    return load(path) if os.path.exists(path) else None


def conapo_metro_series(mun, members, successors=()):
    """{year: population} summed over member municipalities, or None if any member is missing. Successor
    municipalities (created after 2020) are added when CONAPO lists them; when it does not, CONAPO still counts
    their people in the parent municipality, which is a member."""
    if mun is None or any(c not in mun["mun"] for c in members):
        return None
    out = defaultdict(float)
    for c in list(members) + [c for c in successors if c in mun["mun"]]:
        for y, v in mun["mun"][c].items():
            out[int(y)] += v
    return dict(out)


def iter_2020():
    """Municipal and state totals from ITER 2020: population, inhabited private dwellings, with internet."""
    z = zipfile.ZipFile(os.path.join(RAW, "inegi", "censo2020", "iter_00_cpv2020_csv.zip"))
    name = next(n for n in z.namelist() if n.endswith("conjunto_de_datos_iter_00CSV20.csv"))
    mun, state = {}, {}

    def val(x):
        return int(x) if x not in ("", "*", "N/D") else None

    for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig")):
        if r["LOC"] != "0000" or r["ENTIDAD"] == "00":
            continue
        rec = {"pop": val(r["POBTOT"]), "dw": val(r["TVIVPARHAB"]), "net": val(r["VPH_INTER"])}
        if r["MUN"] == "000":
            state[r["ENTIDAD"]] = rec
        else:
            mun[r["ENTIDAD"] + r["MUN"]] = rec
    return mun, state


# ---------------------------------------------------------------- GDP (PIBE)

def pibe(suffix="actividad_pibe2025_p.csv", code="PIBPM"):
    """{folded state name: {year label: millions of 2018 pesos}} and the year labels, for one PIBE file and
    concept code (PIBPM = GDP at market prices; B.1bV = gross value added of the file's activity)."""
    z = zipfile.ZipFile(os.path.join(RAW, "inegi", "pibe", "conjunto_de_datos_pibe_csv.zip"))
    name = next(n for n in z.namelist() if n.endswith(suffix))
    rd = csv.reader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig", errors="strict"))
    header = next(rd)
    years = {i: h for i, h in enumerate(header) if i}
    out = {}
    for r in rd:
        parts = r[0].split("|")
        if len(parts) != 3 or parts[0] != "Millones de pesos a precios de 2018" or not parts[1].startswith(code):
            continue
        place = parts[2].split("<")[0].strip()
        out[fold(place)] = {years[i]: float(v) for i, v in enumerate(r) if i and v not in ("", None)}
    return out, years


PIBE_ALIASES = {"coahuila de zaragoza": "coahuila de zaragoza", "michoacan de ocampo": "michoacan de ocampo",
                "veracruz de ignacio de la llave": "veracruz de ignacio de la llave", "mexico": "mexico"}


# ---------------------------------------------------------------- Censos Económicos 2024

def num(x):
    x = (x or "").strip()
    return float(x) if x else None


def ce_area_rows():
    """Per area (state 'EE' or municipality 'EEMMM'): totals, stratum-4 count, sector and stratum detail."""
    area = defaultdict(lambda: {"ue": None, "h": None, "vacb": None, "sector_ue": {}, "sub_ue": {}})

    for ab in CE_ABBR:
        z = zipfile.ZipFile(os.path.join(RAW, "inegi", "ce2024", f"conjunto_de_datos_ce_{ab}_2024_csv.zip"))
        name = next(n for n in z.namelist() if n.startswith("conjunto_de_datos/") and n.endswith(".csv"))
        for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig")):
            key = r["E03"].strip() + r["E04"].strip()
            sector, sub, strat = r["SECTOR"].strip(), r["SUBSECTOR"].strip(), r["ID_ESTRATO"].strip()
            a = area[key]
            if r["CODIGO"].strip() == "TOTAL DE SECTOR":
                if strat == "":
                    a["ue"], a["h"], a["vacb"] = num(r["UE"]), num(r["H001A"]), num(r["A131A"])
                continue
            if sector and not sub and strat == "":
                a["sector_ue"][sector] = num(r["UE"])
            elif sub and not r["RAMA"].strip() and strat == "":
                a["sub_ue"][sub] = num(r["UE"])
    return area


def ce_sum(area, keys):
    """Sum the CE quantities over member areas. A quantity is None when any member's value is unpublished."""
    out = {"ue": 0.0, "h": 0.0, "vacb": 0.0, "ki": 0.0, "missing": []}
    for k in keys:
        a = area.get(k)
        if a is None or a["ue"] is None:
            out["missing"].append(k)
            continue
        out["ue"] += a["ue"]
        out["h"] = None if out["h"] is None or a["h"] is None else out["h"] + a["h"]
        out["vacb"] = None if out["vacb"] is None or a["vacb"] is None else out["vacb"] + a["vacb"]
        out["ki"] += sum(a["sector_ue"].get(s) or 0 for s in KI_SECTORS) + sum(a["sub_ue"].get(s) or 0 for s in KI_SUBSECTORS)
    return out


def business_metrics(c, pop, pop_year, pop_src):
    """CE 2024 business metrics for one area, c from ce_sum, pop the denominator."""
    out = {}
    year = f"{CE_YEAR} / pop {pop_year}"
    if c["missing"] or not pop:
        why = "the area has no Censos Económicos 2024 row" if c["missing"] else "no population"
        for k in ("business_locations_per_1k", "ki_business_locations_per_1k", "vacb_per_worker"):
            out[k] = na(CE_SRC, why, CE_YEAR)
        return out
    out["business_locations"] = m(int(c["ue"]), year=CE_YEAR, source=CE_SRC,
                                  note="economic units (establishments), not firms")
    out["business_locations_per_1k"] = m(round(1000 * c["ue"] / pop, 2), year=year, source=f"{CE_SRC} / {pop_src}",
                                         note="economic units (establishments, not firms) per 1,000 residents")
    out["ki_business_locations_per_1k"] = m(round(1000 * c["ki"] / pop, 3), year=year,
                                            source=f"{CE_SRC}, SCIAN 51 + 54 + 334",
                                            note="information, professional/scientific/technical services and "
                                                 "computer and electronic manufacturing units per 1,000 residents")
    out["vacb_per_worker"] = (
        m(round(1e6 * c["vacb"] / c["h"]), year=CE_YEAR, source=f"{CE_SRC} (A131A / H001A)",
          note="census gross value added per person employed, pesos of 2023; covers the sectors the census covers")
        if c["vacb"] is not None and c["h"] else
        na(CE_SRC, "gross value added is withheld for confidentiality in at least one member area", CE_YEAR))
    if c["vacb"] is not None:
        out["vacb_mmxn"] = m(round(c["vacb"], 1), year=CE_YEAR, source=f"{CE_SRC} (A131A)",
                             note="census gross value added, millions of pesos of 2023")
    else:
        out["vacb_mmxn"] = na(CE_SRC, "withheld for confidentiality in at least one member area", CE_YEAR)
    return out


# ---------------------------------------------------------------- DENUE large establishments

def denue_large():
    """{municipality key EEMMM: establishments with 101+ people outside SCIAN 61/62/93}, or None if incomplete."""
    paths = [os.path.join(RAW, "inegi", "denue", f"denue_{p}_csv.zip") for p in DENUE_PARTS]
    if not all(os.path.exists(p) for p in paths):
        return None
    out = defaultdict(int)
    for path in paths:
        z = zipfile.ZipFile(path)
        for name in z.namelist():
            if not (name.startswith("conjunto_de_datos/") and name.endswith(".csv")):
                continue
            for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="latin-1", newline="")):
                if r["PER_OCU"] in LARGE_BANDS and not r["CODIGO_ACT"].startswith(LARGE_EXCLUDED):
                    out[r["CVE_ENT"] + r["CVE_MUN"]] += 1
    return dict(out)


def large_metric(denue, keys, pop, pop_year, pop_src):
    if denue is None:
        return blocked("DENUE download incomplete (pipeline.sources.mx_economy)")
    if not pop:
        return na(DENUE_SRC, "no population", "2026-11")
    n = sum(denue.get(k, 0) for k in keys)
    return m(round(1e4 * n / pop, 3), year=f"2026-11 / pop {pop_year}", source=f"{DENUE_SRC} / {pop_src}",
             note=f"{n} establishments with 101+ people, excluding education, health and public administration "
                  "(SCIAN 61, 62, 93); a size measure")


# ---------------------------------------------------------------- science

def science(level):
    fn, coll, key = (("metro_distinct_works_2021_2025.json", "metros", "metro_id") if level == "cma"
                     else ("state_distinct_works_2021_2025.json", "states", "state_id"))
    d = load(os.path.join(RAW, "openalex", fn))
    rows = {r[key]: r for r in d[coll]}
    for rid, note in openalex_stability(fn, coll, key, rows).items():
        rows[rid]["stability_note"] = note
    return rows


OA_PREVIOUS = os.path.join(RAW, "openalex", "history", "2026-12-07")


def openalex_stability(fn, coll, key, rows):
    """Audit 4 M1: flag places whose distinct count breaks the bounds set by OpenAlex's own institution totals
    (at least the largest queried institution, at most their sum) or moved more than 25% from the 2026-12-07 run.
    The published count is kept; only a note is added."""
    inst = {i["id"].rsplit("/", 1)[-1]: i for i in load(os.path.join(RAW, "openalex", "institutions_mx.json"))}
    own = lambda iid: sum(c.get("works_count", 0) for c in (inst.get(iid) or {}).get("counts_by_year", [])
                          if 2021 <= c.get("year", 0) <= 2025)
    prev_path = os.path.join(OA_PREVIOUS, fn)
    prev = {r[key]: r["distinct_works_2021_2025"] for r in load(prev_path)[coll]} if os.path.exists(prev_path) else {}
    out = {}
    for rid, r in rows.items():
        w = r["distinct_works_2021_2025"]
        owns = [own(i) for i in r.get("queried_ids", [])]
        why = []
        if owns and w < max(owns):
            why.append(f"it is below the largest institution's own total ({max(owns):,})")
        if owns and w > sum(owns):
            why.append(f"it is above the sum of the institutions' own totals ({sum(owns):,})")
        p = prev.get(rid)
        if p and abs(w - p) / p > 0.25:
            why.append(f"it moved from {p:,} on 2026-12-07")
        if why:
            out[rid] = ("OpenAlex's count for this place changed sharply or disagrees with its institution summary: "
                        + "; ".join(why) + " (audit 4 M1; to re-check after OpenAlex's next snapshot)")
    return out


def science_metrics(row, pop_mean, mean_note=None):
    if row is None:
        # N3: not 0, not a percentile. Audit m6: a located record with no 2021-2025 work has no row either.
        note = "no research institutions with 2021-2025 output located here (OpenAlex geocodes)"
        return {"science_works_per_100k": na(OA_SRC, note, "2021-2025"),
                "science_top10_share_pct": na(OA_SRC, note, "2021-2025"),
                "ai_works_share_pct": na(OA_SRC, note, "2021-2025")}
    w, t, ai = row["distinct_works_2021_2025"], row["distinct_top10pct_works_2021_2025"], row.get("distinct_ai_works_2021_2025")
    note = (f"distinct works; top {row['institutions_queried']} of {row['institutions']} institutions "
            f"({row['coverage_pct']}% of output)")
    if w == 0:  # audit m5: an observed zero, not a filled N/A
        note += "; an observed zero: the located institutions here have no 2021-2025 works in OpenAlex"
    if row.get("stability_note"):
        note += "; " + row["stability_note"]
    out = {"science_works_2021_2025": m(w, year="2021-2025", source=OA_SRC, note=note)}
    if pop_mean:
        out["science_works_per_100k"] = m(round(1e5 * w / pop_mean, 2), year="2021-2025", source=OA_SRC,
                                          note="per 100k mean 2021-2025 population (N6)"
                                               + ("; " + row["stability_note"] if row.get("stability_note") else ""))
    else:
        out["science_works_per_100k"] = blocked(mean_note or "no 2021-2025 population")
    reliable = w >= MIN_WORKS_FOR_SHARE
    small = na(OA_SRC, f"fewer than {MIN_WORKS_FOR_SHARE} works 2021-2025 ({w}); a share on so few works is not "
                       "reliable", "2021-2025")
    out["science_top10_share_pct"] = (m(round(100 * t / w, 2), year="2021-2025", source=OA_SRC,
                                        note="share of distinct works in the global top 10% cited")
                                      if reliable else small)
    if ai is not None:
        out["ai_works_2021_2025"] = m(ai, year="2021-2025", source=OA_SRC,
                                      note="distinct works whose primary topic is in OpenAlex subfield 1702 "
                                           "(Artificial Intelligence)")
        out["ai_works_share_pct"] = (m(round(100 * ai / w, 2), year="2021-2025", source=OA_SRC,
                                       note="AI share of distinct works (OpenAlex topic classifier)")
                                     if reliable else small)
    return out


# ---------------------------------------------------------------- not yet available (data/ISSUES.md)

REGPAT_SRC = "OECD, REGPAT database, August 2026"
SNII_SRC = "SECIHTI, Sistema Nacional de Investigadoras e Investigadores (SNII), padrón 2026 (first semester)"


def regpat_metrics(level, uid, series, rp):
    """International patent applications per 100k (pipeline.builders.regpat). rp is the input file or None:
    missing means the archives are not registered, so blocked, never zero. Per 100k of the mean CONAPO population
    over the same priority years."""
    out = {}
    for office, label in (("pct", "PCT international applications"), ("epo", "EPO applications")):
        key = f"{office}_patents_per_100k"
        window = "2019-2023" if office == "pct" else "2018-2022"
        if rp is None:
            out[key] = blocked("awaiting the OECD REGPAT archives (pipeline.sources.oecd_files) and its builder")
            continue
        if level == "cma":
            out[key] = na(REGPAT_SRC, "REGPAT places Mexican inventors by state; its sub-state regions are not "
                                      "metropolitan areas, so nothing is apportioned to a metropolis (see the state)",
                          window)
            continue
        r = rp.get(level, {}).get(uid) or {}
        y0, y1 = r.get(f"{office}_window", [None, None])
        pm = mean_pop(series or {}, y0, y1) if y0 else None
        if f"{office}_per_year" in r and pm:
            out[key] = m(round(1e5 * r[f"{office}_per_year"] / pm, 3), year=f"{y0}-{y1}", source=REGPAT_SRC,
                         note=r[f"{office}_note"] + f"; per 100k mean CONAPO population {y0}-{y1}")
        else:
            out[key] = na(REGPAT_SRC, f"no {label} row or population for this state", window)
    return out


IMPI_SRC = "IMPI, IMPI en cifras (1993 - 3T 2026), Inv 3"
FUND_SRC = "SECIHTI, proyectos apoyados F002-F003 (datos abiertos)"


def impi_metrics(level, uid, series, ip):
    """Domestic patent applications per 100k (pipeline.builders.impi, MISSING_WORK E3), states only."""
    if ip is None:
        return {"patents_per_100k": blocked("IMPI en cifras workbook not downloaded (pipeline.sources.mx_impi)")}
    y0, y1 = ip["window"]
    if level == "cma":
        return {"patents_per_100k": na(IMPI_SRC, "IMPI publishes applications by the applicant's state, not by "
                                                 "municipality (see the state)", f"{y0}-{y1}")}
    r = ip["er"].get(uid)
    pm = mean_pop(series or {}, y0, y1)
    if r is None or not pm:
        return {"patents_per_100k": na(IMPI_SRC, "no IMPI row or population for this state", f"{y0}-{y1}")}
    return {"patents_per_100k": m(round(1e5 * r["per_year"] / pm, 3), year=f"{y0}-{y1}", source=IMPI_SRC,
                                  note=r["note"] + f"; per 100k mean CONAPO population {y0}-{y1}")}


def funding_metrics(level, uid, series, fund):
    """SECIHTI project funding per person per year (pipeline.builders.secihti_funding, ruling O7), states only."""
    if fund is None:
        return {"research_funding_per_capita": blocked("SECIHTI F002/F003 tables not downloaded (owner_files)")}
    y0, y1 = fund["window"]
    if level == "cma":
        return {"research_funding_per_capita": na(FUND_SRC, "the F002/F003 tables give each project's state, not its "
                                                            "municipality (see the state)", f"{y0}-{y1}")}
    r = fund["er"].get(uid)
    pm = mean_pop(series or {}, y0, y1)
    if r is None or not pm:
        return {"research_funding_per_capita": na(FUND_SRC, "no population for this state", f"{y0}-{y1}")}
    return {"research_funding_per_capita": m(round(r["per_year"] / pm, 2), year=f"{y0}-{y1}", source=FUND_SRC,
                                             note=r["note"] + f"; per person, mean CONAPO population {y0}-{y1}")}


def snii_metrics(level, uid, pop26, snii):
    """SNII members per 100k (pipeline.builders.owner_inputs), states only."""
    if snii is None:
        b = blocked("SNII researcher register (SECIHTI) is served only from repodatos.atdt.gob.mx, which refuses "
                    "scripted clients; owner download")
        return {"research_chairs_per_100k": b, "research_chairs": b}
    if level == "cma":
        why = ("the SNII register gives the state of each member's accrediting institution, not its municipality; "
               "multi-campus institutions cannot be placed in a metropolis (see the state)")
        return {"research_chairs_per_100k": na(SNII_SRC, why, "2026"), "research_chairs": na(SNII_SRC, why, "2026")}
    r = snii["er"].get(uid)
    if r is None or not pop26:
        n = na(SNII_SRC, "no SNII member with an institution in this state, or no population", "2026")
        return {"research_chairs_per_100k": n, "research_chairs": n}
    return {"research_chairs_per_100k": m(round(1e5 * r["num"] / pop26, 2), year=f"{r['year']} / pop 2026", source=SNII_SRC,
                                          note=r["note"] + "; per 100k, CONAPO population 2026"),
            "research_chairs": m(r["num"], year=r["year"], source=SNII_SRC, note=r["note"])}


def blocked_metrics():
    return {
        "research_funding_per_capita": blocked("SECIHTI project funding (F002/F003) is served only from "
                                               "repodatos.atdt.gob.mx; owner download"),
        "patents_per_100k": blocked("IMPI applications by state of the inventor are not published as a machine-"
                                    "readable table; metropolitan placement needs inventor addresses"),
        # E2 (checked 2026-12-08): EDN 2019-2023's nine tables are for Mexico as a whole, by size and sector.
        "business_opening_rate": na("INEGI, Estudio sobre la Demografía de los Negocios (EDN) 2019-2023",
                                    "EDN publishes establishment births for Mexico as a whole (by size and sector); "
                                    "there is no table by state or metropolis", "2019-2023"),
        "vc_per_capita": blocked("no public venture-capital series by state or metropolis (AMEXCAP publishes "
                                 "national totals)"),
        "federal_reach": blocked("no geocoded register of federal innovation programme recipients"),
        "tech_funding_per_capita": blocked("no geocoded register of federal technology funding"),
        "stem_share_pct": blocked("2020 Census field of study is in the sample microdata, not in ITER; not built"),
    }


def internet(rec):
    if rec and rec["dw"] and rec["net"] is not None:
        return m(round(100 * rec["net"] / rec["dw"], 2), year="2020", source=f"{ITER_SRC} (VPH_INTER / TVIVPARHAB)",
                 note="share of inhabited private dwellings with internet access; digital access, not AI")
    return na(ITER_SRC, "dwelling counts withheld", "2020")


ENDUTIH_SRC = "INEGI, ENDUTIH 2024 (tabulado h2ed110, indicadores de precisión)"
ENDUTIH = os.path.join(RAW, "inegi", "endutih2024", "2024_h2ed110.xlsx")


def endutih_states(names):
    """{state id: {pct, se, cv, lo, hi}}: households with internet, ENDUTIH 2024, from the precision sheet
    ("Indicadores", percentage block: Internet = estimate, standard error, CV %, 90% interval). None if absent."""
    if not os.path.exists(ENDUTIH):
        return None
    import openpyxl

    ws = openpyxl.load_workbook(ENDUTIH, read_only=True, data_only=True)["Indicadores"]
    rows = [r for r in ws.iter_rows(values_only=True)]
    header = next(r for r in rows if r and r[0] == "Entidad Federativa")
    col = header.index("Internet")
    nat = [i for i, r in enumerate(rows) if r and r[0] == "Estados Unidos Mexicanos"]
    if len(nat) != 2:
        raise RuntimeError("ENDUTIH h2ed110: expected an absolute and a percentage block")
    by_name = {fold(r[0]): r for r in rows[nat[1] + 1:nat[1] + 33] if r and r[0]}
    out = {}
    for sid, name in names.items():
        r = by_name.get(fold(name))
        if r is None:
            raise RuntimeError(f"ENDUTIH h2ed110 has no row for {name!r}")
        out[sid] = dict(zip(("pct", "se", "cv", "lo", "hi"), (float(v) for v in r[col:col + 5])))
    if not 0 < out["09"]["pct"] <= 100:
        raise RuntimeError("ENDUTIH h2ed110: percentage block not found")
    return out


def internet_2024(rec):
    if rec is None:
        return blocked("ENDUTIH 2024 state table not downloaded (pipeline.sources.mx_endutih)")
    return m(round(rec["pct"], 1), year="2024", source=ENDUTIH_SRC,
             note=(f"survey estimate of households with internet; CV {rec['cv']:.1f}%, 90% interval "
                   f"{rec['lo']:.1f}-{rec['hi']:.1f}%; a different instrument from the 2020 census share"))


def sum_iter(recs):
    if any(r is None for r in recs):
        return None
    out = {"pop": 0, "dw": 0, "net": 0}
    for r in recs:
        for k in out:
            out[k] = None if out[k] is None or r[k] is None else out[k] + r[k]
    return out


# ---------------------------------------------------------------- builders

def build_metros(ce, mun_iter, denue):
    xw = {f["properties"]["metro_id"]: f["properties"]
          for f in load(os.path.join(PROC, "boundaries", "metro.geojson"))["features"]}
    sci = science("cma")
    mun = load_input("conapo_municipal.json")
    rp, snii, ip = load_input("regpat.json"), load_input("snii.json"), load_input("patents.json")
    fund = load_input("secihti_funding.json")
    mun_src = CONAPO_MUN_SRC + " (sum of member municipalities)"
    succ_path = os.path.join(PROC, "metro", "successors.json")
    succ_all = load(succ_path)["successors"] if os.path.exists(succ_path) else {}
    succ_names = {k: v["name"] for k, v in succ_all.items()}
    mun_names = {f["properties"]["mun_id"]: f["properties"]["name"]
                 for f in load(os.path.join(PROC, "boundaries", "mun.geojson"))["features"]}
    # Audit 3 m1: a member that lost territory after 2020 to a municipality outside this metro.
    lost = defaultdict(list)
    for k, v in sorted(succ_all.items()):
        for c, t in sorted(v["by_2020_municipality"].items()):
            for mid0, p0 in xw.items():
                if c in p0["members"] and v.get("metro_id") != mid0:
                    lost[mid0].append(f"{mun_names.get(c, c)} ({c}), {t['pop_2020']:,} people in 2020, became part of "
                                      f"{v['name']} ({k})")
    out = []
    for mid, p in sorted(xw.items()):
        members = p["members"]
        succ = p.get("successors", [])
        now = members + succ  # 2024 municipal keys covering the 2020 delineation (E16)
        it = sum_iter([mun_iter.get(c) for c in members])
        pop20 = it and it["pop"]
        series = conapo_metro_series(mun, members, succ)
        src_here = mun_src.replace("member municipalities)", "member municipalities and post-2020 successors)") \
            if succ else mun_src
        pmean = mean_pop(series) if series else None
        pop_note = "2020 Census, sum of member municipalities" + (
            "; rates divide by CONAPO projections of the numerator's year, not by this count" if series else "")
        mt = {"population": m(pop20, year="2020", source=ITER_SRC, note=pop_note)
              if pop20 else na(ITER_SRC, "missing municipal totals", "2020"),
              "population_mean_2021_2025": (m(round(pmean, 1), year="2021-2025", source=src_here) if pmean else
                                            blocked("CONAPO municipal projections are served only from "
                                                    "repodatos.atdt.gob.mx; owner download")),
              "member_municipalities": m(len(members), year="2020", source="SEDATU/CONAPO/INEGI, Metrópolis de México 2020",
                                         note=(f"plus {', '.join(f'{succ_names.get(c, c)} ({c})' for c in succ)}, "
                                               "created after 2020 from a member; counted in every figure after 2020")
                                         if succ else
                                         (f"part of {'; '.join(lost[mid])} after 2020; outside this metro's figures "
                                          "after 2020") if lost.get(mid) else None),
              "gdp_per_capita": na(PIBE_SRC, "PIBE is published by state only; see census value added per worker",
                                   "2024"),
              "household_internet_pct": internet(it),
              "household_internet_pct_2024": na(ENDUTIH_SRC, "ENDUTIH is representative by state, not by metropolis",
                                                "2024")}
        if series:
            mt["population_2025"] = m(round(series[2025]), year="2025", source=src_here, note="mid-year projection")
            mt.update(business_metrics(ce_sum(ce, now), series.get(2023), "2023", CONAPO_MUN_SRC))
            mt["large_employer_locations_per_10k"] = large_metric(denue, now, series.get(2026), "2026",
                                                                  CONAPO_MUN_SRC)
        else:
            mt.update(business_metrics(ce_sum(ce, members), pop20, "2020", ITER_SRC))
            mt["large_employer_locations_per_10k"] = large_metric(denue, members, pop20, "2020", ITER_SRC)
        mt.update(science_metrics(sci.get(mid), pmean,
                                  "needs a 2021-2025 municipal population (CONAPO municipal projections, owner "
                                  "download); a 2020 census base would not match the window (N6)"))
        mt.update(blocked_metrics())
        mt.update(regpat_metrics("cma", mid, None, rp))
        mt.update(impi_metrics("cma", mid, None, ip))
        mt.update(funding_metrics("cma", mid, None, fund))
        mt.update(snii_metrics("cma", mid, None, snii))
        out.append({"id": mid, "level": "cma", "cmatype": "CA" if p["type"] == "ZC" else "B",
                    "metro_type": p["type"], "name": p["name"], "pruids": p["state_ids"],
                    "members": members, "successors": succ, "has_capital": p["has_capital"], "peer_set": p["type"] != "ZC",
                    "metrics": mt})
    return out


def build_states(ce, state_iter, con, gdp, gdp_years, denue):
    mining, _ = pibe("actividad_212025_p.csv", "B.1bV")
    vab, _ = pibe("actividad_b.1bv2025_p.csv", "B.1bV")
    feats = load(os.path.join(PROC, "boundaries", "state.geojson"))["features"]
    names = {f["properties"]["state_id"]: f["properties"]["name"] for f in feats}
    sci = science("er")
    rp, snii, ip = load_input("regpat.json"), load_input("snii.json"), load_input("patents.json")
    fund = load_input("secihti_funding.json")
    revised = [h for h in gdp_years.values() if h.endswith("<R>")]
    gdp_label = revised[-1] if revised else max(h for h in gdp_years.values() if h.isdigit())
    gyear = int(gdp_label[:4])
    endutih = endutih_states(names)
    er, pr = [], []
    for sid, name in sorted(names.items()):
        p = con.get(sid, {})
        pmean = mean_pop(p)
        g = gdp.get(fold(name)) or gdp.get(PIBE_ALIASES.get(fold(name), ""))
        if g is None:
            raise RuntimeError(f"PIBE has no row for {name!r}")
        gv, gp = g.get(gdp_label), p.get(gyear)
        base = {"population": m(round(p[2025]), year="2025", source=CONAPO_SRC, note="mid-year projection"),
                "population_mean_2021_2025": m(round(pmean, 1), year="2021-2025", source=CONAPO_SRC)
                if pmean else na(CONAPO_SRC, "missing years", "2021-2025"),
                "gdp_mmxn": m(round(gv, 1), year=f"{gyear} (revised)", source=PIBE_SRC,
                              note="GDP at market prices, millions of constant 2018 pesos")
                if gv else na(PIBE_SRC, "not published", str(gyear)),
                "gdp_per_capita": m(round(1e6 * gv / gp), year=f"{gyear} / pop {gyear}", source=f"{PIBE_SRC} / {CONAPO_SRC}",
                                    note="constant 2018 pesos per person, same-year population (F12)")
                if gv and gp else na(PIBE_SRC, "missing GDP or population", str(gyear)),
                "household_internet_pct": internet(state_iter.get(sid)),
                "household_internet_pct_2024": internet_2024(endutih and endutih[sid])}
        mt = dict(base)
        # F12 (audit m1): census units of reference year 2023 per 2023 population.
        mt.update(business_metrics(ce_sum(ce, [sid]), p.get(2023), "2023", CONAPO_SRC))
        mt["large_employer_locations_per_10k"] = large_metric(
            {k: v for k, v in (denue or {}).items() if k[:2] == sid} if denue is not None else None,
            [k for k in (denue or {}) if k[:2] == sid], p.get(2026), "2026", CONAPO_SRC)
        mt.update(science_metrics(sci.get(sid), pmean))
        mt.update(blocked_metrics())
        mt.update(regpat_metrics("er", sid, p, rp))
        mt.update(impi_metrics("er", sid, p, ip))
        mt.update(funding_metrics("er", sid, p, fund))
        mt.update(snii_metrics("er", sid, p.get(2026), snii))
        er.append({"id": sid, "level": "er", "name": name, "pruids": [sid], "peer_set": True, "metrics": mt})
        mn, tv = (mining.get(fold(name)) or {}).get(gdp_label), (vab.get(fold(name)) or {}).get(gdp_label)
        mining_share = (m(round(100 * mn / tv, 1), year=f"{gyear} (revised)", source=PIBE_SRC,
                          note="mining (SCIAN 21, incl. oil and gas extraction) share of gross value added, "
                               "constant 2018 pesos")
                        if mn is not None and tv else na(PIBE_SRC, "not published", str(gyear)))
        mt["mining_share_vab_pct"] = mining_share
        pr.append({"id": sid, "level": "pr", "name": name, "metrics": {
            "population": base["population"], "gdp_mmxn": base["gdp_mmxn"], "gdp_per_capita": base["gdp_per_capita"],
            "mining_share_vab_pct": mining_share,
            "gerd_pct_gdp": na("INEGI ESIDET", "R&D expenditure is published for Mexico as a whole (World Bank "
                                               "GB.XPD.RSDV.GD.ZS in the national context)"),
            "vc_per_capita": blocked_metrics()["vc_per_capita"]}})
    return er, pr


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    ce = ce_area_rows()
    mun_iter, state_iter = iter_2020()
    con = conapo_states()
    gdp, years = pibe()
    denue = denue_large()
    cma = build_metros(ce, mun_iter, denue)
    er, pr = build_states(ce, state_iter, con, gdp, years, denue)
    for name, data in (("cma.json", cma), ("er.json", er), ("pr.json", pr)):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        print(f"  wrote data/processed/metrics/{name}: {len(data)} regions")
    nat = {"census_2020_population": sum(r["pop"] for r in state_iter.values()),
           "conapo_2025_population": round(con["00"][2025])}
    with open(os.path.join(OUT, "national.json"), "w", encoding="utf-8") as fh:
        json.dump(nat, fh, indent=1)
    print(f"  national: {nat}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
