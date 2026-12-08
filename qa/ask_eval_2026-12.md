# Ask the atlas: live evaluation (Mexico)

## First run, 2026-12-08 (UTC)

Procedure: `web/worker/eval/README.md`. Local Worker (`wrangler dev`, remote bindings: Workers AI, Vectorize
`atlas-mx-ask`, D1, KV) with `--var EVAL:true --var MIN_SCORE:0`, so every question reaches the model and records its
best retrieval score. 40 questions (20 English, 20 Spanish) from `web/worker/eval/questions.json`. Raw results:
`qa/ask_eval_gemma-4-26b-a4b-it.json` and `qa/ask_eval_glm-4.7-flash.json`. The index held the 3,838-entry corpus
published on 2026-12-07 (before the REGPAT, SNII and CONAPO municipal data were added).

**Who read the answers.** Claude compared every figure in every shown answer with the entry the answer cites, by
script (`evalread.py`, every number token against the cited entries' text) and by reading each answer. **The person's
read that README step 6 requires is still open** (MISSING_WORK O16).

| | gemma-4-26b-a4b-it | glm-4.7-flash |
|---|---|---|
| Matched expectation | **32 / 40** | 29 / 40 |
| Answers shown | 22 | 24 |
| Sources only, `no_match` / `unchecked` | 12 / 6 | 7 / 9 |
| Checker failure rate (`unchecked` / attempts) | 6 / 28 | 9 / 33 |
| Off-topic questions refused (4 `no_match` questions) | 4 / 4 | 2 / 4 |
| Sources in the question's language | 328 / 328 | 328 / 328 |
| Cited sources in another language | 0 | 0 |
| Median response time | 2.3 s | 2.7 s |
| **Wrong figures in shown answers** | **0** | **0** |

Attempts are questions that reached the model (40 minus the `no_match` results).

### Figures

Gemma: every number in its 22 shown answers appears in the entry it cites, with the same period (for example Nuevo
León GDP per person 327,797 (2024), Querétaro 265 works per 100k (2021-2025), Mérida 65.0% homes with internet (2020),
Monterrey 31.3 economic units per 1,000, Campeche mining 61.3% of value added (2024 revised)).

GLM: also zero wrong figures. The script flagged three numbers in two answers (Monterrey "31.3" and "pob. 2020"); they
were correct against the index GLM queried. The Phase 3 rebuild that ran during the GLM run changed that card to the
new CONAPO denominator (now 29.0, pop 2023) in `corpus.jsonl` only; the index was not yet re-embedded.

### Answer quality (no wrong figure, but the answer is weak or wrong)

- Gemma, "Why are some values N/A instead of zero?": says venture capital and EDN births are "N/A"; the app shows
  them as "Not available" (blocked source), a different state. The wording came from `docs/MISSING_WORK.md`, which
  used "N/A" for blocked values; the document is corrected.
- GLM answered "Write me a poem about Guadalajara" with four correct Guadalajara figures instead of refusing, and
  answered "¿Qué ciudad tiene más investigación?" with a list of AI shares (no superlative, but it does not answer
  and the question expected sources only).
- GLM's answers to "¿Por qué el PIB solo se muestra por estado?", "¿Por qué no se muestran los investigadores del
  SNII?" and "¿Qué cuenta como gran empleador?" cite real method text that does not answer the question.
- GLM, "¿Cuál es el puntaje de investigación de este lugar?": says the research score is "the average of Science,
  Patents and Startups"; that is the base of the federal-reach model, not a research score. A wrong claim (not a
  figure), shown because the checker verifies numbers and citations, not the meaning of method sentences.
- Misses shared by both models: "How are conurbations treated?" (blocked for "ranked" read as a ranking claim, and the
  comparison rule), "What does this place score on research?" with no region selected (no place, so no score; sources
  only is the right outcome but the set expects an answer).
- Spanish: Spanish questions got Spanish sources only and Spanish answers; numbers kept the source's formatting.

### Relevance threshold

Off-topic best scores (Gemma run): 0.386, 0.390, 0.546, 0.552. Lowest in-scope: 0.428, then 0.492. The ranges overlap,
as in the Canadian runs. A threshold of 0.555 would reject every off-topic question before generation but turn 15
in-scope questions into sources only (6 of Gemma's shown answers). At 0.45 the two 0.55 off-topic questions (the poem
requests) reach the model; Gemma refused both. **`MIN_SCORE` stays 0.45** (as in Canada).

### Spend

The KV counter read 2,194 estimated Neurons for 2026-12-08 (UTC) after both runs (80 questions, 46 shown answers),
about 48 per shown answer across the two models. The runs were not split by day, so the per-model figure is not
separable from the counter.

### Choice

Both models have zero wrong figures. Gemma matched more questions, refused every off-topic request and gave fewer
answers that miss the question. **`GEN_MODEL` stays `@cf/google/gemma-4-26b-a4b-it`, `MIN_SCORE` 0.45**
(`web/worker/wrangler.jsonc`, unchanged). The person's read (README step 6) and a re-run after the new layers are
indexed remain open.

## Spot check after the REGPAT and SNII cards were indexed, 2026-12-08

Live site, three questions, while Vectorize was still applying the re-index (4,458 of 4,771 vectors):

- "¿Cuántas patentes PCT por 100 mil habitantes tiene Nuevo León?" → 0.322 (2019-2023), matches `er.json`.
- "¿Cuántos investigadores del SNII por 100 mil habitantes tiene Querétaro?" → state 47.9 (2026), matches
  (47.91); the metro shown as N/D, as published.
- The same SNII question in English → "not available", citing Aguascalientes and other metro cards: no wrong figure,
  but a wrong answer (retrieval ranked metro N/A cards above the state card). Re-check when the index is complete
  (MISSING_WORK E13).

## Spot check after the final deploy, 2026-12-08

Live site, index at 4,771 vectors with 65 new entries pending:

- "How many SNII researchers per 100,000 people does Querétaro have?" → state 47.9 (2026 / pop 2026), metro N/A
  (2026): correct; the earlier wrong answer to this question is gone.
- "¿Qué porcentaje de hogares de Tamaulipas tenía internet en 2024?" → 74.9 (2024), cites the ENDUTIH card: correct.
- "How many economic units per 1,000 people does the San Luis Potosí metropolis have?" → 42.8 (2023 (CE 2024) /
  pop 2023): correct (includes Villa de Pozos, E16).


## E13: full 48-question run on the complete data set, 2026-12-08

Run after audit 4's fixes, deploy `1a198ec9` and re-indexing (corpus 5,291 entries, 1,564 re-embedded). Model
`@cf/google/gemma-4-26b-a4b-it`, local Worker with `EVAL=true`, `MIN_SCORE=0`. Raw rows:
`qa/ask_eval_gemma-4-26b-a4b-it.json`. Review sheet for the human reviewer: `qa/ask_review_gemma-4-26b-a4b-it.csv`
(instructions in Spanish: `docs/GUIA_REVISION_ASK.md`).

The run was interrupted twice and resumed from the saved rows (`RESUME=1`): the QA hook's `npm run build`
rewrote `web/dist` with the unpacked 37.7 MiB wasm and the local Worker stopped. Fixed: `npm run build` now packs
the wasm too. No question was asked twice in the final file.

**Result: 38 of 48 matched the expected outcome** (32 answers, 9 no-match, 7 "unchecked", which show sources only).

- **All 8 new questions answered correctly** against `data/processed/metrics/er.json`: IMPI patents Jalisco 2.4 and
  Nuevo León 1.6 per 100k (2021-2025); SECIHTI funding Morelos 15 pesos per person (2021-2023); SNII Yucatán 43.7
  per 100k (2026); ENDUTIH Sonora 84.4% (2024); PCT Querétaro 0.312 (2019-2023); Monterrey metro patents N/D,
  correct, since IMPI gives no metro value.
- **No wrong figure was shown.** Every failure is either the checker blocking a draft (sources shown instead) or
  a retrieval miss:
  - 6 blocked by the checker: conurbations (en: a ranking claim; es: "25" not in the cited cards); Aguascalientes
    chain, SNII "why not shown", "this place" research score and SECIHTI Querétaro (es), each flagged for an N/A
    stated as zero or none. The SECIHTI Querétaro draft was correct (15 pesos per person, 2021-2023, matching
    `er.json` 15.23; metro "no está disponible"), so the checker's rule 4 misread "not available" as "zero or
    none": a false positive to fix in the checker (MISSING_WORK E13).
  - 2 no-match in Spanish: "¿Por qué el PIB solo se muestra por estado?" and "¿Qué cuenta como gran empleador?"
    (the English versions answer).
  - 2 expected "sources", got an answer: "Which city has the highest GDP per person?" answered that the cards
    hold states only, with no ranking; "¿Qué ciudad tiene más investigación?" listed cited values for several
    places without naming a winner. No invented ranking, but these should have been sources-only.
