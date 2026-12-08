# Mexico Innovation Atlas — 4X view (Godot 4)

A Civilization-style hex client for the atlas. It reads the **same static bundle** as the
React app (`web/public/data/*.json`) and applies the **same rules**:

- every number comes from the bundle (nothing is copied, hardcoded or derived beyond formatting);
- blocked values show "Not available", missing values "N/A", never 0; estimates carry `≈`;
- lenses whose layer has `display: false` in `layers.json` are listed but disabled, with the
  layer's reason as tooltip, and the lens cannot be switched to even by URL or script;
- city yields follow the gating of the layer behind them (science stays "… pending
  verification" while `layers.science.display` is false).

## What it renders

| Feature | Source |
| --- | --- |
| Terrain tiles (bevelled hexes with biome glyphs: canopies, scrub, grass, fields, reeds, bare ground, city blocks, ripples; NALCMS 2020 classes) | `hex_national.json` (10 km) `biome` + `biome_order`, colours from `web/src/colors.ts` |
| Lenses: Terrain; by state: GDP per person, research works per 100k, venture capital; by metropolis: business density, STEM workforce, SNII researchers, AI research, household internet, tech funding, patents, international patents, federal reach; innovation chain diagnosis | `lens.gd`, a one-for-one port of `web/src/lens.ts` (same quantile breaks and legend) |
| State, metropolis borders and coastline | neighbour tests from `HexMap.tsx`, drawn as constant-width GPU lines (`border.gdshader`) |
| City markers and banners with gold / science / industry / growth yields | `map_features.json` `cities[].yields`; banner badge is metropolis population from `regions.json`; one banner colour per state |
| University Wonders | `map_features.json` `wonders.items` (rank, citations received 2021–2025) |
| Cluster head offices (blue diamonds) | `map_features.json` `beacons.items`, only while `layers.cluster_beacons.display` |
| AI compute & infrastructure sites (orange squares, with credit) | `map_features.json` `ai_compute.items`, only while `layers.ai_compute.display` |
| Science lens and science disclosures (government HQ, coverage) | `regions.json` metrics + `science_context.json`, only while `layers.science.display` |
| 5 km corridor insets (Centro, Bajío, Monterrey–Saltillo, Guadalajara) | `hex_inset_*.json`, loaded on demand |
| Inspector (metropolis / conurbation / state) | `regions.json`, `scores.json`, mirrors `Inspector.tsx` |
| "+ source" on every figure: publisher, table, vintage, fetch date, SHA-256, link | the metric's `source`, resolved against `provenance.json` (`scripts/provenance.gd`) |
| Sources & known gaps panel (top bar) | `provenance.json` inputs grouped by publisher; hidden layers, reasons and conditions, and caveats from `layers.json` |
| Compared with metropolises of similar size (median, n) | `regions.json`; population bands < 250k, 250k–500k, 500k–1M, > 1M; only `ok` values, estimates and N/A excluded (`scripts/peers.gd`) |
| Data vintage and source under each data lens's legend | most common `year` and `source` of the published values the lens colours |
| Compare two cities: "Compare with another city", then click a second one (or `?compare=19.1.01,14.1.01`) | `regions.json` values side by side, outlined in two colours; per figure: comparable, with care (estimate, different years or sources) or cannot compare (N/A, Not available); `scripts/compare.gd` |
| Coverage grid in the Sources panel | counts of published, ≈, N/A and not-available values per figure and kind of place |
| Less motion (top bar; follows the system setting; `?motion=reduced`, `--less-motion`) | stops water, swells, the selection pulse and camera easing |
| Kiosk mode (`?kiosk=1`, `--kiosk`) | hides the 2D link, stores nothing, returns to the opening view after a quiet minute |
| ES / EN | `i18n.gd`, generated from `web/src/i18n.ts` by `tools/gen_i18n.mjs`; shares the `atlas-lang` preference with the React app on the web |

Hex geometry (`hex_geo.gd`) is the pointy-top axial layout of `web/src/hex.ts`:
x = d(q + r/2), y = 1.5·(d/√3)·r in Mexico Albers metres (`+proj=aea +lat_0=12 +lat_1=17.5 +lat_2=29.5 +lon_0=-102`). The scene works in kilometres with
y pointing down so float32 vertices stay precise.

## Layout

```
godot/
  project.godot          Godot 4.7, GL Compatibility renderer (required for Web)
  main.tscn              single root node; the scene is built in scripts/main.gd
  export_presets.cfg     "Web" -> ../web/public/godot/index.html, "Windows Desktop" -> build/windows/
  scripts/
    main.gd              scene, UI, selection, presets, URL params, window.atlas4x API, QA shots
    atlas_data.gd        bundle loader (fetch on Web, file read on desktop)
    hex_geo.gd hex_grid.gd mesh_build.gd   geometry, grid columns, GPU meshes
    lens.gd i18n.gd      ports of lens.ts / colors.ts / i18n.ts (i18n dictionaries generated: node godot/tools/gen_i18n.mjs)
    overlay.gd           cities, yield icons, Wonders, hover and selection outlines
    inspector.gd         region inspector panel
    map_camera.gd        smooth zoom-to-cursor, inertial drag, keys, trackpad gestures
  shaders/               terrain.gdshader, border.gdshader, sea.gdshader
```

## Open and run

Godot 4.7.1 (standard build, not .NET). On this machine it is at
`C:\Users\User\dev\tools\godot\Godot_v4.7.1-stable_win64.exe`.

```powershell
# open in the editor
& "C:\Users\User\dev\tools\godot\Godot_v4.7.1-stable_win64.exe" --path godot -e
# run directly (reads ../web/public/data)
& "C:\Users\User\dev\tools\godot\Godot_v4.7.1-stable_win64.exe" --path godot
```

User arguments after `--`: `--lang=es|en`, `--lens=economy_gdp`, `--preset=centro`,
`--data-dir=<folder with hex_national.json>`, `--qa-shots=<folder>` (saves national, corridor and
city screenshots, then quits).

Controls: drag to pan (with inertia), wheel / pinch to zoom toward the cursor, arrows or WASD
to pan, `+` / `-` to zoom, click a hex, city banner or Wonder to inspect.

## Offline checks

```powershell
& "C:\Users\User\dev\tools\godot\Godot_v4.7.1-stable_win64_console.exe" --headless --path godot --script res://tests/run_checks.gd
```

`tests/run_checks.gd` runs its checks against the real bundle with no network, browser or GPU and
exits 1 on any failure: bundle shape and hex geometry round trip; referential integrity (every
hex, city, Wonder, beacon, AI compute site, inset and score points at a region that exists);
display rules (blocked shows Not available, N/A never shows a number, estimates carry ≈, ES/EN
number formats (es-MX groups and decimals like en), hidden layers keep yields pending); layer gating (every hidden layer has an English
and a Spanish reason); provenance coverage (every published figure's source resolves to an input
with a SHA-256, URL and fetch time); the derived figures (lens classes, peer medians); comparison verdicts; and WCAG contrast of the palette and city banners. Pass
`-- --data-dir=<folder>` to check another bundle. Exports exclude `tests/`.

## Ideas adopted from Archive Argues With Itself

[archive-argues-with-itself](https://github.com/agentjakey/archive-argues-with-itself) (MIT) lets
people ask a scanned public record a question and ties every sentence to its page; it puts two
records years apart side by side and says whether they can be compared. From it:

- comparison with an explicit verdict, never an implied one ("Compare with another city": comparable,
  with care, or cannot compare, per figure, with the reason; missing values are never compared with
  zero);
- its accessible design tokens: parchment text, dark gold, near-black ground, two comparison colours,
  Cinzel for headings and labels, Crimson Text with lining tabular figures for reading and numbers.
  The two font families ship in `fonts/` under the SIL Open Font License 1.1 (`fonts/OFL-*.txt`);
  colour values are from its MIT-licensed `design/tokens.css`. `tests/run_checks.gd` checks the WCAG
  contrast ratios (body text 7:1, other text 4.5:1), which caught 8 city-banner colours below 4.5:1;
  they were darkened;
- "less motion" and a kiosk mode that stores nothing and resets after a quiet minute;
- a coverage statement ("answers can draw on N of M documents"): here the coverage grid.

## Ideas adopted from qipu-pipeline

[qipu-pipeline](https://github.com/AbstractsMachine/qipu-pipeline) (AGPL-3.0, the pipeline behind
qipu.org) publishes municipal finance figures so anyone can rebuild and check them. No code was
copied; these ideas were reimplemented here:

- every published figure is traceable to its public source (their marts plus REPRODUCE.md; here the
  per-figure "+ source" chain and the Sources panel, built from `provenance.json`, nothing typed in);
- a sources page generated from the catalog, and an explicit list of known gaps (their
  `mart_*_sources` and `seed_*_known_gaps`; here the Sources & known gaps panel from `layers.json`);
- comparison with places of the same size by population band (their `mart_br_municipio_pares`;
  here "Compared with metropolises of similar size");
- layered, offline checks with pinned tools (their dbt test categories and offline CI; here
  `tests/run_checks.gd` with Godot 4.7.1).

## Export

Export templates for 4.7.1 must be installed once (Editor → Manage Export Templates, or the
official `Godot_v4.7.1-stable_export_templates.tpz` unpacked into
`%APPDATA%\Godot\export_templates\4.7.1.stable\`).

```powershell
# Web (single-threaded build, so no cross-origin isolation headers are needed)
& "C:\Users\User\dev\tools\godot\Godot_v4.7.1-stable_win64_console.exe" --headless --path godot --export-release "Web"
# Windows desktop; copy the bundle beside the exe so it can find it
& "C:\Users\User\dev\tools\godot\Godot_v4.7.1-stable_win64_console.exe" --headless --path godot --export-release "Windows Desktop"
Copy-Item -Recurse web\public\data godot\build\windows\data
```

The Web export (about 40 MB, mostly `index.wasm`) lands in `web/public/godot/` and is committed,
so a fresh clone's `npm run build` ships a working 4X view. Re-run the Web export and commit it
whenever `godot/` changes. Vite copies it into `dist/godot/` and the
React header's **4X view** link (`godot/index.html?lang=…&lens=…`) opens it. The 4X page
loads the bundle from `../data/`, the same files the React app serves.

```powershell
cd web; npm run build; npm run preview   # then open http://localhost:4173/godot/index.html
```

Exports exclude `godot/build/` (`exclude_filter="build/*"`), so the Windows build's data copy never
ends up inside the web pack.

Inherited from the Canada Innovation Atlas client: there the Web export was checked with 38
Playwright checks (presets, every lens including refusal of hidden ones, beacons, compute sites,
zoom, drag, keys, legend, inspector, language and back link). The Mexico port has to be re-exported
and re-checked after every `godot/` change; see `docs/MISSING_WORK.md` for its current state.

Headless Chromium screenshot tip: a capture taken while the page is idle can return a stale
WebGL frame; await a few `requestAnimationFrame`s in the page first.

The web export does not use the browser's gzip negotiation inside Godot (`accept_gzip = false`):
the browser already decompresses the JSON, and asking Godot to decompress again fails.

On the web the page also accepts `?lang=es|en`, `?lens=<id>`, `?preset=<id>` and
`?select=<metro or state id, e.g. 19.1.01 or 19>`, and exposes `window.atlas4x.{preset,select,lens,lang}` plus
`window.atlas4xState` for browser tests. `window.atlas4x.debug()` writes the camera, the on-screen
hit rectangles of beacons, compute sites, Wonders and banners, the tooltip, inspector, legend and
lens-menu text to `window.atlas4xDebug` (CSS pixels), so tests can click exact markers.

## Deploy to Cloudflare Workers

The whole site (2D atlas, 4X view and the data bundle) is served as an assets-only Worker named
`mexico-innovation-atlas` (the `name` in `web/package.json`). It has not been deployed yet: the
deploy runs under the owner's Cloudflare account (`cf auth login`), never from an agent session.

```powershell
cd web; npm run deploy:workers     # npm run build, pack the 4X wasm, then: cf deploy ./dist
```

Workers static assets cap each file at 25 MiB, and `index.wasm` is about 38 MiB.
`web/scripts/pack-godot-for-workers.mjs` therefore gzips it in `dist/` to `godot/index.wasm-gz`
(about 10 MiB), removes the original from `dist/` and fails if any file is still over the limit.
The loader patch in `export_presets.cfg` (`html/head_include`) fetches `index.wasm-gz` and unpacks it
with the browser's `DecompressionStream`; where that file does not exist (local `npm run preview`)
it falls back to the plain `index.wasm`. `npm run build` itself is unchanged.

Custom domain: once the domain's zone is on Cloudflare, add it to the Worker (dashboard: Workers &
Pages, mexico-innovation-atlas, Settings, Domains & Routes, Add, Custom domain), or manage it in a
`cloudflare.config.ts` (`worker.domains`) so every deploy keeps it. The 4X view uses relative paths
(`../data/`), so it works unchanged on any host or path.
