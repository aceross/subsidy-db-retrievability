# Route specification

Complete before the freeze, using pilot records only: standalone awards 14391, 25887 and 17855; schemes SC11100 and SC10824. Record what the interface shows and what its documentation says; do not assume behaviour it does not document. Then set each query's support in `data/queries/routes.csv`, rebuild the registers and the coding sheet, and replace every TO DO. `scripts/freeze_inputs.py` refuses to freeze while any remain.

## Environment

- Date and time of the preflight, with timezone: TO DO
- Browser and version: TO DO
- Viewport: TO DO
- Cookie choice (analytics cookies rejected): TO DO
- Session (anonymous, no sign-in): TO DO
- Service address used: TO DO

## Standalone awards: the "Start search" question flow

- Screens in order, with each screen's heading: TO DO
- Every input: its literal label, whether it is free text or a fixed list, and any documented matching scope (quote the source): TO DO
- Field used for Q1 to Q3 (recipient name): TO DO
- Field for Q4 (awarding authority), if any: TO DO
- Field that searches award titles or descriptions (Q5), if any: TO DO
- Default ordering of results, as labelled or as observed: TO DO
- Default page size, and whether further results come in pages or load on request; if there are no pages, the result cap equivalent to five pages: TO DO
- How a result identifies its record (the link to the award page and its ID): TO DO
- How the flow is reset between queries: TO DO

## Schemes: the list filters

- Scheme-name box: literal label and any documented matching scope: TO DO
- Authority dropdown: number of options; for each S4 label in `data/queries/authority_names.csv`, whether the dropdown offers it, with the displayed label and option value: TO DO
- Default ordering and page size: TO DO
- How the filters are reset between queries: TO DO

## Support decisions

| Query | Supported | Field used, or why not | Evidence |
| --- | --- | --- | --- |
| Q1 | TO DO | | |
| Q2 | TO DO | | |
| Q3 | TO DO | | |
| Q4 | TO DO | | |
| Q5 | TO DO | | |
| S1 | TO DO | | |
| S2 | TO DO | | |
| S3 | TO DO | | |
| S4 | TO DO | | |

## Pilot log

| Date and time | Record | Query | Outcome | Problem noted | Evidence |
| --- | --- | --- | --- | --- | --- |
| TO DO | | | | | |

## Amendments after the pilots

Each amendment, its reason and the files it changed (protocol, registers, routes), or "None": TO DO

## Completed

Date: TO DO
