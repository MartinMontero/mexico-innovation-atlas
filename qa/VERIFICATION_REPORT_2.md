# Verification Report 2 — Mexico Innovation Atlas (re-audit of the rebuilt bundle)

- **Date:** 2026-12-08 (audit run 07:10–07:40 UTC)
- **Auditor:** independent AI agent, fresh context; did not write the builders; not a human review. The first report
  (`qa/VERIFICATION_REPORT.md`) is left untouched and no longer applies: the bundle was rebuilt.
- **Object audited:** `web/public/data/*.json` built `2026-12-08T07:07:24+00:00` (provenance.json `built_at`), pinned by
  the SHA-256 values in `qa/audit2/out/bundle_sha256_at_audit.txt` (for example `regions.json` `04874614…f0`,
  `layers.json` `24c487d7…9a`, `findings.json` `c8787eaf…4e`, `scores.json` `fbdf081c…be`,
  `provenance.json` `27c5f59e…7b`). The same file also pins `data/manifest.json`, `data/processed/inputs/*.json`,
  `web/src/i18n.ts`, `web/src/components/Rankings.tsx` and `godot/scripts/i18n.gd` as read.
- **Result:** **0 Critical, 3 Major, 9 Minor.** Every published figure checked re-derives from `data/raw/` (about 3,500 figure
  comparisons, 0 failures). The two new Major findings are in the frontend (a decimal clamp that misprints the new
  patent rates, and an Inspector path that bypasses layer gating); the third is audit-1 M1, still awaiting the owner.

## 1. Method

Independence rule: every figure was re-derived by scripts written for this audit (or audit-1's own raw readers,
re-run into `qa/audit2/out/`). Builder code was not imported; `pipeline/builders/regpat.py` and `emit.py` were read only
after the auditor's numbers existed, to explain gating. No network. Nothing from `data/raw/` was executed. The REGPAT 7z
archives were streamed through `C:\Windows\System32\tar.exe -xOf` into Python (nothing extracted to disk). No inventor
or SNII member names were written anywhere; outputs hold counts, codes and place names only.

| Script (run from repo root with `.venv/Scripts/python -I -X utf8 <script>`) | What it does |
|---|---|
| `qa/audit2/b00_a01_pdf_text.py`, `b00_a02_crosswalk.py`, `b00_a04_iter.py`, `b00_a05_ce.py`, `b00_a06_denue.py`, `b00_a07_conapo.py` | Audit-1 raw readers re-run with outputs in `qa/audit2/out/`: SEDATU PDF → 92 metros / 421 members; ITER exact totals; Censos Económicos 2024 totals and SCIAN 51/54/334; DENUE 11/2026 101+ excl. 61/62/93; CONAPO state mid-year population |
| `qa/audit2/b01_regpat.py` | Streams all four REGPAT archives (15.1 M PCT and 13.0 M EPO inventor rows; 19.5 M / 19.7 M IPC rows); keeps rows with `ctry_code` MX or `reg_code` ME*; joins prio_year; fractional `reg_share × inv_share` by state and year; global completeness profile by priority year |
| `qa/audit2/b02_snii.py` | SNII 2026-S1 register: counts by `entidad_acreditacion_comision`, level, category, duplicate CVU, multi-state institutions; 2025 S191 file by state |
| `qa/audit2/b03_new_state_layers.py` | ME01–ME32 vs REGPAT_REGIONS.txt labels; 32 PCT + 32 EPO + 32 SNII count + 32 SNII rate vs `regions.json er`; metros N/A with reason |
| `qa/audit2/b04_regpat_unplaced.py` | Scans address/city text of unregionalised Mexican rows in each window for the zero states' names and cities (counts only) |
| `qa/audit2/b05_denominators.py` | CONAPO municipal file (both sexes) → reconciliation with state projections 1990–2040; every metro (92) and state (32) metric incl. the changed denominators, year labels and DENUE counts in notes |
| `qa/audit2/b06_findings.py` | Every number, extreme, ratio and the wording fixes in `findings.json` |
| `qa/audit2/b07_scores.py` | Mid-rank percentiles, stage means, breaks, peer sets (adapted audit-1 a15) |
| `qa/audit2/b08_provenance.py` | SHA-256 of all 97 raw files vs manifest and provenance; manifest fields; source strings; is_estimated; layer gating; year labels (adapted a17) |
| `qa/audit2/b09_members.py`, `b10_features.py`, `b11_insets_canaries.py` | Members/types/states vs PDF; city-hex yields and 25 wonders; insets, 16 canaries, has_capital (adapted a03, a14, a20) |

## 2. Summary of checks

| Check group | Checks | Fail | Verdict |
|---|---|---|---|
| Raw fixity: 97 files vs manifest SHA-256; provenance inputs; no null table_id | 97 + all provenance inputs | 0 | PASS |
| REGPAT state mapping ME01–ME32 vs REGPAT_REGIONS.txt `Up_reg_label` | 32 | 0 | PASS |
| `pct_patents_per_100k`, `epo_patents_per_100k`, all 32 states (er) | 64 | 0 | PASS |
| `research_chairs`, `research_chairs_per_100k`, all 32 states (er) | 64 | 0 | PASS |
| New metrics N/A with a note at all 92 metros | 368 | 0 | PASS |
| CONAPO municipal sum = state projection, every state-year 1990–2040 | 1,632 | 0 (max abs diff 0.0) | PASS |
| Metros: 16 metrics × 92 (1,472 values) + 3 year labels and the DENUE count in the note × 92 (368) | 1,840 | 0 | PASS |
| States: er 17 metrics + pr 4 metrics × 32 (672 values) + 3 year labels × 32 (96) | 768 | 0 | PASS |
| Findings: numbers, extremes, ratios, es + en, wording fixes | 35 | 0 | PASS |
| Scores: 405 indicator percentiles, 408 stage means, 102 break sets; ZC excluded; 70 + 32 scored | 915 | 0 | PASS |
| Members/types/states/peer_set vs PDF (92 metros); 8 interstate | 368 | 0 | PASS |
| City-hex yields = regions.json (no 0 for N/A); 25 wonders same set, order, counts | 393 | 0 | PASS |
| Insets (4) structure; 16 canaries; 32 has_capital | 20 + 16 + 32 | 0 | PASS |
| Hex national and insets | — | — | byte-identical to the audit-1 files (same SHA-256), audit-1 PASS carries over |
| is_estimated true / status estimated anywhere | all records | 0 present | PASS |
| Hidden layers: display false + reason; no audit key on any layer | 16 layers | 0 | PASS |

Value comparisons: 128 (new state layers) + 1,472 (metros) + 672 (states) + 35 (findings) + 405 + 408 (scores) + 368 +
25 (features) = **3,513, 0 failures**, plus 1,632 reconciliation and the structural checks above.

## 3. Re-derived values for the new layers (all 32 states)

PCT: priority years 2019–2023, annual mean of fractional Mexican inventor counts placed in the state ÷ mean CONAPO
mid-year population 2019–2023 × 10⁵. EPO: same with 2018–2022. SNII: members by `entidad_acreditacion_comision`
÷ CONAPO 2026 × 10⁵. "rows" = inventor rows in the window (shows how thin the small-state values are). Every value
equals the published `er` value.

| id | State | PCT rows | PCT /100k/yr | EPO rows | EPO /100k/yr | SNII members | SNII /100k |
|---|---|---|---|---|---|---|---|
| 01 | Aguascalientes | 24 | 0.158 | 10 | 0.128 | 444 | 28.32 |
| 02 | Baja California | 30 | 0.085 | 37 | 0.065 | 1,682 | 40.15 |
| 03 | Baja California Sur | 2 | 0.010 | 2 | 0.010 | 374 | 40.58 |
| 04 | Campeche | 2 | 0.025 | 0 | 0 | 363 | 37.73 |
| 05 | Coahuila | 37 | 0.068 | 25 | 0.042 | 911 | 26.48 |
| 06 | Colima | 8 | 0.128 | 0 | 0 | 401 | 51.97 |
| 07 | Chiapas | 7 | 0.011 | 9 | 0.009 | 776 | 12.55 |
| 08 | Chihuahua | 64 | 0.104 | 67 | 0.117 | 1,126 | 27.55 |
| 09 | Ciudad de México | 475 | 0.380 | 227 | 0.166 | 11,490 | 125.44 |
| 10 | Durango | 12 | 0.046 | 3 | 0.011 | 439 | 22.63 |
| 11 | Guanajuato | 108 | 0.132 | 30 | 0.035 | 1,506 | 22.85 |
| 12 | Guerrero | 0 | 0 | 0 | 0 | 460 | 12.76 |
| 13 | Hidalgo | 10 | 0.023 | 5 | 0.013 | 932 | 27.95 |
| 14 | Jalisco | 800 | 0.661 | 179 | 0.126 | 3,104 | 34.56 |
| 15 | México | 167 | 0.069 | 98 | 0.032 | 2,956 | 16.59 |
| 16 | Michoacán | 14 | 0.026 | 9 | 0.014 | 1,317 | 25.88 |
| 17 | Morelos | 25 | 0.089 | 9 | 0.029 | 1,456 | 70.42 |
| 18 | Nayarit | 27 | 0.046 | 1 | 0.008 | 297 | 22.19 |
| 19 | Nuevo León | 255 | 0.322 | 120 | 0.149 | 2,108 | 32.35 |
| 20 | Oaxaca | 5 | 0.009 | 1 | 0.001 | 697 | 15.95 |
| 21 | Puebla | 87 | 0.094 | 39 | 0.049 | 1,950 | 27.28 |
| 22 | Querétaro | 105 | 0.312 | 134 | 0.292 | 1,294 | 47.91 |
| 23 | Quintana Roo | 6 | 0.054 | 2 | 0.013 | 292 | 13.64 |
| 24 | San Luis Potosí | 50 | 0.115 | 29 | 0.055 | 1,090 | 36.30 |
| 25 | Sinaloa | 25 | 0.138 | 1 | 0.006 | 1,137 | 35.44 |
| 26 | Sonora | 24 | 0.092 | 8 | 0.016 | 1,326 | 41.85 |
| 27 | Tabasco | 15 | 0.089 | 1 | 0.008 | 602 | 24.35 |
| 28 | Tamaulipas | 19 | 0.024 | 36 | 0.042 | 713 | 18.88 |
| 29 | Tlaxcala | 25 | 0.150 | 9 | 0.047 | 349 | 23.83 |
| 30 | Veracruz | 32 | 0.029 | 17 | 0.014 | 1,889 | 23.29 |
| 31 | Yucatán | 19 | 0.083 | 14 | 0.054 | 1,112 | 43.74 |
| 32 | Zacatecas | 0 | 0 | 0 | 0 | 730 | 42.27 |

National REGPAT checks (`qa/audit2/out/regpat_counts.json`, `new_layers_check.json`):

- Mexican fractional counts in the windows: PCT 1,020.4 (unregionalised 91.1 = 8.9 %), EPO 382.5 (17.5 = 4.6 %).
  The layer caveat's "9% of PCT, 5% of EPO" is correct.
- Joins are complete: every PCT number and EPO appln_id with a Mexican inventor has a priority year (0 missing), and no
  key carries two priority years. 0 malformed rows. One exact duplicate PCT row (same application, inventor, region) out
  of 13,323 Mexican rows; negligible and counted the same way by the build.
- Window completeness (global distinct applications by priority year): PCT 2022 269,622, **2023 267,596** (complete),
  2024 153,190 (partial, correctly excluded). EPO 2021 174,443, **2022 169,273** (−3 %, near complete), 2023 90,291
  (partial, correctly excluded). Mexico shows no truncation in the last window year (PCT 2023 178.6 vs 2022 201.9,
  within the 2019–2022 range of 197–235; EPO 2022 79.3 vs 2021 65.7).
- The unregionalised code in the raw data is **`MXZZZ`** (914 PCT / 276 EPO rows), not `MEZZZ` as listed in
  REGPAT_REGIONS.txt and written in docs (m3). Rows with `ctry_code` "ME" (Montenegro, 57 PCT / 39 EPO) share the "ME"
  reg-code prefix; the build correctly filters on `ctry_code == "MX"`.
- Measured zeros: PCT Guerrero and Zacatecas, EPO Campeche, Colima, Guerrero and Zacatecas have **no placed Mexican
  inventor row in the window** (Zacatecas has 31 PCT rows in other years; Guerrero 3). None of the 249 PCT / 52 EPO
  unregionalised in-window rows mentions these states or their main cities (b04). They are true zeros of the placed
  data; the unplaced 9 % / 5 % cannot be ruled out entirely (164 PCT unplaced rows have no city).

SNII checks (`qa/audit2/out/snii_counts.json`): 47,999 rows, 0 duplicate CVU; 2,676 "Sin Institucion" (5.6 %) not
placed, as the caveat says; 45,323 placed in 32 states, every state non-zero. Levels: I 24,107; candidate (C) 12,853
(26.8 %); II 7,475; III 2,632; emeritus (E) 932. Every validity period ends in 2026 or later.

## 4. Changed denominators (CONAPO municipal)

- `data/raw/conapo/municipal/pobproy_quinq1.csv`: 252,450 rows, HOMBRES and MUJERES only, 2,475 municipalities,
  1990–2040. Summed over both sexes and municipalities it equals the CONAPO state mid-year projection exactly for all
  1,632 state-years (max absolute difference 0). Every one of the 421 metro members is present.
- All 92 metros: `population_mean_2021_2025`, `population_2025`, `science_works_per_100k` (78 metros with located
  institutions; 64 ZM/MM ranked), `business_locations_per_1k` and `ki_business_locations_per_1k` with 2023 population,
  `large_employer_locations_per_10k` with 2026 population and the DENUE count stated in the note — all re-derive
  exactly, with matching year labels ("pop 2023", "pop 2026").
- All 32 states: business ratios now divide by CONAPO **2023** (audit-1 m1 fixed, F12), large employers by 2026,
  GDP per person by 2024; all re-derive.
- Six CONAPO municipalities are not in ITER 2020 (02007, 04013, 12082–12085: created after the census). Only 02007
  San Felipe touches a metro (m4).

## 5. Findings

### Critical (0)

No published figure was found wrong, invented, zero-filled, imputed without ≈, or unsupported by a raw file.

### Major (3)

**MJ1. The frontend prints the new patent rates with 2 decimals, not 3, and shows a non-zero value as 0.00.**
Files: `web/src/i18n.ts` (`NF` is built for 0, 1, 2 digits and `num()` clamps with `Math.max(0, Math.min(2, digits))`);
`godot/scripts/i18n.gd` (`num()` does `digits = clampi(digits, 0, 2)`). `decimalsFor` / `decimals_for` return 3 for
`pct_patents_per_100k` and `epo_patents_per_100k`, but the clamp wins. Evidence (from `regions.json`): 27 of 32 PCT and
27 of 32 EPO state values display differently from the published value (Campeche PCT 0.025 → "0.03"), and **Oaxaca
EPO 0.001 displays as "0.00"**, indistinguishable from the four measured zeros (Campeche, Colima, Guerrero, Zacatecas).
The lens legend breaks go through the same `num()`. The comment next to `decimalsFor` states the intent (3 decimals so
small rates are not printed as zero); the code does not achieve it. Audit-1 item "decimals (PCT/EPO 3 decimals)":
**not fixed**. Must be fixed before `intl_patents` gets its audit key.

**MJ2. The Inspector and the score pipeline bypass layer gating (SPEC §5.8).**
Files: `web/src/components/Inspector.tsx` renders `ER_SECTIONS.patentsFunding` (line 217: `pct_patents_per_100k`,
`epo_patents_per_100k`) for every state with no gate, and `ER_SECTIONS.science` (line 209, includes
`research_chairs_per_100k`) whenever `science` displays; `metricShown()` in `web/src/shown.ts` exists but the Inspector
does not call it. `web/public/data/scores.json` `er` ranks `research_chairs_per_100k` for 32 states
(`indicators_ranked`), and it enters the state Science stage score (e.g. Aguascalientes science stage 53.65 = mean of
48.44, 57.81 and SNII 54.69), which `Chain` in the Inspector shows while `layers.json` has `research_chairs.display:
false` "waiting for an independent audit verdict". So, in the audited build, figures of two layers that are formally
hidden were already reachable by users. The figures themselves are correct (§3), and the Ask corpus does respect the
gate (no SNII/REGPAT region figures in `data/processed/chat/corpus.jsonl`), so the practical harm today is nil; but the
gate that is meant to keep unaudited figures off the site does not hold for the Inspector or for stage scores.
Recommendation: gate every `MetricRow` with `metricShown(bundle.layers, k)` and exclude indicators of hidden layers
from stage scores (or gate the score display on them).

**M1 (audit 1, still open). Ruling N1 removes capital-metro government research centres from their own state and
metro.** Unchanged data (`data/raw/openalex/*_distinct_works_2021_2025.json`, same SHA-256 as audit 1). MISSING_WORK
O11 and O18 still ask the owner to rule. The science caveats in `layers.json` and `findings.json` now state the rule
correctly. Until the owner rules, `science` and `ai_talent` display only with this caveat visible.

### Minor (9)

- **m1. Zero wording for REGPAT.** `layers.json` `intl_patents` caveat "a state with no Mexican inventor in the window
  shows a measured 0" should read "no Mexican inventor that REGPAT placed in the state". It also matters that the EPO
  zeros are four states, not one (Campeche, Colima, Guerrero, Zacatecas). No evidence was found that unplaced rows
  belong to these states (b04).
- **m2. Very small counts behind state patent rates.** Sixteen non-zero states rest on ≤ 10 in-window inventor rows
  for PCT or EPO (for example Baja California Sur 2 + 2, Oaxaca 5 PCT / 1 EPO, Nayarit, Sinaloa and Tabasco 1 EPO row). Values are
  correct, but the order among the bottom half is noise. Add a caveat (for example "fewer than about 10 inventor
  records: ordering not meaningful"), or show the underlying annual count in the note.
- **m3. Unplaced code is `MXZZZ` in the data, `MEZZZ` in the docs.** `docs/MISSING_WORK.md` line 142 and the docstring
  in `pipeline/builders/regpat.py` say MEZZZ; REGPAT_REGIONS.txt lists MEZZZ; the inventor files use MXZZZ. The build
  is right (it matches `ZZZ`). Add a test that Montenegro (`ctry_code` "ME") rows can never be placed.
- **m4. Mexicali (02.2.03) loses San Felipe after its split.** Membership is the 2020 municipality 02002; San Felipe
  (02007) was split off later and has its own rows in CONAPO (20,570 in 2023), Censos Económicos (1,056 units) and DENUE
  (4 large employers). Numerator and denominator exclude it consistently (units/1,000: 31.15 vs 31.53 with it, −1.2 %),
  but the 2020 population and internet share (ITER) include the area. Not logged in `data/ISSUES.md`.
- **m5. Metro "population" shown is the 2020 Census.** `regions.json cma.*.population` (ITER 2020) heads the metro
  Inspector and is the default Rankings sort, while every metro ratio now uses CONAPO municipal projections (CONAPO 2020
  is 128.2 M nationally vs 126.0 M in the census). Each value states its year, so nothing is wrong, but the population
  next to the ratios is not their denominator (continuation of audit-1 m10; states show 2025).
- **m6. ≈ rule: residual status-only checks.** `formatMetric` (web) and `format_metric` (Godot) now honour
  `is_estimated` (audit-1 m8 fixed there). Still keyed on `status` only: the "estimated" badge in
  `web/src/components/Inspector.tsx` line 21, `godot/scripts/inspector.gd` line 53, and `compact_population` in
  `godot/scripts/i18n.gd` line 378. No value has `is_estimated: true` today.
- **m7. Stale method docs that also feed the Ask corpus.** `docs/SPEC.md` §5.1 ("metro per-100k waits on CONAPO
  municipal projections"), §5.7 N6, and the §5.8 table (intl_patents / research_chairs "owner download");
  `docs/MISSING_WORK.md` lines 117–118 ("REGPAT not downloaded; builder not written", "SNII register not downloaded").
- **m8. Provenance vintage of PIBE.** `provenance.json` gives PIBE `data_year` "2003-2024" although the file holds
  2025 (P) (remainder of audit-1 m2; the finding text itself is fixed).
- **m9. Audit scope moved during the audit.** `pipeline/builders/metrics.py`, `emit.py`, `owner_inputs.py` and
  `score_pipeline.py` were modified at 07:13–07:15 UTC, after the bundle was built (07:07 UTC) and while this audit ran
  (for example the `innovation_chain` caveat text in `emit.py` no longer matches `layers.json`). The bundle hashes did
  not change (§7). These verdicts apply only to the hashed bundle; a rebuild needs at least b03, b05–b08 re-run.

### Audit-1 items re-checked

| Item | Status in this bundle |
|---|---|
| M2 science caveat contradiction | **Fixed** (`findings.json` science caveat now says multi-campus systems go to the head office; consistent with `layers.json`) |
| m1 F12 state business ratios | **Fixed** (CONAPO 2023; labels "pop 2023") |
| m2 GDP vintage | **Fixed** in the finding ("2024 (revised figures)"); provenance data_year remains (m8) |
| m3 lower bounds | **Fixed** (finding caveat says totals of the largest states are lower bounds) |
| m4 KI wording | **Fixed** ("metrópoli de Oaxaca"; SCIAN 334 described as computer, communication and electronic) |
| m5 Ocotlán note | **Fixed** ("an observed zero: the located institutions here have no 2021-2025 works") |
| m6 Minatitlán note | **Fixed** ("no research institutions with 2021-2025 output located here") |
| m7 manifest table_id | **Fixed** (all 97 entries have a table_id) |
| m8 ≈ rule | **Mostly fixed**; residuals in m6 |
| PCT/EPO 3 decimals | **Not fixed** (MJ1) |
| m9 Rankings columns | **Fixed** (`CMA_COLS` and `PR_COLS` list keys that exist at those levels; GDP per person in the state table) |

### Informational (no finding)

- `research_chairs` fairness: `entidad_acreditacion_comision` is the state of the member's accrediting **campus**, not
  of a head office (UNAM members appear in 19 states, TecNM in 32, IPN in 16; 57 institutions span several states).
  That is a fair basis for "where SNII members work", better than head-office placement. It is not residence.
- Label "SNII researchers" / "Investigadores del SNII": SECIHTI calls all members, candidates included,
  "investigadoras e investigadores"; acceptable because the caveat and every value note say "all levels: candidates,
  levels I-III and emeritus". Candidates are 26.8 % and emeriti 1.9 %; a "levels I–III only" variant would rank states
  differently at the margin and could be offered later.
- `regions.json pr` records carry only six PIBE/CONAPO keys by design; the state lenses read `er` (`web/src/lens.ts`).
- 14 metros have no `science_works_2021_2025` / `ai_works_2021_2025` key (absent, not an `na` record); the Inspector
  shows N/A, as in audit 1.
- The SNII and CONAPO municipal raw files are recorded in the manifest as downloaded "in the owner's own Chrome by
  Claude in Chrome at the owner's request" after the server refused scripts. CLAUDE.md rule 4 says such files are
  "downloaded by the owner in a browser". Data integrity is unaffected (SHA-256 recorded, official URLs); whether an
  agent driving the owner's browser meets rule 4 is for the owner to decide.
- No inventor or member names exist in `data/processed/inputs/*.json` or the bundle (checked).

## 6. Per-layer verdicts

| Layer | Verdict | Reason and conditions |
|---|---|---|
| economy_gdp | **may display** | PIBE 2024 revised levels, GDP per person (CONAPO 2024), mining share (32 states, er and pr) and metro census VACB / VACB per worker (92) re-derive exactly; finding correct. Fix the provenance vintage label (m8) when convenient. |
| business_density | **may display** | Units, KI units per 1,000 (now CONAPO 2023 for states and municipal 2023 for metros) and 101+ per 10k (2026) re-derive exactly for 92 metros and 32 states; finding (Oaxaca 1.93 vs Playa del Carmen 0.50, 3.9×) correct. Mexicali split noted (m4). |
| science | **may display, with the N1 caveat kept visible** | Counts, shares and per-100k (states: CONAPO; metros: municipal projections, new) re-derive; percentiles correct; finding and caveats now consistent. Owner ruling O11/O18 on M1 still pending. |
| ai_talent | **may display, with the N1 caveat** | AI works and shares reproduce the raw counts; < 500 works → N/A. Same attribution rule as science (M1). |
| digital_access | **may display** | ITER VPH_INTER / TVIVPARHAB re-derives for 92 metros and 32 states; finding correct. |
| terrain | **may display** | Hex files are byte-identical to those audited in audit 1 (PASS); insets re-checked. |
| intl_patents | **may display (state only) once MJ1 is fixed; may not display before** | All 64 state values re-derive exactly from the REGPAT archives; mapping, windows and unplaced shares verified; metros N/A with reason. The UI currently misprints the values (MJ1). Also apply m1 wording and preferably m2. |
| research_chairs | **may display (state only)** | All 32 counts and rates re-derive exactly; "Sin Institucion" correctly not placed; basis and label acceptable with the existing caveat (all levels incl. candidates and emeritus). MJ2 should be fixed so that later layers cannot leak, but it does not block this layer. |

Hidden layers without data (innovation_chain, federal_reach, patents_ip, tech_funding, stem_workforce,
venture_capital, cluster_beacons, ai_compute) have `display: false` with a reason and only `blocked`/null values:
**must not display**, as published.

## 7. Bundle hashes

Recorded at audit start in `qa/audit2/out/bundle_sha256_at_audit.txt`; re-checked at the end of the audit
(see the last lines of that file): **unchanged**.

## 8. Limits

- OpenAlex distinct-work counts are API results stored in `data/raw/openalex/`; without network they cannot be
  recounted. Those files are unchanged since audit 1 (same SHA-256), whose placement checks (a18) still apply.
- REGPAT is taken as published by the OECD: the auditor checked the mapping, joins, windows and arithmetic, not OECD's
  own address-to-region assignment (b04 found 3 placed rows whose address text names Colima or Guerrero but were placed
  in Jalisco or Aguascalientes; these tokens are also common street names, so no conclusion is drawn).
- Hex national grid and land cover were not recomputed: the files are byte-identical to audit 1's.
- The frontend was read, not run: no `npm run build`, no browser check; MJ1 and MJ2 are from source reading plus the
  bundle values. `preservation.json` and the Ask Worker were not audited.
- CONAPO 2026 and municipal projections are projections, not counts; the audit checks consistency, not accuracy.

## 9. Changes after this audit (by the builder, 2026-12-08)

Recorded so that a reader knows what the audited bundle and the published one differ in. Displayed data values
did not change; labels, notes, caveats and display code did.

| Finding | Change |
|---|---|
| MJ1 | `num()` in `web/src/i18n.ts` and `godot/scripts/i18n.gd` now allows 3 decimals; PCT and EPO rates show 3 decimals |
| MJ2 | Inspector (web and Godot) shows a value only when its layer displays; scores drop indicators of hidden layers (`score_pipeline.GATED`) |
| m1, m2 | REGPAT caveats: windows, "state only", measured zeros, few-record noise |
| m3 | `regpat.py` docstring: unplaced inventors use code MXZZZ |
| m4 | Not fixed: logged as `data/ISSUES.md` and MISSING_WORK E16 (municipalities created after 2020) |
| m5 | Metro `population_2025` (CONAPO municipal sum) shown, with a note that rates use the numerator's year |
| m6 | The ≈ prefix and estimate badge also follow `is_estimated` |
| m7 | SPEC §5.1, §5.7, §5.8 and MISSING_WORK updated |
| m8 | PIBE vintage label "2003-2025 (2025 preliminary; 2024 latest revised)" in the source and manifest |
| other | SNII value year is "2026" (the source names the first-semester register): "first semester" in the value was read as a superlative by the Ask checker; EDN business births are N/A (national only); `emit.AUDIT_VERDICTS` adds each layer's verdict |

