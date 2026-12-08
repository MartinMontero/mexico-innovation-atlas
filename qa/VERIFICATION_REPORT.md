# Phase 2 Verification Report — Mexico Innovation Atlas

- **Date:** 2026-12-08
- **Auditor:** independent AI agent (fresh context, did not write the builders); not a human review
- **Object audited:** the published bundle `web/public/data/*.json` built `2026-12-07T22:04:49+00:00` (provenance.json),
  pinned by the SHA-256 values in `qa/audit/out/bundle_sha256_at_audit.txt` (for example `regions.json`
  `14206e6a…0510b`, `findings.json` `045ac144…e8874`). Any rebuild changes these hashes and needs a new audit.
- **Result:** **0 Critical, 2 Major, 13 Minor** findings. Every audited figure in the bundle re-derives exactly from
  `data/raw/` (2,322 figure comparisons, 0 failures). The Major findings concern a method choice and a contradictory
  caveat in the Science layer, not arithmetic.

## 1. Method

Independence rule followed: every figure was re-derived by scripts written for this audit under `qa/audit/`, reading
`data/raw/` directly (archives opened in memory with `python -I`; nothing from `data/raw/` executed; no network).
Builder code in `pipeline/builders/` was not imported or copied; `hexgrid.py` was read only after the auditor's own
hex numbers existed, to explain the 29 label differences (§4, m11).

| Script | What it does (own implementation) |
|---|---|
| `qa/audit/a01_pdf_text.py` | Dumps the text of all 188 pages of the SEDATU *Metrópolis de México 2020* PDF |
| `qa/audit/a02_crosswalk.py` | Parses annex tables A.<id> and B.<id> and Cuadro 4.1; reconciles PDF defects (A ∩ B when it equals the Cuadro 4.1 count) → 92 metros, 421 members |
| `qa/audit/a03_members_vs_bundle.py` | Members, type (ZM/MM/ZC from the id), states, cmatype and peer_set vs regions.json |
| `qa/audit/a04_iter.py` | ITER 2020 totals: municipal `LOC == "0000"` and `MUN != "000"`; state `MUN == "000"`; national `ENTIDAD == "00"` |
| `qa/audit/a05_ce.py` | Censos Económicos 2024: rows `ID_ESTRATO == ""` ("Suma de Estratos") and `CODIGO == "TOTAL DE SECTOR"`; KI units from rows 51, 54, 334 |
| `qa/audit/a06_denue.py` | DENUE 11/2026, 33 files: `PER_OCU` in {101 a 250, 251 y más}, SCIAN 61/62/93 excluded; duplicate-ID check |
| `qa/audit/a07_conapo.py` | CONAPO pry23 mid-year population summed by state and year (xlsx read from the zip) |
| `qa/audit/a08_states.py` | All 32 states: PIBE constant-2018 levels, GDP per person, mining share of VAB, internet, CE, DENUE, science; compared with `er` and `pr` |
| `qa/audit/a09_metros.py` | All 92 metros (superset of the 26 required), 13 metrics each, using the auditor's PDF membership |
| `qa/audit/a10_ce_absence.py` | Proves an absent SCIAN row in a municipality is a true zero (sector UE sums = total UE in all 2,472 municipalities) |
| `qa/audit/a11_pop_vs_pdf.py` | Metro 2020 population from ITER vs the total row printed in the PDF |
| `qa/audit/a12_hex.py` | Hex grid: count, keys, labels, biome codes, cma labels vs membership, own point-in-polygon on MG 2024, geodesic area |
| `qa/audit/a13_biome_majority.py` | Own 19-point land-cover majority on 3,000 hexes vs the published biome |
| `qa/audit/a14_features.py` | City-hex yields vs regions.json; the 25 "wonders" recomputed from `institutions_mx.json` |
| `qa/audit/a15_scores.py` | Mid-rank percentiles, stage means, break rule, peer sets (no ZC) in scores.json |
| `qa/audit/a16_findings.py` | Every number, name and ratio in findings.json |
| `qa/audit/a17_provenance.py` | SHA-256 of all raw files vs manifest and provenance; source strings; is_estimated; layer gating; year labels |
| `qa/audit/a18_openalex_placement.py` | Each OpenAlex institution id that a region query used, placed by its geocode with the auditor's own PIP |
| `qa/audit/a19_gov_sensitivity.py` | Upper-bound sensitivity of the state science ranking to ruling N1 |
| `qa/audit/a20_insets_canaries.py` | Inset grids; canary list; has_capital list |
| `qa/audit/a21_report_tables.py` | Builds the tables in §3 from the outputs |

Reproduce: run the scripts in numeric order with `.venv/Scripts/python -I qa/audit/aNN_*.py` from the repository
root. Outputs (all comparisons, row by row) are in `qa/audit/out/*.json`.

Limits of independence: OpenAlex distinct-work counts are API results stored in `data/raw/openalex/*.json`; without
network they cannot be recounted. The audit checks that the bundle reproduces those raw counts, that the shares and
ratios are computed correctly, and that every institution behind each count is geocoded inside the region
(a18). Whether OpenAlex itself is complete is outside this audit.

## 2. Summary of checks

| Check group | Checks | Fail | Verdict |
|---|---|---|---|
| Metro membership, type, states, cmatype/peer set vs PDF (all 92 metros) | 368 | 0 | PASS |
| Metro 2020 population (ITER sum) vs PDF total row | 92 (86 automatic, 6 by hand: 03.2.02, 09.1.01, 20.1.01, 21.1.01, 23.2.03, 29.1.01) | 0 | PASS |
| Metro metrics, 13 per metro × 92 metros (population, internet, CE units, units/1k, KI/1k, VACB, VACB/worker, 101+/10k, works, top-10 share, AI works, AI share, members) | 1,196 | 0 | PASS |
| State metrics, `er` and `pr`, all 32 states | 672 | 0 | PASS |
| Canary list in golden_benchmarks.json: name, type, states | 16 | 0 | PASS |
| Findings (4 statements × es + en: numbers, names, ratios, years, extremes) | 40 | 0 numeric; 1 caveat contradiction | WARN (M2) |
| Scores: indicator percentiles 309, stage means 408, breaks 102; ZC excluded from peer sets | 819 | 0 | PASS |
| Hex national: count 22,697, unique keys, labels, pr = er, cd nests in pr, cd in MG 2024, biome codes | 7 structural checks over 22,697 hexes | 0 | PASS |
| Hex national: cma label vs PDF membership of the hex's municipality | 22,697 | 0 | PASS |
| Hex national: own point-in-polygon of hex centre on unsimplified MG 2024 | 22,697 | 29 other municipality, 2 outside (documented) | WARN (m11) |
| Hex insets (4): count, keys, labels, nesting, biome codes | 20 | 0 | PASS |
| Hex geodesic area, 300 sampled hexes | 300 | 0 (max deviation 0.00006 %) | PASS |
| Biome: own 19-point majority on 3,000 hexes | 3,000 | 89.2 % agreement, disagreements symmetric between neighbouring classes | PASS |
| City-hex yields (4 per metro) = regions.json, no 0 for N/A | 368 | 0 | PASS |
| Wonders: top 25 education institutions by citations 2021–2025 | 25 | 0 (same set, same order, same counts) | PASS |
| OpenAlex placement: queried ids inside their metro/state; no excluded id queried | every queried id (78 metros, 32 states) | 0 | PASS |
| Raw fixity: SHA-256 of 97 raw files vs manifest; provenance inputs vs files | 97 + 76 | 0 | PASS |
| Manifest provenance fields (source_url, table_id, data_year, fetched_at, is_estimated, sha256) | 97 × 6 | 3 null table_id | WARN (m7) |
| No status ≠ ok with a value; no ok without a value; no is_estimated true; no estimated status | all metric records (92 + 32 + 32 regions) | 0 | PASS |
| Zero values: each 0 checked to be an observed zero, not a filled N/A | 24 | 0 filled; 1 noted (m5) | PASS |
| Blocked/N/A layers have display false and a reason; displayed layers have their inputs | 16 layers | 0 | PASS |
| Every displayed metric's source maps to a provenance input | 15 source strings | 0 | PASS |
| Vintages stated on every value; F12 numerator-year rule | 22 metric/year label pairs | 1 rule departure | WARN (m1) |
| Conurbations (ZC) not ranked (scores peer set, Rankings filter `cmatype === "B"`, lens quantiles) | 3 | 0 | PASS |

Total: **2,322 figure comparisons** (§3) plus about **72,000 structural, score, hex and provenance checks**; 0 figure
failures.

## 3. Re-derived values

Tables generated by `qa/audit/a21_report_tables.py`. The full row-by-row comparison for all 92 metros and 32 states
(every metric, published value, re-derived value, verdict, status, year label) is in `qa/audit/out/metros_check.json`
and `qa/audit/out/states_check.json`. Tolerances: exact for counts; half of the last published decimal for rounded
values (for example ±0.005 for two decimals, ±1 peso for pesos).

Notes on the definitions the audit used (and found the builder also used):

- Census value added: municipal rows with `CODIGO == "TOTAL DE SECTOR"` **and `ID_ESTRATO == ""`**. The same total row
  exists once per size stratum (1–4, 99); a builder that matched `CODIGO` alone would double count. The published
  values equal the "Suma de Estratos" row exactly: **no double counting**.
- Three Chiapas municipalities (07070, 07080, 07113) have a suppressed `A131A`; none is a metro member, so no metro
  VACB is affected. State totals are published rows, not sums.
- KI units: an absent 51, 54 or 334 row is a true zero (a10: sector UE sums equal the total UE in all 2,472 municipalities).
- DENUE: 6,148,247 rows, 0 duplicate IDs across the 33 files; 35,831 establishments with 101+ people, 26,892 after
  excluding SCIAN 61, 62, 93.
- ITER: 2,469 municipal total rows, summing to the national 126,014,024 (= golden benchmark).
- CONAPO: GDP per person uses the PIBE year (2024) population; works per 100k use the mean of 2021–2025.
- PIBE files carry eleven unit families per state; only "Millones de pesos a precios de 2018" levels are used
  (the auditor's first run mixed unit families and failed every GDP check; the filter was added and the run repeated).

#### Canary metros (16, golden_benchmarks.json)

| Metro (id, type) | Members PDF = published | Metric | Published | Re-derived | Verdict |
|---|---|---|---|---|---|
| Monterrey (19.1.01, ZM) | yes, 16: 19006, 19009, 19010, 19012, 19018, 19019, 19021, 19025, 19026, 19031, 19039, 19041, 19045, 19046, 19048, 19049 | member_municipalities | 16 | 16 | PASS |
|  |  | population | 5,322,117 | 5,322,117 | PASS |
|  |  | household_internet_pct | 72.12 | 72.12 | PASS |
|  |  | business_locations | 166,474 | 166,474 | PASS |
|  |  | business_locations_per_1k | 31.28 | 31.28 | PASS |
|  |  | ki_business_locations_per_1k | 1.018 | 1.018 | PASS |
|  |  | vacb_mmxn | 1,293,986.4 | 1,293,986.4 | PASS |
|  |  | vacb_per_worker | 701,765 | 701,765 | PASS |
|  |  | large_employer_locations_per_10k | 4.940 | 4.940 | PASS |
|  |  | science_works_2021_2025 | 29,903 | 29,903 | PASS |
|  |  | science_top10_share_pct | 11.41 | 11.41 | PASS |
|  |  | ai_works_2021_2025 | 428 | 428 | PASS |
|  |  | ai_works_share_pct | 1.43 | 1.43 | PASS |
| Guadalajara (14.1.01, ZM) | yes, 7: 14039, 14051, 14070, 14097, 14098, 14101, 14120 | member_municipalities | 7 | 7 | PASS |
|  |  | population | 5,110,617 | 5,110,617 | PASS |
|  |  | household_internet_pct | 69.47 | 69.47 | PASS |
|  |  | business_locations | 207,127 | 207,127 | PASS |
|  |  | business_locations_per_1k | 40.53 | 40.53 | PASS |
|  |  | ki_business_locations_per_1k | 0.920 | 0.920 | PASS |
|  |  | vacb_mmxn | 711,650.9 | 711,650.9 | PASS |
|  |  | vacb_per_worker | 484,975 | 484,975 | PASS |
|  |  | large_employer_locations_per_10k | 3.086 | 3.086 | PASS |
|  |  | science_works_2021_2025 | 19,282 | 19,282 | PASS |
|  |  | science_top10_share_pct | 6.93 | 6.93 | PASS |
|  |  | ai_works_2021_2025 | 384 | 384 | PASS |
|  |  | ai_works_share_pct | 1.99 | 1.99 | PASS |
| Ciudad de México (09.1.01, ZM) | yes, 63: 09002, 09003, 09004, 09005, 09006, 09007, 09008, 09009, 09010, 09011, 09012, 09013, 09014, 09015, 09016, 09017, 13013, 13069, 15002, 15011, 15013, 15020, 15022, 15023, 15024, 15025, 15028, 15029, 15030, 15031, 15033, 15035, 15037, 15038, 15039, 15044, 15046, 15053, 15057, 15058, 15059, 15060, 15069, 15070, 15075, 15081, 15083, 15084, 15089, 15091, 15092, 15093, 15095, 15099, 15100, 15103, 15104, 15108, 15109, 15120, 15121, 15122, 15125 | member_municipalities | 63 | 63 | PASS |
|  |  | population | 21,436,911 | 21,436,911 | PASS |
|  |  | household_internet_pct | 68.35 | 68.35 | PASS |
|  |  | business_locations | 971,725 | 971,725 | PASS |
|  |  | business_locations_per_1k | 45.33 | 45.33 | PASS |
|  |  | ki_business_locations_per_1k | 0.946 | 0.946 | PASS |
|  |  | vacb_mmxn | 4,364,165.1 | 4,364,165.1 | PASS |
|  |  | vacb_per_worker | 783,346 | 783,346 | PASS |
|  |  | large_employer_locations_per_10k | 2.709 | 2.709 | PASS |
|  |  | science_works_2021_2025 | 141,194 | 141,194 | PASS |
|  |  | science_top10_share_pct | 8.26 | 8.26 | PASS |
|  |  | ai_works_2021_2025 | 1,427 | 1,427 | PASS |
|  |  | ai_works_share_pct | 1.01 | 1.01 | PASS |
| Tijuana (02.1.01, ZM) | yes, 2: 02004, 02005 | member_municipalities | 2 | 2 | PASS |
|  |  | population | 2,049,413 | 2,049,413 | PASS |
|  |  | household_internet_pct | 73.00 | 73.00 | PASS |
|  |  | business_locations | 62,366 | 62,366 | PASS |
|  |  | business_locations_per_1k | 30.43 | 30.43 | PASS |
|  |  | ki_business_locations_per_1k | 1.179 | 1.179 | PASS |
|  |  | vacb_mmxn | 313,080.6 | 313,080.6 | PASS |
|  |  | vacb_per_worker | 453,438 | 453,438 | PASS |
|  |  | large_employer_locations_per_10k | 4.089 | 4.089 | PASS |
|  |  | science_works_2021_2025 | 1,784 | 1,784 | PASS |
|  |  | science_top10_share_pct | 10.59 | 10.59 | PASS |
|  |  | ai_works_2021_2025 | 192 | 192 | PASS |
|  |  | ai_works_share_pct | 10.76 | 10.76 | PASS |
| Mérida (31.1.01, ZM) | yes, 13: 31002, 31013, 31020, 31038, 31039, 31041, 31050, 31063, 31090, 31093, 31095, 31100, 31101 | member_municipalities | 13 | 13 | PASS |
|  |  | population | 1,324,771 | 1,324,771 | PASS |
|  |  | household_internet_pct | 65.03 | 65.03 | PASS |
|  |  | business_locations | 62,555 | 62,555 | PASS |
|  |  | business_locations_per_1k | 47.22 | 47.22 | PASS |
|  |  | ki_business_locations_per_1k | 1.439 | 1.439 | PASS |
|  |  | vacb_mmxn | 143,845.1 | 143,845.1 | PASS |
|  |  | vacb_per_worker | 369,244 | 369,244 | PASS |
|  |  | large_employer_locations_per_10k | 3.065 | 3.065 | PASS |
|  |  | science_works_2021_2025 | 5,743 | 5,743 | PASS |
|  |  | science_top10_share_pct | 7.68 | 7.68 | PASS |
|  |  | ai_works_2021_2025 | 37 | 37 | PASS |
|  |  | ai_works_share_pct | 0.64 | 0.64 | PASS |
| León (11.1.02, ZM) | yes, 3: 11020, 11025, 11031 | member_municipalities | 3 | 3 | PASS |
|  |  | population | 1,935,928 | 1,935,928 | PASS |
|  |  | household_internet_pct | 57.48 | 57.48 | PASS |
|  |  | business_locations | 97,136 | 97,136 | PASS |
|  |  | business_locations_per_1k | 50.18 | 50.18 | PASS |
|  |  | ki_business_locations_per_1k | 1.053 | 1.053 | PASS |
|  |  | vacb_mmxn | 208,742.9 | 208,742.9 | PASS |
|  |  | vacb_per_worker | 362,185 | 362,185 | PASS |
|  |  | large_employer_locations_per_10k | 3.172 | 3.172 | PASS |
|  |  | science_works_2021_2025 | 3,992 | 3,992 | PASS |
|  |  | science_top10_share_pct | 7.21 | 7.21 | PASS |
|  |  | ai_works_2021_2025 | 58 | 58 | PASS |
|  |  | ai_works_share_pct | 1.45 | 1.45 | PASS |
| Puebla-Tlaxcala (21.1.01, ZM) | yes, 28: 21001, 21015, 21034, 21041, 21090, 21106, 21114, 21119, 21125, 21136, 21140, 21163, 21181, 29017, 29022, 29025, 29027, 29028, 29029, 29032, 29041, 29042, 29044, 29051, 29053, 29054, 29058, 29059 | member_municipalities | 28 | 28 | PASS |
|  |  | population | 2,776,893 | 2,776,893 | PASS |
|  |  | household_internet_pct | 59.60 | 59.60 | PASS |
|  |  | business_locations | 160,520 | 160,520 | PASS |
|  |  | business_locations_per_1k | 57.81 | 57.81 | PASS |
|  |  | ki_business_locations_per_1k | 1.240 | 1.240 | PASS |
|  |  | vacb_mmxn | 280,382.6 | 280,382.6 | PASS |
|  |  | vacb_per_worker | 398,763 | 398,763 | PASS |
|  |  | large_employer_locations_per_10k | 2.377 | 2.377 | PASS |
|  |  | science_works_2021_2025 | 14,635 | 14,635 | PASS |
|  |  | science_top10_share_pct | 8.24 | 8.24 | PASS |
|  |  | ai_works_2021_2025 | 323 | 323 | PASS |
|  |  | ai_works_share_pct | 2.21 | 2.21 | PASS |
| Querétaro (22.1.01, ZM) | yes, 4: 22006, 22008, 22011, 22014 | member_municipalities | 4 | 4 | PASS |
|  |  | population | 1,530,820 | 1,530,820 | PASS |
|  |  | household_internet_pct | 77.52 | 77.52 | PASS |
|  |  | business_locations | 63,796 | 63,796 | PASS |
|  |  | business_locations_per_1k | 41.67 | 41.67 | PASS |
|  |  | ki_business_locations_per_1k | 1.406 | 1.406 | PASS |
|  |  | vacb_mmxn | 331,432.4 | 331,432.4 | PASS |
|  |  | vacb_per_worker | 600,685 | 600,685 | PASS |
|  |  | large_employer_locations_per_10k | 5.239 | 5.239 | PASS |
|  |  | science_works_2021_2025 | 6,325 | 6,325 | PASS |
|  |  | science_top10_share_pct | 8.09 | 8.09 | PASS |
|  |  | ai_works_2021_2025 | 69 | 69 | PASS |
|  |  | ai_works_share_pct | 1.09 | 1.09 | PASS |
| Hermosillo (26.2.03, MM) | yes, 1: 26030 | member_municipalities | 1 | 1 | PASS |
|  |  | population | 936,263 | 936,263 | PASS |
|  |  | household_internet_pct | 70.30 | 70.30 | PASS |
|  |  | business_locations | 33,838 | 33,838 | PASS |
|  |  | business_locations_per_1k | 36.14 | 36.14 | PASS |
|  |  | ki_business_locations_per_1k | 1.470 | 1.470 | PASS |
|  |  | vacb_mmxn | 219,562.0 | 219,562.0 | PASS |
|  |  | vacb_per_worker | 769,289 | 769,289 | PASS |
|  |  | large_employer_locations_per_10k | 3.813 | 3.813 | PASS |
|  |  | science_works_2021_2025 | 5,053 | 5,053 | PASS |
|  |  | science_top10_share_pct | 10.98 | 10.98 | PASS |
|  |  | ai_works_2021_2025 | 13 | 13 | PASS |
|  |  | ai_works_share_pct | 0.26 | 0.26 | PASS |
| Juárez (08.2.03, MM) | yes, 1: 08037 | member_municipalities | 1 | 1 | PASS |
|  |  | population | 1,512,450 | 1,512,450 | PASS |
|  |  | household_internet_pct | 63.65 | 63.65 | PASS |
|  |  | business_locations | 40,993 | 40,993 | PASS |
|  |  | business_locations_per_1k | 27.10 | 27.10 | PASS |
|  |  | ki_business_locations_per_1k | 0.629 | 0.629 | PASS |
|  |  | vacb_mmxn | 251,075.9 | 251,075.9 | PASS |
|  |  | vacb_per_worker | 434,771 | 434,771 | PASS |
|  |  | large_employer_locations_per_10k | 4.192 | 4.192 | PASS |
|  |  | science_works_2021_2025 | 3,122 | 3,122 | PASS |
|  |  | science_top10_share_pct | 6.66 | 6.66 | PASS |
|  |  | ai_works_2021_2025 | 50 | 50 | PASS |
|  |  | ai_works_share_pct | 1.60 | 1.60 | PASS |
| Cancún (23.1.01, ZM) | yes, 2: 23003, 23005 | member_municipalities | 2 | 2 | PASS |
|  |  | population | 934,189 | 934,189 | PASS |
|  |  | household_internet_pct | 61.03 | 61.03 | PASS |
|  |  | business_locations | 26,317 | 26,317 | PASS |
|  |  | business_locations_per_1k | 28.17 | 28.17 | PASS |
|  |  | ki_business_locations_per_1k | 0.681 | 0.681 | PASS |
|  |  | vacb_mmxn | 98,741.8 | 98,741.8 | PASS |
|  |  | vacb_per_worker | 451,546 | 451,546 | PASS |
|  |  | large_employer_locations_per_10k | 3.286 | 3.286 | PASS |
|  |  | science_works_2021_2025 | 587 | 587 | PASS |
|  |  | science_top10_share_pct | 7.16 | 7.16 | PASS |
|  |  | ai_works_2021_2025 | 17 | 17 | PASS |
|  |  | ai_works_share_pct | 2.90 | 2.90 | PASS |
| Oaxaca (20.1.01, ZM) | yes, 26: 20023, 20045, 20063, 20067, 20083, 20087, 20091, 20107, 20115, 20157, 20174, 20227, 20293, 20338, 20342, 20350, 20375, 20385, 20390, 20399, 20403, 20409, 20519, 20539, 20553, 20565 | member_municipalities | 26 | 26 | PASS |
|  |  | population | 744,912 | 744,912 | PASS |
|  |  | household_internet_pct | 57.59 | 57.59 | PASS |
|  |  | business_locations | 57,356 | 57,356 | PASS |
|  |  | business_locations_per_1k | 77.00 | 77.00 | PASS |
|  |  | ki_business_locations_per_1k | 2.026 | 2.026 | PASS |
|  |  | vacb_mmxn | 38,821.4 | 38,821.4 | PASS |
|  |  | vacb_per_worker | 220,216 | 220,216 | PASS |
|  |  | large_employer_locations_per_10k | 1.262 | 1.262 | PASS |
|  |  | science_works_2021_2025 | 1,572 | 1,572 | PASS |
|  |  | science_top10_share_pct | 6.87 | 6.87 | PASS |
|  |  | ai_works_2021_2025 | 9 | 9 | PASS |
|  |  | ai_works_share_pct | 0.57 | 0.57 | PASS |
| Tuxtla Gutiérrez (07.1.02, ZM) | yes, 5: 07012, 07027, 07079, 07086, 07101 | member_municipalities | 5 | 5 | PASS |
|  |  | population | 848,274 | 848,274 | PASS |
|  |  | household_internet_pct | 50.73 | 50.73 | PASS |
|  |  | business_locations | 48,405 | 48,405 | PASS |
|  |  | business_locations_per_1k | 57.06 | 57.06 | PASS |
|  |  | ki_business_locations_per_1k | 1.246 | 1.246 | PASS |
|  |  | vacb_mmxn | 46,488.3 | 46,488.3 | PASS |
|  |  | vacb_per_worker | 273,541 | 273,541 | PASS |
|  |  | large_employer_locations_per_10k | 1.356 | 1.356 | PASS |
|  |  | science_works_2021_2025 | 3,310 | 3,310 | PASS |
|  |  | science_top10_share_pct | 7.70 | 7.70 | PASS |
|  |  | ai_works_2021_2025 | 12 | 12 | PASS |
|  |  | ai_works_share_pct | 0.36 | 0.36 | PASS |
| La Paz (03.2.01, MM) | yes, 1: 03003 | member_municipalities | 1 | 1 | PASS |
|  |  | population | 292,241 | 292,241 | PASS |
|  |  | household_internet_pct | 69.05 | 69.05 | PASS |
|  |  | business_locations | 13,394 | 13,394 | PASS |
|  |  | business_locations_per_1k | 45.83 | 45.83 | PASS |
|  |  | ki_business_locations_per_1k | 1.855 | 1.855 | PASS |
|  |  | vacb_mmxn | 28,175.9 | 28,175.9 | PASS |
|  |  | vacb_per_worker | 382,554 | 382,554 | PASS |
|  |  | large_employer_locations_per_10k | 1.916 | 1.916 | PASS |
|  |  | science_works_2021_2025 | 2,357 | 2,357 | PASS |
|  |  | science_top10_share_pct | 7.72 | 7.72 | PASS |
|  |  | ai_works_2021_2025 | 6 | 6 | PASS |
|  |  | ai_works_share_pct | 0.25 | 0.25 | PASS |
| La Laguna (05.1.01, ZM) | yes, 4: 05017, 05035, 10007, 10012 | member_municipalities | 4 | 4 | PASS |
|  |  | population | 1,375,248 | 1,375,248 | PASS |
|  |  | household_internet_pct | 55.48 | 55.48 | PASS |
|  |  | business_locations | 48,634 | 48,634 | PASS |
|  |  | business_locations_per_1k | 35.36 | 35.36 | PASS |
|  |  | ki_business_locations_per_1k | 1.013 | 1.013 | PASS |
|  |  | vacb_mmxn | 186,073.1 | 186,073.1 | PASS |
|  |  | vacb_per_worker | 490,939 | 490,939 | PASS |
|  |  | large_employer_locations_per_10k | 3.185 | 3.185 | PASS |
|  |  | science_works_2021_2025 | 456 | 456 | PASS |
|  |  | science_top10_share_pct | N/A | N/A | PASS |
|  |  | ai_works_2021_2025 | 12 | 12 | PASS |
|  |  | ai_works_share_pct | N/A | N/A | PASS |
| Tampico (28.1.02, ZM) | yes, 5: 28003, 28009, 28038, 30123, 30133 | member_municipalities | 5 | 5 | PASS |
|  |  | population | 927,379 | 927,379 | PASS |
|  |  | household_internet_pct | 60.92 | 60.92 | PASS |
|  |  | business_locations | 32,419 | 32,419 | PASS |
|  |  | business_locations_per_1k | 34.96 | 34.96 | PASS |
|  |  | ki_business_locations_per_1k | 0.759 | 0.759 | PASS |
|  |  | vacb_mmxn | 122,834.5 | 122,834.5 | PASS |
|  |  | vacb_per_worker | 678,142 | 678,142 | PASS |
|  |  | large_employer_locations_per_10k | 2.221 | 2.221 | PASS |
|  |  | science_works_2021_2025 | 624 | 624 | PASS |
|  |  | science_top10_share_pct | 5.45 | 5.45 | PASS |
|  |  | ai_works_2021_2025 | 26 | 26 | PASS |
|  |  | ai_works_share_pct | 4.17 | 4.17 | PASS |

#### Auditor-picked metros (10)

| Metro (id, type) | Members PDF = published | Metric | Published | Re-derived | Verdict |
|---|---|---|---|---|---|
| Toluca (15.1.01, ZM) | yes, 16: 15005, 15018, 15027, 15051, 15054, 15055, 15062, 15067, 15072, 15073, 15076, 15087, 15090, 15106, 15115, 15118 | member_municipalities | 16 | 16 | PASS |
|  |  | population | 2,353,924 | 2,353,924 | PASS |
|  |  | household_internet_pct | 52.84 | 52.84 | PASS |
|  |  | business_locations | 116,142 | 116,142 | PASS |
|  |  | business_locations_per_1k | 49.34 | 49.34 | PASS |
|  |  | ki_business_locations_per_1k | 0.842 | 0.842 | PASS |
|  |  | vacb_mmxn | 262,899.6 | 262,899.6 | PASS |
|  |  | vacb_per_worker | 495,799 | 495,799 | PASS |
|  |  | large_employer_locations_per_10k | 2.455 | 2.455 | PASS |
|  |  | science_works_2021_2025 | 8,831 | 8,831 | PASS |
|  |  | science_top10_share_pct | 5.47 | 5.47 | PASS |
|  |  | ai_works_2021_2025 | 103 | 103 | PASS |
|  |  | ai_works_share_pct | 1.17 | 1.17 | PASS |
| Saltillo (05.1.04, ZM) | yes, 3: 05004, 05027, 05030 | member_municipalities | 3 | 3 | PASS |
|  |  | population | 1,031,779 | 1,031,779 | PASS |
|  |  | household_internet_pct | 65.72 | 65.72 | PASS |
|  |  | business_locations | 33,296 | 33,296 | PASS |
|  |  | business_locations_per_1k | 32.27 | 32.27 | PASS |
|  |  | ki_business_locations_per_1k | 0.896 | 0.896 | PASS |
|  |  | vacb_mmxn | 469,238.9 | 469,238.9 | PASS |
|  |  | vacb_per_worker | 1,246,620 | 1,246,620 | PASS |
|  |  | large_employer_locations_per_10k | 4.458 | 4.458 | PASS |
|  |  | science_works_2021_2025 | 5,373 | 5,373 | PASS |
|  |  | science_top10_share_pct | 6.57 | 6.57 | PASS |
|  |  | ai_works_2021_2025 | 35 | 35 | PASS |
|  |  | ai_works_share_pct | 0.65 | 0.65 | PASS |
| Chihuahua (08.1.01, ZM) | yes, 3: 08002, 08004, 08019 | member_municipalities | 3 | 3 | PASS |
|  |  | population | 988,065 | 988,065 | PASS |
|  |  | household_internet_pct | 68.22 | 68.22 | PASS |
|  |  | business_locations | 35,567 | 35,567 | PASS |
|  |  | business_locations_per_1k | 36.00 | 36.00 | PASS |
|  |  | ki_business_locations_per_1k | 1.210 | 1.210 | PASS |
|  |  | vacb_mmxn | 172,389.6 | 172,389.6 | PASS |
|  |  | vacb_per_worker | 530,694 | 530,694 | PASS |
|  |  | large_employer_locations_per_10k | 3.785 | 3.785 | PASS |
|  |  | science_works_2021_2025 | 4,573 | 4,573 | PASS |
|  |  | science_top10_share_pct | 7.17 | 7.17 | PASS |
|  |  | ai_works_2021_2025 | 21 | 21 | PASS |
|  |  | ai_works_share_pct | 0.46 | 0.46 | PASS |
| San Luis Potosí (24.1.01, ZM) | yes, 2: 24028, 24035 | member_municipalities | 2 | 2 | PASS |
|  |  | population | 1,243,980 | 1,243,980 | PASS |
|  |  | household_internet_pct | 66.89 | 66.89 | PASS |
|  |  | business_locations | 51,884 | 51,884 | PASS |
|  |  | business_locations_per_1k | 41.71 | 41.71 | PASS |
|  |  | ki_business_locations_per_1k | 1.254 | 1.254 | PASS |
|  |  | vacb_mmxn | 207,824.1 | 207,824.1 | PASS |
|  |  | vacb_per_worker | 578,401 | 578,401 | PASS |
|  |  | large_employer_locations_per_10k | 3.650 | 3.650 | PASS |
|  |  | science_works_2021_2025 | 7,418 | 7,418 | PASS |
|  |  | science_top10_share_pct | 6.28 | 6.28 | PASS |
|  |  | ai_works_2021_2025 | 27 | 27 | PASS |
|  |  | ai_works_share_pct | 0.36 | 0.36 | PASS |
| Morelia (16.1.02, ZM) | yes, 3: 16022, 16053, 16088 | member_municipalities | 3 | 3 | PASS |
|  |  | population | 988,704 | 988,704 | PASS |
|  |  | household_internet_pct | 63.35 | 63.35 | PASS |
|  |  | business_locations | 49,728 | 49,728 | PASS |
|  |  | business_locations_per_1k | 50.30 | 50.30 | PASS |
|  |  | ki_business_locations_per_1k | 1.365 | 1.365 | PASS |
|  |  | vacb_mmxn | 78,066.6 | 78,066.6 | PASS |
|  |  | vacb_per_worker | 371,433 | 371,433 | PASS |
|  |  | large_employer_locations_per_10k | 1.851 | 1.851 | PASS |
|  |  | science_works_2021_2025 | 7,613 | 7,613 | PASS |
|  |  | science_top10_share_pct | 6.00 | 6.00 | PASS |
|  |  | ai_works_2021_2025 | 58 | 58 | PASS |
|  |  | ai_works_share_pct | 0.76 | 0.76 | PASS |
| Culiacán (25.2.01, MM) | yes, 1: 25006 | member_municipalities | 1 | 1 | PASS |
|  |  | population | 1,003,530 | 1,003,530 | PASS |
|  |  | household_internet_pct | 62.46 | 62.46 | PASS |
|  |  | business_locations | 41,132 | 41,132 | PASS |
|  |  | business_locations_per_1k | 40.99 | 40.99 | PASS |
|  |  | ki_business_locations_per_1k | 1.194 | 1.194 | PASS |
|  |  | vacb_mmxn | 91,265.8 | 91,265.8 | PASS |
|  |  | vacb_per_worker | 394,383 | 394,383 | PASS |
|  |  | large_employer_locations_per_10k | 2.402 | 2.402 | PASS |
|  |  | science_works_2021_2025 | 4,673 | 4,673 | PASS |
|  |  | science_top10_share_pct | 8.69 | 8.69 | PASS |
|  |  | ai_works_2021_2025 | 47 | 47 | PASS |
|  |  | ai_works_share_pct | 1.01 | 1.01 | PASS |
| Ensenada (02.2.02, MM) | yes, 1: 02001 | member_municipalities | 1 | 1 | PASS |
|  |  | population | 443,807 | 443,807 | PASS |
|  |  | household_internet_pct | 66.32 | 66.32 | PASS |
|  |  | business_locations | 16,688 | 16,688 | PASS |
|  |  | business_locations_per_1k | 37.60 | 37.60 | PASS |
|  |  | ki_business_locations_per_1k | 1.390 | 1.390 | PASS |
|  |  | vacb_mmxn | 43,808.0 | 43,808.0 | PASS |
|  |  | vacb_per_worker | 390,004 | 390,004 | PASS |
|  |  | large_employer_locations_per_10k | 2.839 | 2.839 | PASS |
|  |  | science_works_2021_2025 | 2,740 | 2,740 | PASS |
|  |  | science_top10_share_pct | 6.93 | 6.93 | PASS |
|  |  | ai_works_2021_2025 | 87 | 87 | PASS |
|  |  | ai_works_share_pct | 3.18 | 3.18 | PASS |
| Puerto Vallarta (14.1.02, ZM) | yes, 2: 14067, 18020 | member_municipalities | 2 | 2 | PASS |
|  |  | population | 479,471 | 479,471 | PASS |
|  |  | household_internet_pct | 63.56 | 63.56 | PASS |
|  |  | business_locations | 24,537 | 24,537 | PASS |
|  |  | business_locations_per_1k | 51.18 | 51.18 | PASS |
|  |  | ki_business_locations_per_1k | 1.145 | 1.145 | PASS |
|  |  | vacb_mmxn | 63,705.9 | 63,705.9 | PASS |
|  |  | vacb_per_worker | 419,593 | 419,593 | PASS |
|  |  | large_employer_locations_per_10k | 3.003 | 3.003 | PASS |
|  |  | science_works_2021_2025 | 2 | 2 | PASS |
|  |  | science_top10_share_pct | N/A | N/A | PASS |
|  |  | ai_works_2021_2025 | 0 | 0 | PASS |
|  |  | ai_works_share_pct | N/A | N/A | PASS |
| Moroleón-Uriangato (11.3.05, ZC) | yes, 3: 11021, 11041, 16020 | member_municipalities | 3 | 3 | PASS |
|  |  | population | 138,665 | 138,665 | PASS |
|  |  | household_internet_pct | 41.73 | 41.73 | PASS |
|  |  | business_locations | 14,478 | 14,478 | PASS |
|  |  | business_locations_per_1k | 104.41 | 104.41 | PASS |
|  |  | ki_business_locations_per_1k | 2.034 | 2.034 | PASS |
|  |  | vacb_mmxn | 5,911.4 | 5,911.4 | PASS |
|  |  | vacb_per_worker | 161,570 | 161,570 | PASS |
|  |  | large_employer_locations_per_10k | 0.649 | 0.649 | PASS |
|  |  | science_works_2021_2025 | N/A | N/A | PASS |
|  |  | science_top10_share_pct | N/A | N/A | PASS |
|  |  | ai_works_2021_2025 | N/A | N/A | PASS |
|  |  | ai_works_share_pct | N/A | N/A | PASS |
| Atitalaquia (13.3.03, ZC) | yes, 2: 13010, 13074 | member_municipalities | 2 | 2 | PASS |
|  |  | population | 60,151 | 60,151 | PASS |
|  |  | household_internet_pct | 39.37 | 39.37 | PASS |
|  |  | business_locations | 4,169 | 4,169 | PASS |
|  |  | business_locations_per_1k | 69.31 | 69.31 | PASS |
|  |  | ki_business_locations_per_1k | 0.964 | 0.964 | PASS |
|  |  | vacb_mmxn | 28,214.7 | 28,214.7 | PASS |
|  |  | vacb_per_worker | 1,373,243 | 1,373,243 | PASS |
|  |  | large_employer_locations_per_10k | 3.990 | 3.990 | PASS |
|  |  | science_works_2021_2025 | N/A | N/A | PASS |
|  |  | science_top10_share_pct | N/A | N/A | PASS |
|  |  | ai_works_2021_2025 | N/A | N/A | PASS |
|  |  | ai_works_share_pct | N/A | N/A | PASS |

#### All 32 states (level er; pr carries the same GDP, population and mining values, also checked)

Each cell is published / re-derived (re-derived rounded the same way). Verdict counts every er and pr metric compared for the state.

| State | GDP 2024 MMXN | CONAPO 2025 | GDP/person 2024 | Mining % VAB | Works/100k | Internet % | Units/1k | KI/1k | 101+/10k | VACB/worker | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Aguascalientes (01) | 329586.70 / 329586.65 | 1,549,118 / 1,549,118 | 215,390 / 215390.07 | 1.10 / 1.14 | 198.31 / 198.31 | 61.07 / 61.07 | 42.18 / 42.18 | 1.217 / 1.217 | 2.488 / 2.488 | 648,563 / 648,563 | PASS (21 checks) |
| Baja California (02) | 952560.00 / 952559.97 | 4,131,619 / 4,131,619 | 233,937 / 233936.62 | 0.20 / 0.19 | 258.45 / 258.45 | 69.65 / 69.65 | 29.71 / 29.71 | 1.090 / 1.090 | 3.323 / 3.323 | 472,068 / 472,068 | PASS (21 checks) |
| Baja California Sur (03) | 187114.00 / 187114.03 | 904,052 / 904,052 | 211,178 / 211177.73 | 3.00 / 2.95 | 271.61 / 271.61 | 61.85 / 61.85 | 40.79 / 40.79 | 1.308 / 1.308 | 2.810 / 2.810 | 415,042 / 415,042 | PASS (21 checks) |
| Campeche (04) | 474653.20 / 474653.16 | 958,567 / 958,567 | 497,197 / 497196.55 | 61.30 / 61.32 | 588.97 / 588.97 | 43.73 / 43.73 | 43.35 / 43.35 | 0.911 / 0.911 | 1.268 / 1.268 | 1,765,839 / 1,765,839 | PASS (21 checks) |
| Coahuila de Zaragoza (05) | 925736.30 / 925736.32 | 3,400,257 / 3,400,257 | 275,600 / 275599.52 | 1.40 / 1.37 | 172.77 / 172.77 | 57.68 / 57.68 | 32.52 / 32.52 | 0.932 / 0.932 | 3.160 / 3.160 | 805,202 / 805,202 | PASS (21 checks) |
| Colima (06) | 157850.60 / 157850.65 | 767,105 / 767,105 | 207,048 / 207047.93 | 2.40 / 2.39 | 340.86 / 340.86 | 58.36 / 58.36 | 48.24 / 48.24 | 1.207 / 1.207 | 1.918 / 1.918 | 414,548 / 414,548 | PASS (21 checks) |
| Chiapas (07) | 387476.20 / 387476.23 | 6,107,903 / 6,107,903 | 64,278 / 64277.76 | 2.40 / 2.36 | 60.27 / 60.27 | 21.63 / 21.63 | 34.62 / 34.62 | 0.562 / 0.562 | 0.448 / 0.448 | 375,856 / 375,856 | PASS (21 checks) |
| Chihuahua (08) | 936294.20 / 936294.17 | 4,043,130 / 4,043,130 | 234,278 / 234278.30 | 1.40 / 1.38 | 192.63 / 192.63 | 56.75 / 56.75 | 30.63 / 30.63 | 0.815 / 0.815 | 2.887 / 2.887 | 456,919 / 456,919 | PASS (21 checks) |
| Ciudad de México (09) | 3899324.30 / 3899324.34 | 9,183,658 / 9,183,658 | 423,655 / 423654.58 | 0.00 / 0.01 | 1440.36 / 1440.36 | 75.61 / 75.61 | 46.18 / 46.18 | 1.285 / 1.285 | 4.116 / 4.116 | 996,344 / 996,344 | PASS (21 checks) |
| Durango (10) | 327045.10 / 327045.08 | 1,927,128 / 1,927,128 | 170,890 / 170890.12 | 6.40 / 6.42 | 118.22 / 118.22 | 43.57 / 43.57 | 33.84 / 33.84 | 0.744 / 0.744 | 1.789 / 1.789 | 383,686 / 383,686 | PASS (21 checks) |
| Guanajuato (11) | 1176526.90 / 1176526.94 | 6,537,669 / 6,537,669 | 181,520 / 181519.72 | 0.20 / 0.20 | 210.47 / 210.47 | 48.18 / 48.18 | 41.66 / 41.66 | 0.894 / 0.894 | 2.232 / 2.232 | 572,330 / 572,330 | PASS (21 checks) |
| Guerrero (12) | 316161.30 / 316161.29 | 3,607,434 / 3,607,434 | 87,659 / 87658.63 | 2.00 / 1.98 | 89.22 / 89.22 | 31.65 / 31.65 | 46.32 / 46.32 | 0.520 / 0.520 | 0.510 / 0.510 | 217,719 / 217,719 | PASS (21 checks) |
| Hidalgo (13) | 456745.80 / 456745.75 | 3,299,857 / 3,299,857 | 139,917 / 139917.43 | 1.40 / 1.39 | 283.48 / 283.48 | 38.77 / 38.77 | 43.67 / 43.67 | 0.930 / 0.930 | 1.116 / 1.116 | 371,253 / 371,253 | PASS (21 checks) |
| Jalisco (14) | 1872839.30 / 1872839.27 | 8,903,326 / 8,903,326 | 212,318 / 212318.03 | 0.40 / 0.40 | 223.47 / 223.47 | 61.68 / 61.68 | 41.43 / 41.43 | 0.911 / 0.911 | 2.234 / 2.234 | 449,311 / 449,311 | PASS (21 checks) |
| México (15) | 2332154.40 / 2332154.36 | 17,723,173 / 17,723,173 | 132,388 / 132388.28 | 0.20 / 0.20 | 139.60 / 139.60 | 56.07 / 56.07 | 42.54 / 42.54 | 0.662 / 0.662 | 1.525 / 1.525 | 414,605 / 414,605 | PASS (21 checks) |
| Michoacán de Ocampo (16) | 685547.70 / 685547.75 | 5,045,030 / 5,045,030 | 137,146 / 137146.47 | 1.00 / 0.96 | 171.07 / 171.07 | 43.73 / 43.73 | 52.14 / 52.14 | 1.001 / 1.001 | 0.984 / 0.984 | 315,076 / 315,076 | PASS (21 checks) |
| Morelos (17) | 270554.30 / 270554.31 | 2,056,103 / 2,056,103 | 132,373 / 132372.63 | 0.20 / 0.17 | 301.49 / 301.49 | 54.90 / 54.90 | 49.71 / 49.71 | 0.965 / 0.965 | 1.311 / 1.311 | 343,693 / 343,693 | PASS (21 checks) |
| Nayarit (18) | 158318.70 / 158318.71 | 1,324,282 / 1,324,282 | 120,906 / 120906.40 | 1.10 / 1.06 | 173.15 / 173.15 | 46.86 / 46.86 | 49.59 / 49.59 | 0.983 / 0.983 | 1.233 / 1.233 | 294,543 / 294,543 | PASS (21 checks) |
| Nuevo León (19) | 2067809.20 / 2067809.19 | 6,413,123 / 6,413,123 | 327,797 / 327797.08 | 0.70 / 0.66 | 485.88 / 485.88 | 69.53 / 69.53 | 28.82 / 28.82 | 0.900 / 0.900 | 4.162 / 4.162 | 690,053 / 690,053 | PASS (21 checks) |
| Oaxaca (20) | 469581.90 / 469581.95 | 4,339,377 / 4,339,377 | 108,989 / 108988.57 | 0.30 / 0.30 | 86.81 / 86.81 | 29.29 / 29.29 | 58.53 / 58.53 | 0.842 / 0.842 | 0.460 / 0.460 | 238,014 / 238,014 | PASS (21 checks) |
| Puebla (21) | 889372.60 / 889372.60 | 7,070,124 / 7,070,124 | 127,246 / 127245.88 | 0.60 / 0.59 | 224.48 / 224.48 | 40.35 / 40.35 | 52.67 / 52.67 | 0.901 / 0.901 | 1.199 / 1.199 | 327,792 / 327,792 | PASS (21 checks) |
| Querétaro (22) | 624473.90 / 624473.95 | 2,654,421 / 2,654,421 | 239,565 / 239565.13 | 0.70 / 0.72 | 265.09 / 265.09 | 64.33 / 64.33 | 37.48 / 37.48 | 1.083 / 1.083 | 3.643 / 3.643 | 581,075 / 581,075 | PASS (21 checks) |
| Quintana Roo (23) | 385832.30 / 385832.30 | 2,101,638 / 2,101,638 | 187,194 / 187194.46 | 0.00 / 0.02 | 75.42 / 75.42 | 55.46 / 55.46 | 28.49 / 28.49 | 0.614 / 0.614 | 2.545 / 2.545 | 413,257 / 413,257 | PASS (21 checks) |
| San Luis Potosí (24) | 579111.30 / 579111.29 | 2,979,775 / 2,979,775 | 195,921 / 195920.99 | 2.50 / 2.51 | 257.36 / 257.36 | 44.46 / 44.46 | 38.43 / 38.43 | 0.892 / 0.892 | 2.118 / 2.118 | 575,730 / 575,730 | PASS (21 checks) |
| Sinaloa (25) | 516931.90 / 516931.90 | 3,187,466 / 3,187,466 | 163,292 / 163292.22 | 0.60 / 0.55 | 192.98 / 192.98 | 51.60 / 51.60 | 38.83 / 38.83 | 0.950 / 0.950 | 1.995 / 1.995 | 363,253 / 363,253 | PASS (21 checks) |
| Sonora (26) | 827638.00 / 827637.96 | 3,140,762 / 3,140,762 | 265,976 / 265975.80 | 8.80 / 8.84 | 214.74 / 214.74 | 60.54 / 60.54 | 35.57 / 35.57 | 1.087 / 1.087 | 2.657 / 2.657 | 620,033 / 620,033 | PASS (21 checks) |
| Tabasco (27) | 605232.60 / 605232.65 | 2,467,519 / 2,467,519 | 245,874 / 245874.11 | 48.20 / 48.19 | 161.01 / 161.01 | 34.14 / 34.14 | 34.08 / 34.08 | 0.678 / 0.678 | 1.177 / 1.177 | 1,699,293 / 1,699,293 | PASS (21 checks) |
| Tamaulipas (28) | 770015.10 / 770015.12 | 3,748,419 / 3,748,419 | 207,126 / 207125.94 | 2.90 / 2.93 | 125.07 / 125.07 | 54.27 / 54.27 | 34.81 / 34.81 | 0.773 / 0.773 | 2.441 / 2.441 | 455,518 / 455,518 | PASS (21 checks) |
| Tlaxcala (29) | 151450.80 / 151450.81 | 1,447,721 / 1,447,721 | 105,873 / 105872.86 | 0.40 / 0.37 | 116.53 / 116.53 | 38.60 / 38.60 | 61.00 / 61.00 | 0.877 / 0.877 | 1.093 / 1.093 | 299,539 / 299,539 | PASS (21 checks) |
| Veracruz de Ignacio de la Llave (30) | 1103273.60 / 1103273.57 | 8,121,275 / 8,121,275 | 135,742 / 135741.96 | 5.00 / 5.03 | 172.95 / 172.95 | 40.14 / 40.14 | 38.68 / 38.68 | 0.673 / 0.673 | 1.012 / 1.012 | 471,004 / 471,004 | PASS (21 checks) |
| Yucatán (31) | 404951.70 / 404951.74 | 2,513,461 / 2,513,461 | 163,063 / 163063.44 | 1.40 / 1.41 | 236.53 / 236.53 | 51.53 / 51.53 | 52.52 / 52.52 | 1.017 / 1.017 | 1.876 / 1.876 | 306,739 / 306,739 | PASS (21 checks) |
| Zacatecas (32) | 240466.80 / 240466.77 | 1,712,936 / 1,712,936 | 141,597 / 141596.64 | 14.10 / 14.08 | 203.63 / 203.63 | 46.30 / 46.30 | 38.59 / 38.59 | 0.886 / 0.886 | 0.828 / 0.828 | 456,531 / 456,531 | PASS (21 checks) |

#### Check counts

- metro metric comparisons (92 metros x 13): 1196
- state metric comparisons (er + pr): 672
- metro membership/type/states/peer-set (92 x 4): 368
- metro 2020 population vs PDF total row: 86
- metro comparisons failing: 0; state comparisons failing: 0
#### Findings statements (findings.json), es and en

| id | Statement (en) | Published | Re-derived | Verdict |
|---|---|---|---|---|
| gdp_per_capita_range | Campeche highest GDP per person, 2024 | Campeche 497,197; Chiapas 64,278; 7.7×; mining 61.3 % of VAB | Campeche 497,196.55 (max of 32); Chiapas 64,277.76 (min); 7.735×; mining 61.32 % | PASS (vintage note m2) |
| ki_density_range | Oaxaca vs Minatitlán, KI units per 1,000 | 2.03 vs 0.54; 3.8× | Oaxaca (20.1.01) 2.0257 = max of the 70 ranked metros; Minatitlán (30.1.03) 0.5397 = min; 3.75× | PASS (wording m4) |
| science_range | Ciudad de México vs Chiapas, works per 100k, 2021–2025 | 1,440 vs 60 | 1,440.36 (max) vs 60.27 (min), mean CONAPO 2021–2025 | PASS numbers; caveat contradicts method (M2); count is a lower bound (m3) |
| internet_range | Ciudad de México vs Chiapas, households with internet, 2020 | 75.6 % vs 21.6 % | 75.61 % (max) vs 21.63 % (min), ITER state rows | PASS |

Spanish and English texts carry the same numbers, names and years (checked token by token in a16). Over all 92
metros including conurbations the KI extremes would be Sahuayo (2.05) and Ozumba (0.52), both ZC; the finding
correctly uses the ranked set.

## 4. Findings

### Critical (0)

None. No published figure was found wrong, invented, zero-filled, imputed without ≈, or unsupported by a raw file.

### Major (2)

**M1. Ruling N1 removes state and metro research centres from their own state's and metro's science counts.**
File: `data/raw/openalex/state_distinct_works_2021_2025.json` and `metro_distinct_works_2021_2025.json`
(`government_excluded`), published in `web/public/data/regions.json` metrics `science_works_2021_2025`,
`science_works_per_100k`, `science_top10_share_pct`, `ai_works_*` for `er` and `cma`.
Government-typed OpenAlex records geocoded in any metropolis that contains a state capital are excluded everywhere,
including from the **state** total, where the location is not in doubt. Examples: Centro de Investigación en
Alimentación y Desarrollo (I4210100172, 2,209 own works 2021–2025, Hermosillo 26.2.03, a canary metro, published
5,053 works), Instituto Nacional de Salud Pública (I4210128723, 2,993, Cuernavaca 17.1.02, published 5,990),
CIATEJ (I4387153549, 1,261, Guadalajara), and state bodies of the same state (Instituto de Salud del Estado de México,
ISSEMyM). Upper-bound sensitivity (a19, own works added back; overlaps would make the true change smaller): Sonora's
state rank on works per 100k could move from 14th to as high as 6th (214.7 → ≤ 286.6), Morelos from 5th to 4th
(301.5 → ≤ 448.8). The rule is disclosed (layers.json science caveat, science_context.json lists all 67 records) and
SPEC §5.7 says the owner has not yet confirmed it (MISSING_WORK O11), so this is a method finding, not a wrong number.
It does not change the extremes named in findings.json (Ciudad de México max, Chiapas min). Recommendation: owner
ruling O11 before the science ranking is presented as a ranking; at minimum do not apply the capital rule at the state
level, where Canada's original reason for N1 (federal labs in the capital serving the whole country) does not apply to
state bodies.

**M2. The science finding's caveat contradicts the published method.**
File: `web/public/data/findings.json`, id `science_range`, `caveat.es` "las redes nacionales se cuentan por sus
planteles" / `caveat.en` "national networks are counted through their campuses". `layers.json` (`science.caveats`)
and SPEC §7 say the opposite: multi-campus systems recorded under one OpenAlex head office (for example Tecnológico de
Monterrey) are credited to the head office's city. The raw method also keeps UNAM's and IPN's head records in Ciudad
de México and removes TecNM's head record (14,711 own works) as a government body. The caveat is therefore inaccurate in
both languages. The numbers in the statement are correct.

### Minor (13)

- **m1. F12 numerator-year rule not followed for state business ratios.** `regions.json` `er.*.metrics.business_locations_per_1k`
  and `ki_business_locations_per_1k` divide Censos Económicos (reference year 2023) by CONAPO **2024**; CONAPO 2023
  exists in the raw file. Differences are about 1 % (Aguascalientes 42.18 published vs 42.72 with 2023). Disclosed in
  layers.json ("states use CONAPO 2024") and in each value's year label, but contrary to SPEC §5.7 F12.
- **m2. GDP-per-person extreme depends on the vintage.** PIBE in `data/raw/inegi/pibe/conjunto_de_datos_pibe_csv.zip`
  carries a 2025 preliminary column. The build uses 2024 revised (as SPEC §6 says). With 2025 preliminary and CONAPO
  2025, Ciudad de México (434,307) is above Campeche (420,294). The finding is correct for 2024 and says "2024"; it
  should say "2024 (revised)" to match the data label. `provenance.json` gives PIBE `data_year` "2003-2024" although
  the file holds 2025 (P).
- **m3. Ciudad de México science counts are lower bounds.** The OpenAlex query takes at most 100 institution ids:
  metro 09.1.01 uses 100 of 221 (coverage 98.81 % of own output), state 09 uses 100 of 178 (99.56 %). The layer caveat
  says so; the finding's "1,440" does not.
- **m4. KI finding wording.** `findings.json` `ki_density_range`: "Oaxaca" is the zona metropolitana 20.1.01, easily
  read as the state; SCIAN 334 is described as "computer manufacturing" / "fabricación de equipo de cómputo", but the
  subsector also covers communication, measuring and electronic components.
- **m5. Ocotlán (14.3.03, ZC) shows 0 science works with status ok** (one located institution with no 2021–2025
  output). It is an observed zero, not a filled N/A, so it complies with N3; recorded because 14 other metros show N/A
  for "no institution located".
- **m6. Minatitlán (30.1.03) note says "no research institutions located here"** while `institutions_mx.json` has a
  company record (Alpek, I4210113627) whose coordinates fall in the metro (its `geo.city` says Monterrey: an OpenAlex
  geocode inconsistency). It has 0 works 2021–2025, so N/A is still right; the note is slightly inaccurate.
- **m7. `data/manifest.json` has `table_id: null`** for `data/raw/openalex/institutions_mx.json`,
  `metro_distinct_works_2021_2025.json`, `state_distinct_works_2021_2025.json` (CLAUDE.md rule 1 lists table_id).
- **m8. ≈ rendering is keyed on `status`, not on `is_estimated`.** `web/src/i18n.ts` `formatMetric` adds ≈ only when
  `status === "estimated"`. No value in this bundle has `is_estimated: true`, so nothing is wrong now, but a future
  value with `status: "ok"` and `is_estimated: true` would render without ≈ (rule 6).
- **m9. Rankings table columns carried over from Canada.** `web/src/components/Rankings.tsx` `PR_COLS` lists
  `gdp_musd`, `vc_musd`, `vc_deals` and `CMA_COLS` lists `gdp_musd`, `gdp_per_capita`; none of these is published for
  that level in this bundle, so the columns show N/A for every row and the state table omits GDP per person, the main
  state measure. No wrong number is shown.
- **m10. State population shown is 2025** (`er`/`pr` `population.year` "2025") while GDP per person divides by 2024
  and the DENUE ratio by 2026. Each value states its year, but the population row next to GDP per person is not its
  denominator.
- **m11. 29 national hexes (0.13 %) carry a neighbouring municipality label** compared with the auditor's
  point-in-polygon on unsimplified MG 2024 (`qa/audit/out/hex_check.json`, for example q 76, r 50 labelled 07117, centre
  in 07008). The builder labels on independently simplified layers (hexgrid.py, read after the fact). 2 further
  centres fall outside every municipality and were filled from the nearest polygon, as SPEC §4 says. State labels and
  metro labels agree with the auditor's membership for every hex.
- **m12. PDF defects not logged in `data/ISSUES.md`.** The Ensenada B table is printed under the heading
  "Cuadro B.02.1.01" (Tijuana's id); the A tables of 28.2.03, 28.2.04 and 28.2.05 carry a stray "26043 Nogales" row.
  The crosswalk handles both correctly (all 92 memberships match). ISSUES.md says the Nogales annex table is an image;
  its text layer is in fact extractable (it prints the Nogales row twice).
- **m13. Audit scope moved during the audit.** While this audit ran, new raw files were registered (CONAPO
  `data/raw/conapo/municipal/pobproy_quinq1.csv`, SNII, OECD REGPAT, SEDATU CSVs, timestamps 2026-12-07 23:46 local) and
  `pipeline/builders/metrics.py`, `emit.py`, `run_phase3.py`, `pipeline/sources/owner_files.py` have uncommitted
  changes. The audited bundle predates them and does not use them. These verdicts apply only to the bundle hashes in
  `qa/audit/out/bundle_sha256_at_audit.txt`; a rebuild with the new inputs (for example metro per-100k science on
  CONAPO municipal projections) needs a fresh audit of the changed metrics.

### Informational (no finding)

- Atitalaquia (13.3.03, ZC) has no national 10 km hex labelled with its id; it has a city hex in `map_features.json`,
  so it still appears (SPEC §4 "every metro gets a city hex").
- All 32 metros with `has_capital: true` are the 31 state capitals' metros plus Ciudad de México (auditor's general
  knowledge of Mexican state capitals; not derived from a raw file).
- The interstate count is 8 (La Laguna, Ciudad de México, Moroleón-Uriangato, Puerto Vallarta, La Piedad-Pénjamo,
  Lázaro Cárdenas, Puebla-Tlaxcala, Tampico), confirming SPEC §3 and ISSUES.md against the research pack's seven.
- Golden benchmarks marked verified (32 states, 2,478 municipalities, 92 metros, 421 members, 8 interstate,
  126,014,024) were each reproduced independently.

## 5. Per-layer verdicts

| Layer | Verdict | Reason |
|---|---|---|
| economy_gdp | **may display** | State GDP (PIBE 2024 revised, constant 2018 pesos), GDP per person (CONAPO 2024), mining share and metro census VACB and VACB per worker re-derive exactly for all 32 states and 92 metros; no double counting of size strata; metro GDP correctly N/A. Fix the finding's vintage label (m2). |
| business_density | **may display** | Economic units, KI units per 1,000 and DENUE 101+ per 10k re-derive exactly everywhere; absent SCIAN rows proven to be true zeros; 61/62/93 exclusion applied. State ratios use CONAPO 2024 for a 2023 numerator (m1), disclosed. |
| science | **may display** | Every count, share and per-100k value reproduces the raw OpenAlex files; every queried institution sits in its region; M2 threshold and N3 N/A applied. Conditions: keep the N1 caveat visible until the owner rules on M1 (rank-sensitive for Sonora, Morelos), and correct the contradictory findings caveat (M2). |
| ai_talent | **may display** | AI works and shares reproduce the raw counts; share withheld under 500 works (51 metros N/A, never 0); labelled as OpenAlex topic classification. Subject to the same N1 attribution rule as science (M1). |
| digital_access | **may display** | VPH_INTER / TVIVPARHAB from exact ITER total rows re-derives for all 92 metros and 32 states; labelled 2020 and "digital access, not AI". |
| terrain | **may display** | 22,697 hexes, unique keys, all labelled, valid biome codes, 30 no-data hexes as −1 (not guessed); equal-area deviation ≤ 0.00006 %; independent 19-point majority agrees on 89 % with no systematic bias. |

Hidden layers (innovation_chain, federal_reach, patents_ip, intl_patents, tech_funding, stem_workforce,
research_chairs, venture_capital, cluster_beacons, ai_compute) all have `display: false` and a stated reason, and
their metrics are `blocked` with `value: null` everywhere: **must not display** in this bundle, as published.

**Critical findings: 0.** Phase 2 gate (SPEC §8: 0 critical; canary metros; 10 metros hand-audited) is met for this
bundle. The two Major findings should be resolved or ruled on by the owner before the Science layer's "independent
re-audit pending" caveat is replaced with an audit key.
