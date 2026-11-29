# Subsidy database retrievability

Can a subsidy that sits on the UK subsidy database be found by someone who does not already hold its record? And can a would-be challenger tell when their one-month window to go to the Competition Appeal Tribunal opened?

This folder holds the data, code and coding sheet for a known-item retrieval test of the public *Search for UK subsidies* service, written up for *Underlying Drift*.

- Protocol: [`protocol.md`](protocol.md), version 2 (`Status: frozen.` at release [`freeze-20261129`](https://github.com/aceross/subsidy-db-retrievability/releases/tag/freeze-20261129)); design decisions in [`DECISIONS.md`](DECISIONS.md)
- Data collected: 25 September 2026 (baseline frames & sample); 29 November 2026 (live portal preflight, pilots, main battery, H5 diagnostic, Task B audit & export demos on `"Improved search"` at `https://searchforuksubsidies.beis.gov.uk/`)
- Status: completed; main run, H5 diagnostic, Task B audit, `--final` exports (`results/`), retrieval figure (`figures/fig1_retrieval.png`), and Substack draft (`draft_20261129.md`) complete
- Verification and issue-closure record: [`CLOSURE_LOG.md`](CLOSURE_LOG.md)

## Layout

```
protocol.md            Study protocol, version 2 (frozen at release freeze-20261129)
DECISIONS.md           Decision log
docs/                  Protocol version 1, the 25 Sep reconnaissance, the route specification, the data dictionary
data/raw/              Official list exports and the list pages read in the browser (restricted, not in git: they name recipients)
data/frames/           Minimal sampling frames: record numbers, dates and status only
data/sample/           Sample register: the 35 sampled records, their titles and descriptions, the secondary set and its draws
data/queries/          Query register and its sources: Companies House names, Q5 decisions, S3 literals, authority names, routes
scripts/               The draw, frames, registers, coding sheet, export, freeze and figure scripts, and the shared rules
scripts/browser/       Record of the JavaScript run in the browser on 25 Sep 2026
coding/                Populated coding sheet, generated from the registers and completed during the 29 Nov 2026 run
tests/                 Tests
results/               Final exported outcomes (observations, summary, H5 alias diagnostic, evidence manifest); PDFs stay local in results/pdfs/
figures/               Rendered retrieval rate figure (fig1_retrieval.png)
freeze/                Frozen input manifest (FREEZE_MANIFEST.sha256) and commit metadata (FREEZE.md)
draft_20261129.md      Write-up draft for Underlying Drift
SHA256SUMS             Hashes of the public inputs
SHA256SUMS.restricted  Hashes of the raw exports in data/raw/
```

Every data file's columns are defined in [`docs/data_dictionary.md`](docs/data_dictionary.md).

## Reproduce the sample

```
python3 scripts/draw_sample.py
```

This needs only Python 3.9 or later. The script checks the frames' hashes, headers, row counts, ID formats and uniqueness, dates and status values, reruns both draws, and exits with status 0 only if the eligible counts and all 35 sampled records match the original draw, in order. A date it cannot read stops the run rather than excluding a record. It runs from the minimal frames alone; if `data/raw/` is present it also checks the raw exports' hashes, that the frames derive from the exports in every field, and that the list pages read in the browser agree with the export.

To check the public inputs in any clone: `shasum -a 256 -c SHA256SUMS` (on Linux, `sha256sum -c SHA256SUMS`). The raw exports are checked separately, and only where they are held: `shasum -a 256 -c SHA256SUMS.restricted`.

`python3 scripts/make_minimal_frames.py` rebuilds both frames from the raw exports and confirms they are byte-identical to the committed ones. It never overwrites `data/frames/`; frames from a new capture go to a new folder (`--out`).

## Sample

| Set | Frame | Eligible | Drawn |
| --- | --- | --- | --- |
| Standalone awards | 2,464 rows | 2,285 (Published, awarded on or after 4 Jan 2023) | 20 main, 3 pilots |
| Schemes | 1,559 rows | 717 (start and publication on or after 4 Jan 2023) | 10 main, 2 pilots |
| Secondary awards | Award IDs 1 to 69,725 | 35 kept from 63 draws | Publication-lag measure only |

Generator: mulberry32, seed 20260925; eligible records sorted by number, then shuffled with a Fisher–Yates pass from the last element down. The Python port gives the same values as the JavaScript original.

The secondary set was drawn live from the award ID space in the browser, so it cannot be redrawn offline: whether an ID returned a record or was awaiting approval depends on the database on the day. The IDs drawn do follow from the seed: `data/sample/secondary_draws.csv` lists all 63 in draw order, marking the 35 kept and the 4 awaiting approval, and `scripts/build_registers.py` checks the list against them. For the other 24 only the totals were saved (11 parsed as empty, 13 awarded before 4 Jan 2023); which ID fell into which group is unknown.

## Registers

The sample register (`data/sample/`) and the query register (`data/queries/query_register.csv`, one row per record-query pair) are built by `python3 scripts/build_registers.py`. By default it checks that the committed files match a fresh build; `--write` rebuilds them, and is refused once the inputs are frozen. The query rules live in `scripts/analysis_helpers.py`; the judgements they rest on (Companies House names, Q5 phrases, S3 literals, authority names, route support) are in the files beside the register, each with its source.

## Coding sheet

`coding/subsidy_retrievability_coding_sheet.xlsx` is built from the registers:

```
python3 scripts/build_coding_sheet.py --out coding/subsidy_retrievability_coding_sheet.xlsx
```

The Observations tab has one row per record and query. Grey cells come from the registers, blue query text is still a draft, yellow cells are filled in during the run, and darker grey cells are for queries that are not applicable or not supported. Formulas derive each query's status at page 1 and within five pages, whether a record was found by any query (incomplete until every query is resolved), and a Summary of main-sample counts, rates and 95% Wilson intervals. The builder needs an explicit output path, refuses paths that look frozen, and will not overwrite a sheet in which anything has been recorded.

Results come from the export, not the sheet:

```
python3 scripts/export_outcomes.py --workbook coding/subsidy_retrievability_coding_sheet.xlsx --evidence-dir results/pdfs
```

It checks every observation against the register and its evidence, and writes `results/observations.csv`, `summary.md`, `summary.json` and `evidence_manifest.csv`. Add `--final` for the final figures; it refuses while any main query is unrun, a draft query remains, or the inputs are not frozen.

## Completed run and outputs

1. **Pre-run freeze (`freeze-20261129`):** After closing pre-freeze gates (`S009`–`S010`) and committing the pre-freeze tree (`3d08994`), `scripts/freeze_inputs.py` hashed all 17 immutable inputs into `freeze/FREEZE_MANIFEST.sha256` (manifest SHA-256 `35d8f4a4aaf452c5fd894eb6082491b05dded079806b450bd39ce00846c22882`) at freeze commit `3480efe`. The manifest and `freeze/FREEZE.md` were published on GitHub at [`freeze-20261129`](https://github.com/aceross/subsidy-db-retrievability/releases/tag/freeze-20261129) (`publishedAt: 2026-11-29T05:55:15Z`) prior to executing any main query.
2. **Main audit and diagnostics (29 November 2026, `05:56–06:23 UTC`):** Executed all 104 applicable main queries (`run017`–`run120`), 11 secondary `"Standalone award"` checks on `/awards` misses with `total_results > 50`, live record check on `/award/?award=52123`, the `H5` authority-alias diagnostic (`results/h5_aliases.json`, `results/h5_aliases.md`), live Task B monitoring checklist across `/`, `/privacy`, `/awards`, `/schemes` and `/mfaawards`, and two timed CSV export demonstrations. All 23 standalone and 12 scheme sampled records matched live 29 November exports without modification.
3. **Final export, figure and draft:** `scripts/export_outcomes.py --final` verified all 120 main and pilot observations (`0` problems, `209` PDFs hashed, `0` unreferenced) and wrote `results/observations.csv`, `results/summary.md`, `results/summary.json`, and `results/evidence_manifest.csv`. `scripts/figure.py` rendered [`figures/fig1_retrieval.png`](figures/fig1_retrieval.png), and the Substack draft is in [`draft_20261129.md`](draft_20261129.md).

## Freezing the protocol

1. Close every gate in the checklist at the end of `protocol.md`, change its status line to `Status: frozen`, and commit.
2. Run `python3 scripts/freeze_inputs.py`. It refuses while any gate is open; otherwise it writes `freeze/FREEZE_MANIFEST.sha256`, the hashes of the immutable inputs (protocol, frames, sample and query registers, route table and specification, and the rule and analysis scripts), and `freeze/FREEZE.md`, which records the commit they came from.
3. Commit those two files. That commit is the freeze.
4. Publish the manifest where its date can be checked independently, for example as an OSF registration or a Zenodo deposit, and note the location and timestamp on the coding sheet's Draw log tab. A private commit and a digest alone do not establish the chronology to readers.

The coding sheet is not an input and is not hashed; it changes during the run. If a copy of a sheet is archived, keep its exact bytes, because re-saving an XLSX changes the file.

## Evidence and privacy

Result pages (`209` PDFs: `32` pilot and `177` main) are saved in `results/pdfs/` as `runNN_<record>_<query>_pNN.pdf`. They stay local because they may show names of individuals or sole traders; `results/evidence_manifest.csv` lists each file with its query metadata and SHA-256. A redacted archive of those PDFs is not hosted in this repository yet and remains local until published separately.

Record IDs are linkable to public records: leaving names out does not make the data anonymous. No individual or family partnership is named in the post or in any public file. Before release, review the evidence archive and this repository's history; a clean release repository is preferred to making this working history public.

## Tests and environment

```
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests
```

The tests cover the query rules, the draw and frames, the registers, the coding sheet's formulas (evaluated against the Python rules by a small evaluator in `tests/xlsx_formulas.py`), the export, the checksum manifests and privacy. Tests that need `data/raw/` are skipped without it. An optional CI job (`.github/workflows/tests.yml`) runs the public checks and the tests on every push.

Tested on 27 September 2026 with Python 3.14.7 and openpyxl 3.1.5 (et-xmlfile 2.0.0), the versions pinned in `requirements.txt`, and re-verified on 24 November and 29 November 2026 with Python 3.14.10 (including `-I` isolated-mode execution across scripts, frozen manifest checks, `--final` outcome validation, and all 90 unit tests). The draw, frame and register scripts need only the standard library and were also run under Python 3.9.6 and 3.12.14. The 27 September terminal output is in [`docs/verification_20260927.txt`](docs/verification_20260927.txt).

## Data sources and handling

The exports come from the *Search for UK subsidies* service, run by the Department for Business, Innovation, Science and Trade (portal privacy notice still refers to DBT). While the portal footer carries the Open Government Licence v3.0 / Crown copyright, the service's privacy notice confirms it publishes names of sole traders as well as businesses (personal data is outside OGL v3.0). Raw exports in `data/raw/` therefore remain excluded from git by default, and the post and public files name no individuals or family partnerships.
