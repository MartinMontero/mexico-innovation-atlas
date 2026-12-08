"""Phase 3: inputs from the files downloaded in the owner's browser (pipeline.sources.owner_files), no network.

  conapo_municipal.json  CONAPO municipal projections (pobproy_quinq1.csv): mid-year population by municipality,
                         both sexes, 2015-2030. Checked on build: for every state and year the municipalities sum
                         to CONAPO's state projection (0_Pob_Mitad_1950_2070.xlsx), so both come from one edition.
  snii.json              SECIHTI, SNII register, first semester 2026 (s191_snii_01s_2026.csv): members by the
                         state of their accrediting institution ("entidad_acreditacion_comision"). Members listed
                         "Sin Institucion" have no institution and are counted in the audit, not placed. The file
                         names each member; only counts per state are kept here, never a name or a CVU.
                         The register gives no municipality, so nothing is placed in a metropolis.
                         The 2025 programme file (base_snii-s191_2025.csv, by the state of the member's own
                         institution) is counted in the audit as a cross-check.

Writes data/processed/inputs/{conapo_municipal,snii,owner_inputs_audit}.json.

Usage:  .venv\\Scripts\\python -m pipeline.builders.owner_inputs
"""
import csv
import json
import os
import sys
import unicodedata
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(PROC, "inputs")

CONAPO_MUN = os.path.join(RAW, "conapo", "municipal", "pobproy_quinq1.csv")
SNII = os.path.join(RAW, "secihti", "snii", "s191_snii_01s_2026.csv")
S191 = os.path.join(RAW, "secihti", "snii", "base_snii-s191_2025.csv")
YEARS = range(2015, 2031)
CONAPO_MUN_SRC = "CONAPO, municipal population projections (pobproy_quinq1.csv, datos.gob.mx)"
SNII_SRC = "SECIHTI, Sistema Nacional de Investigadoras e Investigadores (SNII), padrón 2026 (first semester)"
NO_INSTITUTION = "sin institucion"
# Short state names in the SNII files -> official names folded (data/processed/boundaries/state.geojson).
ALIASES = {"coahuila": "coahuila de zaragoza", "estado de mexico": "mexico", "michoacan": "michoacan de ocampo",
           "veracruz": "veracruz de ignacio de la llave"}


def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).lower().split())


def state_ids():
    feats = json.load(open(os.path.join(PROC, "boundaries", "state.geojson"), encoding="utf-8"))["features"]
    return {fold(f["properties"]["name"]): f["properties"]["state_id"] for f in feats}


def conapo_municipal():
    """{mun_id EEMMM: {year: population}} for YEARS, both sexes."""
    out = defaultdict(lambda: defaultdict(float))
    with open(CONAPO_MUN, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            y = int(r["ANO"])
            if y in YEARS:
                out[f"{int(r['CLAVE']):05d}"][y] += float(r["POB_TOTAL"])
    return {k: {y: round(v) for y, v in sorted(s.items())} for k, s in sorted(out.items())}


def check_against_states(mun):
    """Every state's municipal sum equals CONAPO's state projection for every year (same edition)."""
    from pipeline.builders.metrics import conapo_states

    st = conapo_states()
    sums = defaultdict(float)
    for k, s in mun.items():
        for y, v in s.items():
            sums[(k[:2], y)] += v
    worst = 0.0
    for (sid, y), v in sums.items():
        ref = st.get(sid, {}).get(y)
        if ref is None:
            continue
        worst = max(worst, abs(v - ref) / ref)
    if worst > 1e-6:
        raise ValueError(f"CONAPO municipal sums differ from the state projections by up to {worst:.2%}")
    return worst


def place(name, ids):
    f = fold(name)
    return ids.get(ALIASES.get(f, f))


def snii(ids):
    counts, levels = Counter(), defaultdict(Counter)
    unplaced, rows = Counter(), 0
    with open(SNII, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            rows += 1
            ent = r["entidad_acreditacion_comision"]
            sid = None if fold(ent) == NO_INSTITUTION else place(ent, ids)
            if sid is None:
                unplaced[ent] += 1
                continue
            counts[sid] += 1
            levels[sid][r["nivel"]] += 1
    if set(counts) != set(ids.values()):
        raise ValueError(f"SNII states not matched: {sorted(set(ids.values()) - set(counts))}")
    if set(unplaced) - {e for e in unplaced if fold(e) == NO_INSTITUTION}:
        raise ValueError(f"SNII state names not recognised: {sorted(unplaced)}")
    note = ("SNII members (all levels: candidates, levels I-III and emeritus) by the state of their accrediting "
            "institution, register of the first semester of 2026; members with no institution are not placed")
    er = {sid: {"num": n, "year": "2026", "source": SNII_SRC, "note": note,
                "by_level": dict(sorted(levels[sid].items()))} for sid, n in sorted(counts.items())}
    audit = {"rows": rows, "placed": sum(counts.values()), "without_institution": sum(unplaced.values()),
             "levels": dict(sorted(Counter(l for c in levels.values() for l in c.elements()).items()))}
    if os.path.exists(S191):
        cross, total = Counter(), 0
        with open(S191, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                total += 1
                sid = place(r["entidad_federativa_inst_adscrip"], ids)
                cross[sid or "unplaced: " + r["entidad_federativa_inst_adscrip"]] += 1
        audit["cross_check_s191_2025"] = {"rows": total, "by_state": dict(sorted(cross.items()))}
    return {"er": er}, audit


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    audit = {}
    if os.path.exists(CONAPO_MUN):
        mun = conapo_municipal()
        worst = check_against_states(mun)
        with open(os.path.join(OUT, "conapo_municipal.json"), "w", encoding="utf-8") as fh:
            json.dump({"source": CONAPO_MUN_SRC, "years": [YEARS[0], YEARS[-1]], "mun": mun}, fh,
                      separators=(",", ":"))
        audit["conapo_municipal"] = {"municipalities": len(mun), "max_relative_gap_to_state_projection": worst}
        print(f"  conapo_municipal: {len(mun)} municipalities, {YEARS[0]}-{YEARS[-1]}")
    else:
        print("  conapo_municipal: pobproy_quinq1.csv not registered (pipeline.sources.owner_files); skipped")
    if os.path.exists(SNII):
        data, a = snii(state_ids())
        with open(os.path.join(OUT, "snii.json"), "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        audit["snii"] = a
        print(f"  snii: {a['placed']} of {a['rows']} members placed in 32 states")
    else:
        print("  snii: register not registered (pipeline.sources.owner_files); skipped")
    with open(os.path.join(OUT, "owner_inputs_audit.json"), "w", encoding="utf-8") as fh:
        json.dump(audit, fh, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
