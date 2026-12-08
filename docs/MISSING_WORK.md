# Missing work and unreachable sources

The complete open list for the Mexico Innovation Atlas (Atlas de la Innovación en México), as of 2026-12-07 (UTC).
Every item says who acts, the exact next step, and how to tell it is done. Sources and pages that could not be
reached are in part B, with direct links. Background detail stays in [FOLLOW_UP_SOURCES.md](FOLLOW_UP_SOURCES.md)
and [data/ISSUES.md](../data/ISSUES.md). This file is the one to-do list; the hand-off prompt for other models is
[HANDOFF.md](HANDOFF.md).

Not deployed. The repository has no commits and no remote yet.

Who acts: **Owner** = a person must do it (sign-in, download, e-mail, decision). **Engineer** = any coding agent or
developer can do it from this repository. **Retry** = no person needed, try again later.

---

## A. Missing work

### A1. Publish and deploy (Owner)

| # | Item | Exact next step | Done when |
|---|---|---|---|
| 1 | **GitHub repository.** | Create `mexico-innovation-atlas` on GitHub, add it as `origin`, and ask the engineer to commit and push. `data/raw/`, `.env` and `web/.env.local` are git-ignored and must stay so. | `git log origin/main` shows the first commit |
| 2 | **Cloudflare resources for Ask.** The Worker configs have empty ids on purpose: the Canadian atlas's ids were removed. | Signed in as the owner, from `web/`: `npx wrangler vectorize create atlas-mx-ask --dimensions=1024 --metric=cosine`, `npx wrangler d1 create atlas-mx-ask` (then `npx wrangler d1 execute atlas-mx-ask --remote --file worker/schema.sql`), `npx wrangler kv namespace create atlas-mx-ask`. Paste the returned ids into `web/worker/wrangler.jsonc` and `web/worker/wrangler.indexer.jsonc` (see [CHAT.md](CHAT.md)). | `npx wrangler deploy --dry-run -c worker/wrangler.jsonc` passes |
| 3 | **First deploy.** | Only after A1.2 and the A2 checks. Use the Ask-preserving deploy in [HANDOFF.md](HANDOFF.md), never `npm run deploy:workers` once Ask is live. | The site answers at the owner's workers.dev URL |
| 4 | **Cesium ion token** for the 3D globe. | Create a read-only token restricted to the site URLs; put it in git-ignored `web/.env.local` as described in [CESIUM.md](CESIUM.md). Without it the globe view says it is not configured. | The globe view loads terrain |
| 5 | **Feedback target** (C10). | Choose a mailto or form URL and set `FEEDBACK_URL` in `web/src/config.ts` (`?lang=es|en` is appended). | "Send a suggestion" opens it |
| 6 | **OpenAlex API key.** Already used for this build (in the untracked `.env`). | Keep it out of git. Rotate if it is ever printed. | — |

### A2. Data the owner must download in a browser (Owner, then Engineer)

datos.gob.mx serves every file from `repodatos.atdt.gob.mx`, which answers HTTP 403 to scripted clients. The project
never disguises its client, so these files need a browser download. Register each with
`.venv\Scripts\python -m pipeline.sources.owner_files <file> ...`, then rebuild with `run_phase3`.

| # | File | Switches on | Dataset page |
|---|---|---|---|
| 1 | SECIHTI SNII padrón (`s191_snii_*.csv`) | `research_chairs` lens; SNII indicator in the Science stage | https://www.datos.gob.mx/ (search "SNII") |
| 2 | SECIHTI projects funded, F002 and F003 | research funding per person in the Science stage | https://www.datos.gob.mx/ (search "F002", "F003") |
| 3 | CONAPO municipal population projections 2020-2040 (`pobproy_quinq1`) | metropolitan science per 100k; 2021-2025 and 2024+ populations for every metropolitan ratio | https://www.datos.gob.mx/ (search "proyecciones municipios") |
| 4 | OECD REGPAT archives (`.7z`) | `intl_patents` lens; needs a Mexican TL2 region builder (Engineer) after registration with `pipeline.sources.oecd_files` | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/ |

The `owner_files` script checks each file (CSV header and rows; ZIP CRC), copies it to `data/raw/` and records its
hash in `data/manifest.json`. A different file never silently replaces a registered one (`--replace` records the
change).

### A3. Engineering work (Engineer)

| # | Item | Next step | Done when |
|---|---|---|---|
| 1 | **Independent audit (Phase 2) of the Mexican build.** Every displayed layer carries "independent re-audit pending". | A fresh reviewer who did not write the builders re-derives the canary metropolises and 10 hand-picked metros from `data/raw/`, writes `qa/VERIFICATION_REPORT.md` and adds an `"audit"` key per layer that passes. | 0 critical findings recorded |
| 2 | **Business births (EDN).** | Add EDN to `pipeline/sources/mx_economy.py` (state tables, latest edition), log any refusal in `data/ISSUES.md`, and build `business_opening_rate` labelled "births", not startups. | Startups stage has two indicators |
| 3 | **REGPAT region builder for Mexico.** | After A2.4: port the Canadian `regpat.py` to Mexican TL2 regions (states); metropolises stay N/A unless REGPAT publishes a finer key. | `intl_patents` shows by state |
| 4 | **IMPI.** | Search again for a machine-readable table of applications by applicant or inventor state (IMPI en cifras, SIGA, datos.gob.mx). If one exists, state the address basis in the label. | `patents_ip` displays or the search is recorded |
| 5 | **Ask: eval run and index.** | After A1.2: `npm run chat:corpus`, start the local indexer, `npm run chat:index`, then the 40-question eval (`web/worker/eval/README.md`). | Eval results saved under `qa/` |
| 6 | **Godot Web export** must be redone after every change in `godot/`. | `Godot_v4.7.1 --headless --path godot --export-release "Web"`, then `tests/run_checks.gd`. | `web/public/godot/` matches `godot/` |
| 7 | **Playwright audit (Phase 5).** | Port the Canadian checks to the Mexican presets, lenses and ids; save screenshots in `qa/screenshots/`. | 0 console errors, 0 JSON 404s |

### A4. Owner rulings

| # | Item |
|---|---|
| 1 | Sensitivity of the government-science rule: national institutes based in state capitals (for example in Cuernavaca, Hermosillo, Ciudad de México) are reported as government totals, not credited to the city. Confirm or change the rule. |
| 2 | Multi-campus systems credited to the head office (Tecnológico de Monterrey, TecNM, UNAM campuses recorded under one OpenAlex institution). Confirm the disclosure, or fund a campus-level crosswalk. |
| 3 | Policy documents for Ask: approve the list in `pipeline/sources/policy_docs.py` before it is fetched and indexed. |

---

## B. Sources and pages that could not be reached

Nothing blocked was ever replaced with substitute numbers.

| Source | Direct link | What came back | State | What unblocks it |
|---|---|---|---|---|
| datos.gob.mx file host | https://repodatos.atdt.gob.mx/ | HTTP 403 to every scripted request (2026-12-07) | **Blocked: owner download** | A2 |
| IMPI patents by place | https://www.gob.mx/impi | No machine-readable table by inventor or applicant state found | **Not published** | A3.4 |
| OECD REGPAT archives | https://webfs-sti.oecd.org/files/STI-PIE/IP_DATA/2026_2/ | HTTP 403 to scripts | **Blocked: owner download** | A2.4 |
| INEGI ENDUTIH 2024 | https://www.inegi.org.mx/programas/endutih/2024/ | Open-data page lists the 2024 files as pending | **Retry** | Household internet uses the 2020 Census meanwhile |
| INEGI EDN | https://www.inegi.org.mx/programas/edn/ | Not fetched yet | **Engineer** | A3.2 |

### Data that does not exist at the needed geography (not access failures)

- **GDP below the state:** INEGI PIBE is by state only. Metropolises show census gross value added instead.
- **Venture capital by state or city:** AMEXCAP and LAVCA publish national totals only.
- **Federal innovation programme recipients with locations:** no geocoded register, so Track 2 and the
  federal reach and technology funding lenses are not computable.
- **High-growth enterprises:** no open longitudinal enterprise register.
- **Innovation clusters and AI compute sites:** no official national list with verified locations.
- **STEM workforce:** field of study is only in the 2020 Census sample microdata.
