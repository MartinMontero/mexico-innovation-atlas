r"""SECIHTI lists of projects funded without a call ("proyectos sin mediar convocatoria"), as PDFs (owner ruling O7).

The owner ruled on 2026-12-08 that PDFs count as a source and must be ingested in full. These lists name each
project, its beneficiary institution and its state, without amounts; the amounts come from the F002/F003 tables
(pipeline.sources.owner_files, pipeline.builders.secihti_funding). The atlas uses them as a documented
cross-check of the tables (pipeline.builders.secihti_pdfs), not as a second funding figure.

The 2025 list (Proyectos_DGSNIC_2025.pdf) answered 404 on 2026-12-08; the failure is logged, not substituted.

Usage:  .venv\Scripts\python -m pipeline.sources.mx_secihti_pdfs
"""
from pipeline.sources.fetch import download

BASE = "https://secihti.mx/wp-content/uploads/"
PDFS = [
    ("tecnologias_e_innovacion/proy-sin-mediar-conv/2024/Proyectos_CRIP_2022-2024.pdf", "2022-2024"),
    ("convocatorias/proyectos_sin_mediar_convocatoria/2025/Proyectos_DGSNIC_2025.pdf", "2025"),
    ("tecnologias_e_innovacion/proy-sin-mediar-conv/2026/Proyectos_DGSNIC_2026.pdf", "2026"),
]


def main() -> int:
    ok = 0
    for path, year in PDFS:
        name = path.rsplit("/", 1)[1]
        if download(BASE + path, f"secihti/pdf/{name}", worker="G", data_year=year,
                    source="SECIHTI, proyectos apoyados sin mediar convocatoria (PDF)", table_id=name,
                    notes="project list without amounts; ingested by pipeline.builders.secihti_pdfs (ruling O7)"):
            ok += 1
    print(f"secihti pdfs: {ok}/{len(PDFS)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
