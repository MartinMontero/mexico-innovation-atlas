r"""SECIHTI project funding by state, 2021-2024 (owner ruling O7, MISSING_WORK O7).

Inputs (owner downloads, pipeline.sources.owner_files; PDFs from pipeline.sources.mx_secihti_pdfs):
  * F002/F003 project tables, one per fiscal year:
      2024, 2023: base_pp-f002-f003_<year>.csv  (state = ent_fed_benef, the beneficiary's state;
                                                 paid = mont_minis_etapa, amount paid in the fiscal year)
      2022, 2021: programa_presupuestario_f002_y_f003_<year>_c.csv (state = entidad_federativa_de_desarrollo,
                  the state where the project is carried out; paid = monto_ministrado_en_ejercicio_fiscal)
  * SECIHTI's PDF lists of projects approved without a call (2022-2024, 2026): number, title and beneficiary,
    no amount and no state. Every project number is looked up in the tables; the result is written to the audit.

Rules:
  * Pesos paid in the fiscal year, as published (current pesos, not deflated). A blank amount means the table
    records no payment for that project that year; it adds nothing to the sum.
  * A row counts for a state only if its state cell names exactly one state: exact match after removing accents
    and case, plus the spellings in ALIASES (short or misspelled state names, and four state capitals written
    alone). Rows naming several states, "Sin Datos", blank cells and abroad are left out, never split or guessed;
    the amount left out is reported per year in the audit and in the layer's caveat.
  * 2024 is read but left out of the figure: for 942 projects (82.3% of the 2024 amount) the 2024 table repeats
    the 2023 row exactly (same project, same stage, same amount), which cannot be a second payment of the same
    stage. repeats() recomputes this on every build and the audit records it; the build stops if the 2021-2023
    tables ever show the same pattern. Logged in data/ISSUES.md for SECIHTI to confirm.
  * Value per state = annual mean 2021-2023 of the amount paid; pipeline.builders.metrics divides it by the mean
    CONAPO population 2021-2023. States only: the tables give no municipality.

Writes data/processed/inputs/secihti_funding.json and secihti_funding_audit.json.
Usage:  .venv\Scripts\python -m pipeline.builders.secihti_funding
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw", "secihti")
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(PROC, "inputs")
SRC = "SECIHTI, proyectos apoyados por los programas presupuestarios F002 y F003 (datos abiertos), 2021-2023"
WINDOW = (2021, 2023)
EXCLUDED = {2024: "the 2024 table repeats 2023 rows (same project, stage and amount) for most of its amount"}
REPEAT_LIMIT_PCT = 10.0  # a year whose amount repeats the previous year's rows beyond this is not used
TABLES = {
    2024: ("base_pp-f002-f003_2024.csv", "ent_fed_benef", "mont_minis_etapa", "num_proy", "beneficiary's state"),
    2023: ("base_pp-f002-f003_2023.csv", "ent_fed_benef", "mont_minis_etapa", "num_proy", "beneficiary's state"),
    2022: ("programa_presupuestario_f002_y_f003_2022_c.csv", "entidad_federativa_de_desarrollo",
           "monto_ministrado_en_ejercicio_fiscal", "id_del_proyecto", "state where the project is carried out"),
    2021: ("programa_presupuestario_f002_y_f003_2021_c.csv", "entidad_federativa_de_desarrollo",
           "monto_ministrado_en_ejercicio_fiscal", "id_del_proyecto", "state where the project is carried out"),
}
# Folded spelling -> MG 2024 state name. Short names, misspellings and capitals written alone.
ALIASES = {
    "veracruz": "Veracruz de Ignacio de la Llave", "coahuila": "Coahuila de Zaragoza",
    "michoacan": "Michoacán de Ocampo", "estado de mexico": "México", "cdmx": "Ciudad de México",
    "cuidad de mexico": "Ciudad de México", "aguacalientes": "Aguascalientes", "hodalgo": "Hidalgo",
    "yucatan": "Yucatán", "queretaro": "Querétaro", "san luis": "San Luis Potosí",
    "cuernavaca": "Morelos", "hermosillo": "Sonora", "monterrey": "Nuevo León", "guadalajara": "Jalisco",
}
PDFS = ["Proyectos_CRIP_2022-2024.pdf", "Proyectos_DGSNIC_2026.pdf"]
PDF_ROW = re.compile(r"(20\d\d)\s+(C-\d+/20\d\d|FOP\d+-20\d\d-\d+|\d{6})\s")


def present() -> bool:
    return all(os.path.exists(os.path.join(RAW, "funding", t[0])) for t in TABLES.values())


def amount(v):
    v = (v or "").strip()
    return float(v) if v else 0.0


def read_tables(sid_of):
    from pipeline.builders.metrics import fold

    paid = defaultdict(lambda: defaultdict(float))
    projects = defaultdict(lambda: defaultdict(int))
    audit, ids, rows_of = {}, defaultdict(dict), defaultdict(dict)
    for y, (name, scol, acol, icol, meaning) in TABLES.items():
        rows = list(csv.DictReader(open(os.path.join(RAW, "funding", name), encoding="utf-8-sig", newline="")))
        left = defaultdict(float)
        total = 0.0
        for r in rows:
            a = amount(r[acol])
            total += a
            pid = r[icol].strip().removesuffix(".0")
            ids[pid][y] = ids[pid].get(y, 0.0) + a
            stage = (r.get("etapa_des_ejer_fisc") or r.get("etapa_a_desarrollar_en_ejercicio_fiscal") or "").strip()
            rows_of[y].setdefault(pid, []).append((round(a, 2), stage.removesuffix(".0")))
            k = fold(r[scol])
            k = " ".join(k.split())
            sid = sid_of.get(k) or sid_of.get(fold(ALIASES.get(k, "")))
            if sid is None:
                why = ("several states" if any(s in r[scol] for s in (",", "|", " y "))
                       else "Sin Datos / blank" if k in ("sin datos", "", "no aplica") else "abroad" if k in ("extranjero", "cuba")
                       else "unmatched")
                left[why] += a
                continue
            paid[sid][y] += a
            if a:
                projects[sid][y] += 1
        if "unmatched" in left:
            raise RuntimeError(f"F002/F003 {y}: state cells left unmatched (add an alias or a rule)")
        audit[y] = {"file": name, "rows": len(rows), "state_column": scol, "state_meaning": meaning,
                    "paid_total": round(total, 2), "paid_left_out": {k: round(v, 2) for k, v in left.items()},
                    "left_out_share_pct": round(100 * sum(left.values()) / total, 1) if total else None}
    return paid, projects, audit, ids, rows_of


def repeats(rows_of):
    """For each year, the share of its paid amount whose project rows repeat the previous year's exactly."""
    out = {}
    for y in sorted(rows_of)[1:]:
        prev, cur = rows_of[y - 1], rows_of[y]
        total = sum(a for v in cur.values() for a, _ in v)
        same = [k for k, v in cur.items() if k in prev and sum(a for a, _ in v) > 0 and sorted(v) == sorted(prev[k])]
        amt = sum(a for k in same for a, _ in cur[k])
        out[y] = {"projects_repeating_previous_year": len(same),
                  "share_of_amount_pct": round(100 * amt / total, 1) if total else None}
    return out


def read_pdfs(ids):
    """Project rows from SECIHTI's PDF lists, each looked up in the F002/F003 tables."""
    import pypdf

    out = []
    for name in PDFS:
        path = os.path.join(RAW, "pdf", name)
        if not os.path.exists(path):
            out.append({"file": name, "status": "not downloaded"})
            continue
        text = " ".join(p.extract_text() or "" for p in pypdf.PdfReader(path).pages)
        text = " ".join(text.split())
        hits = list(PDF_ROW.finditer(text))
        rows = []
        for i, h in enumerate(hits):
            end = hits[i + 1].start() if i + 1 < len(hits) else text.find("Ciudad de México, a", h.end())
            pid = h.group(2)
            found = ids.get(pid)
            rows.append({"year": int(h.group(1)), "project": pid, "text": text[h.end():end].strip(),
                         "in_tables": sorted(found) if found else [],
                         "paid_in_tables": {y: round(v, 2) for y, v in sorted((found or {}).items())}})
        out.append({"file": name, "projects": rows})
    return out


def build():
    from pipeline.builders.metrics import fold

    feats = json.load(open(os.path.join(PROC, "boundaries", "state.geojson"), encoding="utf-8"))["features"]
    sid_of = {fold(f["properties"]["name"]): f["properties"]["state_id"] for f in feats}
    paid, projects, audit, ids, rows_of = read_tables(sid_of)
    rep = repeats(rows_of)
    for y, r in rep.items():
        if WINDOW[0] <= y <= WINDOW[1] and (r["share_of_amount_pct"] or 0) > REPEAT_LIMIT_PCT:
            raise RuntimeError(f"F002/F003 {y}: {r['share_of_amount_pct']}% of the amount repeats {y - 1}")
    n = WINDOW[1] - WINDOW[0] + 1
    note = (f"SECIHTI F002/F003 amounts paid (2021-2022: in the fiscal year; 2023: for the stage carried out in 2023), "
            f"current pesos, annual mean {WINDOW[0]}-{WINDOW[1]}; "
            "2021-2022 by the state where the project is carried out, 2023 by the beneficiary's state; "
            "projects listed under several states, without a state or abroad are left out; 2024 not used "
            "(its table repeats 2023)")
    out = {"source": SRC, "window": list(WINDOW), "er": {}}
    for sid in sorted(sid_of.values()):
        by_year = {y: round(paid[sid].get(y, 0.0), 2) for y in range(WINDOW[0], WINDOW[1] + 1)}
        out["er"][sid] = {"per_year": round(sum(by_year.values()) / n, 2), "paid": by_year,
                          "projects_paid": {y: projects[sid].get(y, 0) for y in by_year}, "window": list(WINDOW),
                          "note": note}
    return out, {"window": list(WINDOW), "excluded_years": EXCLUDED, "repeats_previous_year": rep,
                 "tables": audit, "pdf_lists": read_pdfs(ids)}


def main() -> int:
    if not present():
        print("  secihti_funding: F002/F003 tables not downloaded (owner_files); funding stays blocked")
        return 0
    out, audit = build()
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "secihti_funding.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "secihti_funding_audit.json"), "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=1)
    print(json.dumps(audit, ensure_ascii=False, indent=1)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
