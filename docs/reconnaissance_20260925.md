# Reconnaissance, 25 September 2026

Observed on 25 September 2026, during reconnaissance and the sample draw, and recorded in version 1 of the protocol (`docs/protocol_v1.md`). The text below is copied from it unchanged.

Evidence: the official list exports and the list pages read in the browser (`data/raw/`, restricted; hashes in `SHA256SUMS.restricted`) and the minimal frames built from them (`data/frames/`). No screenshots or page captures were saved, and capture times were not recorded. Until checked in the final run, these descriptions remain reconnaissance, not results.

Version 2 of the protocol revises some readings below: the MFA/SPEIA search is a cross-interface comparison, not a before-and-after contrast, and a failed connection to the official address is a failure in the tested environment, not evidence of an outage.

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

## Monitoring features seen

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
