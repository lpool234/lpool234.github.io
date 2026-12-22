# LimeSurvey → static site: 5 ways to get survey data out (survey 847366)

Scope: LimeSurvey survey **847366** on `https://survey.buchon.ch` (also run locally via Docker `martialblog/limesurvey` + MariaDB), target is the **static GitHub Pages site** `ideas/malinezimmermann.ch` (plain HTML/CSS/JS, no backend, no build step). Goal: surface response data / supporter count on the static page.

All claims below are based on primary sources: the official LimeSurvey manual (manual.limesurvey.org), the LimeSurvey GitHub source (github.com/LimeSurvey/LimeSurvey) and the official generated API reference (api.limesurvey.org).

---

## 1. Admin UI response export (Responses → Export)

**What you get:** the full response table as a downloadable file. Per the manual, the available file formats are:

- **CSV** (field separator selectable: comma, semicolon, tab)
- **Excel** (.xlsx)
- **SPSS** (.sav data file and/or SPSS syntax file)
- **R** (data file + syntax file)
- **Stata** (.xml)
- **PDF**
- **VVExport** (the raw responses table as a TSV/CSV "vertical verification" file, v1 or v2, intended for bulk editing and re-import via VVImport)

You choose which responses to include (all / complete / incomplete). Exporting does not modify the data.

**Where in the UI:** Results → Responses ("Responses & statistics") → **Export**; in the new editor the export dialog also offers per-format options (Export R, Export Stata-xml, Export SPSS sav, VVExport).

**Sources:**
- https://manual.limesurvey.org/Export_responses/en (file-format list, VVExport, filters)
- https://manual.limesurvey.org/Exporting_results/en (CSV/Excel/SPSS/R/Stata overview, VVExport/VVImport)

**Verdict for malinezimmermann.ch:** manual, human-driven step only — **not automatable from a static site**. Feasible only as a *build-time* input: an admin exports CSV/JSON once (or on a schedule by hand) and the file is committed into the `ideas/malinezimmermann.ch` repo, where client-side JS fetches it same-origin (no CORS issue). Not feasible as a live client-side `fetch` to survey.buchon.ch (admin UI requires an authenticated session and returns file downloads, not CORS-enabled JSON).

---

## 2. RemoteControl 2 API (REST/JSON-RPC)

**What you get:** programmatic JSON-RPC (v1) or XML-RPC access. Relevant methods:

- `get_session_key(username, password[, plugin])` → returns a **session key** string; `release_session_key(key)` ends it. The used account's permission set applies, exactly as if the user logged into the admin UI.
- `export_responses(sSessionKey, iSurveyID, sDocumentType, sLanguageCode?, sCompletionStatus?, sHeadingType?, sResponseType?, iFromResponseID?, iToResponseID?, aFields?)` → returns the export **file as a base64-encoded string**; `sDocumentType` supports at least `csv`, `xls`, `pdf`, `doc`, `json` (formats provided via export plugins).
- `export_statistics(...)` and `export_timeline(...)` → statistics/timeline exports, also returned base64-encoded.

**Endpoint & enablement:** LSRC2 is **disabled by default**; enable it in *Global settings → Interfaces* (JSON-RPC recommended, or XML-RPC). Endpoint URL is `https://<host>/index.php/admin/remotecontrol` (equivalently `index.php?r=admin/remotecontrol`; `/remotecontrol` with URL rewriting). Requests are POST with `Content-Type: application/json`, body `{"method": ..., "params": [...], "id": 1}` — params as an **array**.

**Sources:**
- https://manual.limesurvey.org/RemoteControl_2_API (enablement, session key, JSON-RPC 1 / XML-RPC compliance, endpoint, array params)
- https://github.com/LimeSurvey/LimeSurvey/blob/master/application/helpers/remotecontrol/remotecontrol_handle.php (implementation of `export_responses` etc.)
- https://api.limesurvey.org/classes/remotecontrol-handle.html (official generated API reference: `export_responses` signature, base64 return)

**CORS / auth constraints for a browser call from the static site:**
- LimeSurvey can emit `Access-Control-Allow-Origin: *` on the RPC interface via the config setting **`$config['add_access_control_header']`** in `application/config/config-defaults.php` (overridable in `config.php`) — https://github.com/LimeSurvey/LimeSurvey/blob/master/application/config/config-defaults.php and https://manual.limesurvey.org/Global_settings/en. So a cross-origin `fetch` from `*.github.io` (or jungegrueneluzern.ch) to `survey.buchon.ch/index.php/admin/remotecontrol` is *technically* possible if that header is enabled (or added at the web-server level).
- **But** every data method needs a session key, and getting one requires `get_session_key` with an admin **username + password**. Embedding those in client-side JS on a public GitHub Pages site would expose full admin credentials to anyone. Therefore a direct browser call from the static page is **not acceptable**; the API must be called server-side (GitHub Actions runner, cron, or a tiny proxy).
- For the **local Docker** instance the same applies: RPC reachable at `http://localhost:<port>/index.php/admin/remotecontrol`, but a GitHub Pages page in a visitor's browser cannot reach the visitor's or our localhost — and cloud CI cannot reach a local Docker network either. Local Docker therefore needs a locally run script/cron that pushes data out.

**Verdict for malinezimmermann.ch:** **feasible and recommended, but server-side only** — a scheduled GitHub Actions workflow (or cron on a host that can reach survey.buchon.ch) calls `get_session_key` → `export_responses(..., "json" or "csv", completionStatus="complete")` → parses the count → writes a small JSON file into the `ideas/malinezimmermann.ch` repo (or deploys it). The static page then does a plain same-origin `fetch('supporter-count.json')`. No CORS, no secrets in the browser. Direct client-side calls are **not feasible securely**.

---

## 3. Direct database access

**What you get:** raw tables in MariaDB. Table names use a configurable prefix (default **`lime_`**):

- Response table for survey 847366: **`lime_survey_847366`** — in source, `SurveyDynamic::tableName()` returns `{{survey_<sid>}}`, which with the default prefix resolves to `lime_survey_847366`.
- Token/participant table (only if the survey uses tokens): **`lime_tokens_847366`** — `TokenDynamic::tableName()` returns `{{tokens_<sid>}}`.
- Shared lookup tables: `lime_answers` (answer options keyed by question), `lime_questions`, `lime_groups`, `lime_surveys`, etc.

**Sources:**
- https://github.com/LimeSurvey/LimeSurvey/blob/master/application/models/SurveyDynamic.php (`{{survey_$sid}}`)
- https://github.com/LimeSurvey/LimeSurvey/blob/master/application/models/TokenDynamic.php (`{{tokens_$sid}}`)
- https://manual.limesurvey.org/Database_documentation and https://manual.limesurvey.org/LimeSurvey-5.x-database-schema.html (schema, default `lime_` prefix)

**Verdict for malinezimmermann.ch:** **server-side only, never from the browser** (DB credentials would be exposed; browsers cannot open MySQL connections). Practical pattern: a script with DB access (e.g. cron next to the Docker MariaDB container, or a small backend) runs `SELECT COUNT(*) FROM lime_survey_847366 WHERE submitdate IS NOT NULL` and writes the count as JSON where the static site can fetch it. From GitHub Pages itself: **not feasible**. Note the local Docker MariaDB is not reachable from GitHub Actions/cloud, so for the Docker instance this means a locally scheduled job.

---

## 4. Survey structure export (.lss / question export)

**What you get:** the survey **definition only** — groups, questions, subquestions, answer options, conditions/logic, quotas and settings, as an XML `.lss` file ("Export survey structure (.lss)"). A `.lsa` "survey archive" additionally bundles responses/participants but only for active surveys and is meant for backup/migration, not live data. Also available: printable survey (ZIP of HTML) and tab-separated question structure.

**Sources:**
- https://manual.limesurvey.org/Display/Export_survey/en (.lss = structure incl. questions/groups/logic/settings, backup/move/share; .lsa archive; printable survey .html)
- https://manual.limesurvey.org/Create_a_survey (import of .lss/.lsa)

**Verdict for malinezimmermann.ch:** contains **no response data**, so it cannot power a live supporter count — **not applicable** for the stated goal. Useful only if the page needs the question wording (e.g. rendering the survey questions statically), via a build-time committed file.

---

## 5. Statistics / printable survey export

**What you get:**
- **Statistics** (Results → Statistics): per-question charts and frequency tables computed from collected responses. Expert mode produces a statistics **report exportable as web page (HTML), PDF or Excel**; simple mode is on-screen bar charts. A **"public statistics"** option can show participants their statistics after completion.
- **Printable survey** (survey toolbar → Export → "Printable survey (.html)"): a ZIP of static HTML pages of the questionnaire (no responses, no logic/ExpressionScript at runtime), printable via the browser.

**Sources:**
- https://manual.limesurvey.org/Statistics (Statistics page, expert mode report as web page/PDF/Excel, simple mode, public statistics)
- https://manual.limesurvey.org/Display/Export_survey/en (printable survey .html export)

**Verdict for malinezimmermann.ch:** statistics are aggregate, not raw responses, and the export is a manual admin action returning HTML/PDF/Excel — **not machine-readable JSON and not CORS-enabled**, so no client-side fetch. Usable only as a build-time committed artifact (e.g. a weekly exported statistics PDF/HTML linked from the page). For a supporter *count*, method 1/2/3 are the right sources. The "public statistics" page could be linked/iframed but is a LimeSurvey-hosted page, not data for the static site.

---

## Comparison table

| # | Method | What you get | Source | Static-site integration verdict |
|---|--------|--------------|--------|--------------------------------|
| 1 | Admin UI export (Responses → Export) | Response table as CSV / Excel / SPSS (.sav+syntax) / R / Stata-xml / PDF / VVExport TSV; filter all/complete/incomplete | https://manual.limesurvey.org/Export_responses/en ; https://manual.limesurvey.org/Exporting_results/en | Manual step. Feasible only as **build-time committed file**; no live client-side fetch (session auth, file download). |
| 2 | RemoteControl 2 API (`/index.php/admin/remotecontrol`, JSON-RPC) | `export_responses` (csv/xls/pdf/doc/json, base64), `export_statistics`, `export_timeline`; auth via `get_session_key` session key; CORS header optional via `$config['add_access_control_header']` | https://manual.limesurvey.org/RemoteControl_2_API ; https://github.com/LimeSurvey/LimeSurvey/blob/master/application/helpers/remotecontrol/remotecontrol_handle.php ; https://api.limesurvey.org/classes/remotecontrol-handle.html ; https://github.com/LimeSurvey/LimeSurvey/blob/master/application/config/config-defaults.php | **Recommended, server-side only**: scheduled GitHub Actions/cron calls API with secrets, writes count JSON into the Pages repo; page fetches it same-origin. Browser-direct call technically possible with CORS header but **insecure (would expose admin credentials)** → not feasible for a public static site. Local Docker: not reachable from Pages/cloud, needs local cron. |
| 3 | Direct DB (MariaDB) | Raw tables: `lime_survey_847366` (responses), `lime_tokens_847366`, `lime_answers`, … (default prefix `lime_`) | https://github.com/LimeSurvey/LimeSurvey/blob/master/application/models/SurveyDynamic.php ; …/TokenDynamic.php ; https://manual.limesurvey.org/Database_documentation | **Server-side only** (local Docker cron / small backend writes JSON). Never from browser; not feasible from GitHub Pages. |
| 4 | Structure export (.lss / .lsa / printable .html) | Survey **definition** (questions, answers, logic, settings); .lsa adds data for backup/migration only | https://manual.limesurvey.org/Display/Export_survey/en | **Not applicable** for live response counts (no response data). Build-time static question rendering only. |
| 5 | Statistics / printable export | Aggregate charts & frequency tables (HTML/PDF/Excel), printable questionnaire HTML | https://manual.limesurvey.org/Statistics ; https://manual.limesurvey.org/Display/Export_survey/en | Manual aggregate export; build-time committed artifact at best. No JSON, no CORS → no client-side fetch. Not a source for raw counts. |

---

## Recommendation

For surfacing a live supporter count from survey **847366** on the static `ideas/malinezimmermann.ch` GitHub Pages site, use **method 2 (RemoteControl 2 API) driven server-side**:

1. Enable JSON-RPC in Global settings → Interfaces on survey.buchon.ch; create a dedicated RPC user with permission only to read/export responses of survey 847366 (least privilege).
2. Add a **scheduled GitHub Actions workflow** in the site repo: `get_session_key` → `export_responses(key, 847366, "json", ..., completionStatus="complete")` → count responses → write e.g. `ideas/malinezimmermann.ch/data/supporters.json` (`{"count": N, "updated": "…"}`) and commit/deploy. Credentials live in GitHub Actions secrets, never in the browser.
3. The static page does `fetch('data/supporters.json')` (same origin — **no CORS issues**) and renders the number with plain JS.

Fallbacks: if automation is not wanted, method 1 or 3 on a manual/scheduled basis (admin CSV export, or `SELECT COUNT(*) FROM lime_survey_847366 WHERE submitdate IS NOT NULL` against the Docker MariaDB) producing the same committed JSON. Methods 4 and 5 do not provide usable live response data. Direct browser calls to survey.buchon.ch (RPC or admin UI) are ruled out for a public static site because they would require exposing admin credentials and depend on CORS headers.
