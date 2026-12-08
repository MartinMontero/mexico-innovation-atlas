r"""IMPI en cifras: IMPI's own statistics workbook (MISSING_WORK E3).

IMPI publishes "IMPI en cifras" on https://www.gob.mx/impi/documentos/instituto-mexicano-de-la-propiedad-industrial-en-cifras-impi-en-cifras
(updated 2026-10-30, data 1993 to the third quarter of 2026). The page links the workbook as a Google Sheets
file; this worker downloads IMPI's file through Google's export link, unchanged. The atlas uses sheet
"Inv 3", "Solicitudes de invenciones de mexicanos por entidad federativa" (applications by Mexican applicants
by state).

Usage:  .venv\Scripts\python -m pipeline.sources.mx_impi
"""
from pipeline.sources.fetch import download

PAGE = ("https://www.gob.mx/impi/documentos/"
        "instituto-mexicano-de-la-propiedad-industrial-en-cifras-impi-en-cifras")
SHEET_ID = "13xGX8XiKXsQhPbcLTbifBQrJQ_aCtdLq"  # first workbook on the page: the full "IMPI en cifras"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx"
REL = "impi/impi_en_cifras_3T2026.xlsx"


def main() -> int:
    ok = download(URL, REL, worker="F", source="IMPI, IMPI en cifras (1993 - 3T 2026)",
                  table_id="Inv 3: Solicitudes de invenciones de mexicanos por entidad federativa",
                  data_year="1993-3T 2026",
                  notes=f"workbook linked from {PAGE} (page updated 2026-10-30); Google Sheets export of IMPI's file")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
