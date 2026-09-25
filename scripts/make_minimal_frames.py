"""Build the minimal sampling frames from the raw list exports.

The minimal frames hold only what the draw needs (record number, the dates the
eligibility rules use, and status). They contain no recipient names, so they
can be published even if the raw exports are kept private.

Run from the repository root:
    python3 scripts/make_minimal_frames.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "frames"


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    sa = pd.read_csv(RAW / "standaloneawards_export_20260925.csv", dtype=str)
    sa_min = pd.DataFrame({
        "record_id": sa["Subsidy award number"].str.strip(),
        "awarded_date": sa["Awarded date"].str.strip(),
        "published_date": sa["Published date"].str.strip(),
        "status": sa["Subsidy award status"].str.strip(),
    })
    sa_min.to_csv(OUT / "standalone_awards_frame_20260925.csv", index=False, lineterminator="\n")

    sc = pd.read_csv(RAW / "subsidyschemes_export_20260925.csv", dtype=str)
    sc_min = pd.DataFrame({
        "sc_number": sc["Subsidy control number"].str.strip(),
        "confirmation_date": sc["Confirmation date"].str.strip(),
        "start_date": sc["Start date"].str.strip(),
        "published_date": sc["Published date"].str.strip(),
        "status": sc["Subsidy status"].str.strip(),
    })
    sc_min.to_csv(OUT / "schemes_frame_20260925.csv", index=False, lineterminator="\n")

    print(f"standalone awards frame: {len(sa_min)} rows")
    print(f"schemes frame: {len(sc_min)} rows")


if __name__ == "__main__":
    main()
