> Version 1, superseded on 27 September 2026 by version 2 (`protocol.md`). Kept unchanged, apart from this note, as the historical record; its reconnaissance is also preserved in `docs/reconnaissance_20260925.md`.

# Subsidy database retrievability: study protocol

27 September 2026 · awc

## Question and scope

The study asks whether a subsidy that sits on the public database can be found by someone who does not already hold its record, and whether a would-be challenger can tell when the one-month window opened.

It runs two tasks on the public *Search for UK subsidies* service:

- **Task A, known-item retrieval.** For 30 randomly drawn awards, can a fixed battery of plausible queries retrieve each one?
- **Task B, monitoring.** Can an interested party see new entries in their market, with their publication dates, inside one month?

Out of scope: whether the database is complete, whether any authority met its upload duty, why so few challenges are brought, and whether any defect is "minor" in law.

Output: one post for Substack. The protocol, sample IDs, query sheet and results are published alongside it.

## Legal frame

For any subsidy or scheme that must be uploaded, the one-month challenge clock starts on the day the entry is made on the database.

- **Upload duty.** Section 33 of the Subsidy Control Act 2022 requires an entry, generally within three months of the decision. Awards under £100,000 given under a scheme, a streamlined route or the MFA/SPEIA rules need no individual entry. ([Local Government Lawyer](https://localgovernmentlawyer.co.uk/projects-and-regeneration/317-projects-features/57635-subsidy-control-and-transparency))
- **Time limit.** A CAT application must be made within one month beginning with the "relevant date" (CAT Rules r 98A(1)). By default that is the "transparency date" (r 98A(2)(c)). ([CAT Rules Part 5A](https://www.legislation.gov.uk/uksi/2015/1648/part/5A))
- **Transparency date.** Where the s 33 duty applies, it is the date the entry is made on the database. Otherwise it is the date the challenger first knew or ought to have known (r 98A(4)(b)).
- **Pre-action requests.** A s 76 request moves the relevant date only if made within one month of the transparency date (r 98A(2)(a)).
- **Extension.** The Tribunal may not extend the limit unless the circumstances are exceptional (r 98A).
- **Minor errors.** When fixing the date of entry, the Tribunal may disregard a minor omission or error in the entry (r 98A(5)).
- **No entry at all.** Where an authority records nothing because it treats the measure as not a subsidy, the CAT has applied the knew-or-ought-to-have-known date. ([Ward Hadaway on *New Lottery*](https://www.wardhadaway.com/insights/updates/competition-appeal-tribunal-rejects-new-lottery-subsidy-control-challenge/))

The post poses one legal question and does not answer it: whether an entry that search cannot surface still counts as notice, and whether a defect that hides it from search is "minor".

Rule text was read from search extracts of legislation.gov.uk. Check paragraph numbers against the official text before publication.

## What the reconnaissance found

The main award search has not been redesigned yet. Only the MFA and SPEIA search has been upgraded, which gives a before-and-after contrast inside one service.

| Interface (25 Sep 2026) | Records | Search inputs | Order | Dates on screen | Export |
| --- | --- | --- | --- | --- | --- |
| Standalone awards list | 2,464 | Purpose, sector, form only; no name box | Newest entry first, unlabelled | Award date only | Excel/CSV, up to 50,000 rows |
| Schemes list | 1,559 | SC number, scheme name, authority dropdown, start/end dates, budget | Newest publication first | Scheme publication date, last modified | Excel/CSV; CSV confirmed |
| Award detail page | n/a | n/a | n/a | Awarded, published, created, last modified | n/a |
| MFA/SPEIA search (new) | 2,445 | Keyword, assistance type, amount range, confirmation-date range | User sorts by published date or recipient name | Published date, confirmation date | Excel/CSV |
| "Start search" question flow | n/a | Recipient name, purpose, sector, form, award date (per GOV.UK guidance) | Not tested | Not tested | Not tested |

Other findings:

- **Redesign status.** The home page invites feedback on proposed changes to search. It calls the MFA/SPEIA search the first of several planned improvements.
- **Address.** GOV.UK's "Start now" button points to `searchforuksubsidies.beis.gov.uk`. That address returned Chrome's error page; the service loaded at its Azure host. It may be a local network issue, so check from another connection.
- **Authority names.** The schemes dropdown lists 574 authority strings. At least 12 differ only by case or punctuation ("Ceredigion County council" and "Ceredigion County Council"). Others are misspellings ("Advanced Propluslion Centre UK Limited"). Choosing one variant misses schemes filed under another.
- **Created versus published.** One sampled award was created on 31 October 2025 and published on 6 May 2026. Four drawn IDs show "Awaiting Approval" when opened directly. Across all 2,460 published standalone awards, 35 were published later than the day they were created. Rule 98A dates the clock from when an entry "is made", which could mean either date.
- **Recipient names.** Innovate UK entries prefix the company name with a project number ("10077190-QUEST MEAT LTD"). One Welsh entry appends an address to the name. One farm entry carries the company number 00000000.
- **Challenges run through schemes.** Section 70(2) requires a challenge to an award under a scheme to target the scheme decision. So the clock that matters runs from standalone award entries and scheme entries, not from individual awards under schemes. The sampling section below changes the sample accordingly.

Found while drawing the sample:

- **Confirmation dates.** Scheme records show the confirmation date that the three-month upload duty runs from. Standalone award records do not.
- **Re-uploads.** One sampled award says it was first published in October 2024 under another number, since deleted, and re-uploaded. The date on screen is the re-upload's.
- **Unapproved records in public lists.** The standalone list shows four records with status "Awaiting Approval".
- **Impossible dates.** One sampled award has an award date seven months after its publication date.
- **Question flow.** "Start search" accepts only form submissions, so its inputs could not be seen without running it.

## Hypotheses

Five hypotheses are fixed before any search is run, so a null result is reportable.

1. **H1.** The exact recorded name finds nearly every sampled standalone award and scheme on the first results page. A failure here is the headline.
2. **H2.** Name variants (the Companies House name, a short form without suffixes) cut first-page success materially below H1.
3. **H3.** Queries built from the purpose of the subsidy perform worst.
4. **H4.** No list view or search route lets a user sort or filter standalone awards by publication date. Reconnaissance already supports this for the standalone list; the question flow is untested.
5. **H5.** For schemes, the authority filter splits some authorities across variant spellings, so filtering by authority misses some of their schemes.

With 20 standalone awards and 10 schemes, only large gaps are readable. A difference below about 25 points between query types will be reported as unresolved.

## Sampling frame and sample

The main sample is 20 standalone awards and 10 schemes, the two kinds of entry that start a challenge clock. Both were drawn on 25 September 2026.

**Frames.** Both are complete enumerations of the browse lists, not search results, so the sample cannot favour findable records.

- **Standalone awards.** Every row of the standalone list (2,464 rows on 25 Sep 2026), read 100 rows per page. Eligible if the status is Published and the award date is on or after 4 January 2023.
- **Schemes.** Every row of the schemes list (1,559 rows). Eligible if both the start date and the publication date are on or after 4 January 2023. The start-date condition was added before any search, after a first pass admitted a 2020 scheme published in 2023.

**Draw.** Sort each eligible list by record ID, ascending. Shuffle with a Fisher–Yates pass driven by mulberry32, seed 20260925. Take the first 20 standalone awards and first 10 schemes as the main sample, and the next 3 and 2 as pilots. Save both frames, with timestamps and row counts, to the repo.

**Result of the draw.**

| Frame | Rows listed | Excluded | Eligible | Main sample (record IDs) | Pilots |
| --- | --- | --- | --- | --- | --- |
| Standalone awards | 2,464 | 175 awarded before 4 Jan 2023; 4 awaiting approval | 2,285 | 12691, 14833, 52594, 12223, 13891, 69531, 22661, 10682, 68966, 12682, 50466, 13529, 69613, 42722, 41038, 12319, 52123, 16989, 40920, 25832 | 14391, 25887, 17855 |
| Schemes | 1,559 | 842 started or published before 4 Jan 2023 | 717 | SC11030, SC10910, SC11221, SC10936, SC11375, SC11239, SC11205, SC10998, SC11263, SC11529 | SC11100, SC10824 |

The mulberry32 generator gives identical first values in the browser and in Python, so the draw reruns from the saved frames. Both frames are saved as the official list exports: standalone awards (2,464 rows, SHA-256 fe64e1fd…5960b) and schemes (1,559 rows, SHA-256 304274f8…a3372). The script draw\_sample.py reruns both draws from them and reproduces all 35 sampled records in order. Data, scripts and the coding sheet live in this repository.

**Named individuals.** A recipient that looks like a person or a family partnership stays in the sample but is not named in the post.

**Secondary set, already drawn.** 35 awards were drawn from the award ID space (IDs 1 to 69,725, same seed). The draw took 63 IDs: 11 were empty, 4 were awaiting approval and 13 predated 4 January 2023. Of the 35, 32 sit under schemes and 13 are HMRC tax reliefs. They are not used for the main retrieval rates. All 35 feed the publication-lag measure in Task B. The pilots come from the main draw above.

## Task A: known-item queries

Every query is written into the coding sheet and the sheet is hashed before the first search runs.

**Standalone awards** go through the "Start search" question flow.

| Query | Built from | Tests |
| --- | --- | --- |
| Q1 | Recipient name exactly as recorded | Sanity check; upper bound |
| Q2 | Companies House name, looked up by the recorded company number | Legal name versus recorded name; N/A if identical or no valid number |
| Q3 | Q1 with project-number prefixes, suffixes (Ltd, Limited, PLC, (UK)) and "&"/"and" normalised | Exact-match brittleness |
| Q4 | Awarding authority's GOV.UK name | Authority-side retrieval; N/A if the flow has no authority input |
| Q5 | Two words naming what was funded, taken from the award title, or from the description when the title is blank (18 of 23 sampled titles are blank), after dropping names and generic words. A mechanical first-two-words rule was tried and produced queries such as "contributions allocated", so this step is judgment, drafted before any search and flagged | Whether knowing what was funded is enough |

Generic words dropped for Q5 and S3: grant, grants, funding, fund, award, scheme, subsidy, subsidies, programme, support, project, revenue, capital, legal, basis, statutory, function, provided, under, pursuant, section, this, that, will, with, from, have, been. Recipient, authority and fund names are also dropped. If the question flow has no free-text box, Q5 is coded F3. If the title and description say nothing about what was funded beyond the legal basis or the fund, Q5 is N/A and the record gets flag D7.

**Schemes** go through the schemes list filters.

| Query | Built from | Tests |
| --- | --- | --- |
| S1 | Scheme name exactly as recorded, in the name box | Sanity check |
| S2 | Scheme name without bracketed text, years and the words "scheme" or "subsidy scheme" | Common-name retrieval |
| S3 | Two words naming what the scheme supports, same rule as Q5 | Partial matching |
| S4 | Authority dropdown, using the variant that matches the GOV.UK name | Whether variant spellings hide schemes (H5) |

**Run rules.**

- One sitting, one browser, analytics cookies rejected, no sign-in. Record the start and end time.
- For each query record: hit on page 1 (Y/N), rank, total results, and hit within five pages (Y/N).
- Save each results page as a PDF named `record_query.pdf`.
- If the interface changes mid-run, stop, note the time, and report both versions separately.
- The question flow submits read-only search forms.

**Failure codes** (one per failed record, the first that applies): F1 name variant; F2 partial string fails; F3 field not searchable on this route; F4 defect in the entry; F5 present beyond page 1; F6 reachable only through another list; F7 ambiguous or duplicate results; F8 other, described.

**Entry-defect flags** (independent of search outcome): D1 misspelt name; D2 placeholder identifier; D3 extra text in the name field; D4 inconsistent ID-type label; D5 authority filed under a variant name; D6 impossible date order (award after publication); D7 description carries no project-specific content.

## Task B: monitoring audit and publication lag

Task B asks whether a competitor could spot a new standalone award or scheme inside its one-month window, and how long entries take to appear.

**Audit checklist.** Cells marked "seen" were observed on 25 September 2026; the rest are filled during the run.

| Feature | Standalone awards | Schemes | Awards under schemes | MFA/SPEIA (new) |
| --- | --- | --- | --- | --- |
| Publication date in list view | No, award date only (seen) | Yes (seen) | To check | Yes (seen) |
| Publication date on the record | Yes (seen) | Yes, with confirmation date (seen) | Yes (seen) | Yes (seen) |
| Sort by publication date | No control; newest entry first, unlabelled (seen) | No control; newest first (seen) | To check | Yes (seen) |
| Filter by publication date | No (seen) | No; start and end dates only (seen) | To check | No; confirmation date only (seen) |
| Filter by sector or region | Sector only (seen) | Neither (seen) | To check | Neither (seen) |
| Name or keyword search | Question flow only | Scheme-name box (seen) | To check | Keyword box (seen) |
| Alerts, feed or documented API | None seen | None seen | To check | None seen |
| Export | CSV works; 30 fields, including published and created dates | CSV works; 21 fields, including confirmation, published and created dates | To check | Excel/CSV (seen) |

The exports carry publication dates, so a determined user can download a whole list and sort it offline. H4 is about the search interface, not about whether the data exist. The export buttons are a public feature; the undocumented endpoint behind them is not, and the post should not point readers to it.

**Publication lag.** For every record in both samples, compute publication date minus award date (awards) or publication date minus confirmation date (schemes, where the record shows it). Report medians and ranges, with tax measures separate because their upload allowance is 12 months. Flag every record whose created and published dates differ.

The lag is descriptive only. Non-MFA award pages do not show the confirmation date that the upload deadline runs from, so no record is called late.

## Measures and analysis

The headline measure is the share of sampled entries found on page 1 by each query type, with a 95% Wilson interval. Standalone awards and schemes are reported separately and never pooled.

- **Primary.** Page-1 hits divided by applicable records, per query type.
- **Secondary.** Hit within five pages; median rank where found; median number of results returned.
- **Record level.** Found by any query (Y/N); the first query that worked; failure codes for records no query found.
- **Entry defects.** Counts of D1 to D7 flags across both samples, reported apart from search outcomes.
- **Authority variants.** From the schemes dropdown, count strings that collapse to one name after case and punctuation are normalised, then add hand-matched spelling variants. State the method beside the number.
- **Publication lag.** As set out in Task B.

No hypothesis tests. With 20 and 10 records, the intervals carry the uncertainty.

**Figures.**

1. Page-1 success by query type, as dots with interval bars, one panel for standalone awards and one for schemes.
2. Failure codes, as a small table rather than a chart.
3. Optional: publication lag as a strip plot, tax measures marked.

## Threats and claims the post will not make

The largest threat is the query writer steering results; the defence is mechanical rules, a hashed query sheet and published PDFs.

| Threat | Handling |
| --- | --- |
| Queries written to succeed or fail | Rules fixed here; sheet hashed before the run; Q5 and S3 involve judgment and are flagged as such |
| Interface changes mid-run | Timestamps and PDFs; versions reported separately |
| Frame gaps | 11 of 63 drawn award IDs were empty, and at least one award was deleted and re-uploaded. The browse lists may not show every record ever entered |
| Small samples | Intervals reported; gaps under about 25 points called unresolved |
| Known-item search is not how competitors monitor | Task B covers monitoring; the post says which task each number answers |
| Legal reading | Rule text from extracts; "entry is made" may mean created or published; the s 70(2) reading is stated, not assumed |

The post will not claim that any authority breached its upload duty, that the database is complete or incomplete, or that search explains the low number of challenges. It will not say whether any defect is "minor" in law. It will not name individuals or family partnerships, and it will not use or point readers to the undocumented search-service endpoint.

## Stop rule, freeze and open decisions

The study stops after one run of the battery on 30 main records and 5 pilots, one monitoring audit and one lag table.

Not in scope: FOI requests, a CAT case study, a completeness estimate, or a repeat after the redesign. A repeat would be a separate short post.

**Freeze.** Once the open decisions below are settled, hash this file and a frozen copy of the filled query sheet with SHA-256, and commit both before the first search, following the steps in the README.

**Open decisions.**

- [ ] Confirm the switch from all awards to standalone awards and schemes as the main sample.
- [x] Done 25 Sep: both list exports downloaded, hashed and checked against the draw.
- [ ] Look up the Companies House names for Q2 on the public Companies House pages.
- [ ] Confirm the Q5 and S3 drafts in the coding sheet before they are frozen.
