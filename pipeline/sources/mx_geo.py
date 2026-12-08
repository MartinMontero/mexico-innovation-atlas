"""Worker A (Mexico): boundaries, metropolitan delineation and land cover.

* INEGI Marco Geoestadístico 2024 (December 2024 release). The official archive is 3.3 GB of per-state
  ZIPs plus one national member, ``mg_2024_integrado.zip``; only that member is read (range requests).
  It holds the state (00ent) and municipality (00mun) layers in INEGI's Lambert conformal projection.
* SEDATU / CONAPO / INEGI, *Metrópolis de México 2020* (single-volume PDF, 2024 edition). Its tables list
  every member municipality with its INEGI key; ``pipeline.builders.metro_crosswalk`` parses them.
  The CSV/SHP copies on datos.gob.mx are served from repodatos.atdt.gob.mx, which answers HTTP 403 to
  scripted clients (logged in data/ISSUES.md); the owner can register them with ``owner_files``.
* CEC North American Land Change Monitoring System, land cover 2020 v2, Mexico, 30 m GeoTIFF plus its
  external overview (.ovr). Same 19-class legend as NRCan 2020 used by the Canadian atlas.

Usage:  .venv\\Scripts\\python -m pipeline.sources.mx_geo [--skip-landcover]
"""
import sys

from pipeline.sources.fetch import download, download_zip_member, log_issue, remote_zip_index

WORKER = "A"

MG_URL = ("https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/"
          "geografia/marcogeo/794551132173_s.zip")
MG_MEMBER = "mg_2024_integrado.zip"

METRO_PDF = "https://www.gob.mx/cms/uploads/sedatu/MM2020_06022024.pdf"

NALCMS_URL = ("https://www.cec.org/files/atlas_layers/1_terrestrial_ecosystems/1_01_0_land_cover_2020_30m/"
              "mex_land_cover_2020v2_30m_tif.zip")
NALCMS_DIR = "mex_land_cover_2020v2_30m_tif/MEX_NALCMS_landcover_2020v2_30m/"
NALCMS_MEMBERS = ["data/MEX_NALCMS_landcover_2020v2_30m.tif", "data/MEX_NALCMS_landcover_2020v2_30m.tif.ovr",
                  "data/MEX_NALCMS_landcover_2020v2_30m.tif.aux.xml",
                  "data/MEX_NALCMS_landcover_2020v2_30m.tif.vat.dbf", "NALCMS_Class_Definitions_en.doc"]


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    ok = True
    ok &= bool(download_zip_member(
        MG_URL, MG_MEMBER, "inegi/mg2024/" + MG_MEMBER, worker=WORKER,
        source="INEGI, Marco Geoestadístico 2024 (integrado)", table_id="MG 2024 (794551132173)",
        data_year="2024", notes="Member of the official per-state archive; states 00ent and municipalities 00mun"))
    ok &= bool(download(
        METRO_PDF, "sedatu/MM2020_06022024.pdf", worker=WORKER,
        source="SEDATU, CONAPO, INEGI: Metrópolis de México 2020", table_id="MM2020", data_year="2020",
        notes="Municipal composition of the 92 metropolises (48 ZM, 22 MM, 22 ZC)"))
    if "--skip-landcover" not in argv:
        try:
            idx = remote_zip_index(NALCMS_URL)
        except Exception as exc:
            log_issue(WORKER, "CEC NALCMS 2020 Mexico", NALCMS_URL, f"index failed ({exc})")
            return 1
        for m in NALCMS_MEMBERS:
            ok &= bool(download_zip_member(
                NALCMS_URL, NALCMS_DIR + m, "cec/nalcms2020/" + m.split("/")[-1], worker=WORKER,
                source="CEC NALCMS Land Cover 2020 v2, Mexico, 30 m", table_id="NALCMS 2020 v2",
                data_year="2020", index=idx))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
