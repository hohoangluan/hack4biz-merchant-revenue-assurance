# Finora Desktop Preview

Open `index.html` directly in a browser. The preview uses deferred classic scripts, local CSS and a local data bundle; there is no server, npm install, or build step. The existing Google Fonts link is optional; browser fallbacks work offline.

## File Map

| Location | Responsibility |
|---|---|
| `index.html`, `assets/` | Static shell, asset load order, and logo |
| `js/core/` | `window.Finora` bootstrap, UI configuration, opt-in diagnostics, delegated actions and case transitions |
| `js/lib/` | DOM-free formatting, date sorting, escaping and scenario arithmetic |
| `js/data.js` | Generated snapshot; do not hand-edit |
| `js/data/` | Preview fixtures, pure preview selectors, and generated merchant/finding view models with contract validation |
| `js/state/` | Session state, persisted overrides, scenario selection, hash routing and view error boundary |
| `js/components/` | Shared controls, app chrome, drawer, hover panels, charts and scenario chat |
| `js/views/` | Overview (`#overview`), recovery (`#recovery`) and optimization (`#optimize`), one file each |
| `js/main.js` | Validate in debug mode, bind listeners in order, restore the saved scenario and route |
| `css/` | Tokens, base, layout, shared components and view rules |
| `../../tests/frontend/run.mjs` | Dependency-free Node VM tests (kept outside `src/`) against preview and generated data |

## Load Order

`index.html` is the source of truth. Scripts load in this order:

1. `core/namespace`, `core/config`, `core/debug`, `lib/format`, `lib/scenario`.
2. `data.js`, `data/demo-fixtures`, `data/demo-selectors`, `data/generated`.
3. `state/store`, `state/scenario`.
4. `components/ui`, `chrome`, `cash-flow`, `case-controls`, `scenario-charts`, `scenario-chat`.
5. `views/overview`, `recovery`, `optimize`; then `components/drawer`, `overlays`.
6. `state/router`, `core/events`, `main`.

CSS loads in original cascade order: `tokens` > `base` > `layout` > `components/{ui,cash-flow,panels}` > `layout-responsive` > `views/overview` > `components/peek` > `views/{overview-responsive,recovery,optimize}`. The responsive sheets stay at their original positions to preserve overrides.

## Add a View or Component

1. Write a classic IIFE receiving `window.Finora`. Keep private helpers inside it and publish only the public functions under `Finora.views` or `Finora.components`.
2. Put data selection under `js/data/` and DOM-free calculations under `js/lib/`. Keep templates in the view or shared component and state changes in the corresponding state/action code.
3. Add a deferred script after its dependencies and before its consumers. For a view, add its route to `core/config.js` and register its render function in `state/router.js`. Bind any new listeners from `main.js`; keep the existing delegated `data-action` convention.
4. Link the stylesheet where its rules belong in the cascade. Run the Node suite and open the page directly to check the new route.

## Debug and Regenerate

- Open `index.html?debug=1#overview`, or set `localStorage.finoraDebug = '1'` and reload. Enable **Verbose** in DevTools to see `[Finora:route]`, `[Finora:state]`, and `[Finora:data]` messages. Remove the query flag and run `localStorage.removeItem('finoraDebug')` to disable logging.
- Contract errors include paths such as `FINORA_DATA.merchants[0].kpi.orders`. If a view render fails, its content shows an inline alert; the navigation remains usable. The exception is logged only in debug mode.
- Regenerate from the repository root with `python scripts/build_ui_data.py`. For a Windows console with a non-UTF-8 code page use `python -X utf8 scripts/build_ui_data.py`. The generator reads the contest database without modifying it.
- Run `node tests/frontend/run.mjs`. To syntax-check the scripts in PowerShell: `Get-ChildItem src/frontend/js -Recurse -Filter *.js | ForEach-Object { node --check $_.FullName; if ($LASTEXITCODE -ne 0) { throw $_.FullName } }`.

The three screens continue to use the curated desktop preview data, including its illustrative order rows and scenario inputs. They did not consume the generated snapshot before this split. `js/data/` is the single seam for switching to Finora engine release JSON: adapt that release to the view models there instead of reading the bundle or release directly from a view. `js/data/generated.js` is the only application script that reads `window.FINORA_DATA`.
