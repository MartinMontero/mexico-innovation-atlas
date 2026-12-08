# Data issues

Every source failure is logged here (CLAUDE.md rule 4): what failed, where, and what the atlas does instead.
Nothing is ever substituted. Workers append entries automatically through `pipeline.sources.fetch.log_issue`.

## Open

- **2026-12-07 · A/B/C · datos.gob.mx file host (repodatos.atdt.gob.mx)**: every file request from the
  project's client is refused with HTTP 403 by the host's bot protection. The client sends its own descriptive
  User-Agent and is never disguised, so these files need a browser download by the owner, registered with
  `pipeline.sources.owner_files`. Affected:
  - SECIHTI SNII padrón (research_chairs_per_100k, research_chairs layer: blocked)
  - SECIHTI projects funded, F002/F003 (research_funding_per_capita: blocked)
  - SECIHTI P001 and S190 (context only)
  - CONAPO municipal population projections 2020-2040, `pobproy_quinq1` (metropolitan per-100k science and
    every metropolitan ratio that needs a 2021-2025 or 2024+ population: blocked or on 2020 Census population)
  - Metrópolis de México 2020 CSV/SHP (the crosswalk uses the official PDF instead, which is reachable)
  URL: `https://repodatos.atdt.gob.mx/`

- **2026-12-07 · D · IMPI**: no machine-readable table of patent applications by inventor state or municipality
  was found on impi.gob.mx or datos.gob.mx. patents_per_100k and the patents_ip layer stay blocked.
  URL: `https://www.gob.mx/impi`

- **2026-12-07 · D · OECD REGPAT**: the OECD server answers HTTP 403 to scripts for the .7z archives (as for the
  Canadian atlas). The owner can download them in a browser and register them with
  `pipeline.sources.oecd_files`; a Mexican region builder (TL2 states) is not written yet.
  URL: `https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/`

- **2026-12-07 · B · INEGI ENDUTIH 2024**: the open-data page lists the 2024 files as pending; household
  internet uses the 2020 Census (ITER) instead, stated on every value.
  URL: `https://www.inegi.org.mx/programas/endutih/2024/`

- **2026-12-07 · C · INEGI EDN (business births and deaths)**: not fetched yet; business_opening_rate stays
  blocked. Correction (re-check the same day): `/programas/edn/` answers HTTP 403 and is the wrong path; the
  programme is at `/programas/dn/` (HTTP 200), latest edition EDN 2019-2023. Its table links are drawn by the
  page's script and were not extracted yet (MISSING_WORK E2).
  URL: `https://www.inegi.org.mx/programas/dn/2023/#tabulados`

- **2026-12-07 · re-check · datos.gob.mx direct file links**: the catalog API
  (`https://www.datos.gob.mx/api/3/action/package_search`) answers 200 and lists the exact files (MISSING_WORK
  O3–O6, O9). Every file link, including `www.datos.gob.mx/dataset/.../download/...`, redirects to
  repodatos.atdt.gob.mx and gets HTTP 403 "Access Denied" with the project's own User-Agent. Still an owner
  download.

- **2026-12-07 · re-check · OECD REGPAT**: HTTP 403 with a bot-challenge page ("Just a moment..."). Still an owner
  download.

- **2026-12-07 · D · SECIHTI F002/F003**: no F002 or F003 dataset in the datos.gob.mx catalog (searches "F002",
  "F003"). SECIHTI publishes F003 project lists as PDFs on secihti.mx; whether they are an acceptable source is
  an owner ruling (MISSING_WORK O7).

- **2026-12-07 · B · CONAPO municipal projections**: the catalog's `proyecciones-de-poblacion` dataset lists
  `pobproy_quinq1.csv`, `pobproy_ggrupos.csv`, `pobproy_inddemo.csv` and national files; which file (if any)
  holds the municipal 1990-2040 series is not confirmed (MISSING_WORK O5, E11).
  URL: `https://www.datos.gob.mx/dataset/proyecciones-de-poblacion`

- **2026-12-07 · D · IMPI statistics page**: `IMPI en cifras` answers 200 but holds one PDF (an IP Key impact
  study), no table by state. Government indicator sheets cite an IMPI series of invention applications by state
  to the second quarter of 2021; its current file is not located (MISSING_WORK E3).
  URL: `https://www.gob.mx/impi/documentos/instituto-mexicano-de-la-propiedad-industrial-en-cifras-impi-en-cifras`

- **2026-12-07 · resolved · owner downloads via the owner's browser**: at the owner's request, Claude in Chrome
  downloaded in the owner's own Chrome the SNII register (first semester 2026), the 2025 S191 programme file,
  CONAPO `pobproy_quinq1.csv` and the five Metrópolis de México 2020 files from repodatos.atdt.gob.mx; each was
  registered with `pipeline.sources.owner_files --agent` (the manifest records how). No CAPTCHA was met. The
  project's own client was never disguised. The OECD REGPAT archives are the owner's 2026-12-06 browser download
  for the Canadian atlas (same August 2026 edition), registered with `pipeline.sources.oecd_files`.

- **2026-12-07 · B · CONAPO municipal projections, resolved**: `pobproy_quinq1.csv` is the municipal series
  (2,475 municipalities, 1990-2040, by sex and five-year age group). For every state and year 2015-2030 its
  municipalities sum exactly to the state projections in `ConDem50a19_ProyPob20a70.zip` (checked on every build by
  `pipeline.builders.owner_inputs`), so both are one edition. Every member municipality of the 92 metros is in it.

- **2026-12-07 · SNII 2025 programme file**: `base_snii-s191_2025.csv` leaves `entidad_federativa_inst_adscrip`
  as "Sin Informacion" for 40,730 of 44,835 rows, so it is a weak cross-check of the register by state (counts in
  `data/processed/inputs/owner_inputs_audit.json`). The register (`s191_snii_01s_2026.csv`) lists 2,676 of 47,999
  members as "Sin Institucion"; they are counted, not placed.

- **2026-12-08 · SEDATU PDF printing defects (audit m12)**: in *Metrópolis de México 2020* the Ensenada B table is
  printed under the heading "Cuadro B.02.1.01" (Tijuana's id), and the A tables of 28.2.03, 28.2.04 and 28.2.05
  carry a stray "26043 Nogales" row. `pipeline.builders.metro_crosswalk` handles both (the independent audit matched
  all 92 memberships, and the publication's own CSVs are now registered for checks).

- **2026-12-08 · Municipalities created after 2020 (audit 2, m4), resolved**: MG 2024 has nine municipalities that the 2020
  census and *Metrópolis de México 2020* do not. `pipeline.builders.mx_boundaries` takes each one's parent from the
  ITER 2020 localities inside its 2024 polygon (`data/processed/metro/successors.json`). 02007 San Felipe (97% from
  Mexicali), 24059 Villa de Pozos and 25019 Eldorado join their parent's metro for every figure after 2020; 25020
  Juan José Ríos (77% Guasave) and five others stay outside any metro. Ensenada (582 people in 2020) and Los Mochis
  (6,332) lost territory to a successor outside them; their records say so. CONAPO lists 02007 and the four Guerrero
  and Campeche successors separately; it still counts 24059, 25019 and 25020 in their parents. Audit 3 re-derived it.

- **2026-12-08 · Atitalaquia (13.3.03) has no national hex** (audit 3 m4): no 10 km hex centre falls in its two
  municipalities; it shows in the Centre 5 km inset. Resolved the same day (MISSING_WORK E17): it now takes the
  nearest hex outside every metro, hex (-22, 103) in 13005, 4.76 km away, listed in the grid meta and marked
  "nearest hex" in the tooltip.

## Notes on sources that work

- INEGI returns HTTP 200 with an HTML page for files that do not exist ("soft 404"). Every INEGI download is
  checked for the ZIP signature and discarded otherwise (`pipeline.sources.fetch.is_zip`).
- The Metrópolis de México 2020 PDF is encrypted with owner permissions only (no password); pypdf needs the
  `cryptography` package to read it.
- The Nogales (26.2.04) annex table was first read as an image; the audit found its text layer is extractable (it
  prints the Nogales row twice). Its single member is read from its section's map page. The research pack's "seven interstate metropolises" is wrong: the publication says eight, and the
  crosswalk finds eight.

- **2026-12-08T19:08:04+00:00 · G · SECIHTI, proyectos apoyados sin mediar convocatoria (PDF)**: download failed after retries (HTTP 404 Not Found)  
  URL: `https://secihti.mx/wp-content/uploads/convocatorias/proyectos_sin_mediar_convocatoria/2025/Proyectos_DGSNIC_2025.pdf`

- **2026-12-08 · O7 · SECIHTI F002/F003 tables downloaded**: the owner's Chrome (Claude in Chrome, at the owner's
  request) downloaded the 2021-2024 project tables and three 2025 result tables from repodatos.atdt.gob.mx;
  registered with `owner_files --agent`. Findings, none substituted:
  * **2024 repeats 2023.** In `base_pp-f002-f003_2024.csv`, 942 projects (82.3% of the 2024 amount paid) repeat
    their 2023 row exactly: same project, same stage, same amount (for example project C-274/2023, BUAP,
    16,478,582.34 both years). Earlier years overlap by 0%. The atlas uses 2021-2023 and leaves 2024 out until
    SECIHTI confirms what the 2024 column holds.
  * **State meaning changes.** 2021-2022 give the state where the project is carried out; 2023-2024 the
    beneficiary's state.
  * **Rows with several states** (about 22% of the 2021 and 2022 amounts) and "Sin Datos", blank, "No aplica" or
    abroad rows (about 5% in 2023) are left out, not split.
  * **PDF lists vs tables.** Of the 9 projects in SECIHTI's PDF *Proyectos_CRIP_2022-2024*, only C-10/2022 and
    C-274/2023 appear in the tables; 322504, 322506, 322507, 322508, 322510, 322517 and FOP18-2024-1 do not.
  * **F003 is now F027** (PDF *Proyectos_DGSNIC_2026*); no 2025 or 2026 table of amounts by project is published.
  URL: `https://www.datos.gob.mx/dataset/programas_presupuestarios_conahcyt`

- **2026-12-08 · G · SECIHTI PDF 2025**: `Proyectos_DGSNIC_2025.pdf` answers 404 (it was reachable before).
  URL: `https://secihti.mx/wp-content/uploads/convocatorias/proyectos_sin_mediar_convocatoria/2025/Proyectos_DGSNIC_2025.pdf`

- **2026-12-08 · E12 · RENIECYT 2023 and SEP CNCT 2026**: `10-reniecyt-2023.csv` lists only the 743 registrations
  made in 2023 (state, no municipality; it includes private persons' names) and cannot place researchers by
  metropolis. `IMPI_2026.csv` is IMPI's open-data publishing plan, not data. The SEP work-centre catalogue
  `cnct2026.csv` (198 MB) is registered for the campus register.

- **2026-12-08 · D · OpenAlex drift**: the refreshed works counts differ from the 2026-12-07 run for some
  institutions (for example Universidad de León: 227 distinct works 2021-2025 through the works filter, against
  2,734 in OpenAlex's institution summary). The atlas keeps the works-filter counts, which are its method;
  OpenAlex's institution summaries count differently and are not used.

## 2026-12-08 — OpenAlex geocodes and run-to-run instability (audit 4 M1, M2)

- **Wrong state in OpenAlex/ROR geocodes.** CENAM (`I4387153439`, ROR 05v1qt749): city "El Marqués", coordinates 16.79, -99.82 (Guerrero). COVEICYDET (`I4405259205`, ROR 01x80kz37): coordinates in Cuauhtémoc, Chihuahua. Corrected in `pipeline/reference/geo_corrections.json` (El Marqués 22011, Querétaro; Xalapa 30087 per INEGI DENUE 8450464) and added to the government register. Official sites checked: https://www.gob.mx/cenam has no address; https://www.cenam.mx/ refused the connection; https://www.coveicydet.gob.mx/ answered HTTP 500. The build now lists every institution whose `geo.region` or city names another state than its coordinates (`geocode_disagreements_for_review`, 34 records) for review.
- **Counts that break OpenAlex's own bounds or moved >25% in a day** (León 3,992 → 2,315; Los Mochis 1,050 → 601; Reynosa 249 → 103 and others) carry a value note. Both earlier runs are kept in `data/raw/openalex/history/` with manifest entries. Re-fetch after OpenAlex's next snapshot; report the León case to OpenAlex (not done: needs the owner's account).
