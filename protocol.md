# Subsidy database retrievability: study protocol

27 September 2026 (pre-freeze working draft amended 29 November 2026) · awc. Version 2, replacing version 1 (`docs/protocol_v1.md`).

Status: frozen.

Drafted against repository commit `806e217b906fb156c50da289646ed2aa448cfb63` and amended before the freeze following the 29 November 2026 route preflight (`docs/route_specification.md`) and five pilot runs after the portal launched its `"Improved search now available"` interface. The original 25 September 2026 sample and reconnaissance remain historical records. The adoption of this version's design decisions is recorded in `DECISIONS.md`; it becomes the operative protocol, and is frozen, only when the execution gates at the end are complete. Bracketed source references are resolved at the end.

## Question and scope

Among entries listed in the database's standalone-award and scheme browse lists on 25 September 2026, how reliably can a user retrieve a specified entry using recorded names, identifier-linked names and shortened names? What facilities does the public service provide for identifying recently published entries and interpreting their displayed dates?

Task A is a known-item retrieval audit of 20 database-classified standalone awards and 10 schemes. It does not estimate how often an uninformed competitor discovers an unknown subsidy. Task B is a cross-sectional audit of monitoring facilities and date interpretability. It does not measure discovery within one month.

The output remains one Substack post, with a protocol, sample register, query register, results and an appropriately redacted evidence archive. No enlargement into a litigation study, longitudinal monitoring study or completeness survey is required.

## Legal frame

Rule 98A links the ordinary one-month period to the relevant date. Where the section 33 duty applies, the transparency date concerns an entry made in accordance with that duty. Timely section 76 requests and post-award referrals can change the relevant date; a request does not simply make its own date the new starting point. Rule 98A(7) governs exceptional extensions. Rule 98A(6) defines a minor omission or error by its prejudicial impact on assessing whether to make a pre-action information request. [L1]

Ordinary upload timing generally runs from confirmation of the decision. For tax awards, the separate period runs from the tax declaration. Tax schemes do not inherit the tax-award period. The £100,000 exceptions concern awards not exceeding that amount, with conditions and exemptions that differ by category. [L2]

Standalone awards and schemes are chosen as priority database categories, not as an exhaustive legal classification. Awards genuinely within a scheme are distinguished from awards wrongly claimed to fall within one. MFA/SPEIA also have review possibilities; their interface is a feature comparator, not a legal control group. [L2]

In *The New Lottery Company Ltd and others v Gambling Commission*, the Tribunal discussed unrecorded measures considered not to be subsidies by the authority. Its reasoning about a one-month expectation was by analogy and concerned undue delay; it was not a direct application of the rule's knowledge limb to every absent entry. [L3]

The empirical audit will not assign legal limitation dates or decide whether an error is legally minor. A search-interface limitation is not automatically an omission in an entry. Its relevance to the legal rule requires a further argument about the nature of the defect and its effect on an interested party.

## Prior evidence and reconnaissance

CMA-commissioned research has already documented difficulties finding known entries and the use of spreadsheet exports as a workaround. This study adds a dated, reproducible task audit rather than claiming to discover that users find the service difficult. [E1]

The original 25 September reconnaissance is preserved in `docs/reconnaissance_20260925.md`. Every observation must have a capture date and evidence reference. Descriptions not independently verified during the final run remain labelled as reconnaissance.

Between 24 November 2026 and 29 November 2026, the service rolled out `"Improved search now available"` across `/awards` and `/schemes`, replacing the `"Start search"` question flow and older scheme-list filters with a unified filter-and-sort interface comparable to `/mfaawards`, and restored direct loading at `https://searchforuksubsidies.beis.gov.uk/`. The live Task A and Task B audits evaluate that updated interface on the execution date (without claiming a causal before-and-after estimate against the 25 September reconnaissance). A failed connection to the official hostname is recorded as a connection failure in the tested environment, not proof of a nationwide outage. [E2]

## Questions fixed before the main run

H1 becomes the primary descriptive question: what proportion of sampled entries is retrieved on the first results page by its exact recorded name?

H2 concerns identifier-linked and shortened names. Comparisons use the same records on both sides and report the applicable denominator, rather than comparing rates from different subsets.

H3 concerns partial recorded scheme-name matching and, only where supported, award title/description searching. It is not a prediction that purpose queries must perform worst.

H4 records visible publication-date controls, verified default ordering, displayed dates, exports and documentation. An absent sort control does not establish the absence of chronological ordering.

H5 asks whether verified aliases for the same authority split access to known schemes. Normalised string duplicates alone are not evidence that the filter omits records.

No result is designated as the headline in advance. There is no arbitrary 25-percentage-point rule for deciding whether a difference is resolved.

## Sampling frame and sample

Keep the original 20 standalone awards and 10 schemes, with the original three and two pilots. Do not redraw because a name is awkward, an identifier conflicts, a title mentions a scheme, or a record becomes difficult to retrieve.

The target population is the original browse-list frame subject to the original date and status rules. This is conditional on list inclusion, not a census of all subsidies, all database records ever created, or all legally reviewable decisions. Award/start/publication dates are operational eligibility variables, not independent proof that a decision falls within the post-2023 legal regime.

Standalone frame: 2,464 rows; eligibility as originally implemented is Published status and recorded award date on or after 4 January 2023. Original eligible count: 2,285.

Scheme frame: 1,559 rows; original eligibility is recorded start and publication dates on or after 4 January 2023. Original eligible count: 717. Validate status values and confirm the status of every eligible scheme before describing this as a published-entry population. If that check fails, document the discrepancy and make an explicit protocol amendment; do not silently add an exclusion or rerun the seed.

Preserve IDs as strings. Require unique IDs, expected headers and explicit date-parse outcomes. A malformed date must cause a validation error or a documented missing-date category, never a silent exclusion. Keep raw date strings alongside parsed ISO dates.

The existing numeric sort, mulberry32 seed 20260925 and Fisher–Yates draw remain unchanged. The minimal frames reproduce the draw; their relationship to the source exports is a separate provenance claim. Preserve exact capture timestamps and export/list reconciliation evidence when available. If the original timestamps were not retained, say so rather than creating them retrospectively.

Main standalone IDs: 12691, 14833, 52594, 12223, 13891, 69531, 22661, 10682, 68966, 12682, 50466, 13529, 69613, 42722, 41038, 12319, 52123, 16989, 40920, 25832.

Standalone pilots: 14391, 25887, 17855.

Main scheme IDs: SC11030, SC10910, SC11221, SC10936, SC11375, SC11239, SC11205, SC10998, SC11263, SC11529.

Scheme pilots: SC11100, SC10824.

The existing secondary set remains exploratory and separate. Preserve the known kept IDs and the four known unapproved IDs. The 24 remaining rejection reasons cannot be reconstructed historically from current pages. Do not call an empty parsed response a proven unused ID without transport and page-template checks.

## Task A: known-item queries

### Route preflight and pilots

Before final freeze, inspect `/awards` and `/schemes` using only pilot records (plus DOM-only inspection of `#filter-pa` options on clean unfiltered pages). Record the literal field labels, whether each field is free text or categorical, documented matching scope, default ordering and default page size (`docs/route_specification.md`, completed 29 November 2026).

Run all five pilots against draft rules (`14391`, `25887`, `17855`, `SC11100`, `SC10824`). Record problems and amendments. Pilot results are excluded from every main rate and paired comparison. Freeze the final protocol and all main queries only after this development step. No main query may have been run before that freeze; any exception must be disclosed and treated as prior observation.

### Query register

Create an immutable UTF-8 query register (`data/queries/query_register.csv`) with one row/object per record-query pair. Required fields are record ID, role, stratum, query type, literal query, route, input field, applicability, reason, source field, source excerpt, source reference, drafting date, approval status and any identity-link warning. Keep results in a separate file.

Q1: recipient name exactly as recorded, entered into `"Keyword or SC number"` (`#keyword-input`) on `/awards` (no dedicated recipient-name box exists under the redesigned interface). Leave `"Award type"` at its default (unchecked, searching all ~56k standalone awards and awards under schemes); where a submitted `/awards` query misses (`Not found in cap`) with `total_results > 50`, run an immediate secondary check ticking `"Standalone award"` and note the result in `Annotations` without altering the primary `Outcome`. This is an upper-bound benchmark conditional on knowing the recorded name, not a model of ordinary outsider knowledge.

Q2: current Companies House name returned by the recorded company number, as checked before freeze, entered into `"Keyword or SC number"` (`#keyword-input`) on `/awards` (same default `"Award type"` rule and secondary check as Q1). Retain the literal name and the source page. For applicability, compare Unicode-normalised, case-folded names with repeated whitespace collapsed; do not equate '&' with 'and', remove punctuation or remove legal suffixes. Case-only equivalents are not separate substantive name variants. Record genuine non-company identifiers as not applicable, without treating them as invalid identifiers.

If name and company number appear to identify different entities, retain the identifier-linked query but flag the conflict. It is not evidence of brittle name matching unless the identity link is resolved. Report such cases separately from same-entity paired contrasts. `data/queries/q2_registry.json` completes the 13 company-number lookups found in the main and pilot source data; it does not certify the beneficiary identities.

Q3: use one explicit normalisation function frozen before the run, entered into `"Keyword or SC number"` (`#keyword-input`) on `/awards` (same default `"Award type"` rule and secondary check as Q1). Strip only a leading project number separated from the name by a hyphen, trailing 'Ltd', 'Limited' or 'PLC', and a trailing '(UK)'; convert '&' to 'and'; collapse spaces. Apply case-insensitive detection but preserve the remaining name's case. Do not remove an internal parenthesis such as '(DSA4)' or '(White Rose)'. If the resulting text is unchanged under the Q2 applicability comparison, mark it not applicable. This tests the composite normalisation, not which individual edit caused a difference.

Q4: select the authority's publicly documented official name at the award date (settled for renamed departments on records 52594 and 17855; see `DECISIONS.md`) in the `"Public Authority"` `<select id="filter-pa">` dropdown on `/awards` (leave `"Award type"` unchecked by default, with secondary `"Standalone award"` check on misses with `total_results > 50`). Apply the same canonical-label dropdown-absence rule as S4: if the pre-approved canonical label is absent from `#filter-pa`, record that absence rather than choosing a recorded acronym or variant (code `Outcome = "Not found in cap"`, `Total results = 0`, `Pages inspected = 1`, `Annotations = "F1; D5; canonical label '<label>' absent from Public Authority dropdown"`, plus a `D5` anomaly row, reserving recorded variants for the separate H5 diagnostic).

Q5: a short phrase about the funded activity from the actual title or description, entered into `"Keyword or SC number"` (`#keyword-input`) on `/awards` (which preflight confirmed matches award description text; same default `"Award type"` rule and secondary check as Q1). Use a contiguous phrase with one or two substantive words, retaining intervening function words. A purpose phrase is allowed even when it also occurs in a fund name. The query must be supported by a saved source excerpt. Do not infer it from the beneficiary's business or from another award. If the source only identifies a general fund/legal basis, record source insufficiency, not a fabricated project description (`D7`). `data/queries/q5_decisions.json` gives, for each award, the approved phrase (19 awards) or the source-insufficiency decision with D7 flag (4 awards), together with the saved source excerpt it rests on; all 23 were approved on 24 November 2026.

S1: exact recorded scheme name entered into `"Keyword or SC number"` (`#keyword-input`) on `/schemes`.

S2: apply the original bracket/year/'scheme' removal rule, specifying its expression in code, and enter into `"Keyword or SC number"` (`#keyword-input`) on `/schemes`; mark equivalent strings not applicable. Freeze the resulting strings, not just the prose rule. Preserve other meaningful words and punctuation unless the rule explicitly removes them.

S3: partial recorded scheme-name retrieval, entered into `"Keyword or SC number"` (`#keyword-input`) on `/schemes`. Select a contiguous phrase containing one or two substantive words, with intervening function words retained. One distinctive word is permitted. This tests partial name matching, not general semantic search. The literals for all 12 records are in `data/queries/s3_queries.json`, adopted on 27 September 2026; they are not adjusted after seeing results.

S4: authority dropdown selection (`#filter-pa`) on `/schemes`. Save the selected display label and underlying option value where visible. Preselect a canonical label from independent official evidence, using the official name at confirmation where an authority was subsequently replaced or renamed (applied to SC11030). If it is absent from `#filter-pa`, record that absence (`Outcome = "Not found in cap"`, `Total results = 0`, `Pages inspected = 1`, `F1; D5` anomaly) rather than choosing the variant known to retrieve the target (applied to DEFRA on SC11221/SC11529 and Sefton Council on SC10824). Tests of other aliases belong in the separate H5 diagnostic.

### Run rules

Use the same browser/environment, viewport, cookie choice (`Reject analytics cookies`) and anonymous session setup. Use the public UI on `https://searchforuksubsidies.beis.gov.uk/` and its export controls, not an undocumented API as a substitute for the tested route. Reset all filters via `"Clear all"` (`/awards?` or `/schemes?`) between queries. Keep default page size (`10`) and ordering (`"Published date, newest first"`); record them. Separate explicitly logged sessions are acceptable if one sitting is impractical and the interface is unchanged.

Run records in their frozen draw order and queries in their declared order. Identify a hit by the exact target record ID/link (`href="/award/?award=<ID>&origin=awardSearch"` or `href="/scheme/?scheme=<SC>&origin=schemeSearch"`), not merely a matching recipient or scheme name. A different award to the same recipient is not a hit. Record page number and global rank (`(page_found - 1) * 10 + position_on_page`, noting any same-date tie-breaking duplicates observed across page boundaries in annotations/notes).

Inspect page 1, then subsequent pages until the target is found, results end or five result pages (50 slots) have been inspected. A negative means 'not retrieved within the tested cap', not 'absent from search'. Record the number of pages and results actually inspected.

Log technical failures separately. Permit one retry after 60 seconds for a failed request; retain both observations, timestamps and evidence. Do not replace a substantive miss with a successful improvised query. Additional diagnostic queries (including secondary `"Standalone award"` checks and H5 alias checks) are labelled separately and excluded from the frozen battery's rates.

Save page evidence with unique names, for example `run01_12691_Q1_p01.pdf`. The evidence manifest records record/query/page, exact input, filters, URL or route, timestamp with timezone, page size, ordering and SHA-256. Preserve every inspected result page needed to support a negative. Inspect PDFs/screenshots for clipping; retain scrolled page captures or structured row captures where viewport height omits relevant content. Do not publish tokens or unnecessary personal information.

Stop if a material interface change invalidates the route specification. Preserve partial results and make an explicit amendment or report separate versions; never silently pool them.

### Outcomes and annotations

Record applicability, route support and observation status separately. The observation categories are: found on page 1; found on pages 2–5; not found within the cap; unsupported field/route; technical error; ambiguous target; not run. 'Not applicable' is reserved for a query that is genuinely redundant or lacks the prespecified source information.

Failure explanations are secondary, non-exclusive annotations. Name variation or entry error is not a proven cause just because both are present. Support causal language with a controlled contrast and matching target ID.

Retain D1–D7 as descriptive flags, with evidence and certainty fields, but rename their collective heading 'record anomalies'. Rename D6 'recorded award date later than displayed publication date: explanation unverified'. Rename D7 'no activity-specific content recoverable under the query rule'. Extra text, unusual identifiers, variant spellings and generic descriptions are not automatically legal defects.

## Task B: monitoring facilities and date interpretability

Retain the original interface checklist and distinguish: visible control; observed default ordering; public export capability; documented alert/feed/API; not observed; not tested. Record evidence separately for each interface (`/awards`, `/schemes`, awards under schemes on `/awards`, and `/mfaawards`) on the execution date alongside the 25 September 2026 reconnaissance baseline, recording both features introduced by the late-November `"Improved search"` rollout (such as list-view `Date published` and `"Sort results"` by publication date) and remaining limitations (such as absent publication-date range filters, default mixing of standalone and scheme awards, `#filter-pa` alias fragmentation, hidden `SC` numbers on scheme cards, same-date tie-breaking pagination duplicates, and absent alerts, feeds or APIs). An absent visible control is not proof that no route supports a task.

Add one modest export demonstration for each main stratum: use the public download button, open the export, identify the displayed publication-date column, parse it and sort it. Record whether this succeeds, the manual steps and elapsed time. This is a researcher demonstration of a workaround, not a population estimate of user burden or discovery probability. No recent-entry recall percentage is reported.

For sampled records record the award, confirmation (where present), created, published and last-modified values separately. Retain raw labels, missingness and inconsistencies. Treat 'published' as the displayed publication proxy, not an adjudicated transparency date. 'Created' is not a substitute for evidence of public availability. A first observation proves availability at that observation, not at an earlier metadata date.

For reported re-uploads, retain the prior ID, the statement about prior publication and its provenance. Do not reset a legal clock to the replacement record's date. A narrative claim of original publication is not independently verified publication history.

Report descriptive date differences in four separate groups: main standalone awards (published minus awarded); main schemes (published minus confirmed); secondary non-tax awards; secondary tax awards. Exclude pilots from main summaries. Keep negative differences visible and flagged. A sensitivity summary excluding identified anomalies must show both versions and its exact exclusions. Do not pool groups or use the tax award date as a tax-declaration date. Do not call records late.

## Measures and analysis

For each stratum and query, report: total sampled; applicable; route-supported; successfully observed; technical/ambiguous; first-page hits; hits within the cap. A completion gate checks every expected record-query pair before final analysis.

The principal retrieval rate is first-page hits among applicable, supported queries with a valid observed response. Report the denominator and a 95% Wilson interval. Also report support coverage among applicable tasks. If a task-level success fraction treats an unsupported route as unsuccessful, label that operational measure separately; never blend it silently with retrieval effectiveness. Report bounds or separate unresolved counts when technical failures remain.

For Q2/Q3 against Q1 and S2/S3 against S1, compare only common applicable records in the same stratum. Report both-success, exact-only success, alternative-only success and neither-success counts, with the paired percentage-point difference. No significance tests or unsupported precision claims are needed. For Q2, distinguish unresolved identity conflicts from verified same-entity variants.

The 'found by any query' outcome stays incomplete until the full prescribed battery has been resolved. A miss from one query cannot make unfinished queries negative. Report both page-1 and within-cap versions. Record the first successful query as order-dependent rather than treating it as a route ranking.

Report rank only conditional on retrieval and state the number retrieved. Do not assign a rank just beyond the cap to a non-hit. Do not combine query-level observations as though they were independent records.

For H5, count normalised duplicate labels separately from verified same-authority alias groups. Verification uses official identity/history evidence, not string similarity alone. For every tested alias group, derive a known target set from the export, select each alias separately and compare returned target IDs, using a filtered export or exhaustive relevant results where available. Page-cap misses do not establish filter exclusion. Report tested-group coverage, not a national missed-scheme rate.

Use one retrieval figure, with counts and intervals shown separately by stratum, and a compact diagnostic table. Date differences belong in an appendix unless they materially illuminate a date-interpretation finding. No causal before/after chart is produced.

## Threats and permitted claims

The audit concerns one dated interface, one researcher, fixed queries and list-visible entries. Query provenance and a pre-run freeze reduce discretion but do not make generated queries representative of competitor behaviour. Missing descriptions, unresolved identity links, changing records, aliases and export workarounds are reported rather than concealed in denominators.

Permitted claim: a specified route retrieved a known listed record under a specified query within a stated result cap. Permitted claim: a tested interface did or did not expose a documented feature. These results may identify practical obstacles relevant to scrutiny.

Not supported: database completeness; national service availability; legal lateness; an adjudicated challenge deadline; actual discovery within a month; the cause of low litigation; a redesign's causal effect; or the legal classification of an error as minor.

Record IDs remain linkable identifiers. Excluding names does not make the data anonymous. Publish no unnecessary names of individuals or family partnerships, and review the evidence archive and Git history before release. A clean release repository is preferable to making a private working history public without review.

## Stop rule, freeze and release

Complete route preflight and five pilots; amend once; freeze the main protocol, 30-record sample and query register; run the prescribed battery, feature audit, two export demonstrations and separate date-difference table. Do not expand the sample in response to an interesting or null result. A later redesign audit is a separate study.

The freeze manifest hashes the immutable protocol, sample register, query register and route specification. Keep the mutable coding workbook and observations outside that input manifest. Record an independently verifiable publication/archive timestamp when making the pre-run freeze public. A private Git commit and a digest alone do not independently establish the chronology to readers.

Use separate public and restricted-source checksum manifests. A clean clone must verify all required public files without failing because private raw exports are absent. Preserve the exact frozen workbook bytes if a workbook is archived; rebuilding an XLSX can change container metadata without a substantive change.

Final release requires complete query outcomes, valid evidence references, matching input hashes, separate pilot/secondary roles, reviewed privacy redactions and successful analytical checks. Freeze an output manifest and submission/post snapshot. Further corrections create a new version with an explicit change log.

## Decisions settled by this revision and remaining execution gates

The main 20/10 sample is retained. Task B is narrowed to facilities and date interpretability. Q2 uses a recorded-number-linked name and separates identity conflicts. S3 becomes a fair partial-name test. The Q5 decision is made by the source-and-route rule, not by trial-and-error search results. The 25-point rule is removed. Pilots precede the final freeze.

Execution gates before the freeze (27 September 2026 baseline; gates 4–5 settled on 24 November 2026; gates 3 and 6 completed on 29 November 2026):

- [x] Validate the original frames and statuses. `scripts/draw_sample.py` checks row counts, IDs, dates and status values. Scheme status takes only the values Active and Inactive (641 and 76 of the 717 eligible; all 12 drawn are Active). It records whether a scheme is live, not publication, so the population is unchanged and no exclusion is added.
- [x] Integrate the completion checks into the working sheet. The coding sheet and `scripts/export_outcomes.py` keep unrun queries incomplete and refuse final summaries until the battery is resolved.
- [x] Complete the route specification (`docs/route_specification.md`) from pilot records, and record route support in `data/queries/routes.csv` (completed 29 November 2026 against the redesigned `/awards` and `/schemes` `"Improved search"` UI; all 9 query routes `Supported`).
- [x] Approve or retire each Q5 under the rule. Confirmed and approved on 24 November 2026 in `data/queries/q5_decisions.json` against `data/sample/award_texts.csv`: 19 applicable contiguous activity phrases and 4 source-insufficient (`NA`, D7) exclusions.
- [x] Confirm the Q4 and S4 labels sourced on 27 September 2026 (`data/queries/authority_names.csv`). Approved on 24 November 2026: renamed departments (records 52594 and 17855, consistent with SC11030) use the official name at the award/confirmation date; Q4 and S4 use the canonical label and record absence if absent from `#filter-pa` (6 Q4 labels and DEFRA/Sefton S4 labels), testing variant labels in the separate H5 diagnostic.
- [x] Run the five pilots and record any amendment (completed 29 November 2026 across 16 applicable/supported pilot queries on `14391`, `25887`, `17855`, `SC11100`, `SC10824`, plus 2 secondary `"Standalone award"` checks; amendments recorded above and in `docs/route_specification.md`).
- [x] Freeze with `scripts/freeze_inputs.py` and publish the manifest with an independently verifiable timestamp.

All pre-freeze execution gates completed; frozen on 29 November 2026.

## Sources

[L1] Subsidy Control Act 2022, ss 33, 70–71; s 71 inserts CAT Rules r 98A. Official enacted text: `https://www.legislation.gov.uk/ukpga/2022/23/pdfs/ukpga_20220023_en.pdf`, printed pp 17–18, 40–42; consolidated HTML CAT Rules r 98A (`https://www.legislation.gov.uk/uksi/2015/1648/rule/98A`, showing no outstanding effects) verified in full alongside the enacted Act on 24 November 2026.

[L2] UK government, *Subsidy Control rules: quick guide to key requirements for public authorities*, updated 4 August 2025, Steps 6–7; and *Statutory guidance for the United Kingdom subsidy control regime*, August 2025, paras 12.4, 12.13–12.21, 13.27–13.32. `https://www.gov.uk/government/publications/subsidy-control-rules-key-requirements-for-public-authorities/subsidy-control-rules-quick-guide-to-key-requirements-for-public-authorities`; `https://assets.publishing.service.gov.uk/media/688c952b486754ec28878345/UK_subsidy_control_statutory_guidance_august_2025.pdf`. Full text verified 24 November 2026.

[L3] CAT, *The New Lottery Company Ltd and Others v the Gambling Commission* `[2026] CAT 14`, 26 February 2026, case 1730/12/13/25, paras 168, 177–181. Case page: `https://www.catribunal.org.uk/cases/1730121325-new-lottery-company-ltd-and-others`; full judgment PDF verified 24 November 2026.

[E1] Revealing Reality for the CMA, *Public Authorities' Experiences of the Subsidy Control Regime*, Appendix D, pp 42–44. `https://assets.publishing.service.gov.uk/media/6a3ce5de33bc5beefd3c4980/Appendix_D_-_Market_research_report.pdf`. Full text verified 24 November 2026.

[E2] Public search service home page and privacy notice, inspected 27 September 2026 and re-checked 24 November 2026 at `https://prod-transparency-db-publicsearch-portal-deploy.azurewebsites.net/` (Open Government Licence v3.0 / Crown copyright footer; homepage then described MFA/SPEIA search as the first of several planned improvements), and re-inspected on 29 November 2026 at `https://searchforuksubsidies.beis.gov.uk/` (direct official host operational; homepage updated to `"Improved search now available"` across `/awards`, `/schemes`, and `/mfaawards`).

Repository facts and original sample metadata are from the commit identified above. The design rules here are not observations of completed searches.
