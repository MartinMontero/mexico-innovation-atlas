# Missing work, unreachable sources and owner requests

The complete open list for the Mexico Innovation Atlas (Atlas de la Innovación en México), as of 2026-12-07.
Nothing is left off this list: every source that failed, every layer that is switched off, every record or file the
build leaves out, every check not yet run and everything the owner must provide is here, with direct links.
Nothing blocked was ever replaced with substitute or estimated numbers.

Background: [data/ISSUES.md](../data/ISSUES.md) (failure log), [FOLLOW_UP_SOURCES.md](FOLLOW_UP_SOURCES.md),
[SPEC.md](SPEC.md) §5.8 (display gating). Hand-off prompt for other models: [HANDOFF.md](HANDOFF.md).

Who acts: **Owner** = a person must do it (sign-in, browser download, decision). **Engineer** = any coding agent
or developer, from this repository. **Retry** = try again later.

---

## 0. Current state

| Item | State |
|---|---|
| Repository | https://github.com/MartinMontero/mexico-innovation-atlas, branch `main` |
| Live site (Cloudflare Worker `mexico-innovation-atlas`) | https://mexico-innovation-atlas.these3remain.workers.dev |
| 4X view | https://mexico-innovation-atlas.these3remain.workers.dev/godot/ |
| Ask API | `POST /api/ask`, switched on (`ASK_ENABLED=true` at deploy) |
| Cloudflare resources (own, not shared with the Canadian atlas) | Vectorize `atlas-mx-ask` (1024, cosine); D1 `atlas-mx-ask` `bf3df9a9-5032-4a96-b528-9caeee8b6906`; KV `atlas-mx-ask` `6db69b88edd3475b97bfffbc753864bd`; rate limiter 6/60 s |
| Ask index | 3,838 corpus entries (rebuilt after this report changed); Vectorize applies updates in the background |
| Gates | pytest 96 passed; vitest 598 passed; web build clean; Godot checks 106 passed |
| Phase | `docs/PHASE.txt` = 4. **Phase 2 (independent audit) and Phase 5 (browser audit) have not run.** |

---

## 1. What I need from the owner (itemized)

| # | Need | Direct link | What to do | Unblocks |
|---|---|---|---|---|
| O1 | **Cesium ion token** for the 3D globe | https://ion.cesium.com/tokens | Create a read-only token restricted to `https://mexico-innovation-atlas.these3remain.workers.dev`. Put it in git-ignored `web/.env.local` as in [CESIUM.md](CESIUM.md); then redeploy. The Canadian token cannot be reused: it is restricted to the Canadian site's URL. | The "3D globe" view; today it says it is not configured |
| O2 | **Feedback target** (C10) | — | Give a mailto address or form URL for `FEEDBACK_URL` in `web/src/config.ts`. | "Send a suggestion" on How to read |
| O3 | **SNII register** (SECIHTI S191), latest semester | https://repodatos.atdt.gob.mx/api_update/secretaria_ciencia_tecnologia/sistema_nacional_investigadoras_investigadores_snii_s191/s191_snii_01s_2026.csv<br>Dataset page: https://www.datos.gob.mx/dataset/sistema_nacional_investigadoras_investigadores_snii_s191 | Download in a browser; register with `.venv\Scripts\python -m pipeline.sources.owner_files <file>`. Earlier semesters on the same page: `s191_snii_2s_2025.csv`, `s191_snii_1s_2025.csv`. | `research_chairs` lens; SNII indicator in Science |
| O4 | **SNII annual beneficiaries 2025** (S191 programme file) | https://repodatos.atdt.gob.mx/api_update/secretaria_ciencia_tecnologia/programas_presupuestarios/base_snii-s191_2025.csv<br>Dataset page: https://www.datos.gob.mx/dataset/programas_presupuestarios | Same as O3 (cross-check of O3; 2019–2024 files are on https://www.datos.gob.mx/dataset/programas_presupuestarios_conahcyt). | Audit of O3 |
| O5 | **CONAPO population projections** (`pobproy_quinq1.csv`) | https://www.datos.gob.mx/dataset/f2b9b220-3ef7-4e3a-bde6-87e1dac78c6a/resource/3c3092be-583e-4490-8c23-67ef9a64b198/download/pobproy_quinq1.csv (redirects to repodatos)<br>Dataset page: https://www.datos.gob.mx/dataset/proyecciones-de-poblacion | Download and register. **Open question:** the catalog search did not show which file holds CONAPO's municipal series ("Reconstrucción y proyecciones de la población de los municipios de México 1990-2040"); if `pobproy_quinq1` is not municipal, the municipal file still has to be located. | Metro per-100k science; 2021–2025 and 2024+ metro populations |
| O6 | **Metrópolis de México 2020** open files (CSV + SHP) | Dataset page: https://www.datos.gob.mx/dataset/metropolis_mexico_2020<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/6f57ab97-d1df-4768-beb8-c929c2449923/download/municipios_poblacion.csv<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/e7284215-f596-4025-9b5d-67c12eb84a4f/download/municipios_tipologia.csv<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/a345dcac-4e9c-461f-a8cf-1abb2e4d6567/download/metropolis_poblacion.csv<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/622497d1-7a92-43e1-8279-e8c286889509/download/metropolis_caracteristicas.csv<br>https://repodatos.atdt.gob.mx/CONAPO/metropolis_mexico/metropolis_2020.zip | Download and register. The crosswalk is parsed from the official PDF today; these files let an auditor check it independently. | Phase 2 check of the 92-metro crosswalk |
| O7 | **SECIHTI project funding (F002, F003)** | No F002/F003 dataset found in the datos.gob.mx catalog (searched 2026-12-07). SECIHTI publishes F003 project lists as PDFs: https://secihti.mx/wp-content/uploads/tecnologias_e_innovacion/proy-sin-mediar-conv/2024/Proyectos_CRIP_2022-2024.pdf, https://secihti.mx/wp-content/uploads/convocatorias/proyectos_sin_mediar_convocatoria/2025/Proyectos_DGSNIC_2025.pdf, https://secihti.mx/wp-content/uploads/tecnologias_e_innovacion/proy-sin-mediar-conv/2026/Proyectos_DGSNIC_2026.pdf | **Decide** whether these PDF lists are an acceptable source (they need institution → place matching, and their amounts and coverage must be checked), or name the dataset you meant. | `research_funding_per_capita`; part of the chain's Science stage |
| O8 | **OECD REGPAT archives** (.7z) | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/ | The server answers scripts with HTTP 403 and a "Just a moment…" bot challenge (re-checked 2026-12-07). Download in a browser; register with `pipeline.sources.oecd_files`. | `intl_patents` by state (after E4) |
| O9 | **SECIHTI context files** (optional) | https://www.datos.gob.mx/dataset/personas_beneficiarias_becas_s190 · https://www.datos.gob.mx/dataset/investigadoras_investigadores_mexico_iixm | Download only if you want scholarships (S190) or IIxM researchers as context; nothing displays them today. | Context only |
| O10 | **Ruling: what may stay out of git** (see §5) | — | Today `data/raw/` (1.54 GB), the large processed caches, secrets and build output are not in the repository, as CLAUDE.md requires. Confirm, or say what you want stored and where (for example Git LFS or an R2 bucket for `data/raw/`). | Reproducible clone |
| O11 | **Ruling: government science rule** | — | National institutes based in state capitals (in Cuernavaca, Hermosillo, Ciudad de México and others) are reported as government totals, not credited to the city: 67 records, 57,354 own works. Confirm or change. | Science counts |
| O12 | **Ruling: multi-campus systems** | — | Tecnológico de Monterrey, TecNM and UNAM campuses recorded under one OpenAlex institution are credited to the head office's city. Confirm the disclosure, or ask for a campus-level crosswalk. | Science counts |
| O13 | **Ruling: Ask policy documents** | Candidates: [CHAT.md](CHAT.md#policy-documents) | Approve or reject each. The approved list in `pipeline/sources/policy_docs.py` is empty, so Ask answers from atlas data and method pages only. | Policy answers in Ask |
| O14 | **Ruling: Ask stays on before its evaluation?** | — | Ask was switched on at the first deploy for parity with the Canadian site. Its 40-question evaluation (E6) has not run. Every answer passes the number/place/vintage checker or shows sources only. Say whether to keep it on or redeploy with `ASK_ENABLED=false` until E6 passes. | Release gate in [CHAT.md](CHAT.md) |
| O15 | **Wrangler login refresh** (optional) | — | `npx wrangler login` warns that the token lacks `k2.read`, `k2.write` and `billing:write`. None is used by this project; deploys work. | — |

---

## 2. Engineering work still open

| # | Item | Direct link | Next step | Done when |
|---|---|---|---|---|
| E1 | **Independent audit (Phase 2).** Every displayed layer says "independent re-audit pending". | — | A reviewer who did not write the builders re-derives the 16 canary metros and 10 hand-picked metros from `data/raw/`, writes `qa/VERIFICATION_REPORT.md`, adds an `"audit"` key per passing layer. | 0 critical findings |
| E2 | **Business births (EDN).** The docs pointed to `/programas/edn/`, which answers 403; the programme is at `/programas/dn/`. Latest edition: EDN 2019-2023 (May 2019 vs May 2023), with "Indicadores demográficos" tables. | https://www.inegi.org.mx/programas/dn/2023/#tabulados | The table links are drawn by the page's script; find the file addresses, check the geography (state or national), fetch in `mx_economy.py`, build `business_opening_rate` labelled "births". | Startups stage has two indicators, or the geography gap is recorded |
| E3 | **IMPI patents by state.** The "IMPI en cifras" page today holds one PDF (an IP Key impact study). Government indicator sheets cite an IMPI series "Solicitudes de invenciones de mexicanos por entidad federativa, 1993–2T 2021", so a state series existed. | https://www.gob.mx/impi/documentos/instituto-mexicano-de-la-propiedad-industrial-en-cifras-impi-en-cifras | Locate the current file (IMPI statistics, SIGA, a transparency request). Use it only from IMPI itself, never from press or secondary sites; state its address basis and its last period. | `patents_ip` displays, or the absence is confirmed with IMPI |
| E4 | **REGPAT region builder for Mexico.** | — | After O8: port the Canadian `regpat.py` to Mexican TL2 regions (states). Metros stay N/A unless REGPAT has a finer key. | `intl_patents` by state |
| E5 | **ENDUTIH 2024.** The programme page answers 200; on 2026-12-07 its open data were listed as pending. | https://www.inegi.org.mx/programas/endutih/2024/ | Retry; it gives state estimates only, so it adds a state series and does not replace the census values. | State series added or still pending |
| E6 | **Ask evaluation** (40 questions, 20 Spanish, 20 English). | [web/worker/eval/README.md](../web/worker/eval/README.md) | Run once (it spends the account's daily Workers AI allowance), read every answer against its cited source, set `MIN_SCORE` for this corpus (0.45 is the Canadian value). Save results under `qa/`. Two live spot checks on 2026-12-07 (Nuevo León GDP per person; Monterrey distinct works) returned the bundle's exact values with citations; that is not the evaluation. | Results in `qa/`; O14 answered |
| E7 | **Vectorize catch-up check.** | — | `npx wrangler vectorize info atlas-mx-ask` should report 3,838 vectors. | vectorCount = 3,838 |
| E8 | **Browser audit (Phase 5).** The live 4X view was not checked by eye: the test browser pane received no animation frames, so Godot could not advance past loading. Its engine started and fetched its first data file from the live site. The same build rendered fully on the local preview. | https://mexico-innovation-atlas.these3remain.workers.dev/godot/ | Port the Canadian Playwright checks to the Mexican presets, lenses and ids; run them against the live site; save screenshots in `qa/screenshots/`. | 0 console errors, 0 JSON 404s, 4X view renders |
| E9 | **Godot Web export** after any change in `godot/`. | — | Export, then `godot/tests/run_checks.gd`. | `web/public/godot/` matches `godot/` |
| E10 | **Workers AI data retention** for the Ask models. | https://developers.cloudflare.com/workers-ai/platform/privacy/ | Confirmed for the Canadian atlas on 2026-12-06; re-check before public announcement. | Confirmed for this account |
| E11 | **Locate CONAPO's municipal projections file** (see O5). | https://www.datos.gob.mx/dataset/proyecciones-de-poblacion | Check the dataset's file list and CONAPO's site for the municipal 1990-2040 series. | Exact file named for the owner |

---

## 3. Sources and pages that could not be reached (re-checked 2026-12-07)

The project's client sends its own descriptive User-Agent and is never disguised (CLAUDE.md rule 4).

| Source | Direct link tried | What came back | State |
|---|---|---|---|
| datos.gob.mx file host | https://repodatos.atdt.gob.mx/ (every file in O3–O6, O9; `www.datos.gob.mx/.../download/...` links redirect here) | HTTP 403 "Access Denied" | **Owner download** |
| OECD REGPAT | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/ | HTTP 403, bot challenge page | **Owner download** |
| INEGI EDN (wrong path in earlier docs) | https://www.inegi.org.mx/programas/edn/ | HTTP 403 | Use https://www.inegi.org.mx/programas/dn/ (200) |
| INEGI EDN tables | https://www.inegi.org.mx/programas/dn/2023/#tabulados | Page 200; file links are built by script and were not extracted | **Engineer (E2)** |
| IMPI statistics | https://www.gob.mx/impi/documentos/instituto-mexicano-de-la-propiedad-industrial-en-cifras-impi-en-cifras | Page 200; no table by state on it | **Engineer (E3)** |
| INEGI ENDUTIH 2024 | https://www.inegi.org.mx/programas/endutih/2024/ | Page 200; open data listed as pending | **Retry (E5)** |
| SECIHTI F002/F003 open data | https://www.datos.gob.mx/api/3/action/package_search?q=F003 | No such dataset in the catalog | **Owner ruling (O7)** |

### Data that does not exist at the needed geography (not access failures)

| Gap | Effect |
|---|---|
| GDP below the state (INEGI PIBE is by state only) | Metros show census gross value added instead, never mixed with GDP |
| Venture capital by state or city (AMEXCAP and LAVCA publish national totals) | `venture_capital` lens off; `vc_per_capita` N/A |
| Federal innovation programme recipients with locations | Track 2, `federal_reach` and `tech_funding` off |
| High-growth enterprises (no open longitudinal register) | Not shown |
| Innovation clusters, AI compute sites (no official list with verified locations) | `cluster_beacons`, `ai_compute` off |
| STEM workforce (field of study only in census sample microdata) | `stem_workforce` off |
| Patent ownership by inventor region | IP leakage warning "not assessable" |

---

## 4. Features present but switched off, and why

Every feature of the Canadian atlas exists. These layers are listed in the app, disabled, with their reason.

| Layer | Reason | Unblocked by |
|---|---|---|
| `innovation_chain` (Track 1) | Patents stage has no source; every metro and state is "not computable" | E3 or O8+E4, plus O3, O7 |
| Track 2 (deep tech and federal reach) | No geocoded federal recipients | — (source does not exist) |
| `patents_ip` | IMPI table by place not found | E3 |
| `intl_patents` | REGPAT not downloaded; builder not written | O8, E4 |
| `research_chairs` | SNII register not downloaded | O3 |
| `federal_reach`, `tech_funding` | No geocoded register | — |
| `stem_workforce` | Microdata only | — |
| `venture_capital` | No public series by place | — |
| `cluster_beacons`, `ai_compute` | No official list | — |
| 3D globe terrain | No Cesium token | O1 |
| Feedback link | No target | O2 |
| Ask policy answers | No approved document | O13 |

---

## 5. Everything the build or the repository leaves out

### 5.1 Records and areas left out of figures (each disclosed in the app)

| What | How many | Rule | Where stated |
|---|---|---|---|
| Government research bodies (jurisdiction roots, national institutes in capitals) | 67 OpenAlex records, 57,354 own works | Reported as government totals, not credited to a place (N1) | How to read; Science context |
| Institutions located only to a state or country centroid | 15 records | Never placed (M3) | How to read |
| Coastal hexes with no land-cover sample | 30 of 22,697 (0.13%) | Shown as "no data", never a guessed class | Terrain caveat |
| Establishments in education (SCIAN 61), health (62), public administration (93) | all in those sectors | Left out of the 101+ people measure (M7) | Measure note |
| Zonas conurbadas | 22 metros | Shown, not ranked | Rankings, How to read |
| Top-10% and AI shares on fewer than 500 works | every place under 500 works | N/A (M2) | Value notes |
| Metro per-100k science | all 70 ranked metros | N/A until O5 (no 2021–2025 metro population) | Value notes |

### 5.2 Files not in the GitHub repository

None of these is hidden: each is listed here with its size and how to recreate it. CLAUDE.md forbids committing
`data/raw/`, `.claude/state/` and secrets; the owner may rule otherwise for the data (O10), never for secrets.

| Path | Size | Why not in git | How to recreate |
|---|---|---|---|
| `data/raw/` | 84 files, 1,538,808,747 bytes; two files over GitHub's 100 MB limit (`mg_2024_integrado.zip` 272 MB, NALCMS `.tif` 253 MB) | CLAUDE.md git rule; GitHub file limit | Run the `pipeline.sources.*` workers and register the owner downloads. Every file, its hash and its direct link are in `data/manifest.json` (committed) and in §6 below |
| `data/processed/boundaries/` | 19 MB | Derived from `data/raw/` | `run_phase3` |
| `data/processed/hex/` | 3.6 MB | Full-precision grids; compact copies are committed in `web/public/data/` | `run_phase3` |
| `data/processed/regpat/` | not created yet | REGPAT extract cache (git-ignored) | E4 |
| `.env`, `web/.env.local` | — | Secrets (OpenAlex key, Cesium token). No `.env` is present in this checkout today | Owner |
| `.claude/state/` | — | Local hook state | — |
| `web/node_modules/`, `web/dist/`, `web/public/cesium/`, `.venv/`, `.wrangler/` | — | Installed or built | `npm ci`, `npm run build`, `python -m venv` |

---

## 6. Every raw source file the bundle is built from (direct links)

Generated from `data/manifest.json`. Each file's SHA-256 is in the manifest; `preservation --check` re-verifies them.

| # | Table | Data year | Size (bytes) | Local file (git-ignored) | Direct link |
|---|---|---|---|---|---|
| 1 | NALCMS 2020 v2 | 2020 | 265071894 | `data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif` | https://www.cec.org/files/atlas_layers/1_terrestrial_ecosystems/1_01_0_land_cover_2020_30m/mex_land_cover_2020v2_30m_tif.zip |
| 2 | NALCMS 2020 v2 | 2020 | 1073 | `data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif.aux.xml` | https://www.cec.org/files/atlas_layers/1_terrestrial_ecosystems/1_01_0_land_cover_2020_30m/mex_land_cover_2020v2_30m_tif.zip |
| 3 | NALCMS 2020 v2 | 2020 | 91575986 | `data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif.ovr` | https://www.cec.org/files/atlas_layers/1_terrestrial_ecosystems/1_01_0_land_cover_2020_30m/mex_land_cover_2020v2_30m_tif.zip |
| 4 | NALCMS 2020 v2 | 2020 | 12074 | `data/raw/cec/nalcms2020/MEX_NALCMS_landcover_2020v2_30m.tif.vat.dbf` | https://www.cec.org/files/atlas_layers/1_terrestrial_ecosystems/1_01_0_land_cover_2020_30m/mex_land_cover_2020v2_30m_tif.zip |
| 5 | NALCMS 2020 v2 | 2020 | 46592 | `data/raw/cec/nalcms2020/NALCMS_Class_Definitions_en.doc` | https://www.cec.org/files/atlas_layers/1_terrestrial_ecosystems/1_01_0_land_cover_2020_30m/mex_land_cover_2020v2_30m_tif.zip |
| 6 | MG 2024 (794551132173) | 2024 | 284338384 | `data/raw/inegi/mg2024/mg_2024_integrado.zip` | https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/marcogeo/794551132173_s.zip |
| 7 | MM2020 | 2020 | 46837472 | `data/raw/sedatu/MM2020_06022024.pdf` | https://www.gob.mx/cms/uploads/sedatu/MM2020_06022024.pdf |
| 8 | pry23 | 1950-2070 | 80454093 | `data/raw/conapo/ConDem50a19_ProyPob20a70.zip` | https://conapo.segob.gob.mx/work/models/CONAPO/pry23/DB/ConDem50a19_ProyPob20a70.zip |
| 9 | ITER 2020 | 2020 | 36615814 | `data/raw/inegi/censo2020/iter_00_cpv2020_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/iter/iter_00_cpv2020_csv.zip |
| 10 | CE2024-01 | 2023 | 1525506 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_ags_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_ags_2024_csv.zip |
| 11 | CE2024-02 | 2023 | 2023459 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_bc_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_bc_2024_csv.zip |
| 12 | CE2024-03 | 2023 | 1330607 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_bcs_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_bcs_2024_csv.zip |
| 13 | CE2024-04 | 2023 | 1346754 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_camp_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_camp_2024_csv.zip |
| 14 | CE2024-09 | 2023 | 3946791 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_cdmx_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_cdmx_2024_csv.zip |
| 15 | CE2024-08 | 2023 | 2504307 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_chih_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_chih_2024_csv.zip |
| 16 | CE2024-07 | 2023 | 3262706 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_chis_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_chis_2024_csv.zip |
| 17 | CE2024-05 | 2023 | 2411120 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_coah_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_coah_2024_csv.zip |
| 18 | CE2024-06 | 2023 | 1403511 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_col_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_col_2024_csv.zip |
| 19 | CE2024-10 | 2023 | 1808209 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_dgo_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_dgo_2024_csv.zip |
| 20 | CE2024-12 | 2023 | 2660884 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_gro_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_gro_2024_csv.zip |
| 21 | CE2024-11 | 2023 | 3554618 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_gto_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_gto_2024_csv.zip |
| 22 | CE2024-13 | 2023 | 2943920 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_hgo_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_hgo_2024_csv.zip |
| 23 | CE2024-14 | 2023 | 5190442 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_jal_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_jal_2024_csv.zip |
| 24 | CE2024-15 | 2023 | 6716512 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_mex_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_mex_2024_csv.zip |
| 25 | CE2024-16 | 2023 | 4059880 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_mich_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_mich_2024_csv.zip |
| 26 | CE2024-17 | 2023 | 2078632 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_mor_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_mor_2024_csv.zip |
| 27 | CE2024-18 | 2023 | 1634990 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_nay_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_nay_2024_csv.zip |
| 28 | CE2024-19 | 2023 | 3401722 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_nl_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_nl_2024_csv.zip |
| 29 | CE2024-20 | 2023 | 4738774 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_oax_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_oax_2024_csv.zip |
| 30 | CE2024-21 | 2023 | 4887685 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_pue_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_pue_2024_csv.zip |
| 31 | CE2024-22 | 2023 | 2059898 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_qro_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_qro_2024_csv.zip |
| 32 | CE2024-23 | 2023 | 1626313 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_qroo_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_qroo_2024_csv.zip |
| 33 | CE2024-25 | 2023 | 2189697 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_sin_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_sin_2024_csv.zip |
| 34 | CE2024-24 | 2023 | 2420183 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_slp_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_slp_2024_csv.zip |
| 35 | CE2024-26 | 2023 | 2587270 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_son_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_son_2024_csv.zip |
| 36 | CE2024-27 | 2023 | 1776338 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_tab_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_tab_2024_csv.zip |
| 37 | CE2024-28 | 2023 | 2420317 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_tamps_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_tamps_2024_csv.zip |
| 38 | CE2024-29 | 2023 | 2184439 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_tlax_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_tlax_2024_csv.zip |
| 39 | CE2024-30 | 2023 | 5339528 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_ver_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_ver_2024_csv.zip |
| 40 | CE2024-31 | 2023 | 2532628 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_yuc_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_yuc_2024_csv.zip |
| 41 | CE2024-32 | 2023 | 2038762 | `data/raw/inegi/ce2024/conjunto_de_datos_ce_zac_2024_csv.zip` | https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/conjunto_de_datos_ce_zac_2024_csv.zip |
| 42 | DENUE-01 | current release | 7233683 | `data/raw/inegi/denue/denue_01_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_01_csv.zip |
| 43 | DENUE-02 | current release | 14564552 | `data/raw/inegi/denue/denue_02_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_02_csv.zip |
| 44 | DENUE-03 | current release | 4154115 | `data/raw/inegi/denue/denue_03_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_03_csv.zip |
| 45 | DENUE-04 | current release | 4140596 | `data/raw/inegi/denue/denue_04_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_04_csv.zip |
| 46 | DENUE-05 | current release | 12930257 | `data/raw/inegi/denue/denue_05_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_05_csv.zip |
| 47 | DENUE-06 | current release | 4055493 | `data/raw/inegi/denue/denue_06_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_06_csv.zip |
| 48 | DENUE-07 | current release | 22483597 | `data/raw/inegi/denue/denue_07_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_07_csv.zip |
| 49 | DENUE-08 | current release | 14624505 | `data/raw/inegi/denue/denue_08_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_08_csv.zip |
| 50 | DENUE-09 | current release | 48157585 | `data/raw/inegi/denue/denue_09_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_09_csv.zip |
| 51 | DENUE-10 | current release | 7364582 | `data/raw/inegi/denue/denue_10_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_10_csv.zip |
| 52 | DENUE-11 | current release | 29852393 | `data/raw/inegi/denue/denue_11_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_11_csv.zip |
| 53 | DENUE-12 | current release | 16708488 | `data/raw/inegi/denue/denue_12_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_12_csv.zip |
| 54 | DENUE-13 | current release | 16144815 | `data/raw/inegi/denue/denue_13_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_13_csv.zip |
| 55 | DENUE-14 | current release | 41956392 | `data/raw/inegi/denue/denue_14_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_14_csv.zip |
| 56 | DENUE-15_1 | current release | 54113828 | `data/raw/inegi/denue/denue_15_1_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_15_1_csv.zip |
| 57 | DENUE-15_2 | current release | 32313116 | `data/raw/inegi/denue/denue_15_2_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_15_2_csv.zip |
| 58 | DENUE-16 | current release | 28544594 | `data/raw/inegi/denue/denue_16_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_16_csv.zip |
| 59 | DENUE-17 | current release | 10641214 | `data/raw/inegi/denue/denue_17_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_17_csv.zip |
| 60 | DENUE-18 | current release | 7081468 | `data/raw/inegi/denue/denue_18_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_18_csv.zip |
| 61 | DENUE-19 | current release | 22796450 | `data/raw/inegi/denue/denue_19_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_19_csv.zip |
| 62 | DENUE-20 | current release | 26630273 | `data/raw/inegi/denue/denue_20_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_20_csv.zip |
| 63 | DENUE-21 | current release | 39807119 | `data/raw/inegi/denue/denue_21_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_21_csv.zip |
| 64 | DENUE-22 | current release | 11084843 | `data/raw/inegi/denue/denue_22_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_22_csv.zip |
| 65 | DENUE-23 | current release | 6339967 | `data/raw/inegi/denue/denue_23_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_23_csv.zip |
| 66 | DENUE-24 | current release | 12696395 | `data/raw/inegi/denue/denue_24_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_24_csv.zip |
| 67 | DENUE-25 | current release | 14415575 | `data/raw/inegi/denue/denue_25_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_25_csv.zip |
| 68 | DENUE-26 | current release | 13254281 | `data/raw/inegi/denue/denue_26_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_26_csv.zip |
| 69 | DENUE-27 | current release | 8983226 | `data/raw/inegi/denue/denue_27_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_27_csv.zip |
| 70 | DENUE-28 | current release | 14637360 | `data/raw/inegi/denue/denue_28_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_28_csv.zip |
| 71 | DENUE-29 | current release | 9478273 | `data/raw/inegi/denue/denue_29_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_29_csv.zip |
| 72 | DENUE-30 | current release | 36679031 | `data/raw/inegi/denue/denue_30_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_30_csv.zip |
| 73 | DENUE-31 | current release | 11748382 | `data/raw/inegi/denue/denue_31_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_31_csv.zip |
| 74 | DENUE-32 | current release | 7235592 | `data/raw/inegi/denue/denue_32_csv.zip` | https://www.inegi.org.mx/contenidos/masiva/denue/denue_32_csv.zip |
| 75 | PIBE 2018 | 2003-2024 | 5108106 | `data/raw/inegi/pibe/conjunto_de_datos_pibe_csv.zip` | https://www.inegi.org.mx/contenidos/programas/pibent/2018/datosabiertos/conjunto_de_datos_pibe_csv.zip |
| 76 | OpenAlex | snapshot | 25166768 | `data/raw/openalex/institutions_mx.json` | https://api.openalex.org/institutions?filter=country_code:MX |
| 77 | OpenAlex | 2021-2025 | 55203 | `data/raw/openalex/metro_distinct_works_2021_2025.json` | https://api.openalex.org/works?filter=authorships.institutions.id:...,publication_year:2021-2025 |
| 78 | OpenAlex | 2021-2025 | 45011 | `data/raw/openalex/state_distinct_works_2021_2025.json` | https://api.openalex.org/works?filter=authorships.institutions.id:...,publication_year:2021-2025 |
| 79 | GB.XPD.RSDV.GD.ZS | 2010-2025 | 3769 | `data/raw/worldbank/GB.XPD.RSDV.GD.ZS.json` | https://api.worldbank.org/v2/country/MX/indicator/GB.XPD.RSDV.GD.ZS?format=json&per_page=100&date=2010:2025 |
| 80 | IT.NET.USER.ZS | 2010-2025 | 3814 | `data/raw/worldbank/IT.NET.USER.ZS.json` | https://api.worldbank.org/v2/country/MX/indicator/IT.NET.USER.ZS?format=json&per_page=100&date=2010:2025 |
| 81 | NY.GDP.MKTP.CD | 2010-2025 | 3386 | `data/raw/worldbank/NY.GDP.MKTP.CD.json` | https://api.worldbank.org/v2/country/MX/indicator/NY.GDP.MKTP.CD?format=json&per_page=100&date=2010:2025 |
| 82 | SP.POP.SCIE.RD.P6 | 2010-2025 | 3670 | `data/raw/worldbank/SP.POP.SCIE.RD.P6.json` | https://api.worldbank.org/v2/country/MX/indicator/SP.POP.SCIE.RD.P6?format=json&per_page=100&date=2010:2025 |
| 83 | SP.POP.TOTL | 2010-2025 | 3228 | `data/raw/worldbank/SP.POP.TOTL.json` | https://api.worldbank.org/v2/country/MX/indicator/SP.POP.TOTL?format=json&per_page=100&date=2010:2025 |
| 84 | TX.VAL.TECH.MF.ZS | 2010-2025 | 3968 | `data/raw/worldbank/TX.VAL.TECH.MF.ZS.json` | https://api.worldbank.org/v2/country/MX/indicator/TX.VAL.TECH.MF.ZS?format=json&per_page=100&date=2010:2025 |

84 distinct files; 1,538,808,747 bytes.
