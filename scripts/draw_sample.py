"""Reproduce the 25 September 2026 sample draw for the subsidy database retrievability study.

By default the draw runs from the minimal frames in data/frames/, which carry no
recipient names. If the raw exports are present in data/raw/, their hashes are
checked too, and the minimal frames are checked against them.

Rules (see the study protocol):
  Standalone awards: status Published and award date on or after 4 Jan 2023.
  Schemes: start date and published date both on or after 4 Jan 2023.
  Each eligible list is sorted by record number, ascending, then shuffled with a
  Fisher-Yates pass driven by mulberry32(20260925). Standalone awards: first 20 =
  main sample, next 3 = pilots. Schemes: first 10 = main sample, next 2 = pilots.

Run from the repository root:
    python3 scripts/draw_sample.py
Exit status 0 means the draw reproduced exactly.
"""
import hashlib
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 20260925
CUTOFF = datetime(2023, 1, 4)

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


def parse_date(s):
    s = " ".join(str(s).split())
    for fmt in ("%d %B %Y %H:%M:%S", "%d %B %Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_hash(label, path, digest):
    got = sha256(path)
    same = got == digest
    print(f"{label}: {path.relative_to(ROOT)} sha256 {'matches' if same else 'DIFFERS: ' + got}")
    return same


def main():
    ok = True
    for label, (path, digest) in FRAMES.items():
        ok &= check_hash(f"{label} frame", path, digest)

    sa = pd.read_csv(FRAMES["standalone"][0], dtype=str)
    sa["id"] = sa["record_id"].astype(int)
    sa["awarded"] = sa["awarded_date"].map(parse_date)
    ids = sorted(sa.loc[(sa["status"] == "Published") & (sa["awarded"] >= CUTOFF), "id"])
    draw_sa = shuffle(ids, SEED)[:23]
    print(f"standalone awards: {len(sa)} rows, {len(ids)} eligible, ID sum {sum(ids)}")
    print("  main:", draw_sa[:20])
    print("  pilots:", draw_sa[20:])
    ok &= draw_sa == EXPECTED_STANDALONE

    sc = pd.read_csv(FRAMES["schemes"][0], dtype=str)
    sc["start"] = sc["start_date"].map(parse_date)
    sc["published"] = sc["published_date"].map(parse_date)
    sc["num"] = sc["sc_number"].str.replace(r"\D", "", regex=True).astype(int)
    elig = sc[(sc["start"] >= CUTOFF) & (sc["published"] >= CUTOFF)].sort_values("num")
    draw_sc = shuffle(elig["sc_number"], SEED)[:12]
    print(f"schemes: {len(sc)} rows, {len(elig)} eligible, SC-number sum {elig['num'].sum()}")
    print("  main:", draw_sc[:10])
    print("  pilots:", draw_sc[10:])
    ok &= draw_sc == EXPECTED_SCHEMES

    present = {k: v for k, v in RAW.items() if v[0].exists()}
    if present:
        for label, (path, digest) in present.items():
            ok &= check_hash(label, path, digest)
        if "standalone export" in present:
            raw = pd.read_csv(present["standalone export"][0], dtype=str)
            same = (raw["Subsidy award number"].str.strip().tolist() == sa["record_id"].tolist()
                    and raw["Awarded date"].str.strip().tolist() == sa["awarded_date"].tolist()
                    and raw["Subsidy award status"].str.strip().tolist() == sa["status"].tolist())
            print(f"standalone frame derives from export: {same}")
            ok &= same
        if "schemes export" in present:
            raw = pd.read_csv(present["schemes export"][0], dtype=str)
            same = (raw["Subsidy control number"].str.strip().tolist() == sc["sc_number"].tolist()
                    and raw["Start date"].str.strip().tolist() == sc["start_date"].tolist()
                    and raw["Published date"].str.strip().tolist() == sc["published_date"].tolist())
            print(f"schemes frame derives from export: {same}")
            ok &= same
    else:
        print("raw exports not present; checked the minimal frames only")

    print("REPRODUCED" if ok else "DOES NOT REPRODUCE")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
