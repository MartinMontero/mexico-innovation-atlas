# Independent verification report 4

Date: 2026-12-08. Scope: `qa/AUDIT_4_BRIEF.md` (E17, the government science rule O11/O18, the 2026-12-08 OpenAlex
refresh, IMPI patents by state, SECIHTI funding, the innovation chain by state, and a security read of the
suggestion form). The auditor did not write the builders.

## Method

Every figure below was re-derived from `data/raw/` with the auditor's own code in `qa/audit4/`. None of it imports
`pipeline/` (the scripts read `pipeline/reference/government_sites.json` as the claim under test, and
`data/processed/boundaries/metro.geojson` only to list the three published post-2020 successor municipalities and
the simplified metro polygon the builder uses). Results were then compared with `data/processed/` and
`web/public/data/`, and with the previous build (`git show HEAD:`) where the brief asks about change. Builder code,
docs and the brief were treated as claims. No network access was used. Nothing from `data/raw/secihti/snii` was
read. The funding tables contain the names of the people responsible for each project (`resp_tec`). They were
never read into any output. Only institution names (beneficiaries) appear in this report.

| Script | What it re-derives |
|---|---|
| `qa/audit4/common.py` | Readers: MG 2024 `00mun`/`00ent` (encoding from the `.cpg`), CONAPO `0_Pob_Mitad_1950_2070.xlsx` (mid-year, summed over age and sex), ITER 2020 (`LOC == "0000"`, `MUN != "000"`) |
| `qa/audit4/a01_e17.py` | 10 km lattice from the published meta (Albers, pointy-top, x = d(q + r/2), y = 1.5·(d/√3)·r). Centres tested against raw MG polygons. Metro membership from raw SEDATU `municipios_tipologia.csv`. Nearest free hex. Atitalaquia's figures |
| `qa/audit4/a02_openalex.py` | Each institution placed by PIP of its OpenAlex geocode on raw MG polygons. Each register body's treatment at metro and state level. Excluded totals. Own works 2021-2025 from `counts_by_year`. Bounds max(own) ≤ distinct ≤ Σown. Raw against processed, web and HEAD. Per-100k for 2 metros and 2 states |
| `qa/audit4/a02b_geocode_region.py` | Queried institutions whose coordinates and OpenAlex `geo.region` text disagree |
| `qa/audit4/a03_impi.py` | `Inv 3`: header, exact `Total / Total` row, 32 states plus abroad, four aliases, per-100k with the raw CONAPO mean 2021-2025, metros |
| `qa/audit4/a04_funding.py` | F002/F003: columns, every non-exact state cell, own classification, left-out shares, repeats between each pair of years, within-year duplicates, pesos per person (raw CONAPO mean 2021-2023), concentration |
| `qa/audit4/a04b_funding_defs.py` | Whether a project's state changes between the 2022 (development) and 2023 (beneficiary) definitions. Independent PDF id extraction and table lookup |
| `qa/audit4/a05_chain.py` | Re-implementation of SPEC §5.2-5.3 (mid-rank percentiles, stage means, breaks, outcomes) on `metrics/er.json` and `cma.json`. Sensitivity of state outcomes to the funding indicator |
| `qa/audit4/out/*.json` | Full outputs. `sha256_at_audit.txt` lists the hashes of the audited files |

Also run: `npx vitest run worker/src/suggest.test.ts` (8/8 pass). This may have refreshed vitest's cache under
`web/node_modules/`. No other file outside `qa/audit4/` and this report was written.

Limitation: the raw OpenAlex files hold the API's group counts, not lists of works. A distinct-works count therefore
cannot be re-counted offline. The auditor checked the counts against bounds that OpenAlex's own per-institution
summaries imply, and checked the published chain end to end (raw = processed = web).

---

## 1. E17: Atitalaquia (13.3.03)

| Check | Result |
|---|---|
| No hex centre in 13010 or 13074 | **Confirmed.** All 52 lattice points around the two municipalities (101.4 km² together) were tested against the raw MG 2024 polygons. None falls inside. |
| (-22, 103) is the nearest hex outside every metro | **Confirmed.** Free means outside every metro by raw SEDATU membership. From the raw polygons' representative point the hex is 4.72 km away. From the builder's simplified polygon it is 4.76 km away, as published. The next free hexes are (-23,103) in 13076 at 5.69 km and (-23,104) in 13070 at 7.23 km. The hex centre lies in 13005 in the raw polygons, and its published `cd` is 13005. |
| No other metro lost a hex | **Confirmed.** Every one of the 22,697 published hexes was relabelled independently. The municipality label agrees with the raw PIP wherever a centre falls in a polygon (0 disagreements; 2 coastal centres fall in no polygon). The metro label agrees with raw membership plus the 3 published successors everywhere except one hex, (-22,103) → 13.3.03. No metro's hex count changed except 13.3.03 (0 → 1). |
| All 92 metros own a hex | **Confirmed.** 92 of 92 in the published grid. By membership alone it would be 91 (13.3.03 missing). The 5 km `centro` inset also gives 13.3.03 four hexes of its own. |
| Hex values not added to Atitalaquia | **Confirmed.** The grid columns carry labels and terrain only, no figures. Atitalaquia's population is 60,151 in processed and web, equal to ITER 13010 + 13074 (31,525 + 28,626). With 13005 it would be 79,023. `members` is `["13010","13074"]`. |
| 2D and 4X tooltips | **Confirmed in source.** `web/src/components/HexMap.tsx:460-461,489` and `godot/scripts/main.gd:419-421` both test `meta.metro_nearest_hex[cma]` against the hovered (q, r), with the `nearestHex` string in `web/src/i18n.ts` and `godot/scripts/i18n.gd`. The exported `web/public/godot/index.pck` (12:36) is newer than both scripts (05:23, 12:26). The pck is compressed, so its contents were not checked byte by byte. The 3D globe tooltip does not show the note (minor m9). |

E17 verdict: **pass.**

## 2. Government science rule (O11/O18, option C)

Register: 39 bodies (4 `metro`, 28 `state`, 7 `national`).

- **Treatment matches the rule for 38 of 39 bodies.** Metro-rule bodies (INCan, INMEGEN, CONABIO) are queried in
  09.1.01 and in state 09 only. State-rule bodies are queried in their geocoded state and in no metro. National
  bodies are queried nowhere. The exception is INECC (`I4387153711`, metro rule, 36 works). It is listed as credited
  at both levels but is in neither query, because 09.1.01 (225 institutions) and state 09 (182) query only their
  top 100. The effect is ≤ 36 works out of 143,912, but the "credited" list overstates it (minor m1).
- **Evidence.** The metro and national rules carry official URLs. They were not fetched, because this audit had no
  network access. The sites they list agree with the auditor's knowledge of each body: single sites in Tlalpan for
  INCan, INMEGEN, CONABIO and INECC; multi-state networks for INSP, CIAD, CIATEJ, CentroGeo, LANGEI, INAPESCA and
  IMP. All 28 state-rule entries cite only "state government body (name)". Each name was read and is a state body
  (state health services, state science councils, state electoral institutes, a state congress), but the ruling
  asks for an official source for each (minor m3).
- **National totals excluded at both levels: confirmed.** Metro level: 63 records, 53,441 own works (recomputed
  from `counts_by_year`: 53,441). State level: 35 records, 52,596 (recomputed: 52,596). None of the excluded ids
  appears in any region's `queried_ids`. All 7 national-rule bodies are in both excluded lists. Every queried id is
  geocoded inside the metro or state that queries it (0 exceptions).
- **Government records outside the register are still counted.** The register says "a government record not listed
  here keeps the national treatment". Six government-typed records outside capital metros are counted (old N1
  behaviour): CENAM (111 works), Instituto Mexicano del Transporte (81), Centro Nacional de Referencia de Control
  Biológico (75), Comisión de Salud Fronteriza México-Estados Unidos (68), COVEICYDET (28) and "Cultura" (11)
  (minor m2). Two of them are placed in the wrong state (major M2).
- **Distinct works recount, two metros and two states.** Raw = processed = web, and per-100k recomputes exactly:

| Region | Distinct works 2021-2025 | Mean pop. 2021-2025 | Per 100k (auditor) | Published |
|---|---|---|---|---|
| 09.1.01 Ciudad de México (metro) | 143,912 | 21,834,587.4 | 659.10 | 659.10 |
| 14.1.01 Guadalajara (metro) | 19,298 | 5,369,630.4 | 359.39 | 359.39 |
| 09 Ciudad de México (state) | 134,369 | 9,223,921.2 | 1,456.74 | 1,456.74 |
| 19 Nuevo León (state) | 30,052 | 6,203,175.8 | 484.46 | 484.46 |

## 3. OpenAlex refresh (2026-12-08)

- **Published figures come from the new files: confirmed.** `generated_at` is 2026-12-08T18:21 (metro) and 18:21:46
  (state). The SHA-256 in `data/manifest.json` matches the files on disk. For all 110 regions (78 metros, 32 states)
  the raw count equals `metrics/*.json` and `regions.json`. 100 differ from HEAD and 10 are unchanged. Summed over
  metros: 364,006 (previous 362,169). Summed over states: 376,231 (previous 373,989).
- **Method unchanged: confirmed.** The source URL is still `works?filter=authorships.institutions.id:...,publication_year:2021-2025`.
  The method text still says distinct works through `authorships.institutions.id`. The diff of
  `pipeline/sources/mx_openalex.py` against HEAD touches only the government rule.
- **But the refreshed counts are internally inconsistent with OpenAlex's own institution summaries** (major M1).
  See below.

## 4. IMPI patents by state (E3, `patents_ip`)

- `Inv 3`: header row "Entidad Federativa / State". Patentes columns 2021-2025 are plain integer years (no "P"). The
  2026 columns are "1T/2T/3T 2026P" and are rightly left out.
- **States plus abroad equal `Total / Total`** (exact label match) in every year: 2021 1,112 + 5 = 1,117; 2022
  981 + 2 = 983; 2023 975 + 3 = 978; 2024 1,168 + 4 = 1,172; 2025 1,147 + 3 = 1,150. In every row and year the four
  type columns also sum to the row's Total column.
- **Aliases: confirmed exactly four.** Coahuila → Coahuila de Zaragoza; Estado de México → México; Michoacán →
  Michoacán de Ocampo; Veracruz → Veracruz de Ignacio de la Llave. The other 28 match the MG 2024 names exactly.
- **Per 100k (annual mean / mean CONAPO 2021-2025 × 10⁵)** matches for all 32 states. Sample:

| State | Mean applications per year | Mean pop. | Per 100k (auditor) | Published / web |
|---|---|---|---|---|
| Aguascalientes | 12.0 | 1,510,782.6 | 0.794 | 0.794 / 0.794 |
| Chiapas | 5.4 | 5,946,168.8 | 0.091 | 0.091 / 0.091 |
| Ciudad de México | 219.2 | 9,223,921.2 | 2.376 | 2.376 / 2.376 |
| Guanajuato | 87.2 | 6,422,293.6 | 1.358 | 1.358 / 1.358 |
| Jalisco | 209.8 | 8,736,237.0 | 2.401 | 2.401 / 2.401 |
| Nuevo León | 96.4 | 6,203,175.8 | 1.554 | 1.554 / 1.554 |

- **Metros: confirmed.** All 70 scored metros and the conurbations have `patents_per_100k` = `na`, value null.
- Small counts. Eight states average under 5 applications a year (Nayarit 2.2, Campeche 2.4, Tlaxcala 2.4,
  Zacatecas 2.8, Colima 3.4, Durango 3.4, Guerrero 3.6, Baja California Sur 4.8). Four states have a zero year (minor m8).

## 5. SECIHTI funding (O7, `research_funding_per_capita`)

1. **Columns: confirmed.** 2021 and 2022 use `entidad_federativa_de_desarrollo` and
   `monto_ministrado_en_ejercicio_fiscal`. 2023 and 2024 use `ent_fed_benef` and `mont_minis_etapa`. `anio_reporte`
   is 2023 (4,052 rows) and 2024 (3,272 rows) throughout. There are no non-numeric and no negative amounts. The
   2023-24 amount column is defined per stage, not per fiscal year (minor m7).
2. **Left out (the auditor's own classification of every distinct state cell; no cell unmatched):**

| Year | Total amount (MXN) | Several states | Blank / Sin Datos / No aplica | Abroad (Extranjero, Cuba) | Left out |
|---|---|---|---|---|---|
| 2021 | 841,002,821.18 | 179,591,375.27 | 0 | 0 | 21.35% |
| 2022 | 1,135,593,909.02 | 224,914,128.39 | 26,242,800.00 | 509,073.80 | 22.16% |
| 2023 | 1,389,760,197.85 | — | 57,602,655.18 | 5,428,676.60 | 4.54% |
| 2024 (not used) | 1,266,719,551.11 | — | 54,613,962.57 | 5,428,676.60 | 4.74% |

   These match `secihti_funding_audit.json` and the layer caveat ("about 22% … 5% of 2023").
3. **2024 repeat: confirmed, and leaving 2024 out is justified.** 942 projects with a payment (82.33% of the 2024
   amount) have exactly the same 2023 rows: same project, stage and amount. Counting row tuples gives the same
   82.33%. Of the 2,513 projects in both tables, 2,509 have the same stage. The same tests on 2021→2022 and
   2022→2023 give 0.0% of the amount, even though 712 and 2,738 projects recur. No year has within-year duplicate
   rows. Counting 2024 would count most of 2023 twice. Dropping only its repeated rows would keep an unexplained 18%
   of the amount whose meaning (new stage or restatement) is unknown. Leaving the year out is the conservative
   choice. It is logged for SECIHTI to confirm.
4. **Pesos per person (annual mean 2021-2023 / mean CONAPO 2021-2023)** match for all 32 states:

| State | Mean paid per year (MXN) | Mean pop. 2021-2023 | Auditor | Published / web |
|---|---|---|---|---|
| Aguascalientes | 29,781,424.42 | 1,491,536.7 | 19.97 | 19.97 / 19.97 |
| Chiapas | 13,457,097.88 | 5,864,929.0 | 2.29 | 2.29 / 2.29 |
| Ciudad de México | 331,386,686.30 | 9,243,976.7 | 35.85 | 35.85 / 35.85 |
| Jalisco | 34,305,863.96 | 8,652,314.7 | 3.96 | 3.96 / 3.96 |
| Nuevo León | 10,811,609.17 | 6,098,185.7 | 1.77 | 1.77 / 1.77 |

5. **Aliases: correct.** Short or misspelled names: COAHUILA / Coahuila, ESTADO DE MEXICO / Estado de México /
   ESTADO DE MÉXICO, VERACRUZ / Veracruz, MICHOACAN / Michoacán / MICHOACÁN, CDMX, CUIDAD DE MÉXICO, Aguacalientes,
   HODALGO, San Luis. Capitals written alone: only Cuernavaca (2021, 0 MXN; 2022, 7,029,418.88 MXN, beneficiary
   INSP) and HERMOSILLO (2022, 0 MXN, CIAD) occur. The "monterrey" and "guadalajara" aliases never match a
   single-state cell. They are harmless but unused. Note that INSP and CIAD are multi-state bodies under the science
   rule, but here the cell names the place where the project is carried out, so mapping a city to its state is right.
6. **PDF cross-check: confirmed.** The auditor's own extraction finds the same 9 project ids in
   `Proyectos_CRIP_2022-2024.pdf` and the same 2 in `Proyectos_DGSNIC_2026.pdf` as the audit file. The table
   lookups are identical: C-10/2022 appears in 2022 at 89,998,000; C-274/2023 appears in 2023 and 2024 at
   16,478,582.34 each, itself an instance of the 2024 repeat; the other 9 ids are in no table.

Extra checks:
- The state definition changes between 2022 and 2023. For projects present in both tables, only 0.51% of the 2023
  amount (1,204,300 MXN) moves to a different state, so the mixed definition barely matters.
- Single projects dominate some states (minor m6): Aguascalientes 78.7% of its 3-year sum is one 2023 INFOTEC row
  (its funding percentile is 95.3); Baja California 63.5% one CICESE row; Chihuahua 59.0% one CIMAV row.
- The funding indicator decides the state outcome in 2 of 32 states. Baja California Sur goes from "Low / no clear
  break" to "Science ahead of startups" without it, and Durango goes to "Growth ahead of research".

**Science layer with funding: may keep displaying** (states only; metros N/A), subject to M1 and M2 below.

## 6. Innovation chain by state (O17)

The auditor's re-implementation of SPEC §5.2-5.3 reproduces every published stage score (±0.01) and every outcome
for all 32 states and all 70 scored metros. `web/public/data/scores.json` equals `data/processed/scores/*.json`. No
state uses the PCT stand-in. State outcomes: 11 Low / no clear break, 10 Science ahead of startups, 6 Startups ahead
of scaleups, 3 Growth ahead of research, 2 Chain works.

| State | Science | Patents | Startups | Scale-up | Break | Outcome |
|---|---|---|---|---|---|---|
| Aguascalientes | 64.84 (51.56, 57.81, 95.31, 54.69) | 70.31 | 92.19 | 70.31 | startups→scaleup 21.88 | Startups ahead of scaleups |
| Jalisco | 53.91 (60.94, 45.31, 48.44, 60.94) | 98.44 | 54.69 | 64.06 | patents→startups 43.75 | Science ahead of startups |

Metros: all 70 are "not computable". The Patents stage is null with `patents_per_100k: na` everywhere, and
`missing_stages` always includes `patents` (plus `science` where the metro has no science score). **Confirmed.**

## 7. Suggestion form (O2), security read

| Check | Result |
|---|---|
| Off unless `SUGGEST_ENABLED` and both secrets are set | **Pass.** `index.ts` `suggest()` returns 404 unless `SUGGEST_ENABLED === "true"` and `GITHUB_TOKEN`, `TURNSTILE_SECRET` and `GITHUB_REPO` are all set. `wrangler.jsonc` ships `"SUGGEST_ENABLED": "false"`. |
| Turnstile before any GitHub call | **Pass.** `handleSuggest` order: validate → rate limit → daily cap (KV read) → `siteverify` → only on `success` the GitHub calls. A failed Turnstile returns 403 with no GitHub request. |
| No mentions, no issue references, no break-out | **Pass for the cases named.** `quiet()` inserts U+200B after every `@` and between `#` and a digit (bytes `e2 80 8b` confirmed). Free text is block-quoted line by line after `\r`/`\r\n` normalisation, so Markdown cannot leave the quote. Title, place and credit are single-line (newline rejected) and quieted. The source is an `http(s)` URL re-serialised by `URL` (`<`, `>` percent-encoded) inside `<…>`. Remaining gaps are minor (m10). |
| Nothing logged | **Pass.** No `console` call in `web/worker/src` outside tests. `observability.enabled: false`. The IP is used only as a truncated SHA-256 rate-limit key. GitHub errors are swallowed into `502 "github"`. |
| Token never echoed | **Pass.** The token is sent only in the `Authorization` header to `https://api.github.com/repos/${GITHUB_REPO}/…`. Responses carry only `{ok, number, url}` or `{ok:false, error}`. The thrown error text (method, path, status) is never returned. |
| Tests | 8/8 pass. There is no `.github/workflows`, so committed submissions trigger no CI. |

---

## Findings

### Critical

None.

### Major

**M1. OpenAlex works-filter counts disagree with OpenAlex's own institution summaries, and some regions swung 40-60% in one day.**
Evidence (`qa/audit4/out/a02_openalex.json`, `distinct_outside_bounds`): a region's distinct count must lie between
the largest own-works count of its queried institutions and their sum (`counts_by_year` 2021-2025). 29 metros and 1
state break this bound:
- Below the largest single institution: León 11.1.02 2,315 < Universidad de León 2,734; Los Mochis 25.2.02 601 <
  1,135; Reynosa 28.1.01 103 < 196; Huauchinango 66 < 101; Teziutlán 98 < 149; Zacatecas-Guadalupe 3,318 < 3,808;
  state 32 Zacatecas 3,455 < 3,808; also Chilpancingo, Colima, Ensenada, Juárez and others.
- Above the sum: Tijuana 1,941 > 1,933; Chetumal 1,089 > 1,043; Matamoros 157 > 106; Orizaba 504 > 494; Piedras
  Negras 12 > 6; Sabinas 8 > 2.

Against the 2026-12-07 build (git HEAD): León 3,992 → 2,315 (−42%), Los Mochis 1,050 → 601 (−43%), Reynosa 249 → 103
(−59%), Huauchinango −33%, Teziutlán −26%, Matamoros +51%. `data/ISSUES.md` (2026-12-08) records the León case
(227 vs 2,734 for Universidad de León) and keeps the works-filter counts as "its method". The method is consistent.
But a displayed per-100k figure that moves by half overnight, for reasons inside OpenAlex, is not stable enough to
show without a note, and the science stage feeds the chain.
Fix: in the builder, flag every region whose distinct count breaks the bounds (or moves more than 25% from the
previous run) and add a value note ("OpenAlex's counts for this place changed sharply between 2026-12-07 and
2026-12-08 and disagree with its institution summary"). Re-fetch after OpenAlex's next snapshot and keep both runs
in the manifest. Report the case to OpenAlex. Do not substitute summary counts.

**M2. OpenAlex geocodes place two government bodies in the wrong state, and their works are credited there.**
- CENAM (`I4387153439`, "National Metrology Center", homepage gob.mx/cenam). OpenAlex `geo.city` is "El Marqués"
  (Querétaro), but the coordinates (16.7947, −99.8209) and `geo.region` say Guerrero. Its 111 own works 2021-2025
  are queried in Acapulco 12.2.02 and state 12. Acapulco publishes 401 distinct works and 50.84 per 100k. Without
  CENAM it would be as low as 290 (36.8 per 100k, −28%), and its percentile 25.78 → 24.22. Querétaro metro and
  state are undercounted by the same works.
- COVEICYDET (`I4405259205`, the Veracruz state science council) is geocoded in Cuauhtémoc, Chihuahua. Its 28 works
  are counted for state 08 (Chihuahua) instead of 30 (Veracruz).

The point-in-polygon step is correct. The input geocode is wrong, and the register does not cover non-capital
government bodies. Fix: add a geocode-correction register (same form as `government_sites.json`, official address
per entry). Place CENAM in El Marqués, Querétaro (22.1.01, per its own name and city) and COVEICYDET in Veracruz
state (state rule). Add a build check that flags institutions whose `geo.city` and coordinates fall in different
states. `a02b_geocode_region.py` lists 18 queried institutions whose `geo.region` text and coordinates disagree;
most are text errors, but they should be reviewed.

**M3. The UI shows state chain diagnoses and a Patents stage score while `innovation_chain` and `patents_ip` are hidden.**
- `web/src/components/Inspector.tsx:226` renders `<Chain>` for every state with no layer check. With this bundle
  each state shows four stage scores, including Patents (IMPI percentile), and a diagnosis. For example,
  Aguascalientes shows "Startups ahead of scaleups".
- `FieldGuide.tsx:86` counts outcomes over metros and states, so the six diagnosis chips now show 32 state
  diagnoses. Next to them, the status text (`guide.ts:88`) still says "no region has a diagnosis yet".
- `score_pipeline.GATED` does not include `patents_per_100k → patents_ip`. This contradicts the audit-2 MJ2 rule
  ("a hidden layer's values never enter a score").
- The committed build (HEAD) had every state "not computable", so this is new in the working copy and would ship at
  the next deploy.

The Ask corpus does gate chain cards on `innovation_chain.display` (`web/worker/corpus/cards.ts:64`). Fix: render
`Chain` only when `layers.innovation_chain.display`, and show the Patents stage only when `patents_ip` displays. Add
`patents_per_100k: "patents_ip"` to `GATED`. Make the Field Guide status text level-aware (states have a diagnosis;
metros are not computable at Patents). The verdicts below allow both layers by state, so this becomes a consistency
fix, but it must land with them.

### Minor

- **m1.** INECC is "credited" to 09.1.01 and 09 but is in neither query (outside the top 100 by output; 36 works).
  Fix: list credited bodies that fell below the cap as "credited, not counted (coverage cap)", or always include
  register-credited bodies in the query.
- **m2.** The register text "a government record not listed here keeps the national treatment" is inaccurate.
  Government records outside capital metros keep N1's credit-to-place treatment: 6 records, 374 own works (see §2).
  Fix: reword, or add these six to the register with a rule each.
- **m3.** All 28 state-rule entries cite only "state government body (name)". The ruling asks for an official source
  for each. The names were checked and are state bodies. Fix: add each body's official page (state decree, law or
  website).
- **m4.** Stale documentation:
  - SPEC §5.7 N1 says "67 records, 57,354 own works"; the build has 63 / 53,441 (metro) and 35 / 52,596 (state).
  - `docs/STAGES.md` still says Patents is blocked and SECIHTI funding has no open dataset.
  - `LAYER_REASON_ES.innovation_chain` and `.patents_ip` in `web/src/i18n.ts` are stale. They are not shown today,
    because `REASON_ES` covers the current reason.

  Fix: update all three.
- **m5.** `data/manifest.json` replaced the 2026-12-07 OpenAlex entries. The old SHA-256s (`11eea10c…`, `762baba1…`)
  survive only in git history, and the old files are gone. CLAUDE.md asks that no file be overwritten without
  recording the change. Fix: append history entries (old sha, fetched_at) instead of replacing them, and keep the
  previous OpenAlex files (they are small) for comparisons like M1.
- **m6.** Single projects dominate some states' funding. Aguascalientes 78.7% is one 2023 INFOTEC row, Baja
  California 63.5% one CICESE row and Chihuahua 59.0% one CIMAV row. Aguascalientes ranks at the 95.3rd percentile,
  which lifts its Science stage above 60. Fix: add the existing "one agreement is N% of this total" style of value
  note (`valueNote` in `i18n.ts`) when one row exceeds 50%.
- **m7.** The 2023-24 amount column is `mont_minis_etapa` (amount paid for the stage), while 2021-22 report
  `monto_ministrado_en_ejercicio_fiscal`. The caveat calls all three years "paid in each fiscal year". The 2024
  repeat shows that the newer schema is per stage. 2023 does not repeat 2022 (0%), so using it is reasonable. Fix:
  say "2023: amount paid for the stage carried out in 2023" in the note, and include it in the SECIHTI question
  already in ISSUES.md.
- **m8.** IMPI: eight states average under 5 applications a year, and four have a zero year. Fix: add the
  REGPAT-style caveat ("many states rest on few applications, so the order among low values is noise").
- **m9.** The 3D globe hex tooltip (`GlobeView.tsx:348-358`) has no "nearest hex" note, unlike the 2D map and the 4X
  view. Fix: add the same `metro_nearest_hex` test.
- **m10.** Suggestion form hardening. None of these blocks the form.
  - The Turnstile `siteverify` result's `hostname` (and `action`) is not checked against the site.
  - `GH-123` short references and full GitHub issue or PR URLs still create cross-references.
  - The daily cap is a non-atomic KV read-modify-write, so concurrent requests can exceed 40.
  - Pull-request content cannot be deleted by the repository owner (refs/pull/N persists). Unmoderated text becomes
    permanently public under the token owner's account. The owner accepted this design, but a moderation step (a
    queue, or issues, which admins can delete) would reduce the risk.

---

## Verdicts

| Layer / item | Verdict | Reason |
|---|---|---|
| `science` (with SECIHTI funding and the O11/O18 government rule) | **may display** (funding by state only; metros N/A) | The government register is applied as stated (38/39 exact; INECC below the query cap, m1). National totals are excluded at both levels. Raw = processed = web for all 110 regions, and per-100k recomputes. Funding reproduces to the centavo for all 32 states, the left-out shares are as stated, leaving 2024 out is justified (82.33% repeat), and the aliases and PDF cross-check are correct. Conditions: fix M2 (CENAM, COVEICYDET) and add the M1 drift note before the next deploy. |
| `patents_ip` | **may display by state only** | `Inv 3` reconciles exactly for every year (states + abroad = `Total / Total`). The four aliases are right. Per 100k recomputes for all 32 states. Metros are N/A. Add the small-count caveat (m8). |
| `innovation_chain` | **may display by state only** | Stage scores and outcomes recompute exactly for 32 states. No PCT stand-in is used. All 70 metros are "not computable" with Patents missing. Must ship with the M3 fix (UI gating and level-aware copy, `GATED` entry). It inherits the science conditions (M1, M2) through the Science stage. |
| E17 (Atitalaquia nearest hex) | **pass** | No hex centre in 13010 or 13074. (-22,103) is the nearest free hex (4.72 km raw, 4.76 km simplified). 92/92 metros own a hex, no other label changed, figures are member sums only, and the 2D/4X tooltips carry the note (3D lacks it, m9). |
| Suggestion form (O2), security read | **pass** | Off by default and needs all three settings. Turnstile is checked before any GitHub call. Mentions and `#n` are neutralised, and text cannot leave its quote. Nothing is logged and the token is never echoed. Hardening items in m10. |

Counts: **0 critical, 3 major, 10 minor.**
