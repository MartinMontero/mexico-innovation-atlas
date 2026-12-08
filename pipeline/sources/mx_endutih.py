r"""ENDUTIH 2024 state tables (INEGI survey of ICT availability and use in households).

The survey is representative by state (not by metropolis). The atlas uses the household tables by state for a
2024 survey estimate of homes with internet, shown beside (not instead of) the 2020 census share
(MISSING_WORK E5). Each estimate carries INEGI's published precision.

Usage:  .venv\Scripts\python -m pipeline.sources.mx_endutih
"""
from pipeline.sources.fetch import download

BASE = "https://www.inegi.org.mx/contenidos/programas/endutih/2024/tabulados/"
TABLES = {
    "2024_h2ed110.xlsx": "ENDUTIH 2024, hogares con TIC por entidad federativa (tabulado h2ed110)",
    "2024_h2ed220.xlsx": "ENDUTIH 2024, hogares con internet por tipo de conexión y entidad federativa (tabulado h2ed220)",
}


def main() -> int:
    ok = True
    for fn, table in TABLES.items():
        ok &= bool(download(BASE + fn, f"inegi/endutih2024/{fn}", worker="E",
                            source="INEGI, Encuesta Nacional sobre Disponibilidad y Uso de Tecnologías de la "
                                   "Información en los Hogares (ENDUTIH) 2024",
                            table_id=table, data_year="2024"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
