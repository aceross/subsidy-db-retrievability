"""Validate the recorded observations and export them with their summaries.

Reads the Observations and Anomalies tabs of a coding sheet (the recorded cells only,
never the formulas), checks every row against the query register and writes:
  observations.csv       one row per record-query pair: recorded fields and statuses
  summary.json           the summaries below, machine-readable
  summary.md             the same, for reading
  evidence_manifest.csv  with --evidence-dir: each evidence file with its SHA-256
Summaries cover main records only, by stratum: per query, the sampled, applicable,
supported, valid, unsupported, unresolved and unrun counts, page-1 and within-5 hits,
rates with 95% Wilson intervals and support coverage; found by any query at both caps
(an operational measure) and the first query that found each record; paired
comparisons of Q2 and Q3 against Q1 and S2 and S3 against S1 on common applicable
records; and the four date-difference groups with a sensitivity row and its exclusions.

Without --final the export is a draft and may contain unrun queries. --final refuses
while any main query is unrun, a draft query remains or the inputs are not frozen.

    python3 scripts/export_outcomes.py --workbook coding/subsidy_retrievability_coding_sheet.xlsx \\
        [--final] [--evidence-dir results/pdfs] [--out results]
"""
import argparse
import csv
import hashlib
import io
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from openpyxl import load_workbook

from analysis_helpers import (found_by_any, observation_problems, observation_status, paired_counts,
                              query_summary, wilson_interval)

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "data" / "queries" / "query_register.csv"
SAMPLE = ROOT / "data" / "sample"
FREEZE_MANIFEST = ROOT / "freeze" / "FREEZE_MANIFEST.sha256"
QUERY_SETS = {"Standalone": ["Q1", "Q2", "Q3", "Q4", "Q5"], "Schemes": ["S1", "S2", "S3", "S4"]}
PAIRS = [("Standalone", "Q1", "Q2"), ("Standalone", "Q1", "Q3"), ("Schemes", "S1", "S2"), ("Schemes", "S1", "S3")]
CAPS = {"page1": "page 1", "within5": "within 5 pages"}
FIELDS = {"Record ID": "record_id", "Query": "query", "Query text": "literal_query", "Role": "role",
          "Stratum": "stratum", "Applicability": "applicability", "Route support": "route_support",
          "Outcome": "outcome", "Page found": "page_found", "Global rank": "rank",
          "Total results": "total_results", "Pages inspected": "pages_inspected", "Page size": "page_size",
          "Ordering": "ordering", "Observed at (date, time, timezone)": "observed_at",
          "Evidence reference(s)": "evidence", "Annotations (optional, non-exclusive)": "annotations"}
INTS = ("page_found", "rank", "total_results", "pages_inspected", "page_size")
EVIDENCE_NAME = re.compile(r"run\d+_([A-Za-z0-9]+)_([QS]\d)_p\d+\.[A-Za-z0-9]+")


def text(value):
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    return str(value).strip()


def whole(value):
    if value in (None, ""):
        return None
    if isinstance(value, bool):
        raise ValueError
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    raise ValueError


def load_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_workbook(path):
    wb = load_workbook(path)
    ws = wb["Observations"]
    header = {ws.cell(4, c).value: c for c in range(1, ws.max_column + 1)}
    missing = [h for h in FIELDS if h not in header]
    if missing:
        sys.exit(f"{path}: the Observations tab lacks columns {missing}")
    rows = []
    for r in range(5, ws.max_row + 1):
        rec = {key: ws.cell(r, header[h]).value for h, key in FIELDS.items()}
        if rec["role"] == "Example" or rec["record_id"] in (None, ""):
            continue
        rec["row"] = r
        rows.append(rec)
    anomalies = defaultdict(set)
    wa = wb["Anomalies"]
    for r in range(5, wa.max_row + 1):
        rid, code = text(wa.cell(r, 1).value), text(wa.cell(r, 4).value)
        if rid and code:
            anomalies[rid].add(code)
    return rows, anomalies


def rate_text(hits, n):
    ci = wilson_interval(hits, n)
    return "no valid responses" if ci is None else f"{hits / n:.1%} ({ci[0]:.1%} to {ci[1]:.1%})"


def date_groups(anomalies):
    """The four descriptive date-difference groups, and a sensitivity row with its exclusions."""
    days = lambda a, b: (date.fromisoformat(b) - date.fromisoformat(a)).days
    stand = [r for r in load_csv(SAMPLE / "standalone_records.csv") if r["role"] == "Main"]
    schemes = [r for r in load_csv(SAMPLE / "scheme_records.csv") if r["role"] == "Main"]
    secondary = load_csv(SAMPLE / "secondary_records.csv")
    groups = [
        ("Standalone main sample: published minus awarded",
         {r["record_id"]: days(r["awarded_date"], r["published_date"]) for r in stand}, []),
        ("Standalone main sample, excluding D6 flags and reported re-uploads",
         {r["record_id"]: days(r["awarded_date"], r["published_date"]) for r in stand
          if "D6" not in anomalies.get(r["record_id"], set()) and not r["reupload_prior_id"]},
         [r["record_id"] for r in stand if "D6" in anomalies.get(r["record_id"], set()) or r["reupload_prior_id"]]),
        ("Schemes main sample: published minus confirmed",
         {r["sc_number"]: days(r["confirmation_date"], r["published_date"]) for r in schemes if r["confirmation_date"]},
         [r["sc_number"] for r in schemes if not r["confirmation_date"]]),
        ("Secondary set, non-tax: published minus awarded",
         {r["record_id"]: days(r["awarded_date"], r["published_date"]) for r in secondary if "tax" not in r["form"].casefold()}, []),
        ("Secondary set, tax measures: published minus awarded",
         {r["record_id"]: days(r["awarded_date"], r["published_date"]) for r in secondary if "tax" in r["form"].casefold()}, []),
    ]
    out = []
    for label, values, excluded in groups:
        v = list(values.values())
        out.append({"group": label, "records": len(v), "median": statistics.median(v) if v else None,
                    "minimum": min(v) if v else None, "maximum": max(v) if v else None,
                    "negative_ids": sorted(k for k, d in values.items() if d < 0), "excluded_ids": excluded})
    return out


def export(workbook, final=False, evidence_dir=None):
    """Returns (problems, observations, summary, evidence manifest rows)."""
    problems = []
    register = load_csv(REGISTER)
    expected = {(r["record_id"], r["query"]): r for r in register}
    rows, anomalies = read_workbook(workbook)

    seen, obs = Counter(), {}
    for rec in rows:
        key = (text(rec["record_id"]), text(rec["query"]))
        seen[key] += 1
        where = f"Observations row {rec['row']} ({key[0]} {key[1]})"
        reg = expected.get(key)
        if reg is None:
            problems.append(f"{where}: not in the query register")
            continue
        for field in ("literal_query", "role", "stratum", "applicability", "route_support"):
            if text(rec[field]) != reg[field]:
                problems.append(f"{where}: {field.replace('_', ' ')} {text(rec[field])!r} differs from the register {reg[field]!r}")
        o = {"outcome": text(rec["outcome"]), "ordering": text(rec["ordering"]), "observed_at": text(rec["observed_at"]),
             "annotations": text(rec["annotations"]),
             "evidence": [e.strip() for e in re.split(r"[;\n,]", text(rec["evidence"])) if e.strip()]}
        for field in INTS:
            try:
                o[field] = whole(rec[field])
            except ValueError:
                problems.append(f"{where}: {field.replace('_', ' ')} is not a whole number")
                o[field] = None
        try:
            o["status_page1"] = observation_status(reg["applicability"], reg["route_support"], o["outcome"], "page1")
            o["status_within5"] = observation_status(reg["applicability"], reg["route_support"], o["outcome"], "within5")
        except ValueError as e:
            problems.append(f"{where}: {e}")
            continue
        problems += [f"{where}: {p}" for p in observation_problems(o)]
        obs[key] = {**reg, **o, "row": rec["row"]}
    problems += [f"{k[0]} {k[1]} appears {n} times" for k, n in seen.items() if n > 1]
    problems += [f"{k[0]} {k[1]}: no Observations row" for k in expected if k not in seen]

    manifest = []
    if evidence_dir:
        referenced = set()
        for key, o in obs.items():
            for ref in o["evidence"]:
                referenced.add(ref)
                path = Path(evidence_dir) / ref
                m = EVIDENCE_NAME.fullmatch(ref)
                if m and (m.group(1), m.group(2)) != key:
                    problems.append(f"{key[0]} {key[1]}: evidence file {ref} is named for another record or query")
                if not path.is_file():
                    problems.append(f"{key[0]} {key[1]}: evidence file {ref} not found in {evidence_dir}")
                    continue
                data = path.read_bytes()
                manifest.append({"file": ref, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                                 "record_id": key[0], "query": key[1], "observation_row": o["row"]})
        for path in sorted(Path(evidence_dir).glob("*")):
            if path.is_file() and path.name not in referenced and not path.name.startswith("."):
                manifest.append({"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                 "bytes": path.stat().st_size, "record_id": "", "query": "", "observation_row": "unreferenced"})

    main = {k: o for k, o in obs.items() if o["role"] == "Main"}
    if final:
        unrun = sorted(f"{k[0]} {k[1]}" for k, o in main.items() if o["status_page1"] == "NOT_RUN")
        if unrun:
            problems.append(f"{len(unrun)} main queries are not run, for example {', '.join(unrun[:5])}")
        drafts = sorted(f"{r['record_id']} {r['query']}" for r in register if r["role"] == "Main" and r["approval_status"] == "draft")
        if drafts:
            problems.append(f"{len(drafts)} main queries are still drafts in the register, for example {', '.join(drafts[:5])}")
        if not FREEZE_MANIFEST.exists():
            problems.append("no freeze manifest: the main run must follow the freeze")
        else:
            listed = dict(reversed(line.split("  ", 1)) for line in FREEZE_MANIFEST.read_text().splitlines() if "  " in line)
            if listed.get("data/queries/query_register.csv") != hashlib.sha256(REGISTER.read_bytes()).hexdigest():
                problems.append("the query register differs from the frozen one")

    summary = {"workbook": str(workbook), "mode": "final" if final else "draft",
               "register_sha256": hashlib.sha256(REGISTER.read_bytes()).hexdigest(),
               "queries": {}, "found_by_any": {}, "first_query_found": {}, "paired": [], "date_differences": []}
    complete_for_final = not problems
    for stratum, queries in QUERY_SETS.items():
        records = sorted({k[0] for k, o in main.items() if o["stratum"] == stratum},
                         key=lambda rid: int(main[(rid, queries[0])]["k"]) if (rid, queries[0]) in main else 0)
        summary["queries"][stratum] = {}
        for q in queries:
            entry = {}
            for cap in CAPS:
                statuses = [main[(rid, q)][f"status_{cap}"] for rid in records if (rid, q) in main]
                s = query_summary(statuses, final=final and complete_for_final)
                entry[cap] = {**s, "wilson": list(s["wilson"]) if s["wilson"] else None}
            summary["queries"][stratum][q] = entry
        summary["found_by_any"][stratum], summary["first_query_found"][stratum] = {}, {}
        for cap in CAPS:
            # A query missing from the valid rows counts as unrun, so its record stays incomplete.
            per_record = {rid: found_by_any([main[(rid, q)][f"status_{cap}"] if (rid, q) in main else None
                                             for q in queries]) for rid in records}
            counts = Counter(per_record.values())
            y, n = counts.get("Y", 0), counts.get("N", 0)
            ci = wilson_interval(y, y + n)
            summary["found_by_any"][stratum][cap] = {
                "records": len(per_record), "counts": dict(sorted(counts.items())),
                "rate": y / (y + n) if y + n else None, "wilson": list(ci) if ci else None,
                "unresolved_ids": sorted(r for r, v in per_record.items() if v == "UNRESOLVED"),
                "incomplete_ids": sorted(r for r, v in per_record.items() if v == "INCOMPLETE")}
            first = Counter(next(q for q in queries if (rid, q) in main and main[(rid, q)][f"status_{cap}"] == "Y")
                            for rid, v in per_record.items() if v == "Y")
            summary["first_query_found"][stratum][cap] = dict(sorted(first.items()))

    for stratum, exact, alt in PAIRS:
        records = sorted({k[0] for k, o in main.items() if o["stratum"] == stratum})
        both = [rid for rid in records if (rid, exact) in main and (rid, alt) in main
                and main[(rid, exact)]["applicability"] == "Applicable" and main[(rid, alt)]["applicability"] == "Applicable"]
        conflicts = [rid for rid in both if main[(rid, alt)]["identity_warning"]]
        common = [rid for rid in both if rid not in conflicts]
        for cap in CAPS:
            e = {rid: main[(rid, exact)][f"status_{cap}"] for rid in common}
            a = {rid: main[(rid, alt)][f"status_{cap}"] for rid in common}
            entry = {"stratum": stratum, "exact": exact, "alternative": alt, "cap": cap,
                     "applicable_in_both": len(both), "identity_conflicts_reported_separately": conflicts,
                     "not_applicable_ids": [rid for rid in records if rid not in both]}
            if "NOT_RUN" in list(e.values()) + list(a.values()):
                entry["status"] = "incomplete: some paired queries are not run"
            else:
                entry.update(paired_counts(e, a))
                entry["status"] = "complete"
            summary["paired"].append(entry)
    summary["date_differences"] = date_groups(anomalies)
    return problems, obs, summary, manifest


def markdown(summary, problems):
    out = io.StringIO()
    w = lambda line="": out.write(line + "\n")
    w("# Retrieval audit: exported outcomes")
    w()
    w(f"Mode: **{summary['mode']}**. Workbook: `{summary['workbook']}`. Query register SHA-256 `{summary['register_sha256']}`.")
    if summary["mode"] != "final" or problems:
        w()
        w("**Not final.** Counts may include unrun queries; do not quote these figures.")
    for stratum, queries in summary["queries"].items():
        w()
        w(f"## {stratum}: main sample")
        w()
        w("| Query | Sampled | Not applicable | Unsupported | Not run | Unresolved | Valid | Page 1 | Within 5 pages | Support coverage |")
        w("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for q, s in queries.items():
            p, c = s["page1"], s["within5"]
            cov = "n/a" if p["support_coverage"] is None else f"{p['support_coverage']:.0%}"
            w(f"| {q} | {p['sampled']} | {p['sampled'] - p['applicable']} | {p['unsupported']} | {p['not_run']} | "
              f"{p['unresolved']} | {p['observed']} | {p['hits']}: {rate_text(p['hits'], p['observed'])} | "
              f"{c['hits']}: {rate_text(c['hits'], c['observed'])} | {cov} |")
        w()
        w("Found by any query (operational: an unsupported query counts as unsuccessful):")
        w()
        for cap, label in CAPS.items():
            f = summary["found_by_any"][stratum][cap]
            y, n = f["counts"].get("Y", 0), f["counts"].get("N", 0)
            w(f"- {label}: {y} of {y + n} resolved records, {rate_text(y, y + n)}; counts {f['counts']}; "
              f"first query found: {summary['first_query_found'][stratum][cap] or 'none'}")
    w()
    w("## Paired comparisons (common applicable records; alternative minus exact)")
    w()
    w("| Stratum | Pair | Cap | n | Both | Exact only | Alternative only | Neither | Difference | Excluded | Reported separately |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for p in summary["paired"]:
        if p["status"] != "complete":
            w(f"| {p['stratum']} | {p['alternative']} v {p['exact']} | {CAPS[p['cap']]} | {p['status']} | | | | | | | |")
            continue
        diff = "n/a" if p["difference"] is None else f"{p['difference']:+.0%}"
        w(f"| {p['stratum']} | {p['alternative']} v {p['exact']} | {CAPS[p['cap']]} | {p['n']} | {p['both']} | "
          f"{p['exact_only']} | {p['alternative_only']} | {p['neither']} | {diff} | {', '.join(p['excluded_ids']) or 'none'} | "
          f"{', '.join(p['identity_conflicts_reported_separately']) or 'none'} |")
    w()
    w("## Date differences (days; descriptive, no record is called late)")
    w()
    w("| Group | Records | Median | Minimum | Maximum | Negative | Excluded |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    for g in summary["date_differences"]:
        w(f"| {g['group']} | {g['records']} | {g['median']} | {g['minimum']} | {g['maximum']} | "
          f"{', '.join(g['negative_ids']) or 'none'} | {', '.join(g['excluded_ids']) or 'none'} |")
    if problems:
        w()
        w("## Problems")
        w()
        for p in problems:
            w(f"- {p}")
    return out.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workbook", type=Path, required=True)
    ap.add_argument("--final", action="store_true", help="refuse unless every main query is resolved")
    ap.add_argument("--evidence-dir", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "results")
    args = ap.parse_args(argv)
    problems, obs, summary, manifest = export(args.workbook, args.final, args.evidence_dir)
    args.out.mkdir(parents=True, exist_ok=True)
    columns = ["record_id", "role", "stratum", "k", "query", "literal_query", "applicability", "route_support",
               "outcome", "page_found", "rank", "total_results", "pages_inspected", "page_size", "ordering",
               "observed_at", "evidence", "annotations", "status_page1", "status_within5"]
    with open(args.out / "observations.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, columns, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for o in sorted(obs.values(), key=lambda o: (o["stratum"] != "Standalone", int(o["k"]), o["query"])):
            writer.writerow({**o, "evidence": "; ".join(o["evidence"])})
    summary["problems"] = problems
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (args.out / "summary.md").write_text(markdown(summary, problems), encoding="utf-8")
    if manifest:
        with open(args.out / "evidence_manifest.csv", "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, list(manifest[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(manifest)
    for p in problems:
        print("PROBLEM:", p)
    print(f"{summary['mode']} export of {len(obs)} observations written to {args.out}; {len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
