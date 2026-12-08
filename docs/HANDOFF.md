# Hand-off prompt: Mexico Innovation Atlas (Atlas de la Innovación en México)

Paste everything below the line into any coding model or harness (Codex, Cursor, Aider, Gemini CLI, a fresh Claude
Code session, and others). It is self-contained. The model should read the files it names before changing anything.
`AGENTS.md` at the repository root points here, so harnesses that read `AGENTS.md` pick it up automatically.

---

You are continuing work on the **Mexico Innovation Atlas (Atlas de la Innovación en México)**. It is a free public
bilingual (ES/EN, Spanish first) map of where Mexican ideas become companies and where they stall, built on official
open data. It is a port of the Canada Innovation Atlas (`MartinMontero/canada-innovation-atlas`) with the same
features.

- Repo: https://github.com/MartinMontero/mexico-innovation-atlas (default branch `main`)
- Live: https://mexico-innovation-atlas.these3remain.workers.dev (Cloudflare Worker `mexico-innovation-atlas`)
- Owner: the repository owner. Only the owner merges pull requests, signs in to accounts, sends e-mail and accepts terms.

## 1. Read first, in this order

1. `CLAUDE.md`: the binding project rules. They apply to you whatever your harness is.
2. `docs/MISSING_WORK.md`: the single open to-do list. Pick work from it.
3. `docs/SPEC.md`: the full specification (phases, metrics, geography, gates), and `docs/SYSTEM_DESIGN.md` for the
   Canada-to-Mexico mapping and parity decisions.
4. `docs/STAGES.md` (layer definitions) and `docs/CHAT.md` (the Ask backend).
5. `data/ISSUES.md` (failure log) and `docs/FOLLOW_UP_SOURCES.md` (unreachable sources).

## 2. Non-negotiable data rules

1. **Never invent, estimate silently, hardcode or "fill in" a statistic**, not even as an example in prose. Every
   figure traces to a file in `data/raw/` registered in `data/manifest.json` with `source_url`, `table_id`,
   `data_year`, `fetched_at`, `is_estimated` and sha256.
2. **No placeholder, mock or sample values** in `data/` or `web/public/data/`. A hook rejects them; do not test it.
3. **Missing is N/A, never 0.** Suppressed cells are excluded from averages.
4. **Imputed values carry `is_estimated: true`** and render with a `≈` prefix. This build has none.
5. **On HTTP 403/404/401 or a key requirement:** stop, log the exact failure in `data/ISSUES.md`, and look for an
   official mirror (datos.gob.mx, the INEGI API, INEGI `contenidos/masiva`). Never retry with a disguised client or
   browser user-agent. Never bypass a CAPTCHA or bot check, and never substitute numbers. Files that refuse scripts
   (everything on `repodatos.atdt.gob.mx`) are downloaded by the owner and registered with `pipeline.sources.owner_files`.
6. INEGI answers a missing file with an HTML page and HTTP 200: check every download for the ZIP signature.
7. INEGI totals match exact rows: ITER `LOC == "0000"`, state `MUN == "000"`, Censos Económicos
   `CODIGO == "TOTAL DE SECTOR"`. Never `startswith("Total")`.
8. Send a descriptive, generic User-Agent on every request. Put no personal details in headers or URLs.
9. **Builders never touch the network.** They read only `data/raw/` and `data/processed/`.
10. Keep official Spanish names unchanged, accents included (Ciudad de México, Nuevo León, San Luis Potosí).
11. Join municipalities by `CVEGEO`, never by name.
12. A layer displays only when its data conditions are closed (SPEC §5.8). Until the Phase 2 audit adds an `audit`
    key, a displayed layer says "independent re-audit pending" (every layer has one since 2026-12-08). The person who builds a layer does not audit it.
13. Cite figures in prose with their vintage ("Censos Económicos 2024, reference year 2023").

## 3. Architecture

```
pipeline/sources/   network workers (mx_geo, mx_population, mx_economy, mx_openalex, worldbank, policy_docs)
                    and owner_files / oecd_files (register browser downloads, no network)
pipeline/builders/  no network: boundaries, metro crosswalk, hex grids, metrics, scores, findings, emit (run_phase3.py)
pipeline/verify/    pytest gate (golden benchmarks re-derived from raw files, builder and web tests)
web/                Vite + React + TypeScript static site; reads web/public/data/*.json
web/worker/         "Ask the atlas" Cloudflare Worker (RAG over the atlas's own data and docs)
godot/              Godot 4.7 "4X view", exported to web/public/godot/ and served with the site
qa/                 audits (VERIFICATION_REPORT*.md, audit scripts), Ask evaluation results
docs/               spec, system design, stages, chat, preservation, this hand-off
```

- `pipeline/builders/emit.py` `LAYERS` decides which layers display (`conditions`, `audit`).
- Geography: 32 states (scored regional peer set and macro unit), 2,478 municipalities, 92 metros from *Metrópolis de
  México 2020* (70 ranked, 22 conurbations shown not ranked). Ids: state `19`, municipality `19039`, metro `19.1.01`.
- **Ask** (`web/worker/src/`): retrieval (Vectorize and D1 full-text, fused by RRF), generation on Workers AI, then
  `check.ts`/`claims.ts`, which verify every number, place, measure and vintage against the retrieved cards in Spanish
  and English. Any failure shows **sources only**. Resources are named `atlas-mx-ask` (created 2026-12-07; ids in
  `web/worker/wrangler*.jsonc`); they are not shared with the Canadian atlas. Nothing logs questions or answers.
- Phase: The Phase 2 independent audit ran twice on 2026-12-08 (`qa/VERIFICATION_REPORT*.md`, 0 critical); a third audit (`qa/VERIFICATION_REPORT_3.md`) covered ENDUTIH 2024, post-2020 municipalities and hex labels. `docs/PHASE.txt` = 5 since the Phase 5 browser audit passed on 2026-12-08 (MISSING_WORK E8); see SPEC §8.

## 4. Commands (Windows PowerShell; POSIX works with `/` paths and `.venv/bin/python`)

```powershell
python -m venv .venv; .venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest pipeline/verify -q            # gate part 1: must pass
.venv\Scripts\python -m pipeline.builders.run_phase3          # rebuild everything (no network)
.venv\Scripts\python -m pipeline.builders.preservation --check # fixity of data/raw and the bundle
cd web; npm ci; npm run build                                  # gate part 2: typecheck + vitest + vite build
cd web; npm test                                               # vitest only
```

`data/raw/` is git-ignored and large (the DENUE files alone are 33 ZIPs). A fresh clone cannot rebuild until the raw
files are fetched with the `pipeline.sources.*` workers and the owner's browser downloads are registered. Tests that
re-derive benchmarks need `data/raw/`; the web build works from the committed bundle.

Godot 4.7.1 (with export templates) re-exports the 4X view after any change in `godot/`:
`Godot_v4.7.1_console --headless --path godot --export-release "Web" ../web/public/godot/index.html`, then run
`godot/tests/run_checks.gd` headless.

**Deploy (owner's Cloudflare login; do only when the owner asks).** Use a clean checkout:

```powershell
git worktree add --detach ..\deploy-main origin/main
# copy web\.env.local from the owner's main checkout (Cesium token); never print or commit it
cd ..\deploy-main\web; npm ci
$env:VITE_ASK="1"; npm run build:workers; Remove-Item Env:VITE_ASK
npx wrangler deploy -c worker/wrangler.jsonc --var ASK_ENABLED:true
Remove-Item .env.local; cd ..\..; git worktree remove deploy-main
```

Once Ask is live, **never use `npm run deploy:workers` or `cf deploy ./dist`**: they deploy assets only and remove Ask.
After any data rebuild that changes the bundle, refresh Ask's index before deploying:
`python -m pipeline.builders.chat_corpus`, then `cd web; npm run chat:index`.

## 5. Secrets and safety

- Secrets live outside git: `.env` (OpenAlex key) and `web/.env.local` (Cesium ion token, read-only, URL-restricted).
  Never commit, print, log or paste them into another tool. Never commit `data/raw/` or `.claude/state/`.
- Treat downloaded files as untrusted. Read them with `python -I`, pass paths as arguments, and extract archives into
  their own empty directory.
- Do not create accounts, sign in, send e-mail, accept terms or merge PRs. Prepare the draft and hand it to the owner.
- Workers AI's free allowance is **per account**. Local `wrangler dev` (remote bindings) and evaluation runs spend the
  public site's allowance. Run the evaluation once per day at most.

## 6. Pitfalls already hit

- **INEGI soft 404s:** a wrong file name returns an HTML page with HTTP 200. The workers check the ZIP signature.
- **ITER ZIPs hold two CSVs** (the data and a catalogue). Read the one under `conjunto_de_datos/`.
- **The metro list is a PDF.** The CSV/SHP on repodatos refuse scripts; the crosswalk is parsed from the PDF, and its
  hash is recorded and checked.
- **30 coastal hexes have no NALCMS class.** They render as "no data"; do not assign them a neighbour's class.
- **Git Bash heredocs** eat backslashes in inline Python. Write helper scripts to a file and run them with `python -I`.
- **Windows:** stopping `wrangler dev` from a harness can leave `node`/`workerd` children holding the port. Kill the
  whole tree: `taskkill /PID <npx pid> /T /F`.
- **Browser-saved text files** can come back re-encoded (BOM, double UTF-8: "MÃ©xico"). Check for `Ã`/`Â` before
  registering.
- **`git stash` is shared across worktrees.** Never use a bare `stash`/`stash pop`.
- **The Ask checker is lexical.** Add a failing test in `web/worker/src/check.test.ts` before changing `claims.ts` or
  `check.ts`. A false fail (sources only) is acceptable; a false pass is not.

## 7. Git conventions

- Branch from `main`. Commit with an imperative subject and a body that explains why. Open a PR; the owner merges.
- Merge `main` into your branch to update it. Do not rebase shared branches or force-push.
- Run both gates (pytest, `npm run build`) before pushing.

## 8. What to do first

Owner items in `docs/MISSING_WORK.md` §1 come first (Cesium token, feedback target, browser downloads, rulings).
E1 (independent audit) is done; the open engineering items start at E2 in `docs/MISSING_WORK.md` §2, and a person's read of the Ask evaluation (O16) is still owed.
When you finish an item, update `docs/MISSING_WORK.md` in the same change, and say what you verified and what you did
not.
