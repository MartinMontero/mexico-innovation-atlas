r"""IMPI patent applications by Mexican applicants, by state (MISSING_WORK E3).

Reads sheet "Inv 3" of IMPI's "IMPI en cifras" workbook (pipeline.sources.mx_impi): applications for
inventions by Mexicans, by state, 1993 to 3T 2026, with columns Patentes / Diseños industriales / Modelos de
utilidad / Trazados de CI / Total per year. The atlas uses the Patentes column (patent applications, as the
Canadian atlas uses CIPO patent applications), complete years 2021-2025 (2026 is quarterly and preliminary).

Rules:
  * Rows are matched by exact state name; the total row is exactly "Total / Total" (CLAUDE.md rule 5).
  * IMPI writes "-" for no applications. Every year used is checked: the 32 states plus "Mexicans living
    abroad" must sum exactly to the published total with "-" read as 0; if a year does not, the build stops.
  * Value per state = annual mean of patent applications 2021-2025 (per 100k in pipeline.builders.metrics).
  * IMPI places an application by the applicant's state, not the inventor's municipality: states only.

Writes data/processed/inputs/patents.json and patents_audit.json.
Usage:  .venv\Scripts\python -m pipeline.builders.impi
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw", "impi", "impi_en_cifras_3T2026.xlsx")
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(PROC, "inputs")
SHEET = "Inv 3"
WINDOW = (2021, 2025)
TOTAL = "Total / Total"
ABROAD = "Mexicanos que radican en el extranjero / Mexicans living abroad"
SRC = "IMPI, IMPI en cifras (1993 - 3T 2026), Inv 3"
# IMPI's state names -> MG 2024 names, where they differ.
ALIASES = {"Coahuila": "Coahuila de Zaragoza", "Estado de México": "México",
           "Michoacán": "Michoacán de Ocampo", "Veracruz": "Veracruz de Ignacio de la Llave"}


def present() -> bool:
    return os.path.exists(RAW)


def count(v):
    if v == "-":
        return 0
    if isinstance(v, (int, float)) and v == int(v) and v >= 0:
        return int(v)
    raise ValueError(f"unexpected IMPI cell {v!r}")


def read():
    import openpyxl

    ws = openpyxl.load_workbook(RAW, read_only=True, data_only=True)[SHEET]
    rows = [r for r in ws.iter_rows(values_only=True)]
    years = next(r for r in rows if r and r[1] == "Entidad Federativa /\nState")
    sub = rows[rows.index(years) + 1]
    cols = {}
    for i, y in enumerate(years):
        if isinstance(y, int) and WINDOW[0] <= y <= WINDOW[1]:
            if not str(sub[i]).startswith("Patentes"):
                raise RuntimeError(f"IMPI {SHEET}: year {y} does not start with a Patentes column")
            cols[y] = i
    if sorted(cols) != list(range(WINDOW[0], WINDOW[1] + 1)):
        raise RuntimeError(f"IMPI {SHEET}: years found {sorted(cols)}")
    body = {r[1]: r for r in rows[rows.index(years) + 2:] if r and isinstance(r[1], str)}
    return cols, body


def build():
    from pipeline.builders.metrics import fold

    feats = json.load(open(os.path.join(PROC, "boundaries", "state.geojson"), encoding="utf-8"))["features"]
    sid_of = {fold(f["properties"]["name"]): f["properties"]["state_id"] for f in feats}
    cols, body = read()
    total, abroad = body[TOTAL], body[ABROAD]
    states = {}
    for name, r in body.items():
        if name in (TOTAL, ABROAD) or name.startswith(("Fuente", "P ")):
            continue
        sid = sid_of.get(fold(ALIASES.get(name, name)))
        if sid is None:
            raise RuntimeError(f"IMPI {SHEET}: no state for row {name!r}")
        states[sid] = {"name_impi": name, "counts": {y: count(r[c]) for y, c in cols.items()}}
    if len(states) != 32:
        raise RuntimeError(f"IMPI {SHEET}: {len(states)} state rows")
    checks = {}
    for y, c in cols.items():
        s = sum(v["counts"][y] for v in states.values()) + count(abroad[c])
        checks[y] = {"states_plus_abroad": s, "published_total": count(total[c]), "abroad": count(abroad[c])}
        if s != count(total[c]):
            raise RuntimeError(f"IMPI {SHEET} {y}: states + abroad = {s}, total row = {total[c]}")
    n = WINDOW[1] - WINDOW[0] + 1
    note = (f"patent applications by Mexican applicants (IMPI, Inv 3, Patentes column), by the applicant's state; "
            f"annual mean {WINDOW[0]}-{WINDOW[1]}")
    out = {"source": SRC, "window": list(WINDOW), "er": {}}
    for sid, v in sorted(states.items()):
        out["er"][sid] = {"per_year": sum(v["counts"].values()) / n, "counts": v["counts"],
                          "window": list(WINDOW), "note": note}
    audit = {"sheet": SHEET, "years": checks,
             "abroad_share_pct": round(100 * sum(c["abroad"] for c in checks.values())
                                       / sum(c["published_total"] for c in checks.values()), 2)}
    return out, audit


def main() -> int:
    if not present():
        print("  impi: workbook not downloaded (pipeline.sources.mx_impi); patents stay blocked")
        return 0
    out, audit = build()
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "patents.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "patents_audit.json"), "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=1)
    print(json.dumps(audit, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
