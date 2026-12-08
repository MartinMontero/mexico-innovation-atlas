"""Register open-data files the owner downloaded in a browser (no network).

datos.gob.mx serves its files from repodatos.atdt.gob.mx, which answers HTTP 403 to every scripted client
(data/ISSUES.md). The project never disguises its client, so the owner downloads these in a browser and this
script registers them: each file is checked (a CSV must decode and have a header and rows; a ZIP must pass its
CRC check), copied to data/raw/<folder>/ and recorded in data/manifest.json with its dataset page. A different
file never silently replaces one already registered: pass --replace, and the change is recorded.

Known files (CC BY 4.0, datos.gob.mx):
  s191_snii_*.csv                  SECIHTI, Sistema Nacional de Investigadoras e Investigadores (padrón)
  base_snii-s191_*.csv             SECIHTI, SNII programme beneficiaries by year (S191), for cross-checks
  *f002*.csv / *f003*.csv          SECIHTI, research and innovation projects funded (F002, F003)
  *p001*.csv                       SECIHTI, Investigadoras e investigadores por México (P001)
  *s190*.csv                       SECIHTI, scholarships (S190)
  pobproy_quinq1*.csv / .zip       CONAPO, municipal population projections 2020-2040
  *metropolis*.csv / .zip          SEDATU/CONAPO/INEGI, Metrópolis de México 2020 (tables or shapefile)
  municipios_*.csv                 the same publication's municipal tables

The manifest records each file's own download address (FILE_URLS) when it is known, else its dataset page.
--agent records that the file was fetched in the owner's own browser by Claude in Chrome at the owner's request.

Usage:  .venv\\Scripts\\python -m pipeline.sources.owner_files [--replace] [--agent] <file> [<file> ...]
"""
import csv
import os
import re
import shutil
import sys
import zipfile

from pipeline.sources.fetch import RAW, log_issue, now_iso, record, sha256_file

WORKER = "O"
DATOS = "https://www.datos.gob.mx/dataset/"
# (pattern on the lower-cased file name, raw folder, source, dataset page, table id)
KNOWN = [
    (r"^s191_snii.*\.csv$", "secihti/snii", "SECIHTI, SNII padrón",
     DATOS + "sistema_nacional_investigadoras_investigadores_snii_s191", "SNII"),
    (r"^base_snii-s191.*\.csv$", "secihti/snii", "SECIHTI, SNII beneficiarios del programa S191",
     DATOS + "programas_presupuestarios", "SNII-S191"),
    (r"f00[23].*\.csv$", "secihti/funding", "SECIHTI, proyectos apoyados (F002/F003)", DATOS, "F002-F003"),
    (r"p001.*\.csv$", "secihti/p001", "SECIHTI, Investigadoras e investigadores por México (P001)", DATOS, "P001"),
    (r"s190.*\.csv$", "secihti/becas", "SECIHTI, becas (S190)", DATOS, "S190"),
    (r"^pobproy_quinq1.*\.(csv|zip)$", "conapo/municipal", "CONAPO, proyecciones de la población municipal 2020-2040",
     DATOS + "proyecciones-de-poblacion", "pobproy_quinq1"),
    (r"(metropolis.*\.(csv|zip)|^municipios_(poblacion|tipologia).*\.csv)$", "sedatu/metropolis2020",
     "SEDATU/CONAPO/INEGI, Metrópolis de México 2020", DATOS + "metropolis_mexico_2020", "MM2020"),
]
REPO = "https://repodatos.atdt.gob.mx/"
# Exact download addresses (from the datos.gob.mx catalog API, 2026-12-07) and the period each file covers.
FILE_URLS = {
    "s191_snii_01s_2026.csv": (REPO + "api_update/secretaria_ciencia_tecnologia/"
                               "sistema_nacional_investigadoras_investigadores_snii_s191/s191_snii_01s_2026.csv",
                               "2026 (first semester)"),
    "base_snii-s191_2025.csv": (REPO + "api_update/secretaria_ciencia_tecnologia/programas_presupuestarios/"
                                "base_snii-s191_2025.csv", "2025"),
    "pobproy_quinq1.csv": (REPO + "api_update/conapo/proyecciones-de-poblacion/pobproy_quinq1.csv", "2020-2040"),
    "municipios_poblacion.csv": (REPO + "api_update/conapo/metropolis_mexico_2020/municipios_poblacion.csv", "2020"),
    "municipios_tipologia.csv": (REPO + "api_update/conapo/metropolis_mexico_2020/municipios_tipologia.csv", "2020"),
    "metropolis_poblacion.csv": (REPO + "api_update/conapo/metropolis_mexico_2020/metropolis_poblacion.csv", "2020"),
    "metropolis_caracteristicas.csv": (REPO + "api_update/conapo/metropolis_mexico_2020/metropolis_caracteristicas.csv",
                                       "2020"),
    "metropolis_2020.zip": (REPO + "CONAPO/metropolis_mexico/metropolis_2020.zip", "2020"),
}


def match(name):
    low = name.lower()
    for pat, folder, source, page, table in KNOWN:
        if re.search(pat, low):
            return folder, source, page, table
    return None


def check(path):
    """A short note on what was checked; raises ValueError when the file is not what it claims to be."""
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            bad = z.testzip()
            if bad:
                raise ValueError(f"CRC error in member {bad}")
            return f"ZIP, {len(z.namelist())} members, CRCs match"
    for enc in ("utf-8-sig", "cp1252"):
        try:
            with open(path, encoding=enc, newline="") as fh:
                rows = list(csv.reader(fh))
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("neither UTF-8 nor Windows-1252 text")
    if len(rows) < 2:
        raise ValueError("fewer than 2 rows")
    return f"CSV ({enc}), {len(rows) - 1} rows, {len(rows[0])} columns"


def register(src, replace=False, agent=False):
    name = os.path.basename(src)
    known = match(name)
    if not known:
        print(f"  {name}: not a known owner download (see the module docstring)")
        return False
    folder, source, page, table = known
    try:
        note = check(src)
    except (OSError, ValueError, zipfile.BadZipFile, csv.Error) as exc:
        log_issue(WORKER, source, page, f"owner download {name} rejected: {exc}")
        print(f"  {name}: REJECTED ({exc})")
        return False
    rel = f"{folder}/{name}"
    dest = os.path.join(RAW, rel)
    new_sha = sha256_file(src)
    how = ("Downloaded in the owner's own Chrome by Claude in Chrome at the owner's request" if agent
           else "Downloaded by the owner in a browser")
    notes = f"{how} (repodatos.atdt.gob.mx answers 403 to scripts); {note}"
    url, year = FILE_URLS.get(name, (page, None))
    if os.path.exists(dest):
        old_sha = sha256_file(dest)
        if old_sha == new_sha:
            print(f"  {name}: already registered (sha256 {new_sha[:12]})")
        elif not replace:
            print(f"  {name}: a different copy is already registered; pass --replace to swap it")
            return False
        else:
            notes += f"; replaced an earlier copy with sha256 {old_sha}"
    if not os.path.exists(dest) or sha256_file(dest) != new_sha:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src, dest)
    record({"local_path": "data/raw/" + rel, "source": source, "source_url": url, "table_id": table,
            "data_year": year, "fetched_at": now_iso(), "http_status": None, "sha256": new_sha,
            "bytes": os.path.getsize(dest), "is_estimated": False, "worker": WORKER, "notes": notes})
    print(f"  {name}: registered as data/raw/{rel}")
    return True


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    replace, agent = "--replace" in args, "--agent" in args
    paths = [a for a in args if a not in ("--replace", "--agent")]
    if not paths:
        print(__doc__)
        return 2
    ok = sum(register(p, replace, agent) for p in paths)
    print(f"owner files: {ok}/{len(paths)} registered")
    return 0 if ok == len(paths) else 1


if __name__ == "__main__":
    sys.exit(main())
