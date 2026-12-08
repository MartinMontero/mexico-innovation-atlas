# Suggestion form (owner decision O2)

"Enviar una sugerencia / Send a suggestion", in the How to read panel, lets anyone send a suggestion, a
contribution, a correction or a request. Each submission becomes a **public pull request** on
https://github.com/MartinMontero/mexico-innovation-atlas: a branch `suggestion/<date>-<id>` with one file
`contributions/<date>-<id>.md`, and a PR whose description repeats it. The form says before sending that the
submission, and any name given for credit, will be public.

A submission never changes the atlas's data. A correction is reviewed like any change: a figure enters only with a
primary source in `data/raw/` (CLAUDE.md rule 1).

## What protects it

| Control | Where | Setting |
|---|---|---|
| Cloudflare Turnstile (proves a person) | form + `worker/src/suggest.ts` | required on every submission |
| Honeypot field | form | a filled hidden field is dropped |
| Rate limit per client | `SUGGEST_LIMITER` in `worker/wrangler.jsonc` | 2 per minute (IP used only as a one-way hash) |
| Daily cap | KV key `suggestions:<UTC date>` | 40 pull requests a day (`DAILY_PR_CAP`) |
| Size limits | `validateSuggestion` | title 5-120, text 20-5,000, place 120, credit 80 characters; source must be http(s) |
| No notifications | `quiet()` | `@` and `#123` in submitted text cannot mention people or link issues |
| No Markdown breakout | `quote()` | submitted text is quoted line by line |
| No logging | Worker observability off | nothing about a submission is stored outside the PR |

## Turning it on (owner steps)

The form is built and deployed but **off**: without the steps below the panel says the channel is not set up and
`/api/suggest` answers 404.

1. **Turnstile widget.** Cloudflare dashboard → Turnstile → Add widget. Hostname
   `mexico-innovation-atlas.these3remain.workers.dev` (add `localhost` for testing). Mode: Managed. It gives a
   **site key** (public) and a **secret key**.
2. **GitHub token.** https://github.com/settings/personal-access-tokens/new → fine-grained token, resource owner
   MartinMontero, **Only select repositories: mexico-innovation-atlas**. Repository permissions: **Contents: Read and
   write**, **Pull requests: Read and write**; nothing else. Set an expiry and a calendar reminder to renew it.
3. **Secrets** (from `web/`; each command asks you to paste the value, which is never shown or stored in files):

   ```powershell
   npx wrangler secret put GITHUB_TOKEN -c worker/wrangler.jsonc
   npx wrangler secret put TURNSTILE_SECRET -c worker/wrangler.jsonc
   ```

4. **Site key.** Add one line to git-ignored `web/.env.local`: `VITE_TURNSTILE_SITE_KEY=<site key>`.
5. **Deploy** with the form on (Ask stays on):

   ```powershell
   cd web; $env:VITE_ASK="1"; npm run build:workers; npx wrangler deploy -c worker/wrangler.jsonc --var ASK_ENABLED:true --var SUGGEST_ENABLED:true
   ```

6. Send one test suggestion and close its PR.

## Reviewing submissions

Each PR is labelled in its title (Sugerencia, Contribución, Corrección, Solicitud). Close or merge it as with any PR;
merging only adds the Markdown file under `contributions/`. Acting on it (a new source, a fix) is a separate change.

## State (2026-12-08)

Live. The Turnstile widget is "Mexico Innovation Atlas suggest form" (its own widget, not shared with other
projects; allowed hostname `mexico-innovation-atlas.these3remain.workers.dev`). Deploy with
`--var SUGGEST_ENABLED:true` every time, or the route answers 404. Run wrangler commands from `web/`.
