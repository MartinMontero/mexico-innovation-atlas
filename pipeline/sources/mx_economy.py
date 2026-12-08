r"""Worker C (Mexico): economic accounts, Economic Census 2024 and DENUE.

* INEGI PIBE (Producto Interno Bruto por Entidad Federativa, base 2018), open-data CSV: state GDP.
* INEGI Censos Económicos 2024, open-data CSV per state (reference year 2023): establishments (UE),
  personnel (H001A) and census gross value added (A131A) by municipality and SCIAN activity.
* INEGI DENUE, bulk CSV per state: active establishments with SCIAN class, personnel band and coordinates.
  Estado de México is published in two parts. DENUE is a directory of establishments, not enterprises.

Usage:  .venv\Scripts\python -m pipeline.sources.mx_economy [--skip-denue]
"""
import os
import os.path
import sys

from pipeline.sources.fetch import download, is_zip, log_issue

WORKER = "C"
INEGI = "https://www.inegi.org.mx/contenidos"
# INEGI's own file abbreviations for the 32 states, in CVE_ENT order (verified 2026-12-07).
CE_ABBR = ("ags bc bcs camp coah col chis chih cdmx dgo gto gro hgo jal mex mich mor nay nl oax pue qro qroo "
           "slp sin son tab tamps tlax ver yuc zac").split()


def _get(url, rel, src, tid, yr):
    p = download(url, rel, worker=WORKER, source=src, table_id=tid, data_year=yr, timeout=900)
    if p and not is_zip(p):
        log_issue(WORKER, src, url, "HTTP 200 but the body is not a ZIP (soft 404)")
        os.remove(p)
        return None
    return p


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    ok = bool(_get(f"{INEGI}/programas/pibent/2018/datosabiertos/conjunto_de_datos_pibe_csv.zip",
                   "inegi/pibe/conjunto_de_datos_pibe_csv.zip", "INEGI, PIB por entidad federativa (base 2018)",
                   "PIBE 2018", "2003-2025 (2025 preliminary; 2024 latest revised)"))
    for i, ab in enumerate(CE_ABBR, 1):
        ok &= bool(_get(f"{INEGI}/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_{ab}_2024_csv.zip",
                        f"inegi/ce2024/conjunto_de_datos_ce_{ab}_2024_csv.zip",
                        "INEGI, Censos Económicos 2024, conjunto de datos abiertos", f"CE2024-{i:02d}", "2023"))
    if "--skip-denue" not in argv:
        parts = [f"{i:02d}" for i in range(1, 33) if i != 15] + ["15_1", "15_2"]
        for part in sorted(parts):
            ok &= bool(_get(f"{INEGI}/masiva/denue/denue_{part}_csv.zip", f"inegi/denue/denue_{part}_csv.zip",
                            "INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE)",
                            f"DENUE-{part}", "current release"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
