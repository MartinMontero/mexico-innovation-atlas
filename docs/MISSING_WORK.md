# Missing work, unreachable sources and owner requests

The complete open list for the Mexico Innovation Atlas (Atlas de la Innovación en México), as of 2026-12-08.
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
| Ask index | Corpus 5,291 entries (1,564 re-embedded after audit 4), embedded 2026-12-08 (`npm run chat:index`); Vectorize applies mutations asynchronously (E7) |
| Gates (2026-12-08, after audit 4 fixes) | pytest 110 passed; vitest 609 passed; tsc and web build clean; Godot checks 114 passed. Deployed version `1a198ec9` |
| Phase | `docs/PHASE.txt` = **5**. Phase 2 independent audits: four ([qa/VERIFICATION_REPORT.md](../qa/VERIFICATION_REPORT.md), [_2](../qa/VERIFICATION_REPORT_2.md), [_3](../qa/VERIFICATION_REPORT_3.md), [_4](../qa/VERIFICATION_REPORT_4.md)), 0 critical. Audit 4 found 3 major issues (M1 OpenAlex instability: note added on flagged places and both earlier runs kept; M2 two misplaced government bodies: corrected; M3 chain shown while hidden: gated) and 10 minor, of which m4, m5, m7, m8 are fixed and m1-m3, m6, m9, m10 stay open (section 2). Phase 5 browser audit passed 2026-12-08 (E8). |

---

## 1. What I need from the owner (itemized)

| # | Need | Direct link | What to do | Unblocks |
|---|---|---|---|---|
| O1 | **Cesium ion token** for the 3D globe | https://ion.cesium.com/tokens | **Owner, 2026-12-08: the token exists.** Do not paste it in chat or commit it. Create it read-only (default asset scope), restricted to `https://mexico-innovation-atlas.these3remain.workers.dev`; put one line `VITE_CESIUM_ION_TOKEN=<token>` in git-ignored `web/.env.local` ([CESIUM.md](CESIUM.md)); then rebuild and deploy (command in [SUGGESTIONS.md](SUGGESTIONS.md) step 5). Only `web/src/cesium/config.ts` reads it, in the lazy globe chunk. | The "3D globe" view; today it says it is not configured |
| O2 | **Suggestion form → pull request** (ruling 2026-12-08) | [SUGGESTIONS.md](SUGGESTIONS.md) | **Live since 2026-12-08 (deploy `e9ebe91f`).** Secrets `GITHUB_TOKEN` and `TURNSTILE_SECRET` set by the owner; a dedicated Turnstile widget "Mexico Innovation Atlas suggest form" (managed mode, only `mexico-innovation-atlas.these3remain.workers.dev`). Checked: the live endpoint rejects an invalid token (403 `turnstile`) and the widget renders in Spanish; a first real submission by a person is still to confirm the pull-request step. "Enviar una sugerencia" (Field Guide → Límites y fuentes) sends a suggestion, contribution, correction or request; `POST /api/suggest` opens a public pull request (branch `suggestion/<date>-<id>`, file `contributions/<date>-<id>.md`). Turnstile, honeypot, 2/min rate limit, 40/day cap, no logging. **Owner:** create the Turnstile widget and a fine-grained GitHub token (this repository only, Contents + Pull requests read/write), `wrangler secret put` both, put the site key in `web/.env.local`, deploy with `--var SUGGEST_ENABLED:true` (SUGGESTIONS.md). Third exception recorded in CLAUDE.md. | Public suggestions |
| O3 | **SNII register** (SECIHTI S191), latest semester | https://repodatos.atdt.gob.mx/api_update/secretaria_ciencia_tecnologia/sistema_nacional_investigadoras_investigadores_snii_s191/s191_snii_01s_2026.csv<br>Dataset page: https://www.datos.gob.mx/dataset/sistema_nacional_investigadoras_investigadores_snii_s191 | **Done 2026-12-07.** Downloaded in the owner's own Chrome by Claude in Chrome at the owner's request; registered with `owner_files --agent`. Built by state (`pipeline/builders/owner_inputs.py`): 45,323 of 47,999 members placed; 2,676 with no institution. Earlier semesters (`s191_snii_2s_2025.csv`, `s191_snii_1s_2025.csv`) not downloaded. | `research_chairs` lens by state (display after the audit verdict) |
| O4 | **SNII annual beneficiaries 2025** (S191 programme file) | https://repodatos.atdt.gob.mx/api_update/secretaria_ciencia_tecnologia/programas_presupuestarios/base_snii-s191_2025.csv<br>Dataset page: https://www.datos.gob.mx/dataset/programas_presupuestarios | **Done 2026-12-07.** Downloaded in the owner's own Chrome by Claude in Chrome at the owner's request; registered with `owner_files --agent`. Weak cross-check: 40,730 of 44,835 rows have no state. 2019–2024 files (https://www.datos.gob.mx/dataset/programas_presupuestarios_conahcyt) not downloaded. | Audit of O3 |
| O5 | **CONAPO population projections** (`pobproy_quinq1.csv`) | https://www.datos.gob.mx/dataset/f2b9b220-3ef7-4e3a-bde6-87e1dac78c6a/resource/3c3092be-583e-4490-8c23-67ef9a64b198/download/pobproy_quinq1.csv (redirects to repodatos)<br>Dataset page: https://www.datos.gob.mx/dataset/proyecciones-de-poblacion | **Done 2026-12-07.** Downloaded in the owner's own Chrome by Claude in Chrome at the owner's request; registered with `owner_files --agent`. It is the municipal series (2,475 municipalities, 1990–2040) and sums exactly to the state projections. | Metro per-100k science; metro rates on CONAPO population (built) |
| O6 | **Metrópolis de México 2020** open files (CSV + SHP) | Dataset page: https://www.datos.gob.mx/dataset/metropolis_mexico_2020<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/6f57ab97-d1df-4768-beb8-c929c2449923/download/municipios_poblacion.csv<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/e7284215-f596-4025-9b5d-67c12eb84a4f/download/municipios_tipologia.csv<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/a345dcac-4e9c-461f-a8cf-1abb2e4d6567/download/metropolis_poblacion.csv<br>https://www.datos.gob.mx/dataset/da65ccd9-888c-4ce8-b3b5-6bd867be344d/resource/622497d1-7a92-43e1-8279-e8c286889509/download/metropolis_caracteristicas.csv<br>https://repodatos.atdt.gob.mx/CONAPO/metropolis_mexico/metropolis_2020.zip | **Done 2026-12-07.** Downloaded in the owner's own Chrome by Claude in Chrome at the owner's request; registered with `owner_files --agent`. The crosswalk is still parsed from the PDF; the audit matched all 92 memberships. A builder check against these CSVs is not written (E14). | Phase 2 check of the 92-metro crosswalk |
| O7 | **SECIHTI project funding (F002, F003)** (ruling 2026-12-08: PDFs count as a source, ingest fully) | Tables (datos.gob.mx `programas_presupuestarios_conahcyt`): https://repodatos.atdt.gob.mx/api_update/secihti/programa_presupuestario_desarrollo_actividades_relacionadas_hcti_f002_f003/base_pp-f002-f003_2024.csv, `.../base_pp-f002-f003_2023.csv`, https://repodatos.atdt.gob.mx/api_update/conahcyt/programas_presupuestarios_conahcyt/programa_presupuestario_f002_y_f003_2022_c.csv, `.../programa_presupuestario_f002_y_f003_2021_c.csv`. PDFs: https://secihti.mx/wp-content/uploads/tecnologias_e_innovacion/proy-sin-mediar-conv/2024/Proyectos_CRIP_2022-2024.pdf, https://secihti.mx/wp-content/uploads/tecnologias_e_innovacion/proy-sin-mediar-conv/2026/Proyectos_DGSNIC_2026.pdf | **Built 2026-12-08** (`pipeline/builders/secihti_funding.py`). Tables downloaded in the owner's Chrome by Claude in Chrome; PDFs by `pipeline.sources.mx_secihti_pdfs`. `research_funding_per_capita` by state = pesos paid per fiscal year, annual mean **2021-2023** per person. **2024 not used**: 82.3% of its amount repeats 2023 rows exactly. Rows naming several states (≈22% of 2021-2022 money), blank or abroad are left out. The PDFs have no amounts or states: each project is looked up in the tables; 7 of 9 PDF projects (2022-2024) are not in the tables. The 2025 PDF answers 404. Metros N/A (no municipality). Details: data/ISSUES.md. | `research_funding_per_capita` by state; Science stage |
| O8 | **OECD REGPAT archives** (.7z) | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/ | **Done 2026-12-07.** The owner's 2026-12-06 browser download (same August 2026 edition, made for the Canadian atlas) was registered with `pipeline.sources.oecd_files`. The server still answers scripts with 403. | `intl_patents` by state (built; display after the audit verdict) |
| O9 | **SECIHTI context files** (optional) | https://www.datos.gob.mx/dataset/personas_beneficiarias_becas_s190 · https://www.datos.gob.mx/dataset/investigadoras_investigadores_mexico_iixm | Download only if you want scholarships (S190) or IIxM researchers as context; nothing displays them today. | Context only |
| O10 | **Ruling: where `data/raw/` is kept. Decided 2026-12-08: a private Cloudflare R2 bucket.** | [pipeline/r2_backup.py](../pipeline/r2_backup.py) | Why R2, not Git LFS: the repository is public, so LFS files would be public too, and the SNII file names researchers (the atlas publishes counts only); GitHub's free LFS quota (1 GB) is below the 2.4 GB of raw files; R2 stays private, stores this for free (10 GB free tier) and is the provider the site already uses. `pipeline.r2_backup push` uploads the 116 raw files plus the manifest to bucket `atlas-mx-raw`, then downloads each one and checks its SHA-256 against `data/manifest.json`; `restore` rebuilds `data/raw/` on a fresh clone. Record: `data/r2_backup.json`. **Blocked:** R2 is not enabled on the account (Cloudflare error 10042); the owner enables it in the dashboard (accept R2's terms; Cloudflare asks for a payment method even for the free tier). | Reproducible clone |
| O11 | **Ruling: government science rule. Decided 2026-12-08 (option C, with O18).** | [pipeline/reference/government_sites.json](../pipeline/reference/government_sites.json) | A body with one site or all sites in one metropolis is credited to that metropolis (INCan, INMEGEN, CONABIO, INECC); a state government body to its state; bodies with sites in more than one state (INSP, CIAD, CIATEJ, CentroGeo, LANGEO, INAPESCA, IMP) stay national totals. Built; audit 4 passed (2026-12-08). After audit finding M2, CENAM (one site, El Marqués, Querétaro) and COVEICYDET (Veracruz state body) were added to the register, with their locations corrected in `pipeline/reference/geo_corrections.json`. | Science counts |
| O12 | **Ruling: multi-campus systems. Decided 2026-12-08: ask for a campus-by-campus list.** | — | Head-office crediting stays disclosed until a campus-by-campus list arrives. Item H1 in [DATA_REQUESTS.md](DATA_REQUESTS.md) says exactly what to ask SECIHTI and the universities for (it also unblocks E12). | Science counts; SNII by metro |
| O13 | **Ruling: Ask policy documents. Decided 2026-12-08: Ask answers only from the atlas's own data.** | [CHAT.md](CHAT.md#policy-documents) | The approved list in `pipeline/sources/policy_docs.py` stays empty. No action left. | — |
| O14 | **Ruling recorded 2026-12-07: Ask stays on** before its evaluation | — | The owner decided to keep Ask switched on (`ASK_ENABLED=true`) while the 40-question evaluation (E6) and the Phase 2 audit (E1) are outstanding. Every answer still passes the number/place/vintage checker or shows sources only. No action left. | — |
| O15 | **Wrangler login refresh** (optional) | — | `npx wrangler login` warns that the token lacks `k2.read`, `k2.write` and `billing:write`. None is used by this project; deploys work. | — |
| O16 | **A person's read of the Ask evaluation. Decided 2026-12-08: Claude's check is accepted;** a professional may review later. | [GUIA_REVISION_ASK.md](GUIA_REVISION_ASK.md) (Mexican Spanish), sheet built by `qa/tools/ask_review_sheet.py` | The guide says what the reviewer checks (figure, period, place, unit/≈/N/D, meaning), how to annotate, and what happens with the result. | Optional second opinion |
| O17 | **Ruling: PCT in the chain's Patents stage. Decided 2026-12-08: yes, at state level, leaving room for IMPI.** | — | Built (`score_pipeline.STAND_INS`): PCT stands in only where IMPI has no state value. IMPI's state table was then found (E3), so today no state uses the stand-in. Metros stay not computable at the Patents stage. | `innovation_chain` by state (displays since audit 4) |
| O18 | **Ruling: audit finding M1. Decided with O11 (option C), 2026-12-08.** | [qa/VERIFICATION_REPORT.md](../qa/VERIFICATION_REPORT.md) M1 | See O11. | Science counts |

---

## 2. Engineering work still open

| # | Item | Direct link | Next step | Done when |
|---|---|---|---|---|
| E1 | **Independent audit (Phase 2). Done 2026-12-08**, twice, by agents that did not write the builders: audit 1 (0 critical, 2 major, 13 minor) and audit 2 on the rebuilt bundle (0 critical, 3 major, 9 minor). MJ1 (3-decimal display) and MJ2 (gating of hidden layers in the inspector and scores) are fixed; M1 waits on O11/O18; open minors are E15 and E16. Changes made after audit 2 are listed in its §9. | [qa/VERIFICATION_REPORT_2.md](../qa/VERIFICATION_REPORT_2.md) | A person may re-run the audit on the final bundle (the agents audited a bundle that later changed in labels, notes and display code, not in displayed values). | Done |
| E2 | **Business births (EDN).** **Checked 2026-12-08:** the nine EDN 2019–2023 tables (for example https://www.inegi.org.mx/contenidos/programas/dn/2023/tabulados/edn2023_establecimientos_totales.xlsx) are for Mexico as a whole, by size and sector; none is by state or metropolis. `business_opening_rate` is N/A with that reason. | https://www.inegi.org.mx/programas/dn/2023/#tabulados | Only if INEGI publishes a regional edition (or earlier EDN editions prove to have state tables: not checked). | Geography gap recorded |
| E3 | **IMPI patents by state. Done 2026-12-08.** "IMPI en cifras" (data to 3T 2026) links IMPI's workbook; sheet "Inv 3" gives applications by Mexican applicants by state, 1993-2026. `pipeline.sources.mx_impi` downloads it; `pipeline/builders/impi.py` uses patents 2021-2025; every year the 32 states plus Mexicans abroad equal IMPI's total exactly. `patents_per_100k` by state; metros N/A. Test `test_impi_state_patents_match_the_published_table`. | https://www.gob.mx/impi/documentos/instituto-mexicano-de-la-propiedad-industrial-en-cifras-impi-en-cifras | — | Displays by state (audit 4, 2026-12-08) |
| E4 | **REGPAT region builder for Mexico.** **Done 2026-12-07** (`pipeline/builders/regpat.py`): PCT 2019–2023 (91% of Mexican inventor shares placed), EPO 2018–2022 (95%). REGPAT's sub-state regions are not metros, so metros are N/A. | — | — | Done |
| E5 | **ENDUTIH 2024. Done 2026-12-08.** `pipeline.sources.mx_endutih` downloads https://www.inegi.org.mx/contenidos/programas/endutih/2024/tabulados/2024_h2ed110.xlsx (used) and `.../2024_h2ed220.xlsx` (registered, not used). States show `household_internet_pct_2024` beside the 2020 census share, with INEGI's CV and 90% interval (sheet "Indicadores"); metros are N/A (the survey is representative by state). Test `test_endutih_2024_matches_the_published_state_table`. | https://www.inegi.org.mx/programas/endutih/2024/ | Independent audit 3: may display ([qa/VERIFICATION_REPORT_3.md](../qa/VERIFICATION_REPORT_3.md)) | Done |
| E6 | **Ask evaluation.** **Done 2026-12-08** ([qa/ask_eval_2026-12.md](../qa/ask_eval_2026-12.md)): 0 wrong figures for both models; Gemma 32/40, GLM 29/40; `GEN_MODEL` Gemma and `MIN_SCORE` 0.45 kept. Open: a person's read (O16) and a re-run once the new layers' cards are indexed (E13). | [web/worker/eval/README.md](../web/worker/eval/README.md) | — | Done (person's read open) |
| E7 | **Vectorize catch-up check. Done 2026-12-08:** `wrangler vectorize info atlas-mx-ask` reads 4,837 vectors, the full corpus. | — | Re-check after each `npm run chat:index`. | Done |
| E8 | **Browser audit (Phase 5), 2026-12-08** with Playwright at 1440×900 on the production build: 0 console errors, every data file 200, 7 lenses each draw a distinct map, metro and state inspectors match `data/processed/metrics` (San Luis Potosí metro 42.8 units per 1,000; Tamaulipas internet 54.3% in 2020 and 74.9% in 2024 with "CV 2.0%, 90% interval 72.5–77.3%"). **The 4X view renders fully** (terrain, banners, legend; 61 frames/s): the earlier failure was the test pane, which received no animation frames. Defect found and fixed: the GDP story read "2024 / pop 2024 (revised figures)" after the m10 change. Screenshots in `qa/screenshots/e8_*`. | https://mexico-innovation-atlas.these3remain.workers.dev/godot/ | Live site 2026-12-08: main page 0 console errors, 8 data files 200, the corrected GDP story and Ask present; 4X view (Spanish) renders with 0 console errors but took more than 25 s to load on this connection (`qa/screenshots/e8_4x_live_es.png`) | Done |
| E9 | **Godot Web export** after any change in `godot/`. | — | Export, then `godot/tests/run_checks.gd`. | `web/public/godot/` matches `godot/` |
| E10 | **Workers AI data retention.** **Re-checked 2026-12-08:** https://developers.cloudflare.com/workers-ai/platform/data-usage/ (modified 2026-10-16): no training on customer content; plain inference keeps no content. | — | Re-check if Ask adds AI Gateway or logging. | Done |
| E11 | **Locate CONAPO's municipal projections file.** **Done:** `pobproy_quinq1.csv` (O5). | — | — | Done |
| E12 | **SNII members by metropolis.** Researched 2026-12-08: the register gives institution, *dependencia* (faculty, institute, campus) and state for each member; 453 institution-dependencia-state rows hold 80% of the 47,999 members, 1,045 hold 95%. A metro figure must place every member of the metro's states, or it undercounts (for example Valle de México needs UNAM's Estado de México campuses too). The SEP catalogue `cnct2026.csv` (registered) gives school centres with municipality but cannot be joined to dependencias by name reliably; RENIECYT 2023 has no municipality. | [DATA_REQUESTS.md](DATA_REQUESTS.md) H1 | Owner's ruling O12: ask for the campus-by-campus list (H1); then place members and test coverage per metro. | `research_chairs` at metro level |
| E13 | **Full Ask evaluation on the complete data set. Done 2026-12-08.** 48 questions (8 new: IMPI, SECIHTI funding, SNII, ENDUTIH 2024, PCT, a metro with no patents value), Gemma 4 26B, after audit 4 fixes and re-indexing. **38 of 48 matched; no wrong figure shown.** All 8 new questions answered correctly. 6 drafts blocked by the checker (sources shown instead); one of these (SECIHTI Querétaro, es) was correct and blocked because the checker did not accept "no está disponible": fixed in `lexicon.ts` with a test. 2 Spanish no-matches (GDP by state, large employer) and 2 "which city is highest" questions answered without a ranking where sources-only was expected. Review sheet for a human reviewer: `qa/ask_review_gemma-4-26b-a4b-it.csv`. | [qa/ask_eval_2026-12.md](../qa/ask_eval_2026-12.md) | Human review of the 32 answers (docs/GUIA_REVISION_ASK.md); tighten the "highest" questions to sources-only; improve Spanish retrieval for the two no-matches | Done (review open) |
| E14 | **Crosswalk check against the SEDATU CSVs. Done 2026-12-08:** `test_crosswalk_matches_sedatu_published_csvs` compares `metro/crosswalk.json` (read from the PDF annex) with `municipios_tipologia.csv` and `metropolis_caracteristicas.csv`: 92 metros, every member municipality identical. | — | — | Done |
| E15 | **Audit minors m10 and m11. Done 2026-12-08.** m10: single-year ratios now name their denominator year (GDP per person "2024 / pop 2024", SNII "2026 / pop 2026"; business and DENUE ratios already did). m11: hexes are labelled on the unsimplified MG 2024 polygons (`hexgrid.full_municipalities`), a hex takes the state of its municipality, and its metro follows from its municipality; an independent point-in-polygon check finds 0 hexes in another municipality (was 29) and 2 coastal centres outside every municipality, filled from the nearest one (SPEC §4). | [qa/VERIFICATION_REPORT.md](../qa/VERIFICATION_REPORT.md) | Independent audit 3: m10 and m11 may display ([qa/VERIFICATION_REPORT_3.md](../qa/VERIFICATION_REPORT_3.md)) | Done |
| E16 | **Municipalities created after 2020. Done 2026-12-08.** `mx_boundaries.successors` places every ITER 2020 locality in the MG 2024 polygons; each new municipality's parent is the 2020 municipality holding most of its 2020 population. Joined to their parent's metro (geometry and 2023-2026 sums of CE 2024, DENUE and CONAPO): 02007 San Felipe → Mexicali (97% from Mexicali), 24059 Villa de Pozos → San Luis Potosí, 25019 Eldorado → Culiacán. Not joined: 25020 Juan José Ríos (77% from Guasave, not a metro member; 16% from Ahome, so Los Mochis's 2023-2026 counts miss that part) and five outside any metro. Effect: San Luis Potosí 39.4 → 42.8 units per 1,000, Culiacán 38.7 → 40.4. The 2020 census values keep the published 2020 members. Output `data/processed/metro/successors.json`. | [data/ISSUES.md](../data/ISSUES.md) | Independent audit 3: may display ([qa/VERIFICATION_REPORT_3.md](../qa/VERIFICATION_REPORT_3.md)); its MJ1 (note not shown) and m1-m3 are fixed | Done |
| E17 | **Atitalaquia (13.3.03) owned no national hex. Done 2026-12-08.** The 10 km grid has no hex centre in its two municipalities (13010, 13074). Rule now in `hexgrid.give_hexless_metros_a_hex`: such a metro takes the hex nearest its representative point among hexes outside every metro, so no metro loses a hex. Atitalaquia gets hex (-22, 103), the one its city marker already used, in 13005 (outside every metro), 4.76 km away. The hex keeps municipality 13005; the grid meta lists it as `metro_nearest_hex`; the 2D and 4X tooltips say "Nearest hex: no 10 km grid centre falls in its municipalities". 92 of 92 metros now own a national hex. This goes further than the Canadian atlas, which only placed the city marker. Tests: `test_every_metro_owns_a_national_hex`, Godot check "E17". Not re-audited by an independent auditor. | [qa/VERIFICATION_REPORT_3.md](../qa/VERIFICATION_REPORT_3.md) | — | Done |
| E19 | **Audit 4 minor findings still open.** m1 INECC is credited but falls below the top-100 query cap (36 works); m2 six government records outside capital metros (374 works) keep credit-to-place, the register text says otherwise; m3 the 28 state-rule entries need each body's official page; m6 one project is over half of some states' funding (Aguascalientes 78.7%, Baja California 63.5%, Chihuahua 59.0%) with no value note; m9 the 3D globe tooltip lacks the nearest-hex note; m10 suggestion-form hardening (Turnstile hostname check, GH-123 references, atomic daily cap). Also M1 follow-up: re-fetch OpenAlex after its next snapshot and report the León case to OpenAlex. | [qa/VERIFICATION_REPORT_4.md](../qa/VERIFICATION_REPORT_4.md) | Engineering, no owner input | Open |
| E18 | **4X load time ("investigate and optimize", 2026-12-08). Done.** Findings: a warm load takes about 3.5 s; a cold load is dominated by the 37.7 MiB `index.wasm` (download, decompression and compile, outside the project's code) and by the eight data files, which were fetched one after another. Change: `AtlasData.load_bundle` now starts all eight requests at once and checks once a frame until all arrive (120 s timeout with the missing file names); verified 2026-12-08 on the local production build: all eight start within 2 ms of each other, the map renders, 0 console errors (`qa/screenshots/e18_4x_parallel_local.png`). Godot checks 114 passed. Not done, and why: a smaller engine build (custom Godot export template without unused modules) could cut the wasm, but needs building Godot from source; out of scope. Background panes (the desktop app's browser pane, background Chrome tabs) give Godot no animation frames, so the 4X view does not progress there; this is a browser behaviour, not a defect. | https://mexico-innovation-atlas.these3remain.workers.dev/godot/ | Optional: custom export template | Done |

---

## 3. Sources and pages that could not be reached (re-checked 2026-12-07)

The project's client sends its own descriptive User-Agent and is never disguised (CLAUDE.md rule 4).

| Source | Direct link tried | What came back | State |
|---|---|---|---|
| datos.gob.mx file host | https://repodatos.atdt.gob.mx/ (every file in O3–O6, O9; `www.datos.gob.mx/.../download/...` links redirect here) | HTTP 403 "Access Denied" to scripts | **Done** via the owner's browser (2026-12-07) |
| OECD REGPAT | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/ | HTTP 403, bot challenge page | **Done** (owner's browser download) |
| INEGI EDN (wrong path in earlier docs) | https://www.inegi.org.mx/programas/edn/ | HTTP 403 | Use https://www.inegi.org.mx/programas/dn/ (200) |
| INEGI EDN tables | https://www.inegi.org.mx/programas/dn/2023/#tabulados | Page 200; files found through INEGI's download API: national only | **Gap recorded (E2)** |
| IMPI statistics | https://www.gob.mx/impi/documentos/instituto-mexicano-de-la-propiedad-industrial-en-cifras-impi-en-cifras | Page 200; the workbook it links has sheet Inv 3 by state | **Done (E3)** |
| INEGI ENDUTIH 2024 | https://www.inegi.org.mx/programas/endutih/2024/ | Page 200; state tables now published | **Engineer (E5)** |
| SECIHTI F002/F003 open data | https://www.datos.gob.mx/dataset/programas_presupuestarios_conahcyt | Found under the CONAHCYT budget-programme datasets (not under "F003"); repodatos 403 to scripts | **Done** via the owner's browser (2026-12-08) |
| SECIHTI PDF 2025 | https://secihti.mx/wp-content/uploads/convocatorias/proyectos_sin_mediar_convocatoria/2025/Proyectos_DGSNIC_2025.pdf | HTTP 404 (2026-12-08) | **Retry** |

### Data that does not exist at the needed geography (not access failures)

| Gap | Effect |
|---|---|
| GDP below the state (INEGI PIBE is by state only) | Metros show census gross value added instead, never mixed with GDP |
| Venture capital by state or city (AMEXCAP and LAVCA publish national totals) | `venture_capital` lens off; `vc_per_capita` "Not available" (blocked) |
| Federal innovation programme recipients with locations | Track 2, `federal_reach` and `tech_funding` off |
| High-growth enterprises (no open longitudinal register) | Not shown |
| Innovation clusters, AI compute sites (no official list with verified locations) | `cluster_beacons`, `ai_compute` off |
| STEM workforce (field of study only in census sample microdata) | `stem_workforce` off |
| Patent ownership by inventor region | IP leakage warning "not assessable" |
| Business births below the national level (EDN 2019–2023 is national only) | `business_opening_rate` N/A |
| REGPAT and SNII below the state | `intl_patents`, `research_chairs` by state only; metros N/A |

---

## 4. Features present but switched off, and why

Every feature of the Canadian atlas exists. These layers are listed in the app, disabled, with their reason.

| Layer | Reason | Unblocked by |
|---|---|---|
| `intl_patents`, `research_chairs` at metro level | Displayed by state since 2026-12-08 (audit 2 verdict "by state only"); REGPAT places inventors in states, and SNII gives each member's institution state, not a municipality | E12 (SNII) |
| `innovation_chain` (Track 1) | Displays by state since audit 4 (2026-12-08): 32 state diagnoses. Metros not computable at the Patents stage | IMPI by municipality (DATA_REQUESTS H7) for metros |
| Track 2 (deep tech and federal reach) | No geocoded federal recipients | — (source does not exist) |
| `patents_ip` | Displays by state since audit 4 (2026-12-08) | IMPI by municipality (H7) for metros |
| `federal_reach`, `tech_funding` | No geocoded register | — |
| `stem_workforce` | Microdata only | — |
| `venture_capital` | No public series by place | — |
| `cluster_beacons`, `ai_compute` | No official list | — |
| 3D globe terrain | No Cesium token | O1 |
| Suggestion form | Built; off until the owner sets the GitHub token and Turnstile | O2 |
| Ask policy answers | Owner ruling O13: Ask answers only from the atlas's own data | — (by decision) |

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
| SNII members with no institution ("Sin Institucion") | 2,676 of 47,999 | Counted, not placed | `research_chairs` caveat |
| REGPAT inventor shares not regionalised in Mexico (MEZZZ) | 9% PCT, 5% EPO (in-window fractions) | Not placed | `intl_patents` caveat |
| SNII and REGPAT at metro level | all 92 metros | N/A: both place people by state only | Value notes |

### 5.2 Files not in the GitHub repository

None of these is hidden: each is listed here with its size and how to recreate it. CLAUDE.md forbids committing
`data/raw/`, `.claude/state/` and secrets; the owner may rule otherwise for the data (O10), never for secrets.

| Path | Size | Why not in git | How to recreate |
|---|---|---|---|
| `data/raw/` | 84 files, 1,538,808,747 bytes; two files over GitHub's 100 MB limit (`mg_2024_integrado.zip` 272 MB, NALCMS `.tif` 253 MB) | CLAUDE.md git rule; GitHub file limit | Run the `pipeline.sources.*` workers and register the owner downloads. Every file, its hash and its direct link are in `data/manifest.json` (committed) and in §6 below |
| `data/processed/boundaries/` | 19 MB | Derived from `data/raw/` | `run_phase3` |
| `data/processed/hex/` | 3.6 MB | Full-precision grids; compact copies are committed in `web/public/data/` | `run_phase3` |
| `data/processed/regpat/` | 0.8 MB | REGPAT extract cache: Mexican inventor rows without names or addresses (git-ignored) | `python -m pipeline.builders.regpat` |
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
| 75 | PIBE 2018 | 2003-2025 (2025 preliminary; 2024 latest revised) | 5108106 | `data/raw/inegi/pibe/conjunto_de_datos_pibe_csv.zip` | https://www.inegi.org.mx/contenidos/programas/pibent/2018/datosabiertos/conjunto_de_datos_pibe_csv.zip |
| 76 | OECD_REGPAT_202608 | 2026-08 | 59183835 | `data/raw/oecd/OECD_REGPAT_202608/202608_EPO_IPC.7z` | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/OECD_REGPAT_202608/202608_EPO_IPC.7z |
| 77 | OECD_REGPAT_202608 | 2026-08 | 288826337 | `data/raw/oecd/OECD_REGPAT_202608/202608_EPO_Inv_reg.7z` | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/OECD_REGPAT_202608/202608_EPO_Inv_reg.7z |
| 78 | OECD_REGPAT_202608 | 2026-08 | 76645366 | `data/raw/oecd/OECD_REGPAT_202608/202608_PCT_IPC.7z` | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/OECD_REGPAT_202608/202608_PCT_IPC.7z |
| 79 | OECD_REGPAT_202608 | 2026-08 | 209825673 | `data/raw/oecd/OECD_REGPAT_202608/202608_PCT_Inv_reg.7z` | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/OECD_REGPAT_202608/202608_PCT_Inv_reg.7z |
| 80 | OECD_REGPAT_202608 | 2026-08 | 309905 | `data/raw/oecd/OECD_REGPAT_202608/REGPAT_REGIONS.txt` | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/OECD_REGPAT_202608/REGPAT_REGIONS.txt |
| 81 | OpenAlex /institutions (country_code:mx) | snapshot | 25166768 | `data/raw/openalex/institutions_mx.json` | https://api.openalex.org/institutions?filter=country_code:MX |
| 82 | OpenAlex /works (distinct, institution groups by metropolis) | 2021-2025 | 55203 | `data/raw/openalex/metro_distinct_works_2021_2025.json` | https://api.openalex.org/works?filter=authorships.institutions.id:...,publication_year:2021-2025 |
| 83 | OpenAlex /works (distinct, institution groups by state) | 2021-2025 | 45011 | `data/raw/openalex/state_distinct_works_2021_2025.json` | https://api.openalex.org/works?filter=authorships.institutions.id:...,publication_year:2021-2025 |
| 84 | GB.XPD.RSDV.GD.ZS | 2010-2025 | 3769 | `data/raw/worldbank/GB.XPD.RSDV.GD.ZS.json` | https://api.worldbank.org/v2/country/MX/indicator/GB.XPD.RSDV.GD.ZS?format=json&per_page=100&date=2010:2025 |
| 85 | IT.NET.USER.ZS | 2010-2025 | 3814 | `data/raw/worldbank/IT.NET.USER.ZS.json` | https://api.worldbank.org/v2/country/MX/indicator/IT.NET.USER.ZS?format=json&per_page=100&date=2010:2025 |
| 86 | NY.GDP.MKTP.CD | 2010-2025 | 3386 | `data/raw/worldbank/NY.GDP.MKTP.CD.json` | https://api.worldbank.org/v2/country/MX/indicator/NY.GDP.MKTP.CD?format=json&per_page=100&date=2010:2025 |
| 87 | SP.POP.SCIE.RD.P6 | 2010-2025 | 3670 | `data/raw/worldbank/SP.POP.SCIE.RD.P6.json` | https://api.worldbank.org/v2/country/MX/indicator/SP.POP.SCIE.RD.P6?format=json&per_page=100&date=2010:2025 |
| 88 | SP.POP.TOTL | 2010-2025 | 3228 | `data/raw/worldbank/SP.POP.TOTL.json` | https://api.worldbank.org/v2/country/MX/indicator/SP.POP.TOTL?format=json&per_page=100&date=2010:2025 |
| 89 | TX.VAL.TECH.MF.ZS | 2010-2025 | 3968 | `data/raw/worldbank/TX.VAL.TECH.MF.ZS.json` | https://api.worldbank.org/v2/country/MX/indicator/TX.VAL.TECH.MF.ZS?format=json&per_page=100&date=2010:2025 |
| 90 | ENDUTIH 2024, hogares con TIC por entidad federativa (tabulado h2ed110) | 2024 | 120548 | `data/raw/inegi/endutih2024/2024_h2ed110.xlsx` | https://www.inegi.org.mx/contenidos/programas/endutih/2024/tabulados/2024_h2ed110.xlsx |
| 91 | ENDUTIH 2024, hogares con internet por tipo de conexión y entidad federativa (tabulado h2ed220) | 2024 | 109147 | `data/raw/inegi/endutih2024/2024_h2ed220.xlsx` | https://www.inegi.org.mx/contenidos/programas/endutih/2024/tabulados/2024_h2ed220.xlsx |
| 92 | pobproy_quinq1 | 2020-2040 | 36658654 | `data/raw/conapo/municipal/pobproy_quinq1.csv` | https://repodatos.atdt.gob.mx/api_update/conapo/proyecciones-de-poblacion/pobproy_quinq1.csv |
| 93 | SNII-S191 | 2025 | 9616357 | `data/raw/secihti/snii/base_snii-s191_2025.csv` | https://repodatos.atdt.gob.mx/api_update/secretaria_ciencia_tecnologia/programas_presupuestarios/base_snii-s191_2025.csv |
| 94 | SNII | 2026 (first semester) | 54840527 | `data/raw/secihti/snii/s191_snii_01s_2026.csv` | https://repodatos.atdt.gob.mx/api_update/secretaria_ciencia_tecnologia/sistema_nacional_investigadoras_investigadores_snii_s191/s191_snii_01s_2026.csv |
| 95 | MM2020 | 2020 | 7531884 | `data/raw/sedatu/metropolis2020/metropolis_2020.zip` | https://repodatos.atdt.gob.mx/CONAPO/metropolis_mexico/metropolis_2020.zip |
| 96 | MM2020 | 2020 | 15282 | `data/raw/sedatu/metropolis2020/metropolis_caracteristicas.csv` | https://repodatos.atdt.gob.mx/api_update/conapo/metropolis_mexico_2020/metropolis_caracteristicas.csv |
| 97 | MM2020 | 2020 | 9531 | `data/raw/sedatu/metropolis2020/metropolis_poblacion.csv` | https://repodatos.atdt.gob.mx/api_update/conapo/metropolis_mexico_2020/metropolis_poblacion.csv |
| 98 | MM2020 | 2020 | 57820 | `data/raw/sedatu/metropolis2020/municipios_poblacion.csv` | https://repodatos.atdt.gob.mx/api_update/conapo/metropolis_mexico_2020/municipios_poblacion.csv |
| 99 | MM2020 | 2020 | 54768 | `data/raw/sedatu/metropolis2020/municipios_tipologia.csv` | https://repodatos.atdt.gob.mx/api_update/conapo/metropolis_mexico_2020/municipios_tipologia.csv |

99 distinct files; 2,282,614,381 bytes.
