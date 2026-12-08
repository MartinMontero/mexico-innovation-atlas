r"""Worker B (Mexico): population and household census context.

* CONAPO, *Conciliación demográfica 1950-2019 y proyecciones 2020-2070* (2023 release): mid-year
  population by state and year. Denominator for every state per-capita ratio (same reference year, F12).
* INEGI, Censo de Población y Vivienda 2020, ITER (principales resultados por localidad), national CSV.
  Municipal totals (rows with LOC = 0000) give 2020 population and household ICT access
  (VPH_INTER, VPH_PC, VPH_CEL) for municipalities and, summed over members, metropolises.
  CONAPO's municipal projections 2020-2040 sit on repodatos.atdt.gob.mx (HTTP 403 to scripts); until the
  owner registers them, metro ratios that need a year other than 2020 stay N/A.

Usage:  .venv\Scripts\python -m pipeline.sources.mx_population
"""
from pipeline.sources.fetch import download, is_zip, log_issue

WORKER = "B"
SOURCES = [
    ("https://conapo.segob.gob.mx/work/models/CONAPO/pry23/DB/ConDem50a19_ProyPob20a70.zip",
     "conapo/ConDem50a19_ProyPob20a70.zip", "CONAPO, Conciliación demográfica y proyecciones de la población "
     "de México y entidades federativas", "pry23", "1950-2070"),
    ("https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/iter/iter_00_cpv2020_csv.zip",
     "inegi/censo2020/iter_00_cpv2020_csv.zip", "INEGI, Censo de Población y Vivienda 2020, ITER nacional",
     "ITER 2020", "2020"),
]


def main() -> int:
    ok = True
    for url, rel, src, tid, yr in SOURCES:
        p = download(url, rel, worker=WORKER, source=src, table_id=tid, data_year=yr)
        if not p or not is_zip(p):
            ok = False
            if p:
                log_issue(WORKER, src, url, "HTTP 200 but the body is not a ZIP (soft 404)")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
