# Data requests for human experts

As of 2026-12-08. Each item below is data that exists, but that the atlas cannot reach. It is held inside an
institution, sits behind a sign-in or a request process, or was never published in a usable form. Every item says
what to ask for, who holds it, why Claude cannot get it, and what it unblocks.

Rules for anything received (CLAUDE.md):

- It must come from the institution that produces it, or from a public file it publishes. Copies passed on by third
  parties, press figures and slides do not count.
- It is registered in `data/raw/` with its source, date and SHA-256, like every other file.
- Personal data (names, CURP, emails) is not needed in any item. If a file includes it, the atlas stores counts
  only.
- Ask for a machine-readable file (CSV or XLSX) and its licence. Open data under the Mexican open-data terms or
  CC BY 4.0 can be published.

## A. Requests to experts and institutions

| # | What to ask for | Who holds it | Why Claude cannot get it | Unblocks |
|---|---|---|---|---|
| H1 | **SNII campus list.** For each *institución* + *dependencia de acreditación* + state in the SNII register (1st semester 2026), the **municipality** (or campus address) where the members work. 453 rows cover 80% of the 47,999 members; 1,045 rows cover 95%. Best: SECIHTI's register with a municipality column (counts only, no names). Second best: each large university's official list of its dependencias and campus cities (UNAM, UdeG, UANL, UAM, IPN, BUAP, UV, UABC, UAEMex, Tec de Monterrey, TecNM, CINVESTAV, then the rest). | SECIHTI, Dirección del SNII; each university's planning office | The published register gives the state only. Matching dependencia names to SEP's school catalogue by name is unreliable. A metro figure needs every member in the metro's states placed, or it undercounts. | SNII researchers per 100k **by metropolis** (E12); owner ruling O12 |
| H2 | **Campus crosswalk for research output.** For multi-campus institutions that OpenAlex records under one head office (Tecnológico de Monterrey, TecNM, UNAM, IPN, UdeG), the campus or city of each author affiliation, or official counts of publications 2021-2025 by campus. | The universities' libraries or research offices; OpenAlex support for affiliation fixes | OpenAlex has no campus-level records for these systems, so their works are credited to the head office's city (disclosed). | Science works per 100k by metropolis without head-office crediting (O12) |
| H3 | **What the 2024 F002/F003 table's paid column means.** In `base_pp-f002-f003_2024.csv`, 942 projects (82.3% of the money) repeat their 2023 row exactly: same project, same stage, same amount. Ask: is `mont_minis_etapa` money paid in fiscal year 2024, or the stage's total carried over? If it was carried over, ask for the corrected 2024 file. | SECIHTI, open-data or transparency unit (Unidad de Transparencia) | Only SECIHTI can say what the column holds. The atlas leaves 2024 out until then. | Funding per person 2021-**2024** |
| H4 | **Amounts by state for multi-state projects, 2021-2022.** Rows whose state cell lists several states hold about MXN 404 million (21% of the 2021 amount, 20% of 2022). Ask for the amount (or share) per state per project. | SECIHTI | The table gives one total per project. Splitting it equally would be a guess, which the atlas does not make. | More complete funding by state |
| H5 | **2025 and 2026 project amounts (programme F027, formerly F003, and F002).** The same table as 2021-2024 (project, beneficiary, state, amount paid in the fiscal year), plus the municipality if possible. | SECIHTI | Not published. The 2025 result files list projects without amounts, and the 2025 PDF answers 404. | Funding up to 2026; funding by metropolis if a municipality is given |
| H6 | **Projects in SECIHTI's PDF but not in the tables.** Ask for the amounts paid, by year, to projects 322504, 322506, 322507, 322508, 322510, 322517 (2022) and FOP18-2024-1 (2024), all listed in *Proyectos_CRIP_2022-2024.pdf*. Also ask SECIHTI to restore the 2025 PDF *Proyectos_DGSNIC_2025.pdf*. | SECIHTI, Coordinación de Repositorios, Investigación y Prospectiva / DGSNIC | They are not in the open tables. | Completeness check of funding |
| H7 | **IMPI patent applications by municipality** (of the inventor or the applicant), 2021-2025, as counts. Also by inventor's state, if IMPI has it, because today's table places by the applicant's state. | IMPI, Dirección Divisional de Patentes / planning (a transparency request also works) | IMPI publishes by state only (Inv 3). | Patents per 100k **by metropolis**; the chain's Patents stage for metros |
| H8 | **Venture capital invested by state** (or by company headquarters state), yearly, with the number of deals. | AMEXCAP (members' data), LAVCA, Secretaría de Economía | Public reports give national totals only; deal-level data is behind memberships or paid databases. | `venture_capital` layer (`vc_per_capita`) |
| H9 | **Recipients of federal innovation programmes with location** (state and municipality, amount, year): SECIHTI programmes other than F002/F003, Secretaría de Economía, NAFIN/Bancomext innovation credit. | Each programme's operating unit; Plataforma Nacional de Transparencia | No geocoded register is published. | `federal_reach` and `tech_funding` layers (Track 2) |
| H10 | **Business births and deaths by state** from INEGI's *Demografía de los Negocios* (EDN 2019-2023), or a tabulation from INEGI's microdata laboratory. | INEGI (Laboratorio de Microdatos, or a special tabulation request) | EDN publishes national tables only. | `business_opening_rate` |
| H11 | **Official list of innovation clusters and AI or high-performance computing sites**, with verified addresses (for example from Secretaría de Economía, state economic development agencies, SECIHTI's Laboratorios Nacionales). | Secretaría de Economía; state agencies; SECIHTI | No official national list exists in open data. | `cluster_beacons`, `ai_compute` |

## B. Things only the owner can do (not for outside experts)

| # | What | Where |
|---|---|---|
| P1 | Put the Cesium token in `web/.env.local` (never in chat), then deploy | MISSING_WORK O1 |
| P2 | Turnstile widget, GitHub token and Worker secrets for the suggestion form | [SUGGESTIONS.md](SUGGESTIONS.md) |
| P3 | Say yes to a private R2 bucket for `data/raw/` | MISSING_WORK O10 |
| P4 | Optional: a professional's review of Ask answers, following [GUIA_REVISION_ASK.md](GUIA_REVISION_ASK.md) | MISSING_WORK O16 |

## C. Missing, but reachable without experts (engineering, not a request)

| What | Why it is not done yet |
|---|---|
| STEM workforce from the 2020 Census sample microdata (field of study) | Public INEGI microdata; a large build not yet started |
| Earlier SNII semesters and S191 2019-2024 files | Browser downloads from datos.gob.mx, done the same way as the others; not needed by any figure today |
| Retry of the 2025 SECIHTI PDF | Answers 404 today; retried on each source run |

## Short request text (Spanish), to adapt

> Estimado/a: desarrollamos el *Atlas de la Innovación en México*, un atlas abierto que publica indicadores por
> estado y zona metropolitana, cada uno con su fuente primaria. Le solicitamos, de ser posible en CSV o Excel y
> sin datos personales: [describir el dato del cuadro, con años y campos]. Lo usaremos solo como cifras
> agregadas, citando a su institución como fuente, con la fecha de entrega y la licencia que nos indique.
> Agradecemos también nos confirme si el archivo puede publicarse como dato abierto.
