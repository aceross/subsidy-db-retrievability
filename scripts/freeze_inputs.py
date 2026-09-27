"""Check the pre-run gates and write the freeze manifest.

The manifest (freeze/FREEZE_MANIFEST.sha256) hashes the immutable inputs of the main
run: the protocol, the frames and sample register, the query register and its
sources, the route table and specification, and the scripts holding the query rules
and the analysis. The coding sheet and observations are not inputs and stay out of it.
freeze/FREEZE.md records the commit the inputs were taken from and what to do next.

It refuses while a gate is open: route support still pending, draft queries in the
register, unfinished items in docs/route_specification.md, protocol.md not marked
frozen, registers that differ from a fresh build, or uncommitted changes to the inputs.

    python3 scripts/freeze_inputs.py
"""
import csv
import hashlib
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FREEZE_DIR = ROOT / "freeze"
MANIFEST = FREEZE_DIR / "FREEZE_MANIFEST.sha256"
INPUTS = [
    "protocol.md",
    "data/frames/standalone_awards_frame_20260925.csv", "data/frames/schemes_frame_20260925.csv",
    "data/sample/standalone_records.csv", "data/sample/scheme_records.csv", "data/sample/award_texts.csv",
    "data/sample/secondary_records.csv", "data/sample/secondary_draws.csv",
    "data/queries/query_register.csv", "data/queries/q2_registry.json", "data/queries/q5_decisions.json",
    "data/queries/s3_queries.json", "data/queries/authority_names.csv", "data/queries/routes.csv",
    "docs/route_specification.md", "scripts/analysis_helpers.py", "scripts/export_outcomes.py",
]


def load_csv(rel):
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def open_gates():
    problems = []
    pending = [r["query"] for r in load_csv("data/queries/routes.csv") if r["support"] == "Pending preflight"]
    if pending:
        problems.append(f"route support is still pending for {', '.join(pending)} (data/queries/routes.csv)")
    drafts = [f"{r['record_id']} {r['query']}" for r in load_csv("data/queries/query_register.csv") if r["approval_status"] == "draft"]
    if drafts:
        problems.append(f"{len(drafts)} queries are still drafts, for example {', '.join(drafts[:4])}")
    if "TO DO" in (ROOT / "docs/route_specification.md").read_text(encoding="utf-8"):
        problems.append("docs/route_specification.md still has TO DO items")
    if "Status: working draft" in (ROOT / "protocol.md").read_text(encoding="utf-8"):
        problems.append("protocol.md is still marked 'Status: working draft'")
    check = subprocess.run([sys.executable, str(ROOT / "scripts/build_registers.py")], capture_output=True, text=True)
    if check.returncode:
        problems.append("the registers differ from a fresh build (run scripts/build_registers.py)")
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True).stdout
    if dirty.strip():
        problems.append("inputs have uncommitted changes:\n" + dirty.rstrip())
    return problems


def main():
    if MANIFEST.exists():
        sys.exit(f"{MANIFEST.relative_to(ROOT)} already exists: the inputs are frozen.")
    problems = open_gates()
    if problems:
        for p in problems:
            print("OPEN GATE:", p)
        sys.exit(1)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    FREEZE_DIR.mkdir(exist_ok=True)
    MANIFEST.write_text("".join(f"{hashlib.sha256((ROOT / p).read_bytes()).hexdigest()}  {p}\n" for p in INPUTS))
    (FREEZE_DIR / "FREEZE.md").write_text(
        f"# Freeze record\n\nInputs frozen on {date.today():%d %B %Y} from commit `{commit}`.\n\n"
        "`FREEZE_MANIFEST.sha256` hashes the inputs of the main run. The coding sheet and the observations are not inputs.\n\n"
        "Next:\n\n"
        "1. Commit `freeze/FREEZE_MANIFEST.sha256` and `freeze/FREEZE.md`. That commit is the freeze.\n"
        "2. Publish the manifest where its date can be checked independently, for example as an OSF registration or a Zenodo "
        "deposit, and note the location and timestamp on the coding sheet's Draw log tab. A private commit and a digest alone "
        "do not establish the chronology to readers.\n"
        "3. If the pilots changed anything, build a fresh coding sheet at a new path for the main run. Then run the main records.\n",
        encoding="utf-8")
    print(f"wrote {MANIFEST.relative_to(ROOT)} ({len(INPUTS)} inputs) and freeze/FREEZE.md; commit them to freeze")


if __name__ == "__main__":
    main()
