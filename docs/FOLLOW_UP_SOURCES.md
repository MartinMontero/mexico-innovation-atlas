# Sources to follow up

Everything the atlas or "Ask the atlas" could not reach, read or verify, as of 2026-12-07.
Each row says what was tried, what came back, and the next step, with direct links.
Nothing here is filled with substitute numbers. Missing sources stay missing until they are fetched and registered.
The running log of failures is [data/ISSUES.md](../data/ISSUES.md); the to-do list is [MISSING_WORK.md](MISSING_WORK.md).

## Needs the owner (a person must act)

| # | Source | What happened | What to do |
|---|---|---|---|
| 1 | **datos.gob.mx files** (served from https://repodatos.atdt.gob.mx/): SECIHTI SNII padrón, SECIHTI F002/F003 projects, SECIHTI P001 and S190, CONAPO municipal projections 2020-2040, Metrópolis de México 2020 CSV/SHP | Every scripted request gets HTTP 403 from the host's bot protection (2026-12-07). The project's client sends its own descriptive User-Agent and is never disguised. The metropolitan crosswalk uses the official Metrópolis de México 2020 PDF instead, which is reachable. | Download each file in a browser from its datos.gob.mx dataset page, then run `.venv\Scripts\python -m pipeline.sources.owner_files <file> ...` (it checks the file, copies it to `data/raw/` and records its hash). Then rebuild with `run_phase3`. |
| 2 | **OECD REGPAT** (PCT and EPO applications by inventor region)<br>Files: https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/ | HTTP 403 to scripts for the `.7z` archives, as for the Canadian atlas. | Download the REGPAT archives in a browser and register them with `pipeline.sources.oecd_files`. A Mexican TL2 region builder is then needed (MISSING_WORK A3.3). |
| 3 | **Ask policy documents** | The approved list in `pipeline/sources/policy_docs.py` is empty; candidates are listed in [CHAT.md](CHAT.md#policy-documents). | Approve or reject each candidate. |

## Retry later or engineer (no person needed)

| # | Source | What happened | What to do |
|---|---|---|---|
| 4 | **INEGI ENDUTIH 2024**<br>https://www.inegi.org.mx/programas/endutih/2024/ | The open-data page lists the 2024 files as pending (2026-12-07). Household internet uses the 2020 Census (ITER), stated on every value. | Retry; ENDUTIH is a survey with state-level estimates only, so it would add a state series, not replace the metropolitan census values. |
| 5 | **INEGI EDN** (business births and deaths)<br>https://www.inegi.org.mx/programas/edn/ | Not fetched yet. | Add to Worker C (MISSING_WORK A3.2). |
| 6 | **IMPI** patents by place<br>https://www.gob.mx/impi | No machine-readable table by inventor or applicant state found on impi.gob.mx or datos.gob.mx. | Search again (MISSING_WORK A3.4); never derive state counts from press releases. |

## Not verified yet (the work exists, the check does not)

| # | Item | Status |
|---|---|---|
| 7 | Independent (Phase 2) audit of the Mexican bundle | Not run. Every displayed layer carries "independent re-audit pending". |
| 8 | Golden benchmarks in `pipeline/verify/golden_benchmarks.json` | Counts checked against the raw files by `pipeline/verify/test_golden_benchmarks.py`; entries say `"verified": true` only with an `evidence` path in `data/raw/`. |
| 9 | Ask live evaluation (40 questions, Spanish and English) | Not run; needs the owner's Cloudflare resources (MISSING_WORK A1.2). |
| 10 | Workers AI data retention | Confirmed for the Canadian atlas on 2026-12-06; re-check before release. |

## Research files

- `Mexico Innovation Atlas research.zip` (owner's evidence review, 2026-12-06): the framework this port follows.
  Where it disagrees with a primary source, the primary source wins and the disagreement is logged in
  `data/ISSUES.md` (for example, the publication lists eight interstate metropolises, not seven).
