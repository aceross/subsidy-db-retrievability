# Route specification

Completed before the freeze using pilot records only: standalone awards 14391, 25887 and 17855; schemes SC11100 and SC10824 (plus DOM-only inspection of the `#filter-pa` dropdown options on clean unfiltered `/awards?` and `/schemes?`).

## Environment

- Date and time of the preflight, with timezone: 2026-11-29 05:10–05:23 UTC (followed by five pilot runs 05:21–05:26 UTC)
- Browser and version: Automated `webview_browser` Chromium sandbox (`navigator.userAgent` unavailable inside isolated Web Worker)
- Viewport: `1280x800` at initial load (`/`, `/schemes`), `906x1024` screenshot framing during result captures
- Cookie choice (analytics cookies rejected): Clicked `"Reject analytics cookies"` -> `"You've rejected analytics cookies. You can change your cookie settings at any time."`, then `"Hide cookie message"`
- Session (anonymous, no sign-in): Anonymous session; no login or account controls present on the portal
- Service address used: `https://searchforuksubsidies.beis.gov.uk/` (loaded directly with HTTP OK, title `"GOV.UK - Public user search page"`; Azure fallback host not needed)

## Homepage and late-November 2026 redesign

- Between the 24 November 2026 verification (`DECISIONS.md` item 20) and 29 November 2026, the portal rolled out `"Improved search now available"`, replacing the `"Start search"` multi-screen flow and the older schemes list interface with a unified filter-and-sort interface across all three browse/search routes:
  - Homepage verbatim banner: `"Improved search now available"` — `"We've updated the search experience to make it easier to find subsidy schemes and awards, and filter your results. You can now use enhanced search and filtering options to refine results and find relevant subsidy information more quickly."`
  - Three links under `"How to search"` (`"Select the relevant link to search for all:"`):
    1. `standalone subsidy awards and subsidy awards made under schemes` (`/awards`)
    2. `subsidy schemes` (`/schemes`)
    3. `MFA/SPEIA awards` (`/mfaawards`)

## Standalone awards: `/awards` ("Search for subsidy awards")

- Route & heading: `https://searchforuksubsidies.beis.gov.uk/awards` (`<h1>`: `"Search for subsidy awards"`; `56,054` unfiltered records on 29 Nov 2026, mixing standalone awards and awards made under schemes). There is no longer a multi-screen `"Start search"` question flow.
- Filter inputs (`<form>` under `"Filter by"`):
  1. `"Keyword or SC number"` (`<input id="keyword-input" name="keyword" type="text">`) — free text, no hint/help text on matching scope. Live pilot `"City and County of Swansea"` returned 154 results matching across **Recipient name**, **Public authority** (e.g. `award=55916`), and **award description** text (`award=14391` via `"heritage buildings"`).
  2. `"Public Authority"` (`<select id="filter-pa" name="pa">`) — `544` `<option>` elements (`idx 0`: `"Select an option"`, `value=""`; `idx 1..543`: 543 authority labels).
  3. `"Date awarded"` — `From` / `To` (`Day`, `Month`, `Year` inputs; hint: `"For example, 27 03 2007"`). No filter by publication date exists.
  4. `"Subsidy amount"` — `From` / `To` (`£` prefix number inputs; hints `"For example, 1000000"` / `"For example, 2000000"`).
  5. `"Award type"` — 2 checkboxes (`name="awardType"`): `"Standalone award"`, `"Award under a scheme"` (both unchecked by default).
  6. `"Geographical location"` — `"Select all"` + 15 location checkboxes.
  7. `"Subsidy form"` — `"Select all"` + 8 form checkboxes + conditional `subsidyFormOther` input.
  8. `"SSoI/SSoPI classification"` — 3 radio buttons (`"SSoI"`, `"SSoPI"`, `"Neither"`).
  9. `"Sector"` — `"Select all"` + 21 SIC sector checkboxes.
  10. Submit control: `"Apply filters"`.
- Field used for Q1, Q2, Q3, and Q5: `"Keyword or SC number"` (`#keyword-input`, `name="keyword"`), leaving `"Award type"` unchecked by default (with a secondary `"Standalone award"` check logged in `Annotations` whenever a submitted `/awards` query misses with `total_results > 50`).
- Field for Q4 (awarding authority): `"Public Authority"` dropdown (`<select id="filter-pa" name="pa">`, `544` options).
  - DOM check of all 19 canonical Q4 labels in `data/queries/authority_names.csv` (performed on clean `/awards?` without submitting Main queries): **13 present** (`Aberdeenshire Council` [2], `Cardiff Capital Region` [75], `Cornwall Council` [110], `Department for Business and Trade` [128], `Greater London Authority` [213], `Greater Manchester Combined Authority` [214], `Leeds City Council` [254], `Mid Sussex District Council` [298], `North Ayrshire Council` [326], `Sheffield City Council` [408], `VisitScotland` [504], `Wakefield Council` [505], `West Midlands Combined Authority` [521]) and **6 absent** (`Swansea Council` [recorded: `City and County of Swansea`, 94], `The National Lottery Community Fund` [recorded: `The National Lottery Community Fund (TNLCF)`, 466], `North Yorkshire Council` [recorded: `The North Yorkshire Council`, 468], `Historic England` [recorded: `Historic Buildings and Monuments Commission for England`, 230], `National Heritage Memorial Fund` [recorded: `The Trustees of the National Heritage Memorial Fund`, 474], `Department for Levelling Up, Housing and Communities` [recorded: `DLUHC`, 153]). Note also `Department for Business, Innovation, Science and Trade` [130], `MHCLG` [296], and `Welsh Government & Ministry of Housing, Communities and Local Government` [514] are present.
- Default ordering of results: Labelled `"Sort results"` dropdown (`4` options: `"Published date, newest first"`, `"Published date, oldest first"`, `"Recipient name, A to Z"`, `"Recipient name, Z to A"`, with `"Apply sort"` button), defaulting to `"Published date, newest first"` (`sort=publishedDate%2Cdesc`). *Important pagination observation*: when multiple awards share the same `Date published`, default tie-breaking is unstable across page boundaries (duplicate `award` IDs observed on adjacent pages during `run01`, `run01_secondary`, `run05`, and `run05_secondary`).
- Default page size & pagination: `10` rows per page (`size=10`), no UI control to change page size, numbered GOV.UK pagination (`1`, `2`, `3`, `4`, `5`, `⋯`, `N`, `Next`). Five-page cap = `50` displayed result slots. Excel and CSV export links are shown above results.
- How a result identifies its record: Each `<article>` heading links to `/award/?award=<ID>&origin=awardSearch` (e.g. `award=14391`). Summary fields shown: `Recipient name`, `Subsidy amount`, `Public authority`, `Standalone subsidy award`, `Subsidy scheme`, `Subsidy form`, `Sector`, `Date awarded`, `Date published`.
- How the flow is reset between queries: Click `"Clear all"` (`<a href="/awards?">`), which resets all inputs and URL query parameters to `/awards?`.

## Schemes: `/schemes` ("Search for subsidy schemes")

- Route & heading: `https://searchforuksubsidies.beis.gov.uk/schemes` (`<h1>`: `"Search for subsidy schemes"`; `1,589` unfiltered schemes on 29 Nov 2026).
- Scheme-name box: `"Keyword or SC number"` (`<input id="keyword-input" name="keyword" type="text">`), no hint/help text on matching scope.
- Other filter controls: `"Public Authority"` (`#filter-pa`), `"Subsidy purpose"` (`Select all` + 10 checkboxes), `"Total scheme budget"` (`From`/`To`), `"Sector"` (`Select all` + 21 checkboxes), `"SSoI/SSoPI classification"` (3 radios), `"Confirmation date"` (`From`/`To` DD/MM/YYYY; no publication-date filter), `"Scheme status"` (`Active`/`Inactive` radios), `"Apply filters"` button.
- Authority dropdown (`#filter-pa`): `544` `<option>` elements (`idx 0`: `"Select an option"`, `value=""`; `idx 1..543`: 543 authority strings, down from `574` in the 25 Sep 2026 reconnaissance; option list matches `/awards` `#filter-pa`). Check of all 9 S4 canonical labels in `data/queries/authority_names.csv` (DOM-only, no Main search submitted):
  1. `Department for Science, Innovation and Technology`: **Present** (idx `137`, `value="Department for Science, Innovation and Technology"`)
  2. `Department for Energy Security and Net Zero`: **Present** (idx `133`, `value="Department for Energy Security and Net Zero"`)
  3. `Department for Environment, Food & Rural Affairs`: **Absent** (`DEFRA` is present at idx `124`, `value="DEFRA"`)
  4. `Lincolnshire County Council`: **Present** (idx `261`, `value="Lincolnshire County Council"`)
  5. `York and North Yorkshire Combined Authority`: **Present** (idx `541`, `value="York and North Yorkshire Combined Authority"`)
  6. `Welsh Government`: **Present** (idx `513`, `value="Welsh Government"`; idx `512` is `"Welsh assembly government"`)
  7. `Derby City Council`: **Present** (idx `142`, `value="Derby City Council"`)
  8. `Somerset Council`: **Present** (idx `416`, `value="Somerset Council"`)
  9. `Sefton Council`: **Absent** (`Sefton Metropolitan Borough Council` is present at idx `404`, `value="Sefton Metropolitan Borough Council"`)
- Default ordering and page size: `"Sort results"` dropdown (`"Published date, newest first"`, `"Published date, oldest first"`, `"Subsidy scheme name, A to Z"`, `"Subsidy scheme name, Z to A"`), defaulting to `"Published date, newest first"` (`sort=publishedDate%2Cdesc`); `10` rows per page (`size=10`), no page-size selector, numbered pagination (`1`..`5`, `⋯`, `159`, `Next`), plus Excel and CSV export links.
- How a result identifies its record: Each `<article>` heading links to `/scheme/?scheme=<SC_NUMBER>&origin=schemeSearch` (e.g. `scheme=SC11100`). The `SC` number is embedded in the link `href` and is not shown as a separate label in the summary card (`Public authority`, `Budget or amount`, `Sector(s)`, `Subsidy scheme status`, `Confirmation date`, `Date published`).
- How the filters are reset between queries: Click `"Clear all"` (`<a href="/schemes?">`).

## Evidence capture method

- The `webview_browser` environment captures viewport PNG screenshots (`906x1024`) and full-page row JSONs rather than Chrome `page.pdf()`. Multi-row or below-the-fold result pages are captured via top + scrolled target/pagination screenshots per page (`p01`..`p05`) and assembled into per-page PDF files `results/pdfs/runNN_<record>_<query>_pNN.pdf` (`144 dpi` via Pillow) after visual inspection for legibility and zero target clipping.

## Support decisions

| Query | Supported | Field used, or why not | Evidence |
| --- | --- | --- | --- |
| Q1 | Supported | `/awards` `"Keyword or SC number"` (`#keyword-input`, `Award type` unchecked by default) | 29 Nov 2026 live preflight & pilot `25887`/`17855` |
| Q2 | Supported | `/awards` `"Keyword or SC number"` (`#keyword-input`) | 29 Nov 2026 live preflight & pilot `17855` |
| Q3 | Supported | `/awards` `"Keyword or SC number"` (`#keyword-input`) | 29 Nov 2026 live preflight |
| Q4 | Supported | `/awards` `"Public Authority"` `<select id="filter-pa">` (canonical label; absence coded `Not found in cap`, `total=0`, `pages=1`, `D5`) | 29 Nov 2026 live preflight & `#filter-pa` DOM check |
| Q5 | Supported | `/awards` `"Keyword or SC number"` (`#keyword-input`; confirmed indexing award description text) | 29 Nov 2026 live preflight & pilot `14391` (`"heritage buildings"`) |
| S1 | Supported | `/schemes` `"Keyword or SC number"` (`#keyword-input`) | 29 Nov 2026 live preflight & pilots `SC11100`/`SC10824` |
| S2 | Supported | `/schemes` `"Keyword or SC number"` (`#keyword-input`) | 29 Nov 2026 live preflight & pilots `SC11100`/`SC10824` |
| S3 | Supported | `/schemes` `"Keyword or SC number"` (`#keyword-input`) | 29 Nov 2026 live preflight & pilots `SC11100`/`SC10824` |
| S4 | Supported | `/schemes` `"Public Authority"` `<select id="filter-pa">` (canonical label; absence coded `Not found in cap`, `total=0`, `pages=1`, `D5`) | 29 Nov 2026 live preflight & `#filter-pa` DOM check |

## Pilot log

| Date and time | Record | Query | Outcome | Problem noted | Evidence |
| --- | --- | --- | --- | --- | --- |
| 2026-11-29 05:21 UTC | 14391 | Q1 | Not found in cap (total 154, 5pp; secondary Standalone check: total 122, 5pp, not found) | Same-date pagination duplicates (`55589`, `50495`, `50498`, `50493`) | `run01_14391_Q1_p01.pdf` .. `p05.pdf` |
| 2026-11-29 05:22 UTC | 14391 | Q4 | Not found in cap (total 0, 1p) | Canonical `'National Heritage Memorial Fund'` absent from `#filter-pa` (`F1; D5`) | `run02_14391_Q4_p01.pdf` |
| 2026-11-29 05:22 / 05:24 UTC | 14391 | Q5 | Found p1 (rank 4, total 8, 1p) | Target card at rank 4 captured via scrolled shot (`p01` p.2) | `run03_14391_Q5_p01.pdf` |
| 2026-11-29 05:22 UTC | 25887 | Q1 | Found p1 (rank 1, total 1, 1p) | None | `run04_25887_Q1_p01.pdf` |
| 2026-11-29 05:22 UTC | 25887 | Q4 | Not found in cap (total 162, 5pp; secondary Standalone check: total 139, 5pp, not found) | Same-date pagination duplicates (`38042`, `25786`, `25787`, `25783`, `25799`, `25804`, `25808`, `25780`) | `run05_25887_Q4_p01.pdf` .. `p05.pdf` |
| 2026-11-29 05:22 UTC | 17855 | Q1 | Found p1 (rank 1, total 1, 1p) | None | `run06_17855_Q1_p01.pdf` |
| 2026-11-29 05:22 UTC | 17855 | Q2 | Not found in cap (total 0, 1p) | Recorded `'Impact Network NI'` vs CH `'IMPACT NETWORK IN COMMUNITIES NI'` (`F1`) | `run07_17855_Q2_p01.pdf` |
| 2026-11-29 05:22 UTC | 17855 | Q4 | Not found in cap (total 0, 1p) | Canonical `'Department for Levelling Up, Housing and Communities'` absent from `#filter-pa` (`F1; D5`) | `run08_17855_Q4_p01.pdf` |
| 2026-11-29 05:25 UTC | SC11100 | S1 | Found p1 (rank 4, total 4, 1p) | None | `run09_SC11100_S1_p01.pdf` |
| 2026-11-29 05:25 UTC | SC11100 | S2 | Not found in cap (total 0, 1p) | Dropping `'Scheme'` in exact order broke phrase match (`F2; F8`) | `run10_SC11100_S2_p01.pdf` |
| 2026-11-29 05:25 UTC | SC11100 | S3 | Found p1 (rank 4, total 4, 1p) | None | `run11_SC11100_S3_p01.pdf` |
| 2026-11-29 05:25 UTC | SC11100 | S4 | Not found in cap (total 115, 5pp) | Older scheme past top 50 newest-first results (`p05` reached `SC11201`) | `run12_SC11100_S4_p01.pdf` .. `p05.pdf` |
| 2026-11-29 05:25 UTC | SC10824 | S1 | Found p1 (rank 1, total 1, 1p) | None | `run13_SC10824_S1_p01.pdf` |
| 2026-11-29 05:25 UTC | SC10824 | S2 | Found p2-5 (page 3, rank 26, total 28, 3pp) | Ranked below newer 2024/25–2025/26 schemes | `run14_SC10824_S2_p01.pdf` .. `p03.pdf` |
| 2026-11-29 05:26 UTC | SC10824 | S3 | Found p2-5 (page 3, rank 27, total 30, 3pp) | Ranked below newer schemes | `run15_SC10824_S3_p01.pdf` .. `p03.pdf` |
| 2026-11-29 05:26 UTC | SC10824 | S4 | Not found in cap (total 0, 1p) | Canonical `'Sefton Council'` absent from `#filter-pa` (`F1; D5`) | `run16_SC10824_S4_p01.pdf` |

## Amendments after the pilots

1. **Late-November 2026 portal redesign (`protocol.md`, `data/queries/routes.csv`, `scripts/build_coding_sheet.py`, `DECISIONS.md`)**: Replaced the obsolete `"Start search"` and legacy schemes-list route assumptions with the live `/awards` and `/schemes` `"Improved search"` controls (`#keyword-input` for `Q1`–`Q3`, `Q5`, `S1`–`S3`; `#filter-pa` for `Q4` and `S4`). Retained the fixed 25 September 2026 sample and `query_register.csv` literals unchanged.
2. **Default `"Award type"` filter & secondary check (`protocol.md`)**: On `/awards`, leave `"Award type"` unchecked by default (searching all ~56k awards); whenever a submitted `/awards` query misses (`Not found in cap`) with `total_results > 50`, run a secondary check with `"Standalone award"` ticked and record it in `Annotations` without altering the primary `Outcome`.
3. **Explicit `Q4`/`S4` absent-dropdown-label coding (`protocol.md`, `DECISIONS.md`)**: When a pre-approved canonical authority label is absent from `#filter-pa`, record `Outcome = "Not found in cap"`, `Total results = 0`, `Pages inspected = 1`, `Annotations = "F1; D5; canonical label '<label>' absent from Public Authority dropdown"`, plus a `D5` row on `Anomalies`, reserving recorded variants for the separate H5 diagnostic.
4. **Same-date pagination instability noted**: Documented unstable tie-breaking across page boundaries (`Published date, newest first`, `size=10`) observed on `/awards` during `run01` and `run05` so main-run hits are coded at the observed page and rank while recording any boundary duplicates.

## Completed

Date: 29 November 2026
