"""Helpers that record synthetic observations on a built coding sheet, for the tests."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import build_coding_sheet as bcs

OC = bcs.OC
OBS = "Observations"
FIRST = bcs.HEADER_ROW + 4  # after the three worked examples


def data_rows(ws):
    return range(FIRST, ws.max_row + 1)


def cell(ws, column, r):
    return ws[f"{OC[column]}{r}"].value


def fill(ws, r, outcome, rng=None):
    """Record a valid observation of the given outcome on Observations row r."""
    rid, q = cell(ws, "Record ID", r), cell(ws, "Query", r)
    ws[f"{OC['Outcome']}{r}"] = outcome
    if not outcome:
        return
    pages = 1
    if outcome.startswith("Found"):
        page = 1 if outcome == "Found p1" else (rng or random.Random(0)).randint(2, 5)
        ws[f"{OC['Page found']}{r}"], ws[f"{OC['Global rank']}{r}"], pages = page, (page - 1) * 10 + 3, page
        ws[f"{OC['Total results']}{r}"] = 60
    elif outcome == "Not found in cap":
        ws[f"{OC['Total results']}{r}"], pages = 212, 5
    ws[f"{OC['Pages inspected']}{r}"] = pages
    ws[f"{OC['Page size']}{r}"], ws[f"{OC['Ordering']}{r}"] = 10, "Newest entry first (unlabelled)"
    ws[f"{OC['Observed at (date, time, timezone)']}{r}"] = "2026-10-01 10:00 BST"
    ws[f"{OC['Evidence reference(s)']}{r}"] = "; ".join(f"run01_{rid}_{q}_p0{p}.pdf" for p in range(1, pages + 1))


def set_support(ws, unsupported=("Q4",)):
    for r in data_rows(ws):
        ws[f"{OC['Route support']}{r}"] = "Unsupported" if cell(ws, "Query", r) in unsupported else "Supported"


def runnable(ws, r):
    return cell(ws, "Applicability", r) == "Applicable" and cell(ws, "Route support", r) == "Supported"
