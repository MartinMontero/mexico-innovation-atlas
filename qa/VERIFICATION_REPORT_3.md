# Verification Report 3 — Mexico Innovation Atlas (changes of 2026-12-08: E16, E15/m10–m11, E5)

- **Date:** 2026-12-08 (audit run about 09:50–10:35 UTC)
- **Auditor:** independent AI agent, fresh context; did not write the builders; not a human review.
- **Object audited:** the files on disk, pinned by SHA-256 in `qa/audit3/out/sha256_at_audit.txt` (for example
  `data/processed/metrics/cma.json` `86bb0a53…`, `er.json` `c1812b36…`, `data/processed/hex/hex_national.json`
  `edda8ac9…`, `web/public/data/regions.json` `29a3ebf6…`, `layers.json` `239653c9…`, `data/manifest.json`
  `148db2f9…`). The web bundle was built `2026-12-08T08:18:11+00:00` (provenance.json `built_at`).
  **Note:** `pipeline/builders/metrics.py`, `findings.py`, `web/src/i18n.ts` and `godot/scripts/i18n.gd` were edited
  at about 10:23–10:24 UTC, after that build and during this audit. The processed files and the bundle audited here
  were therefore built by the earlier code (see MJ1).
- **Result:** **0 Critical, 1 Major, 4 Minor.** Every figure checked re-derives from `data/raw/` with 0 mismatches:
  9 successor parents, 30 metro values (10 per metro × 3 metros), 22,697 + 8,125 hex labels, 32 × 2 year-labelled state rates, 32 ENDUTIH values and notes.
- **Tests:** `.venv/Scripts/python -m pytest pipeline/verify -q` → **103 passed** (71.5 s).

## 1. Scope

1. **E16, municipalities created after 2020** (`pipeline/builders/mx_boundaries.py`, `metrics.py`;
   `data/processed/metro/successors.json`): the parent derivation, and the successor-affected metro metrics of
   02.2.03 Mexicali, 24.1.01 San Luis Potosí and 25.2.01 Culiacán.
2. **E15/m11, hex labels** (`pipeline/builders/hexgrid.py`; `data/processed/hex/*.json`, `web/public/data/hex_*.json`),
   and **E15/m10, year labels** of `gdp_per_capita` and `research_chairs_per_100k`.
3. **E5, ENDUTIH 2024** `household_internet_pct_2024` (`er.json`, `pr.json`, `cma.json`, `regions.json`,
   `layers.json`, `data/manifest.json`, `web/src/i18n.ts`, `web/src/shown.ts`, `godot/scripts/i18n.gd`,
   `godot/scripts/inspector.gd`).

## 2. Method

Scripts written for this audit; `pipeline.builders` was not imported. Builder code was read to learn the stated
definitions, then each figure was recomputed from `data/raw/` with independent code. No network. Run from the repo root
with `.venv/Scripts/python -I -X utf8 <script>`; logs and JSON outputs are in `qa/audit3/out/`.

| Script | What it does |
|---|---|
| `qa/audit3/common.py` | Reads MG 2024 `00mun` from the zip with pyshp (unsimplified, `make_valid` only if invalid), ITER 2020 rows, DMS parser |
| `qa/audit3/c01_successors.py` | Successors = MG 2024 keys with no ITER 2020 municipal total (`LOC == "0000"`, `MUN != "000"`, `ENTIDAD != "00"`). All 189,432 ITER localities (LOC not 0000/9998/9999) projected to the MG CRS and tested with `covers` (boundary inclusive) against every successor polygon in any state. Parent, share, join (share ≥ 0.5 and parent a published member) |
| `qa/audit3/c02_successor_metrics.py` | CE 2024 (exact `CODIGO == "TOTAL DE SECTOR"`, `ID_ESTRATO == ""`; KI = sector 51 + sector 54 + subsector 334 rows), raw CONAPO `pobproy_quinq1.csv` (HOMBRES + MUJERES), DENUE (101–250 and 251+ people, CODIGO_ACT not 61/62/93), OpenAlex metro file; members-only values; CONAPO municipal-vs-state partition; ITER 2020 on 2020 members; OpenAlex institutions geocoded in successor polygons |
| `qa/audit3/c03_hex_labels.py` | Every hex centre (national + 4 insets) → MG CRS → STRtree `covered_by` on unsimplified `00mun`; cd, pr, er, cma checks; metros with hexes; web columns vs processed by (q, r) |
| `qa/audit3/c04_endutih.py` | ENDUTIH `Indicadores` percentage block, Internet columns, exact Spanish names keyed by INEGI state code; values, notes, metros, manifest SHA-256, layer caveat |
| `qa/audit3/c05_year_labels.py` | `gdp_per_capita` = PIBPM[2024<R>] / CONAPO state[stated year]; `research_chairs_per_100k` = research_chairs / CONAPO state[2026]; other years tested |
| `qa/audit3/c06_notes.test.ts` | Feeds the notes in the published `regions.json` to the real `valueNote()` (run from `web/`: `npx vitest run --root .. qa/audit3/c06_notes.test.ts`) |

## 3. Results by change

### 3.1 E16 — successors

**Parent derivation (c01, `out/successors_audit.json`).** MG 2024 has 2,478 municipalities and ITER 2020 has 2,469
municipal totals. Every ITER key exists in MG 2024. The 9 MG keys without an ITER total are listed below. My
independent derivation matches `successors.json` exactly: parent, share, population inside, and every
`by_2020_municipality` locality count and population (0 differences). Coordinates parsed for all 189,432 localities,
and no locality inside a successor has a non-numeric POBTOT.

| Successor | Parent (2020) | Share | 2020 pop inside | Joined metro | Other member metros losing territory |
|---|---|---|---|---|---|
| 02007 San Felipe | 02002 Mexicali | 0.9714 | 20,323 | 02.2.03 Mexicali | 02.2.02 Ensenada (582 people) |
| 04013 Dzitbalché | 04001 Calkiní | 1.0 | 16,573 | — | — |
| 12082 Las Vigas | 12053 San Marcos | 1.0 | 9,942 | — | — |
| 12083 Ñuu Savi | 12012 Ayutla de los Libres | 1.0 | 11,143 | — | — |
| 12084 Santa Cruz del Rincón | 12041 Malinaltepec | 1.0 | 7,124 | — | — |
| 12085 San Nicolás | 12023 Cuajinicuilapa | 1.0 | 7,011 | — | — |
| 24059 Villa de Pozos | 24028 San Luis Potosí | 1.0 | 19,318 | 24.1.01 San Luis Potosí | — |
| 25019 Eldorado | 25006 Culiacán | 1.0 | 36,332 | 25.2.01 Culiacán | — |
| 25020 Juan José Ríos | 25011 Guasave (not a member) | 0.7741 | 38,528 | — (correct) | 25.2.02 Los Mochis (25001 Ahome: 6,332 people) |

The expected joins are confirmed: 02007 → 02.2.03, 24059 → 24.1.01, 25019 → 25.2.01. 25020 is correctly not joined.

**Metro metrics (c02, `out/successor_metrics_audit.json`).** Members are the published members
(`crosswalk.json`) plus the joined successors. All values match the published values exactly, and the bundle
(`regions.json`) carries the same records.

| Metro | Metric | Re-derived = published | Members only (before E16) |
|---|---|---|---|
| 02.2.03 Mexicali | business_locations_per_1k | 31.53 (34,505 UE / CONAPO 2023 1,094,500 = 1,073,930 + 20,570) | 31.15 |
| | ki_business_locations_per_1k | 1.09 | 1.094 |
| | large_employer_locations_per_10k | 3.068 (344 = 340 + 4) | 3.089 |
| | science_works_per_100k | 595.94 (6,521 works / mean 1,094,229.2) | 607.36 |
| 24.1.01 San Luis Potosí | business_locations_per_1k | 42.8 (56,297 UE) | 39.44 |
| | ki_business_locations_per_1k | 1.219 | 1.186 |
| | large_employer_locations_per_10k | 3.62 (495 = 417 + 37 + 41) | 3.32 |
| | science_works_per_100k | 563.78 | 563.78 (unchanged: CONAPO has no 24059) |
| 25.2.01 Culiacán | business_locations_per_1k | 40.37 (42,918 UE) | 38.69 |
| | ki_business_locations_per_1k | 1.146 | 1.127 |
| | large_employer_locations_per_10k | 2.204 (243 = 241 + 2) | 2.186 |
| | science_works_per_100k | 439.54 | 439.54 (unchanged: CONAPO has no 25019) |

Also confirmed: population_2025, population_mean_2021_2025 and business_locations match.

- **KI definition:** the `metrics.py` docstring and code define KI as SCIAN 51 + 54 + subsector 334, counting CE
  economic units. Re-derived from the sector and subsector rows with `ID_ESTRATO == ""`. No KI cell was blank in the 7
  municipalities involved (for example 02007 has 51: 3 and 54: 15; 24059 has 334: 1, 51: 6 and 54: 37).
- **Consistency of numerators and denominators.**
  - CE 2024 and DENUE 11/2026 publish 02007, 24059 and 25019 as separate municipalities. A metro numerator therefore
    misses them unless they are added.
  - CONAPO's municipal file sums exactly to the CONAPO state totals for 02, 24 and 25 in 2020, 2023, 2025 and 2026
    (difference 0.0). The file is a partition, so nothing is counted twice.
  - CONAPO lists 02007 separately. Mexicali 2020 is 1,046,999 and San Felipe 2020 is 20,391. ITER Mexicali 2020
    (old boundary) is 1,049,792, of which 20,323 now lie in San Felipe. CONAPO's 02002 therefore excludes San Felipe,
    and adding 02007 is correct.
  - CONAPO does not list 24059 or 25019. Its 24028 (931,276 in 2020) and 25006 (1,025,957) include their people.
  - Before E16, the San Luis Potosí and Culiacán rates divided a numerator without the successor by a denominator
    with it. After E16 the numerator and denominator cover the same territory in all three metros.
  - No establishment can be counted twice: every CE row and DENUE row carries a single municipal key.
  - No OpenAlex institution is geocoded inside 02007, 24059, 25019 or 25020. The OpenAlex numerator was computed on
    the pre-E16 metro polygons, which is numerically equivalent.
  - Mexicali's science rate falls from 607.36 to 595.94 because the territory grows with no new institutions. This is
    consistent.
- **2020 census values use only the 2020 members:** population is 1,049,792 / 1,243,980 / 1,003,530 (ITER sums of
  02002; 24028 + 24035; 25006). household_internet_pct is 68.59 / 66.89 / 62.46 (VPH_INTER / TVIVPARHAB over the same
  members). Both match.

### 3.2 E15/m11 — hex labels (c03, `out/hex_labels_audit.json`)

| Grid | Hexes | Centre in no municipality | In >1 | cd ≠ polygon | pr ≠ cd[:2] | er ≠ pr | cma ≠ metro(cd) | Web mismatches |
|---|---|---|---|---|---|---|---|---|
| national 10 km | 22,697 | 2 | 0 | 0 | 0 | 0 | 0 | 0 (22,697 matched by q, r) |
| inset centro | 2,759 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| inset bajío | 2,724 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| inset noreste | 2,093 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| inset occidente | 549 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- The 2 centres that fall in no municipality are on the Baja California Sur coast, at (q, r) = (−202, 201) and
  (−225, 208). They are labelled 03002, and lie 7.5 m and 3.8 m from that polygon (nearest-fill), which is correct.
- metro(cd) uses the published members plus my own successor joins. Successor hexes: 02007 has 131 national hexes, all
  labelled 02.2.03; 24059 has 2 national and 8 bajío; 25019 has 8.
- **91 of 92 metros own at least one national hex.** 13.3.03 Atitalaquia (ZC) owns none; see m4.
- All 92 metros have a `cities` entry.

### 3.3 E15/m10 — year labels (c05, `out/year_labels_audit.json`)

- `gdp_per_capita`: all 32 states are labelled `2024 / pop 2024`. Each value equals round(1e6 × PIBPM `2024<R>` /
  CONAPO state mid-year 2024), and no other year from 2019 to 2026 reproduces any of the 32 values. `er.json`,
  `pr.json` and both bundle copies are identical.
- `research_chairs_per_100k`: all 32 states are labelled `2026 / pop 2026`. Each value equals round(1e5 ×
  research_chairs / CONAPO 2026, 2).
  - For Guerrero, 2019 and 2023 also give 12.76 because Guerrero's population is nearly flat. The stated year still
    reproduces the value.
  - The SNII counts themselves were taken from the published `research_chairs` values. Audit 2 re-derived them from
    the raw register.

### 3.4 E5 — ENDUTIH 2024 (c04, `out/endutih_audit.json`)

**Values and notes.**
- The percentage block starts at the row titled "Indicadores de precisión del porcentaje…". The Internet column
  headers were asserted: Estimación, Error estándar, Coeficiente de variación (%), Límite inferior, Límite superior.
- All 32 values (estimate rounded to 1 decimal) and all 32 notes (CV and 90% interval at 1 decimal) match `er.json`
  and `regions.json`. Status is `ok`, year `2024`, `is_estimated: false`.
- No estimate lies within 0.002 of a rounding half, so the rounding is unambiguous.
- Every interval equals the estimate ± 1.645 SE. CV ranges from 1.06% to 4.19% (all "Alta" precision by INEGI's own
  key). Values range from 50.7 (Chiapas) to 84.4 (Ciudad de México).

**State names.** The table uses the same text as the MG 2024 names. "Coahuila de Zaragoza" 83.1, "México" 76.7,
"Michoacán de Ocampo" 67.7 and "Veracruz de Ignacio de la Llave" 64.0 match exactly, accents included. No aliasing is
needed.

**Metros and `pr.json`.**
- All 92 metros have `status: na` with the note "ENDUTIH is representative by state, not by metropolis".
- `pr.json` does not carry the metric, which is acceptable.

**Manifest.** Entries 73 and 74 are `2024_h2ed110.xlsx` and `2024_h2ed220.xlsx`, both HTTP 200. For each:
- `source_url` points to `inegi.org.mx/contenidos/programas/endutih/2024/tabulados/`.
- `data_year` is `2024`.
- The SHA-256 (`5c68752b…a7122`, `e9489b9b…bac4d`) and byte counts match the files.
- `provenance.json` lists h110 with the same hash.

**Layer caveat.** The `digital_access` caveat describes the metric accurately:
- states only, a survey estimate with its CV and interval;
- a different instrument from the 2020 Census, "not a measured trend";
- metros without a 2024 value.

ENDUTIH's percentages are of all households ("Proporciones respecto del total de hogares"), while the census share is
of inhabited private dwellings. The label "Households with internet, 2024 survey (%)" and the "different instrument"
wording cover this. See m3 for the audit tag.

**Display code.**
- `valueNote` (`web/src/i18n.ts`) and `value_note` (`godot/scripts/i18n.gd`, outside the generated block, so
  `gen_i18n.mjs` will not overwrite it) use the same regex `CV ([\d.]+)%, 90% interval ([\d.]+)-([\d.]+)%`.
- Run against the 32 published notes, `valueNote` gives exactly "survey: CV a%, 90% interval b–c%" / "encuesta: CV a
  %, intervalo al 90 %: b–c %" for every state (c06).
- The GDScript twin has the same logic: `float()` of the captured strings and `num(…, 1)`.
- The metric is in `ER_SECTIONS.economy` (`web/src/shown.ts`) and in the state economy list in
  `godot/scripts/inspector.gd`. Both map it to the `digital_access` layer and give it 1 decimal.

## 4. Findings

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| MJ1 | **Major** | The built bundle does not disclose the successors (see below) | c06 output (`qa/audit3/out/c06.log`, lines 40–42); file times in the header |
| m1 | Minor | Los Mochis (25.2.02) rates are slightly low for the territory lost to Juan José Ríos (see below) | `out/successors_audit.json` 25020; CE `tr_ce_sin_2024.csv` E04 020 |
| m2 | Minor | Successor wording understates what Mexicali's San Felipe enters (see below) | `cma.json` 02.2.03; `metrics.py` `build_metros` |
| m3 | Minor | Audit tags on the layers name the wrong report (see below) | `layers.json`; `emit.py` `AUDIT_VERDICTS` |
| m4 | Minor | Atitalaquia has no national hex, contrary to the stated expectation (see below) | `out/hex_labels_audit.json`; `git show HEAD:web/public/data/hex_national.json` |

**MJ1 (Major): the bundle does not show the successor note.**
- The successor note in `cma.json` and `regions.json` reads "plus 02007 (created after 2020 from a member; counted in
  2023-2026 sums)". The same pattern applies to 24059 and 25019.
- The display regex in `web/src/i18n.ts` / `godot/scripts/i18n.gd` expects "plus …, created after 2020 from a member;
  counted in 2023-2026 figures". The real `valueNote()` returns `null` for all three bundle notes.
- As a result, neither the web Inspector nor Godot tells the reader that the Mexicali, San Luis Potosí and Culiacán
  rates include a post-2020 municipality, while "Municipalities" shows 1 / 2 / 1. San Luis Potosí's rate moved from
  39.44 to 42.8.
- Cause: `metrics.py`, `i18n.ts` and `i18n.gd` were edited at about 10:24 UTC, after the 08:18 UTC build. The current
  code would write "plus San Felipe (02007), created after 2020 from a member; counted in 2023-2026 figures", which the
  regex matches.
- **Fix:** re-run `pipeline.builders.run_phase3` and the web/Godot builds, then re-run `c06_notes.test.ts`.

**m1 (Minor): Los Mochis rates are about 2–3% low.**
- 25020 Juan José Ríos took 16.4% of its 2020 population (6,332 people) from 25001 Ahome, Los Mochis's only member.
  It is correctly not joined.
- CE 2024 and DENUE count 25020 separately (CE 1,568 units), so the Los Mochis numerator lacks that part.
- CONAPO has no 25020 key, so the Los Mochis denominator still includes those people.
- Business rates (41.55 per 1,000) are therefore biased low by an estimated 2–3%. This is a population-share
  apportionment for sizing only, not a published figure.
- The bias is disclosed in `docs/MISSING_WORK.md` E16 but not on the region record.
- Ensenada's 582 people moved to San Felipe are consistent, because CONAPO lists 02007.

**m2 (Minor): the successor wording understates San Felipe's reach.**
- The note says the successor is counted in "2023-2026 sums" (bundle) or "2023-2026 figures" (current code).
- For Mexicali, CONAPO lists 02007, so San Felipe is also in `population_2025` and `population_mean_2021_2025`, and
  therefore in `science_works_per_100k` (607.36 → 595.94).
- Those records' source reads "(sum of member municipalities)".
- For San Luis Potosí and Culiacán this is moot, because CONAPO never split them out.

**m3 (Minor): the layer audit tags cite Report 2.**
- `layers.json` `digital_access` (and `business_density`) carry "independently audited … (qa/VERIFICATION_REPORT_2.md
  (2026-12-08))".
- Report 2 predates and does not cover ENDUTIH 2024 or the E16 metro changes.
- The tags should cite this report once its verdicts are accepted.

**m4 (Minor): Atitalaquia has no national hex.**
- The audit brief expects every one of the 92 metros to have at least one hex. In fact 13.3.03 Atitalaquia (ZC;
  members 13010, 13074) owns 0 national hexes; no national centre falls in either member.
- This predates the change: the HEAD bundle also had 0 hexes for it, and audit 1 recorded it as informational.
- It owns 4 hexes in the centro inset. Its city marker sits on a 13005 hex 4.76 km away (cma None), as `hexgrid.py`
  allows for metros smaller than a hex.

**Informational (no finding).**
- The CE KI sum treats an absent or blank sector cell as 0 (`or 0` in `metrics.py ce_sum`). In the 7 municipalities
  audited here no KI cell was blank, so it has no effect on these values. It was not re-checked for the other 89 metros
  in this audit.
- The two coast centres of §3.2 are correctly filled.
- Guerrero's chairs rate coincides across years, as noted in §3.3.

## 5. Verdicts

| Change | Verdict | Basis |
|---|---|---|
| E16 successors (parents, joins, metro rates of 02.2.03, 24.1.01, 25.2.01) | **may display**, after MJ1 is closed by a rebuild so the successor note renders | Parents and all 30 checked values re-derive; numerators and denominators cover the same territory; no double count; 2020 census values on 2020 members |
| E15/m11 hex labels | **may display** | 0 label mismatches in 30,822 hexes (national + insets); web equals processed; 91/92 metros own a national hex, with a pre-existing, disclosed exception (m4) |
| E15/m10 year labels | **may display** | The stated population year is the denominator for all 32 × 2 rates |
| E5 ENDUTIH 2024 | **may display** | 32/32 values and notes; names; metros N/A; manifest hashes; caveat accurate; display parsing verified on the real notes (tag fix m3) |

## 6. Limits

- The audit covers the files pinned in `qa/audit3/out/sha256_at_audit.txt`. Code changed during the audit (MJ1), so a
  rebuilt bundle needs at least `c02`, `c03`, `c04` and `c06` re-run; they are deterministic and take a few minutes.
- Only the three successor-joined metros were re-derived for E16 (and Los Mochis and Ensenada inspected).
  Scores (`data/processed/scores/cma.json` changed), findings and the Ask corpus were not re-audited.
- SNII counts were not re-derived from the raw register here; audit 2 did that. PIBE and CONAPO state values were.
- The Godot `value_note` was checked by reading the code, not by running Godot. The web `valueNote` was run with
  vitest on the real bundle notes.
- The successor method rests on ITER 2020 locality coordinates. A locality that was moved by a later boundary
  rectification is not visible to it.
- Not a human review.

## 7. After the audit (by the builder, 2026-12-08)

| Finding | Change |
|---|---|
| MJ1 | Rebuilt. All five metro notes now render through `valueNote` (web) and `value_note` (Godot; new checks in `godot/tests/run_checks.gd`, 113 passed). `c06_notes.test.ts` now finds 5 notes, not 3, because of the m1 fix; every one renders. |
| m1 | Ensenada and Los Mochis carry a note naming the territory lost to a successor outside them and its 2020 population (582; 6,332). |
| m2 | The note says "counted in every figure after 2020"; CONAPO-based records of a metro with a successor say "sum of member municipalities and post-2020 successors". |
| m3 | Layer `audit` keys and the visible "independently audited" caveat name report 3 for economy_gdp, business_density, digital_access, terrain and science. |
| m4 | Fixed after this report (MISSING_WORK E17): a metro with no hex centre takes the nearest hex outside every metro, disclosed in the grid meta and tooltip. Atitalaquia now owns hex (-22, 103) in 13005; 92 of 92 metros own a national hex. Not re-audited. |

Re-run on the rebuilt bundle: `c02_successor_metrics.py` "mismatches: none"; `c03_hex_labels.py` 0 label mismatches
(national and four insets; 91 of 92 metros own a national hex, m4); `c04_endutih.py` 32 values, notes and hashes match.

