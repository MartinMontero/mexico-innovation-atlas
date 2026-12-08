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
  blocked.
  URL: `https://www.inegi.org.mx/programas/edn/`

## Notes on sources that work

- INEGI returns HTTP 200 with an HTML page for files that do not exist ("soft 404"). Every INEGI download is
  checked for the ZIP signature and discarded otherwise (`pipeline.sources.fetch.is_zip`).
- The Metrópolis de México 2020 PDF is encrypted with owner permissions only (no password); pypdf needs the
  `cryptography` package to read it.
- The Nogales (26.2.04) annex table in that PDF is an image; its single member is read from its section's map
  page. The research pack's "seven interstate metropolises" is wrong: the publication says eight, and the
  crosswalk finds eight.
