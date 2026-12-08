# Ask the atlas

Status: **live since 2026-12-07** at https://mexico-innovation-atlas.these3remain.workers.dev (`ASK_ENABLED=true`), deployed at the owner's request for parity with the Canadian atlas. **Several [Release gate](#release-gate) checks are still open** (policy documents, account plan, budget counter; the live evaluation and the independent data audits ran on 2026-12-08); on 2026-12-07 the owner decided to keep Ask on while they are open (MISSING_WORK O14).

Design: [docs/superpowers/specs/2026-12-03-ask-the-atlas-design.md](superpowers/specs/2026-12-03-ask-the-atlas-design.md) (written for the Canadian atlas; the Mexican build keeps its architecture). Authority: the second owner-approved exception in `CLAUDE.md`.

## What it can and cannot do

It can:

- Take a question in Spanish or English, up to 500 characters.
- Use the region and lens the visitor has selected, so "here" questions work.
- Give a short answer. Every sentence cites a source (an atlas data card, an atlas method note, or an approved policy document), except one short opening sentence (12 words or fewer). The model is told to use at most four sentences; the checker does not count them.
- Show the matching sources instead, when it has nothing relevant or cannot check an answer.

It cannot:

- Answer from outside the corpus. It has no web access and no memory between questions or visits.
- Describe trends, rank places, or compare places unless a cited entry says so.
- Give a number that is not in a cited entry. A checker tests every answer before it is shown. If the check fails, the panel shows sources only.

Sources-only reasons: `no_match` (nothing relevant), `unchecked` (the check failed), `allowance` (the daily budget is used), `busy`, `error`, and `rate_limited` (HTTP 429, no sources).

The panel appears only when the site is built with `VITE_ASK=1`. The endpoint `/api/ask` returns 404 unless the Worker variable `ASK_ENABLED` is `"true"`.

## Corpus

`data/processed/chat/corpus.jsonl` holds three kinds of entry. Every figure the bot shows comes from them. Policy passages do carry figures (for example peso amounts); the model is told to cite policy figures as that document's figures. The checker does not tie a policy figure to a place.

- **Cards** (`card`): one per region and displayed measure, built from the published bundle in `web/public/data/`. They use the site's own formatting, so they match the map. Layers the site hides are left out. Estimates keep `≈`. N/A stays N/A.
- **Methods** (`method`): passages from the site guide (including "Reading the numbers"), the caveats of displayed layers, and `docs/STAGES.md`, `docs/MISSING_WORK.md` and `docs/PRESERVATION.md`. Guide and caveat passages link to the site; the site does not serve `docs/`, so doc passages link to the file in the public repository (`github.com/MartinMontero/mexico-innovation-atlas`, to be created by the owner).
- **Policy** (`policy`): passages from the owner-approved list below. Each keeps its title, date, URL and licence.

### Policy documents

Fetched by `pipeline/sources/policy_docs.py` into `data/raw/policy/`. Licences are as recorded in the passages.

**The approved list is empty.** The Canadian atlas's list (Budget 2026, ISED and tri-agency pages) does not apply to
Mexico, and no Mexican document has been approved by the owner yet, so the corpus has cards and method passages only.
Candidates to put to the owner, all public federal pages (see the module docstring):

| Candidate | Publisher |
| --- | --- |
| Programa Especial de Humanidades, Ciencias, Tecnologías e Innovación, as published in the DOF | SECIHTI |
| Plan México (industrial policy pages) | Gobierno de México, gob.mx |
| SNII and national laboratories pages | SECIHTI |
| Methodology pages for Censos Económicos 2024, DENUE and the 2020 Census | INEGI |

Pages served from `repodatos.atdt.gob.mx` refuse scripted clients (data/ISSUES.md) and are not added. After the owner
approves entries, add them to `PAGES` in `pipeline/sources/policy_docs.py`, fetch, and rebuild the corpus.

## Rebuild the corpus

No network is needed. `run_phase3` runs it. It also writes the checker's gazetteer of region and measure names, `web/worker/src/gazetteer.json`, from the same cards. To run it alone:

```powershell
.venv\Scripts\python -m pipeline.builders.chat_corpus
```

To fetch or refresh the policy documents (network):

```powershell
.venv\Scripts\python -m pipeline.sources.policy_docs
```

## Index the corpus

Only the owner does this, with their own Cloudflare login. It is never run in CI.

Run everything from `web/`, in this order. Steps 1–7 were done on 2026-12-07 with the owner's login: D1
`bf3df9a9-5032-4a96-b528-9caeee8b6906`, KV `6db69b88edd3475b97bfffbc753864bd`, Vectorize `atlas-mx-ask` (1024,
cosine), corpus loaded (3,838 entries after the 2026-12-07 report update). Repeat only step 7 after the corpus changes.

1. `npx wrangler login`.
2. Create the resources:
   ```powershell
   npx wrangler d1 create atlas-mx-ask
   npx wrangler kv namespace create atlas-mx-ask
   ```
3. Put the returned ids in `worker/wrangler.jsonc` (`database_id`, KV `id`) and `worker/wrangler.indexer.jsonc` (`database_id`).
   Then apply the schema:
   ```powershell
   npx wrangler d1 execute atlas-mx-ask -c worker/wrangler.jsonc --remote --file=worker/schema.sql
   ```
4. Create the Vectorize index:
   ```powershell
   npx wrangler vectorize create atlas-mx-ask --dimensions=1024 --metric=cosine
   ```
   1,024 is the documented output size of `@cf/baai/bge-m3`, a multilingual model that covers Spanish. Dimensions cannot change later, so create the index before starting the indexer.
5. Terminal 1: start the local indexer, bound to the loopback address:
   ```powershell
   npx wrangler dev -c worker/wrangler.indexer.jsonc --port 8788 --ip 127.0.0.1
   ```
   The indexer's own guard (`isLocal`) only checks the request's hostname (`127.0.0.1`, `localhost`, `[::1]`); `--ip 127.0.0.1` is what keeps other machines from reaching it.
6. Terminal 2: confirm the embedding dimensions. Every indexer route needs the header `X-Atlas-Indexer: 1`.
   ```powershell
   Invoke-RestMethod http://127.0.0.1:8788/dims -Headers @{ "X-Atlas-Indexer" = "1" }
   ```
   If it does not report 1024, stop terminal 1, delete the (still empty) index with `npx wrangler vectorize delete atlas-mx-ask`, create it again with the reported value, and start terminal 1 again.
7. Terminal 2: embed the corpus.
   ```powershell
   npm run chat:index
   ```

The first load embeds every entry. Keep it under the day's allowance (check the day's spend first; see the evaluation README).

The loader compares hashes, so it embeds only new or changed entries and deletes removed ones.

## Local preview

From `web/`, with the index loaded and real ids in the configs:

```powershell
npx wrangler dev -c worker/wrangler.jsonc --port 8787 --var ASK_ENABLED:true
```

Build the site with `VITE_ASK=1` so the panel appears. All bindings are remote, including KV, so preview and evaluation runs use Workers AI and count against the real day counter and the free allowance.

## Evaluation

`web/worker/eval/` holds 40 questions (20 Spanish, 20 English) about Mexican places and measures, and a runner. The procedure, spend rules and reading rule are in [web/worker/eval/README.md](../web/worker/eval/README.md). In short: run each candidate model, record best retrieval scores, choose `MIN_SCORE`, then read every answer and compare each figure with its cited source. A model with any wrong figure is not chosen.

First live run: 2026-12-08 (UTC), both models ([qa/ask_eval_2026-12.md](../qa/ask_eval_2026-12.md)). Zero wrong figures for both; Gemma matched 32/40 and GLM 29/40. `GEN_MODEL` stays `@cf/google/gemma-4-26b-a4b-it` and `MIN_SCORE` stays `0.45` (the off-topic and in-scope score ranges overlap, as in Canada). Claude read every answer against its cited entries; a person's read is still open (MISSING_WORK O16).

## Privacy

What the code and configs show:

- The Worker has no `console` logging, and observability is disabled in both Wrangler configs. Questions and answers are not logged or stored.
- The client IP is used only as a one-way hash that keys the rate limiter. The hash is not stored.
- KV holds only the day's Neuron estimate, under the key `neurons:<UTC date>`. It expires after two days. See [Allowance](#allowance) for the counter's limits.
- D1 and Vectorize hold the corpus only.

Verified for the Canadian atlas on 2026-12-06 and re-checked for this deployment on 2026-12-08: Cloudflare's [Workers AI data usage](https://developers.cloudflare.com/workers-ai/platform/data-usage/) page (last updated 2026-10-16) states zero data retention for standard inference requests and no training on customer content. This covers the Workers AI models used here. It does not cover AI Gateway or logging, which this Worker does not use.

## Allowance

Workers AI's free allowance is 10,000 Neurons a day (Cloudflare docs, read 2026-12-02; check again before release) and resets at 00:00 UTC. The Worker stops generating at an estimated 9,000 Neurons a day (`DAILY_CAP` in `web/worker/src/budget.ts`) and answers with sources only until the reset. Rate limit: 6 requests per 60 seconds per hashed IP.

### Limits of the budget counter

The day counter is a KV key, kept for this branch (spec §6). Accept these limits before release, or move the counter to D1:

- KV allows about one write per second to the same key. The Worker writes once per request (the embedding and generation estimates summed, after the request settles), so bursts above that rate lose updates.
- Workers Free has a daily KV write quota. Every request that reaches a model spends one write.
- KV reads are cached at the edge, so a fresh total can take time to be seen. The counter can run behind under load.
- A failing write is swallowed on purpose: it never changes the answer. The total then undercounts.
- Local `wrangler dev` runs use the same remote KV and spend the same writes and Neurons.

On Workers Free the real backstop is Workers AI itself: once the free allocation is used, its quota error is mapped to the `allowance` reason and the panel shows sources only. The counter only stops earlier, with a margin.

## Known limits

- The checker is lexical. Its Spanish vocabulary (superlatives such as "el más alto" or "-ísimo", comparisons such as "supera a" or "por encima de", trend verbs, number words) is a port of the Canadian French vocabulary, tested in `web/worker/src/check.test.ts` ("Spanish answers (es-MX)"). Idiomatic wording for trends, superlatives or equality can slip through. The prompt, the live evaluation and the independent audit are the backstops.
- A card's unit label is not required in the answer: the Canadian live run had a percentage card quoted without "%". Numbers found only in a policy table row are rejected (table cells lose their column headings and units).
- The checker reads a figure against the nearest place named before it, and region and measure names from the generated gazetteer. Known false passes, left open for the independent audit (found by the final re-review):
  - A figure with no place before it is not checked, so "Economic units per 1,000: A in Monterrey and B in Saltillo" with the two places swapped passes.
  - A measure swap between two co-cited cards in one sentence passes, because measures are checked per sentence, not per figure.
  - A denominator added to a card that has none ("16 municipios por 100 mil hab."), and a denominator word the checker does not know ("por 100 mil hogares"), pass.
  - A policy figure named with a place ("Monterrey recibirá N millones de pesos", with N taken from a policy passage) passes.
  - A vintage year beside a value passes even when it is not that value's year.
  - Nicknames for places are not recognised.
- A card figure must keep its denominator in its own sentence ("el de Nuevo León fue de $X" after a sentence that said "PIB por persona" is sent to sources only). This is a safe false fail.
- Answers are only as good as the retrieved entries. When retrieval finds nothing relevant, the panel says so.
- The panel shows only in builds made with `VITE_ASK=1`.

## Release gate

The panel stays off any public site until every check below passes and the owner says so.

| Check | State |
| --- | --- |
| Owner's Cloudflare setup done (login, D1, KV, Vectorize, remote schema, index loaded) | Done 2026-12-07 (Vectorize was still processing at deploy: MISSING_WORK E7) |
| No empty `database_id` or KV `id` remains in `web/worker/wrangler*.jsonc` | Passes |
| Policy documents approved by the owner and fetched | Not done (list empty) |
| Zero data retention confirmed | Re-checked 2026-12-08 for this deployment: Cloudflare's data-usage page (modified 2026-10-16) says Workers AI does not train on customer content and keeps no content from plain inference; Ask stores no questions or answers (only its corpus vectors and a KV spend counter) |
| Live evaluation run, results in `qa/ask_eval_*`, wrong-figure count zero | Done 2026-12-08: 0 wrong figures (both models); person's read open (O16) |
| `GEN_MODEL` and `MIN_SCORE` chosen by the evaluation | Done 2026-12-08: Gemma, 0.45 |
| Independent audit recorded in `qa/VERIFICATION_REPORT.md` | Done 2026-12-08: two audits of the data bundle (`qa/VERIFICATION_REPORT.md`, `qa/VERIFICATION_REPORT_2.md`), 0 critical findings. They did not audit the Ask Worker itself (report 2, §8); the checker is covered by `check.test.ts` (598 tests) and the live evaluation |
| Account plan confirmed (Workers Free or Paid) | Not done |
| Budget counter limits accepted, or counter moved to D1 (see [Limits of the budget counter](#limits-of-the-budget-counter)) | Not done |
| Corpus rebuilt against the bundle being deployed and `npm run chat:index` run (index matches that corpus) | Done 2026-12-08 (4,837 entries; Vectorize applies the last changes asynchronously, MISSING_WORK E7) |
| Panel–Worker contract test passes (`web/src/ask.test.ts`) | Passes |
| `pytest pipeline/verify -q` and `cd web; npm run build` pass | See the latest gate run in `docs/HANDOFF.md` |

Check for empty resource ids (no output means clean):

```powershell
Select-String -Path web\worker\wrangler*.jsonc -Pattern '"(database_id|id)": ""'
```

## Release (only after the gate passes and the owner says so)

Required first: rebuild the corpus against the bundle being deployed, then embed it, so the index and the checker's gazetteer match the published site. The index is not tied to the site build; a stale index answers from old figures.

```powershell
.venv\Scripts\python -m pipeline.builders.chat_corpus
cd web; npm run chat:index; cd ..
```

Then:

```powershell
cd web; $env:VITE_ASK="1"; npm run build:workers; Remove-Item Env:VITE_ASK
npx wrangler deploy -c worker/wrangler.jsonc --var ASK_ENABLED:true
```

This replaces the assets-only deploy (`cf deploy ./dist`, `npm run deploy:workers`) for the same Worker name, which would otherwise remove Ask. Do not run these commands before the gate passes.
