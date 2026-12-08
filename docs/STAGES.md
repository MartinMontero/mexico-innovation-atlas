# Chain stages and layers (Mexico build of 2026-12-07)

What each Track 1 stage measures, where every input comes from, and what is still waiting. Builders run in
`pipeline/builders/run_phase3.py` with no network access. Stage scores are mean peer percentiles
(`score_pipeline.py`): the peer sets are the scored metropolises (zonas metropolitanas and metrópolis
municipales of *Metrópolis de México 2020*) and the 32 states. Zonas conurbadas are shown but not ranked.

| Stage | Indicators | Source | Geography | State of the build |
| --- | --- | --- | --- | --- |
| Science | research works per 100k; top-10% cited share; SECIHTI project funding per person; SNII researchers per 100k | OpenAlex (distinct works 2021-2025); SECIHTI F002/F003; SNII register | metropolis, state (SNII: state) | works, per-100k and share built for metropolises and states; SNII members per 100k built by state (register gives no municipality); SECIHTI project funding per person built by state, annual mean 2021-2023 (F002/F003 open data, ruling O7; the tables give no municipality) |
| Patents & IP | invention applications per 100k | IMPI | state | built by state from IMPI en cifras (Inv 3, applications by Mexican applicants by the applicant's state, 2021-2025); IMPI publishes nothing by municipality |
| Startups | knowledge-intensive economic units per 1,000; business births | Censos Económicos 2024 (SCIAN 51, 54 and subsector 334); EDN | metropolis, state | economic units built; births (EDN) not fetched |
| Scale-up | VC per person; establishments with 101+ people per 10k, excluding SCIAN 61, 62 and 93 | DENUE (November 2026 edition) | metropolis, state | DENUE measure built; VC has no public series by place |
| International patents (lens, not scored) | PCT and EPO applications per 100k by inventor region | OECD REGPAT | state | built from the August 2026 edition (PCT 2019-2023, EPO 2018-2022); metros N/A (REGPAT's Mexican regions are states and non-metropolitan sub-state regions) |

The chain diagnosis is shown only when all four stages have a score. Until IMPI and SECIHTI funding are in, the `innovation_chain` layer stays hidden, with that reason in `layers.json`.

## Choices and substitutions

- **Economic units are establishments, not firms** (ruling F11, inherited). Censos Económicos 2024 counts
  economic units at their location. A chain with many branches counts many times. Labels say "economic
  units" or "establishments", never "companies".
- **Startups.** The Canadian atlas used business openings, which Statistics Canada publishes by CMA. Mexico's
  closest source is INEGI's *Estudio sobre Demografía de los Negocios* (EDN), which reports births and
  deaths of establishments. It is not fetched yet, so that indicator is N/A everywhere and the stage uses
  knowledge-intensive economic units alone. Establishment births are not startups. The label will say
  "births" when EDN is added.
- **Scale-up** uses establishments with 101 or more people in DENUE. That is a **size** measure, not growth,
  and the legend says so. Education (SCIAN 61), health and social assistance (62) and public administration
  (93) are left out, the same exclusion as the Canadian audit M7: schools, hospitals and government offices
  would otherwise dominate the count in state capitals. The Economic Census size strata cannot make that
  exclusion, because education and health are grouped as confidential in most metropolitan municipalities.
  DENUE is used instead, and the measure is built only when all 33 state files are present.
- **High-growth enterprises.** The Eurostat definition (10+ employees, more than 10% a year over three years)
  and the OECD definition (more than 20% a year) need a longitudinal enterprise register. Mexico has no
  open one, so no high-growth measure is shown.
- **Venture capital.** AMEXCAP and LAVCA publish national totals. No public series exists by state or
  metropolis, so the layer is hidden with that reason.
- **Science.** OpenAlex distinct works with at least one author affiliated with an institution located in
  the place, 2021-2025. Works are never summed across institutions (rulings F1, F2).
  - Government bodies that are a jurisdiction root, or that are located in a metropolis containing a state
    capital, are reported as government totals and not credited to a city or state. This covers national
    institutes based in capitals (ruling N1, inherited).
  - Multi-campus systems that OpenAlex records under one head office (for example Tecnológico de Monterrey)
    are credited to the head office's city. The caveat is on "How to read".
  - Per-100k values divide by the mean population of 2021-2025 (ruling N6): CONAPO's state projections, and for
    metropolises CONAPO's municipal projections (`pobproy_quinq1.csv`, owner download) summed over members. The
    municipal file sums exactly to the state projections, so both are one edition.
  - The top-10% cited share is shown only on 500 or more works (audit M2).
- **AI research (Atlas of AI).** The share of distinct works whose primary topic is in OpenAlex subfield 1702
  (Artificial Intelligence), using OpenAlex's own topic classifier, on 500 or more works. Not part of any
  score.
- **Digital access (Atlas of AI).** The share of inhabited private dwellings with internet, 2020 Census
  (ITER, `VPH_INTER / TVIVPARHAB`). This measures digital access, not AI adoption, and the label says so.
- **GDP.** INEGI publishes GDP by state only (PIBE, base 2018). States show GDP per person in constant 2018
  pesos, with CONAPO population of the same year (ruling F12). Metropolises show census gross value added
  (Censos Económicos 2024, reference year 2023) and value added per person employed. Both are observed, not
  imputed, so neither carries ≈.
- **Population.** Rates use CONAPO projections for the year of each numerator, for states and (summed over member
  municipalities) for metropolises: census economic units (reference year 2023) per 2023 population (F12),
  DENUE (November 2026) per 2026 population, 5-year flows per the 2021-2025 mean. The metro "population" figure
  shown is the 2020 Census count (ITER), with a 2025 projection beside it; every value says which year it uses.
- **Patents.** IMPI's statistics workbook (*IMPI en cifras*, sheet Inv 3) gives patent applications by Mexican
  applicants by the applicant's state. The Patents stage and the `patents_ip` lens use it by state (audit 4);
  metropolises are not computable, since IMPI publishes nothing by municipality. OECD REGPAT (August 2026)
  places Mexican inventors in OECD regions: states, and sub-state regions that are not metropolitan areas. The
  `intl_patents` lens shows PCT applications per 100k by state, a separate lens as in Canada; it does not fill
  the chain's Patents stage except for a state with no IMPI value (owner ruling O17; today none needs it).
- **Research chairs.** The Canadian layer counted Canada Research Chairs. The Mexican equivalent is the SNII
  register of researchers (SECIHTI), first semester 2026: members at every level (candidates, levels I-III,
  emeritus) by the state of their accrediting institution, per 100k 2026 population. The register gives no
  municipality, so metropolises are N/A; placing members in a metropolis would need a campus register
  (MISSING_WORK E12). Names in the file are never stored (`pipeline/builders/owner_inputs.py`).
- **Federal reach and technology funding (Track 2).** Canada used Proactive Disclosure grant agreements.
  Mexico has no geocoded register of federal innovation programme recipients, so Track 2 is "not computable"
  everywhere and both lenses are hidden.
- **STEM workforce.** Field of study is in the 2020 Census sample microdata, not in ITER. Not built.

## Display

Economy, business density, science, AI research, digital access and terrain display now. Every new layer
carries the caveat "independent re-audit pending": the build's tests check these layers, but the
fresh-context adjudication of SPEC §8 Phase 2 has not been run on them yet. Hidden layers are listed in the
lens menu, disabled, with their reason, and their figures read "Not available", never zero.
