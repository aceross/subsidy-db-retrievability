"""Reproduce the 25 September 2026 sample draw for the subsidy database retrievability study.

The draw runs from the minimal frames in data/frames/, which carry no recipient
names, and needs only the Python standard library. Before drawing it checks the
frames' hashes, headers, row counts, ID formats and uniqueness and status values,
and parses every date it uses strictly: a date that cannot be read stops the run
instead of silently excluding a record. After drawing it checks the eligible counts
and the 35 sampled records against the record of the original draw.

If the restricted sources in data/raw/ are present, it also checks their hashes,
that the frames derive from the exports in every projected field, and that the
list pages read in the browser agree with the standalone export. Those are
provenance checks; they are reported separately from the draw.

Rules (see the study protocol):
  Standalone awards: status Published and award date on or after 4 Jan 2023.
  Schemes: start date and published date both on or after 4 Jan 2023. Scheme status
  (Active or Inactive) records whether a scheme is live, not whether it is
  published; it is reported, not used.
  Each eligible list is sorted by record number, ascending, then shuffled with a
  Fisher-Yates pass driven by mulberry32(20260925). Standalone awards: first 20 =
  main sample, next 3 = pilots. Schemes: first 10 = main sample, next 2 = pilots.

    python3 scripts/draw_sample.py
Exit status 0 means every check passed and the draw reproduced exactly.
"""
import csv
import hashlib
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from analysis_helpers import parse_frame_date
from make_minimal_frames import PROJECTION, frame_value

ROOT = Path(__file__).resolve().parents[1]
SEED = 20260925
CUTOFF = date(2023, 1, 4)

FRAMES = {
    "standalone": (ROOT / "data/frames/standalone_awards_frame_20260925.csv",
                   "1394fc9b779ba66a99383c2b5d6600bac5476bbd6f791846796fd957ef95f11b"),
    "schemes": (ROOT / "data/frames/schemes_frame_20260925.csv",
                "333f37cb8dd96d6364a31faaac37354173e3204469a9a725bda58a4561cb654d"),
}
RAW = {
    "standalone export": (ROOT / "data/raw/standaloneawards_export_20260925.csv",
                          "fe64e1fd2847ed919896db5823de7fe2e2c1a4e54d621149e754eb2232d5960b"),
    "schemes export": (ROOT / "data/raw/subsidyschemes_export_20260925.csv",
                       "304274f8744c4b9aaab994d85e96d4f762530c9087d03f18dcc3b3888f1a3372"),
    "standalone list pages": (ROOT / "data/raw/standalone_frame_20260925.csv",
                              "4042dd4c5f1bdce829f3c94e1e7bedca24b2bcbe1a32dcbcf3cd75917b6918aa"),
}
FRAME_ROWS = {"standalone": 2464, "schemes": 1559}
ELIGIBLE = {"standalone": 2285, "schemes": 717}
ID_COLUMN = {"standalone": "record_id", "schemes": "sc_number"}
ID_FORMAT = {"standalone": r"\d+", "schemes": r"SC\d+"}
STATUS_VALUES = {"standalone": {"Published", "Awaiting Approval"}, "schemes": {"Active", "Inactive"}}
DATE_COLUMNS = {"standalone": ["awarded_date"], "schemes": ["start_date", "published_date"]}

EXPECTED_STANDALONE = [12691, 14833, 52594, 12223, 13891, 69531, 22661, 10682, 68966, 12682,
                       50466, 13529, 69613, 42722, 41038, 12319, 52123, 16989, 40920, 25832,
                       14391, 25887, 17855]
EXPECTED_SCHEMES = ["SC11030", "SC10910", "SC11221", "SC10936", "SC11375", "SC11239", "SC11205",
                    "SC10998", "SC11263", "SC11529", "SC11100", "SC10824"]


def mulberry32(a):
    """Port of the JavaScript mulberry32 generator used in the browser draw.

    First five values for seed 20260925: 0.475283432751894, 0.34156298893503845,
    0.7733166066464037, 0.9350769815500826, 0.8965572987217456.
    """
    a &= 0xFFFFFFFF

    def imul(x, y):
        return ((x & 0xFFFFFFFF) * (y & 0xFFFFFFFF)) & 0xFFFFFFFF

    def rnd():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = imul(a ^ (a >> 15), 1 | a)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    return rnd


def shuffle(items, seed):
    rnd = mulberry32(seed)
    arr = list(items)
    for i in range(len(arr) - 1, 0, -1):
        j = int(rnd() * (i + 1))
        arr[i], arr[j] = arr[j], arr[i]
    return arr


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_rows(path, columns):
    """Rows as dicts of strings; raises ValueError if a required column is missing."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in columns if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{Path(path).name}: missing columns {missing}")
        return list(reader)


def load_frame(name, path=None):
    """A validated frame: (rows, parsed dates by row, problems). Unreadable dates raise."""
    path = path or FRAMES[name][0]
    columns = [col for col, _ in PROJECTION[name][2]]
    rows = read_rows(path, columns)
    problems = []
    if len(rows) != FRAME_ROWS[name]:
        problems.append(f"{len(rows)} rows, expected {FRAME_ROWS[name]}")
    ids = [r[ID_COLUMN[name]] for r in rows]
    bad = [i for i in ids if not re.fullmatch(ID_FORMAT[name], i)]
    if bad:
        problems.append(f"{len(bad)} malformed IDs, for example {bad[:3]}")
    dupes = [i for i, n in Counter(ids).items() if n > 1]
    if dupes:
        problems.append(f"duplicate IDs {dupes[:5]}")
    odd = sorted({r["status"] for r in rows} - STATUS_VALUES[name])
    if odd:
        problems.append(f"unexpected status values {odd}; the eligibility rule needs a protocol amendment")
    dates = []
    for line, r in enumerate(rows, start=2):
        try:
            dates.append({col: parse_frame_date(r[col]) for col in DATE_COLUMNS[name]})
        except ValueError as e:
            raise ValueError(f"{Path(path).name} line {line}: {e}") from None
    return rows, dates, problems


def eligible_standalone(rows, dates):
    return sorted(int(r["record_id"]) for r, d in zip(rows, dates)
                  if r["status"] == "Published" and d["awarded_date"] >= CUTOFF)


def eligible_schemes(rows, dates):
    elig = [r for r, d in zip(rows, dates) if d["start_date"] >= CUTOFF and d["published_date"] >= CUTOFF]
    return sorted(elig, key=lambda r: int(r["sc_number"][2:]))


def check_derivation(name, frame_rows, export_path):
    """Every projected field of every frame row equals the export's value under the frame rule."""
    spec = PROJECTION[name][2]
    export_rows = read_rows(export_path, [col for _, col in spec])
    if len(export_rows) != len(frame_rows):
        return False
    return all(frow[fcol] == frame_value(fcol, erow[ecol])
               for frow, erow in zip(frame_rows, export_rows) for fcol, ecol in spec)


def check_list_pages(pages_path, export_path):
    """The list pages read in the browser agree with the export: ID, recipient, award date, status, order."""
    pages = sorted(read_rows(pages_path, ["record_id", "recipient", "date_awarded", "status", "list_page_order"]),
                   key=lambda r: int(r["list_page_order"]))
    export = read_rows(export_path, ["Subsidy award number", "Recipient name", "Awarded date", "Subsidy award status"])
    if len(pages) != len(export) or len({p["record_id"] for p in pages}) != len(pages):
        return False
    return all((p["record_id"], p["recipient"].strip(), p["date_awarded"].strip(), p["status"].strip()) ==
               (e["Subsidy award number"].strip(), e["Recipient name"].strip(), e["Awarded date"].strip(),
                e["Subsidy award status"].strip()) for p, e in zip(pages, export))


def main():
    ok = True

    def check(label, passed, detail=""):
        nonlocal ok
        ok &= bool(passed)
        print(f"  {label}: {'ok' if passed else 'FAILED'}{' (' + detail + ')' if detail else ''}")

    print("Public inputs")
    frames = {}
    for name, (path, digest) in FRAMES.items():
        check(f"{name} frame sha256", sha256(path) == digest, str(path.relative_to(ROOT)))
        try:
            rows, dates, problems = load_frame(name)
        except ValueError as e:
            check(f"{name} frame dates", False, str(e))
            continue
        statuses = ", ".join(f"{s} {n:,}" for s, n in sorted(Counter(r["status"] for r in rows).items()))
        check(f"{name} frame structure", not problems,
              "; ".join(problems) or f"{len(rows):,} rows, unique well-formed IDs, all dates read; {statuses}")
        frames[name] = (rows, dates)
    if len(frames) < 2:
        print("DOES NOT REPRODUCE")
        sys.exit(1)

    print("Draw")
    sa_rows, sa_dates = frames["standalone"]
    ids = eligible_standalone(sa_rows, sa_dates)
    draw_sa = shuffle(ids, SEED)[:23]
    check("standalone eligible count", len(ids) == ELIGIBLE["standalone"],
          f"{len(ids):,} eligible, expected {ELIGIBLE['standalone']:,}; ID sum {sum(ids)}")
    print("    main:", draw_sa[:20])
    print("    pilots:", draw_sa[20:])
    check("standalone draw matches the record", draw_sa == EXPECTED_STANDALONE)

    sc_rows, sc_dates = frames["schemes"]
    elig = eligible_schemes(sc_rows, sc_dates)
    draw_sc = shuffle([r["sc_number"] for r in elig], SEED)[:12]
    statuses = ", ".join(f"{s} {n}" for s, n in sorted(Counter(r["status"] for r in elig).items()))
    check("schemes eligible count", len(elig) == ELIGIBLE["schemes"],
          f"{len(elig):,} eligible, expected {ELIGIBLE['schemes']}; "
          f"SC-number sum {sum(int(r['sc_number'][2:]) for r in elig)}; status {statuses}")
    print("    main:", draw_sc[:10])
    print("    pilots:", draw_sc[10:])
    check("schemes draw matches the record", draw_sc == EXPECTED_SCHEMES)

    present = {k: v for k, v in RAW.items() if v[0].exists()}
    print("Restricted sources (data/raw/): provenance, not needed for the draw")
    if not present:
        print("  not present; checked the public inputs only")
    for label, (path, digest) in present.items():
        check(f"{label} sha256", sha256(path) == digest)
    if "standalone export" in present:
        check("standalone frame derives from the export (all 4 fields)",
              check_derivation("standalone", sa_rows, present["standalone export"][0]))
    if "schemes export" in present:
        check("schemes frame derives from the export (all 5 fields)",
              check_derivation("schemes", sc_rows, present["schemes export"][0]))
    if "standalone export" in present and "standalone list pages" in present:
        check("browser list pages agree with the export (ID, recipient, award date, status, order)",
              check_list_pages(present["standalone list pages"][0], present["standalone export"][0]))

    print("REPRODUCED" if ok else "DOES NOT REPRODUCE")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
