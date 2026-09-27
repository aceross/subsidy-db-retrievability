# Data dictionary

All data files are UTF-8, comma-separated, with a header row and `\n` line endings. Record IDs are strings: read every column as text (`dtype=str` in pandas), never as numbers. Dates appear twice where they come from a source: as displayed (`*_raw`, or `*_transcribed` for the secondary set) and as ISO 8601 (`*_date`, `YYYY-MM-DD`). An empty field means missing. In the scheme export, a missing confirmation date is written as the literal `NA`; the frames and the sample register store it as empty.

## data/frames/ (public; the draw's inputs)

Built from the official list exports of 25 September 2026 by `scripts/make_minimal_frames.py`; hashes in `SHA256SUMS`.

| File | Column | Meaning |
| --- | --- | --- |
| `standalone_awards_frame_20260925.csv` | `record_id` | Subsidy award number |
| | `awarded_date` | Awarded date, as displayed |
| | `published_date` | Published date, as displayed |
| | `status` | `Published` or `Awaiting Approval` |
| `schemes_frame_20260925.csv` | `sc_number` | Subsidy control number (`SC` and digits) |
| | `confirmation_date` | Confirmation date, as displayed; empty if missing |
| | `start_date`, `published_date` | As displayed |
| | `status` | `Active` or `Inactive`: whether the scheme is live, not whether it is published |

## data/sample/ (public; the sample register)

`standalone_records.csv`, `scheme_records.csv` and `award_texts.csv` are rebuilt from the restricted exports by `scripts/build_registers.py`. `secondary_records.csv` was transcribed from award pages and is maintained by hand; `secondary_draws.csv` is regenerated from the seed. Hashes in `SHA256SUMS`.

`standalone_records.csv`: the 23 sampled standalone awards, in draw order.

| Column | Meaning |
| --- | --- |
| `k` | Draw order: 1 to 20 main, 21 to 23 pilots |
| `role` | `Main` or `Pilot` |
| `record_id` | Subsidy award number |
| `recipient`, `authority` | Recipient name and public authority name, as recorded |
| `id_type`, `id_number` | Recipient identifier type and number, as recorded |
| `amount_gbp` | Subsidy element full amount, as displayed |
| `awarded_*`, `published_*`, `created_*`, `last_modified_*` | The four displayed dates, raw and ISO |
| `status` | Subsidy award status |
| `title` | Standalone award title; empty when blank |
| `reupload_prior_id`, `reupload_statement` | For a record that says it replaces a deleted one: the earlier award number and the statement, verbatim. A claim in the record, not verified publication history |

`scheme_records.csv`: the 12 sampled schemes, in draw order (`k` 1 to 10 main, 11 and 12 pilots), with `sc_number`, `scheme_name`, `authority`, `status`, `budget_gbp` and the raw and ISO forms of the `confirmation`, `start`, `end`, `published`, `created` and `last_modified` dates.

`award_texts.csv`: `k`, `role`, `record_id`, `title` and `description` of the 23 awards, with runs of whitespace collapsed. These are the Q5 sources.

`secondary_records.csv`: the 35 secondary awards, as transcribed on 25 September 2026: `seq`, `record_id`, `standalone` (`Yes` or `No`), `sc_number`, `scheme`, `authority`, `recipient`, `id_type`, `id_number`, `amount_gbp` (empty for tax measures), `form`, and the awarded, published and created dates as transcribed and as ISO. The name of one family partnership is withheld.

`secondary_draws.csv`: all 63 IDs of the secondary draw in order: `draw`, `award_id`, `outcome` (`kept`, `awaiting approval`, or `empty or awarded before 4 Jan 2023 (not recorded which)`) and `secondary_seq` for kept awards.

## data/queries/ (public; the query register and its sources)

`query_register.csv`: one row per record-query pair, 23 × 5 + 12 × 4 = 163 rows, built by `scripts/build_registers.py`.

| Column | Meaning |
| --- | --- |
| `record_id`, `role`, `stratum`, `k` | The record, its role (`Main` or `Pilot`), `Standalone` or `Schemes`, and its draw order |
| `query`, `query_order` | Q1 to Q5 or S1 to S4, run in this order |
| `literal_query` | The exact text to enter or select; empty when not applicable for want of a source |
| `route`, `input_field` | From `routes.csv` |
| `applicability`, `applicability_reason` | `Applicable` or `NA`, with the reason; fixed before the run |
| `route_support` | `Supported`, `Unsupported` or `Pending preflight`; set at preflight |
| `source_field`, `source_excerpt`, `source_reference` | Where the query comes from, the exact text it rests on, and the file or URL |
| `drafting_date` | When the literal was drafted or checked |
| `approval_status` | `adopted`, `draft`, `approved` or `retired` |
| `identity_warning` | Set where a name and its identifier may point to different entities (record 12691, Q2) |
| `note` | Drafting notes, alternatives and historical-name explanations |

`q2_registry.json`: the Companies House name for each of the 13 company-number records, looked up by the recorded number on 27 September 2026, with its URL, a proposed applicability and, for 12691, the identity warning. `s3_queries.json`: the 12 partial-name literals with their rationale. `q5_decisions.json`: for each of the 23 awards, the original draft, the proposed phrase or the source-insufficiency decision, the source field and exact excerpt, a drafting note and an approval status.

`authority_names.csv`: one row per recorded authority label and query (Q4 or S4): the `proposed_name`, its `basis`, any `current_name` after a renaming, a `note`, whether the name labels any scheme in the export (`in_schemes_export`, S4 only), the `source_url` and `source_quote` it rests on, `checked_date` and `approval_status`.

`routes.csv`: for each query type, the `route`, `input_field`, `support`, the `evidence` for that decision and a `note`.

## results/ (written by scripts/export_outcomes.py)

| File | Contents |
| --- | --- |
| `observations.csv` | One row per record-query pair: the register fields, the recorded outcome, page, rank, totals, pages inspected, page size, ordering, time, evidence and annotations, and `status_page1` and `status_within5` (`Y`, `N`, `NA`, `UNSUPPORTED`, `NOT_RUN`, `ERROR` or `AMBIGUOUS`) |
| `summary.json`, `summary.md` | The summaries: counts, rates and Wilson intervals by stratum and query, found by any query, first query found, paired comparisons and date differences, with the mode (`draft` or `final`) and any problems |
| `evidence_manifest.csv` | Each evidence file: `file`, `sha256`, `bytes`, `record_id`, `query` and the Observations row, or `unreferenced` |

Evidence files themselves stay in `results/pdfs/`, which git ignores; they are named `runNN_<record>_<query>_pNN.pdf`.
