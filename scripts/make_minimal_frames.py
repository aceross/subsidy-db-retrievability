"""Build the minimal sampling frames from the raw list exports.

The minimal frames hold only what the draw needs (record number, the dates the
eligibility rules use, and status). They contain no recipient names, so they
can be published even if the raw exports are kept private.

The frames in data/frames/ are historical inputs and are never overwritten. By
default this script checks the raw exports against SHA256SUMS.restricted, rebuilds
both frames in memory and confirms they are byte-identical to the committed ones.
A new capture gets its own output folder:

    python3 scripts/make_minimal_frames.py
    python3 scripts/make_minimal_frames.py --standalone-export PATH --schemes-export PATH \\
        --capture-date YYYYMMDD --out DIR
"""
import argparse
import csv
import hashlib
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAMES_DIR = ROOT / "data" / "frames"
RAW_DIR = ROOT / "data" / "raw"
CAPTURE = "20260925"

# frame -> (export file stem, frame file stem, [(frame column, export column), ...])
PROJECTION = {
    "standalone": ("standaloneawards_export", "standalone_awards_frame", [
        ("record_id", "Subsidy award number"), ("awarded_date", "Awarded date"),
        ("published_date", "Published date"), ("status", "Subsidy award status")]),
    "schemes": ("subsidyschemes_export", "schemes_frame", [
        ("sc_number", "Subsidy control number"), ("confirmation_date", "Confirmation date"),
        ("start_date", "Start date"), ("published_date", "Published date"), ("status", "Subsidy status")]),
}
# The schemes export writes the literal "NA" for 628 missing confirmation dates. The
# 25 Sep 2026 frames were built with pandas, which read that token as missing and wrote
# an empty field; the same rule is applied here explicitly, and only to this column.
MISSING_AS_EMPTY = {"confirmation_date": "NA"}


def read_export(path, columns):
    """Rows of a list export as dicts, after checking the columns the frame needs."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in columns if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"{path.name}: missing columns {missing}")
        return list(reader)


def frame_value(frame_col, raw):
    value = (raw or "").strip()
    return "" if MISSING_AS_EMPTY.get(frame_col) == value else value


def project(rows, spec):
    """The frame as bytes: projected columns, values stripped, '\\n' line endings."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([frame_col for frame_col, _ in spec])
    for row in rows:
        writer.writerow([frame_value(frame_col, row[export_col]) for frame_col, export_col in spec])
    return buf.getvalue().encode("utf-8")


def restricted_digests():
    manifest = ROOT / "SHA256SUMS.restricted"
    return {path: digest for digest, path in
            (line.split("  ", 1) for line in manifest.read_text().splitlines() if line.strip())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--standalone-export", type=Path)
    ap.add_argument("--schemes-export", type=Path)
    ap.add_argument("--capture-date", help="YYYYMMDD of a new capture")
    ap.add_argument("--out", type=Path, help="folder for new frames; never data/frames")
    args = ap.parse_args(argv)

    new_capture = any([args.standalone_export, args.schemes_export, args.capture_date, args.out])
    if new_capture:
        if not all([args.standalone_export, args.schemes_export, args.capture_date, args.out]):
            sys.exit("A new capture needs --standalone-export, --schemes-export, --capture-date and --out.")
        if not re.fullmatch(r"\d{8}", args.capture_date):
            sys.exit("--capture-date must be YYYYMMDD.")
        out = args.out.resolve()
        if out == FRAMES_DIR or FRAMES_DIR in out.parents:
            sys.exit("Refusing to write into data/frames: those frames are historical inputs.")
        sources = {"standalone": args.standalone_export, "schemes": args.schemes_export}
        date = args.capture_date
    else:
        digests = restricted_digests()
        sources, date = {}, CAPTURE
        for name, (export_stem, _, _) in PROJECTION.items():
            path = RAW_DIR / f"{export_stem}_{CAPTURE}.csv"
            if not path.exists():
                sys.exit(f"{path.relative_to(ROOT)} is not present; the historical frames cannot be re-derived here.")
            rel = str(path.relative_to(ROOT))
            if hashlib.sha256(path.read_bytes()).hexdigest() != digests.get(rel):
                sys.exit(f"{rel} does not match SHA256SUMS.restricted; not re-deriving from it.")
            sources[name] = path

    ok = True
    for name, (_, frame_stem, spec) in PROJECTION.items():
        rows = read_export(sources[name], [col for _, col in spec])
        data = project(rows, spec)
        filename = f"{frame_stem}_{date}.csv"
        if new_capture:
            target = out / filename
            if target.exists():
                sys.exit(f"{target} already exists; not overwriting.")
            out.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            print(f"{name} frame: {len(rows)} rows written to {target}, sha256 {hashlib.sha256(data).hexdigest()}")
        else:
            same = (FRAMES_DIR / filename).read_bytes() == data
            print(f"{name} frame: {len(rows)} rows rebuilt from the export; "
                  f"{'byte-identical to' if same else 'DIFFERS from'} data/frames/{filename}")
            ok &= same
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
