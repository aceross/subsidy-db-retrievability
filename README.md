# Subsidy database retrievability

Can a subsidy that sits on the UK subsidy database be found by someone who does not already hold its record? And can a would-be challenger tell when their one-month window to go to the Competition Appeal Tribunal opened?

This folder holds the data, code and coding sheet for a known-item retrieval test of the public *Search for UK subsidies* service, written up for *Underlying Drift*.

- Protocol: a living document until frozen, then exported to `protocol.md` in this folder
- Data collected: 25 September 2026
- Status: sample drawn and verified; protocol not yet frozen; no searches run

## Layout

```
data/raw/        Official list exports and the list pages as read in the browser (not in git by default: they name recipients)
data/frames/     Minimal sampling frames: record numbers, dates and status only
scripts/         Python scripts to rebuild the frames, rerun the draw and rebuild the blank coding sheet
scripts/browser/ Record of the JavaScript run in the browser on 25 Sep 2026
coding/          Coding sheet for the search run (Task A) and the monitoring audit (Task B)
results/         Outputs of the run; saved results pages go in results/pdfs/ (not in git)
SHA256SUMS       Hashes of every data file and the blank coding sheet (the frozen copy replaces it at the freeze)
```

## Reproduce the sample

```
pip install -r requirements.txt
python3 scripts/draw_sample.py
```

The script checks the hashes, reruns both draws and exits with status 0 only if it reproduces all 35 sampled records in order. It runs from the minimal frames alone; if `data/raw/` is present it also checks the raw exports and that the frames derive from them.

To rebuild the minimal frames from the raw exports: `python3 scripts/make_minimal_frames.py`.

## Sample

| Set | Frame | Eligible | Drawn |
| --- | --- | --- | --- |
| Standalone awards | 2,464 rows | 2,285 (Published, awarded on or after 4 Jan 2023) | 20 main, 3 pilots |
| Schemes | 1,559 rows | 717 (start and publication on or after 4 Jan 2023) | 10 main, 2 pilots |
| Secondary awards | Award IDs 1 to 69,725 | 35 kept from 63 draws | Publication-lag measure only |

Generator: mulberry32, seed 20260925; eligible records sorted by number, then shuffled with a Fisher–Yates pass from the last element down. The Python port gives the same values as the JavaScript original.

The secondary set was drawn live from the award ID space in the browser, so it cannot be redrawn offline: whether an ID is empty or awaiting approval depends on the database on the day. The IDs drawn do follow from the seed: the coding sheet's Draw log tab lists all 63 in draw order, marking the 35 kept and the 4 awaiting approval, and `scripts/build_coding_sheet.py` checks that list against them. For the other 24 the log gives only the totals (11 empty, 13 awarded before 4 Jan 2023); which ID fell into which group was not saved.

## Coding sheet

`coding/subsidy_retrievability_coding_sheet.xlsx`. Grey cells were copied from the database; blue text is a draft query to confirm; yellow cells are filled in during the run. The Summary tab calculates page-1 hit rates with 95% Wilson intervals, counting main-sample rows only.

`scripts/build_coding_sheet.py` rebuilds the blank sheet. It will not overwrite a sheet that already exists.

## Freezing the protocol

Before the first search:

1. Settle the open decisions at the end of the protocol and export it to Markdown as `protocol.md` in this folder.
2. Finish the query cells on the coding sheet and enter the protocol export's SHA-256 on its Draw log tab. Save and close the sheet.
3. Copy the sheet to `coding/subsidy_retrievability_coding_sheet_frozen.xlsx`. Never edit or re-save the copy.
4. In `SHA256SUMS`, replace the coding sheet's line with lines for the protocol export and the frozen copy, and commit. That commit is the freeze.

A workbook cannot hold its own hash, because typing the hash in changes the file. So the frozen copy's hash goes in `SHA256SUMS`, and onto the working sheet's Draw log tab only after the freeze commit. The working sheet then changes during the run, which is why `SHA256SUMS` lists the frozen copy instead. Until the freeze it lists the blank sheet as built, so `shasum -c SHA256SUMS` flags the working sheet once you start editing it.

## Data sources and handling

The exports come from the *Search for UK subsidies* service, run by the Department for Business, Innovation, Science and Trade. Check the service's licence terms before publishing the raw exports. They name every recipient, including some sole traders, which is why `data/raw/` is excluded from git by default. The post itself names no individuals or family partnerships.
