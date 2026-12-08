# Independent audit 4: brief

For: an auditor who did not write the builders (a person, or an agent started fresh). Output:
`qa/VERIFICATION_REPORT_4.md`, with findings graded critical / major / minor and a verdict per layer ("may
display", "may display by state only", "may not display"). A layer displays only with a verdict (SPEC §5.8).

The method is the same as audits 1-3. Re-derive each figure from the raw files in `data/raw/`, with your own code
that does not import the builders. Then compare with `data/processed/` and `web/public/data/`. Builders,
docs and this brief are claims to check, not evidence.

## What changed since audit 3 and needs a verdict

### 1. E17: a metro without a hex centre (Atitalaquia, 13.3.03)

What was done: the 10 km national grid has no hex centre inside Atitalaquia's two municipalities (13010, 13074).
`hexgrid.give_hexless_metros_a_hex` gives such a metro the free hex nearest to its representative point:
hex (-22, 103), in municipality 13005, about 4.76 km away. The hex keeps municipality 13005. The grid's meta
lists it under `metro_nearest_hex`, and the tooltips say so.

Check:
1. From the MG 2024 polygons and the grid definition, confirm that no hex centre falls inside 13010 or 13074.
2. Confirm that (-22, 103) is the nearest hex outside every metro to the representative point, and that no
   other metro lost a hex.
3. Confirm that all 92 metros own at least one hex, and that the hex's population and other values are not
   added to Atitalaquia's figures (the hex is a map marker, not a membership change).
4. Confirm that the 2D tooltip and the 4X tooltip show the "nearest hex" note.

### 2. Government science rule (owner ruling O11/O18, option C)

Register: `pipeline/reference/government_sites.json`. One-site or one-metro bodies are credited to that metro,
state government bodies to their state, and multi-state bodies stay national. Check each body's rule against its
cited evidence. Re-count distinct works 2021-2025 for two metros and two states from
`data/raw/openalex/*.json`, and confirm the national-government totals are excluded at both levels.

### 3. OpenAlex refresh

The works counts were re-fetched on 2026-12-08 and differ from the 2026-12-07 run for some institutions (data/ISSUES.md).
Confirm that the published figures come from the new files and that the method (distinct works through the works
filter) is unchanged.

### 4. IMPI patents by state (E3; layer `patents_ip`)

Re-read sheet "Inv 3" of `data/raw/impi/impi_en_cifras_3T2026.xlsx`. For 2021-2025, confirm that the
32 states plus "Mexicans living abroad" equal the "Total / Total" row, and the four name aliases. Recompute
the annual mean per 100k mean CONAPO population for at least five states. Metros must be N/A.

### 5. SECIHTI funding (O7; `research_funding_per_capita`, part of the science layer and the Science stage)

Raw files: `data/raw/secihti/funding/` (four tables) and `data/raw/secihti/pdf/`. Check:
1. The state column and amount column for each year (2021-2022 "state where carried out", 2023 "beneficiary's
   state").
2. That rows naming several states, blank, "Sin Datos", "No aplica" and abroad are left out, and the share left out.
3. The 2024 repeat. Re-measure the share of 2024's amount whose rows repeat 2023 exactly (the builder says 82.3%),
   and judge whether leaving 2024 out is justified.
4. Recompute pesos per person (annual mean 2021-2023 divided by the mean CONAPO population 2021-2023) for five
   states.
5. The aliases (short state names, four capitals written alone).
6. That the PDF cross-check in `inputs/secihti_funding_audit.json` is right.

Give a verdict on whether the science layer may keep displaying with this figure in it.

### 6. Innovation chain by state (O17; layer `innovation_chain`)

The Patents stage uses IMPI. PCT (REGPAT) stands in only where IMPI has no state value, and none needs it
today. Recompute two states' stage scores and the chain diagnosis from `data/processed/metrics/er.json` with
the method in SPEC. Metros must be "not computable" at the Patents stage.

### 7. Suggestion form (O2), security read only

Read `web/worker/src/suggest.ts` and `index.ts`. Check that it is off unless `SUGGEST_ENABLED` and both
secrets are set; that Turnstile is verified before any GitHub call; that submitted text cannot mention users,
reference issues or break out of its quote; that nothing is logged; and that the token is never echoed.

## What not to audit again

Layers with verdicts from audits 2-3 whose inputs did not change (economy, business density, digital access,
terrain, ENDUTIH, REGPAT, SNII by state), unless a change above touches them.
