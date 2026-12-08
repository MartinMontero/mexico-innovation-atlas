# CLAUDE.md — Mexico Innovation Atlas (Atlas de la Innovación en México)

Advisory instructions for Claude Code. Deterministic enforcement lives in `.claude/settings.json` and `.claude/hooks/`. If this file and a hook disagree, the hook wins.

Full specification: [docs/SPEC.md](docs/SPEC.md). Read it before any pipeline or UI work.

## Non-negotiable rules

1. **Never invent, mock, hardcode, or fabricate statistics.** Every displayed or stored figure must trace to a raw file in `data/raw/` with provenance metadata: `source_url`, `table_id`, `data_year`, `fetched_at`, `is_estimated`.
2. **No placeholder data in JSON.** Do not write mock, placeholder, dummy, or fake values into `data/` or `web/public/data/`. The PostToolUse hook rejects them, but do not rely on the hook to catch intent.
3. **Missing data is N/A, not zero.** Suppressed or unavailable cells are excluded from composite averages. Never zero-fill.
4. **If an endpoint returns HTTP 403/404 or requires a key:** stop that worker, log the exact failure in `data/ISSUES.md`, look for the official mirror (datos.gob.mx, the INEGI API or its `contenidos/masiva` bulk files), and never substitute numbers. Never disguise the client to get past a refusal: files that refuse scripts are downloaded by the owner in a browser and registered with `pipeline.sources.owner_files` or `oecd_files`.
5. **Use exact total-row matching** for INEGI tables: ITER municipal totals are `LOC == "0000"`, state totals `MUN == "000"`, Censos Económicos sector totals `CODIGO == "TOTAL DE SECTOR"` (see `pipeline/builders/metrics.py`). Never match totals by prefix (`startswith("Total")`).
6. **Imputed values are flagged.** Any imputed figure (for example a value apportioned from a state residual) must carry `is_estimated: true` and render with a `≈` prefix.
7. **Send a descriptive User-Agent** on every HTTP request. Several government servers block the default Python UA. Use a generic client name; do not put personal details in headers.

## Phase discipline

- The build has phases 0–5 (SPEC §8). `docs/PHASE.txt` holds the current phase number.
- Do not write UI, hex renderer, or visual assets until Phases 0–2 pass: `pytest pipeline/verify/` green, golden benchmarks reconciled, and `qa/VERIFICATION_REPORT.md` shows 0 critical failures.
- Phase 3+ work does not start until Phase 2's gate passes.
- Bump `docs/PHASE.txt` only when that phase's exit criteria are met, and say so in the commit message.

## Verification expectations

- Golden benchmarks in `pipeline/verify/golden_benchmarks.json` are **targets to check against live sources**, not truths. Entries marked `"verified": false` have not been confirmed against primary data yet. Do not present them as confirmed.
- When citing a figure in prose, state its vintage (for example "YTD first nine months 2026" rather than "Q3 2026").
- Do not repeat third-party statistics without a primary source. Unresolved `[unknown_url]`-style citations are not sources.

## Code conventions

- Pipeline: pure Python. Standard library first; `pyproj` and `shapely` only where equal-area projection and polygon joins need them.
- Each source script writes raw downloads to `data/raw/`, appends an entry to `data/manifest.json` (URL, status, SHA-256, vintage), and never overwrites a file without recording the change.
- Builders read only `data/raw/` and `data/processed/`. They never read from the network.
- Frontend (Phase 4+): Vite + React + TypeScript, reading precompiled JSON from `web/public/data/`. No backend, no runtime API keys.
  One owner-approved exception: the Cesium ion token for the 3D globe view (read-only scope, restricted to the site URLs, kept in git-ignored `web/.env.local`, loaded only by the lazy globe chunk; never commit or print it). See [docs/CESIUM.md](docs/CESIUM.md).
  Second owner-approved exception (2026-12-03): an "Ask the atlas" chat backend as a Cloudflare Worker, retrieval-augmented over the atlas's own published data and docs, modelled on AbandonaBA's production path. Cloudflare bindings only (Workers AI, Vectorize, D1, KV, rate limiter), no third-party API keys. It must not invent figures: every number in an answer has to come from a retrieved source and is checked before display; when retrieval or the check fails it shows sources only. No logging of questions or answers.
  Third owner-approved exception (2026-12-08, decision O2): the suggestion form (`POST /api/suggest` in the same Worker) opens a public pull request per submission. It uses two owner-set Worker secrets, `GITHUB_TOKEN` (fine-grained, this repository only, Contents and Pull requests read/write) and `TURNSTILE_SECRET`; never commit, print or log them. Off unless `SUGGEST_ENABLED` is `true`. A submission never changes data: figures still need a primary source in `data/raw/`. See [docs/SUGGESTIONS.md](docs/SUGGESTIONS.md).
- Bilingual ES/EN, Spanish first: keep official Spanish names (Ciudad de México, Nuevo León, San Luis Potosí, Querétaro) unchanged in the data, accents included.

## Commands

```powershell
python -m venv .venv; .venv\Scripts\python -m pip install -r requirements-dev.txt   # one-time setup
.venv\Scripts\python -m pipeline.sources.run_phase1   # Phase 1: all workers in parallel (add --skip-openalex without a key, --skip-denue to skip the 33 DENUE ZIPs)
.venv\Scripts\python -m pipeline.sources.mx_geo         # Worker A: MG 2024 boundaries, Metrópolis de México 2020, NALCMS 2020 (network)
.venv\Scripts\python -m pipeline.sources.mx_population  # Worker B: CONAPO projections, Census 2020 ITER (network)
.venv\Scripts\python -m pipeline.sources.mx_economy     # Worker C: PIBE, Censos Económicos 2024, DENUE (network)
.venv\Scripts\python -m pipeline.sources.mx_openalex    # Worker D: OpenAlex distinct works per metropolis and state (network + key)
.venv\Scripts\python -m pipeline.sources.worldbank      # national context series (network; never a subnational substitute)
.venv\Scripts\python -m pipeline.sources.mx_endutih     # ENDUTIH 2024 state tables, households with internet (network)
.venv\Scripts\python -m pipeline.sources.mx_impi         # IMPI en cifras workbook, patent applications by state (network)
.venv\Scripts\python -m pipeline.sources.mx_secihti_pdfs # SECIHTI project-list PDFs (network; ruling O7)
.venv\Scripts\python -m pipeline.sources.owner_files <file> ...   # register owner-downloaded datos.gob.mx files: SNII, SECIHTI F002/F003 and 2025 results, RENIECYT, SEP CNCT, CONAPO municipal (no network)
.venv\Scripts\python -m pipeline.sources.oecd_files <7z> <7z>   # OECD patent archives the owner downloaded in a browser (server answers 403 to scripts; no network)
.venv\Scripts\python -m pipeline.builders.run_phase3    # Phase 3: boundaries, metro crosswalk, hex grids, metrics, scores, findings, web bundle, preservation, chat corpus (no network)
.venv\Scripts\python -m pipeline.builders.preservation --check   # re-verify fixity of data/raw and the published bundle (docs/PRESERVATION.md)
.venv\Scripts\python -m pipeline.r2_backup push        # copy new/changed data/raw files to the private R2 bucket atlas-mx-raw and re-check each SHA-256 (ruling O10)
.venv\Scripts\python -m pipeline.r2_backup restore     # fresh clone: download data/raw from R2, every file checked against its SHA-256
.venv\Scripts\python -m pipeline.sources.policy_docs          # Ask: fetch approved policy documents (network)
.venv\Scripts\python -m pipeline.builders.chat_corpus         # Ask: policy passages + corpus (no network; runs in run_phase3)
node godot/tools/gen_i18n.mjs                                  # 4X view: regenerate godot/scripts/i18n.gd from web/src/i18n.ts
cd web; npx wrangler dev -c worker/wrangler.indexer.jsonc --port 8788 --ip 127.0.0.1   # Ask: local indexer (owner's Cloudflare login; routes need header X-Atlas-Indexer: 1; isLocal is a hostname check only)
cd web; npm run chat:index                                     # Ask: embed changed corpus entries
.venv\Scripts\python -m pytest pipeline/verify -q     # Phase 0+ gate, part 1
cd web; npm ci; npm run build           # Phase 4+ gate, part 2 (required once docs/PHASE.txt >= 4)
cd web; npm run preview                  # serve the built site at http://localhost:4173 (4X view at /godot/index.html)
```

## Git

- Commit only when asked.
- Commit messages: imperative subject, then a body explaining the why. Name the phase when a phase exit is reached.
- Never commit `data/raw/`, `.claude/state/`, or secrets.
