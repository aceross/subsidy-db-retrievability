"""Build the study's registers from their sources, or check the committed copies.

Sample register (data/sample/), from the restricted exports in data/raw/:
  standalone_records.csv  the 23 sampled standalone awards (20 main, 3 pilots)
  scheme_records.csv      the 12 sampled schemes (10 main, 2 pilots)
  award_texts.csv         the awards' titles and descriptions, the Q5 sources
Also data/sample/secondary_draws.csv, all 63 IDs of the secondary draw regenerated
from the seed. The secondary set itself (secondary_records.csv) was transcribed from
award pages and is maintained by hand.

Query register (data/queries/query_register.csv): one row per record-query pair,
from the sample register, q2_registry.json, q5_decisions.json, s3_queries.json,
authority_names.csv and routes.csv, with the rules in analysis_helpers.py.

    python3 scripts/build_registers.py            # check the committed files
    python3 scripts/build_registers.py --write    # rebuild them; refused after the freeze
Without data/raw/, the sample register is checked against the public frames instead
of being rebuilt.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from analysis_helpers import (is_contiguous_name_query, is_verbatim_phrase, parse_frame_date,
                              same_query, shorten_award_name, shorten_scheme_name)
from draw_sample import EXPECTED_SCHEMES, EXPECTED_STANDALONE, FRAMES, RAW, SEED, mulberry32, read_rows
from make_minimal_frames import restricted_digests

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample"
QUERIES = ROOT / "data" / "queries"
FREEZE_MANIFEST = ROOT / "freeze" / "FREEZE_MANIFEST.sha256"
AWAITING = ["68766", "68769", "39897", "52059"]  # secondary draws found Awaiting Approval
UNKNOWN_REJECT = "empty or awarded before 4 Jan 2023 (not recorded which)"

STANDALONE_COLUMNS = [
    "k", "role", "record_id", "recipient", "authority", "id_type", "id_number", "amount_gbp",
    "awarded_raw", "awarded_date", "published_raw", "published_date", "created_raw", "created_date",
    "last_modified_raw", "last_modified_date", "status", "title", "reupload_prior_id", "reupload_statement"]
SCHEME_COLUMNS = [
    "k", "role", "sc_number", "scheme_name", "authority", "status", "confirmation_raw", "confirmation_date",
    "start_raw", "start_date", "end_raw", "end_date", "budget_gbp", "published_raw", "published_date",
    "created_raw", "created_date", "last_modified_raw", "last_modified_date"]
TEXT_COLUMNS = ["k", "role", "record_id", "title", "description"]
DRAW_COLUMNS = ["draw", "award_id", "outcome", "secondary_seq"]
REGISTER_COLUMNS = [
    "record_id", "role", "stratum", "k", "query", "query_order", "literal_query", "route", "input_field",
    "applicability", "applicability_reason", "route_support", "source_field", "source_excerpt",
    "source_reference", "drafting_date", "approval_status", "identity_warning", "note"]
MISSING_DATE = {"", "NA", "Not applicable"}


def norm(text):
    return " ".join((text or "").split())


def iso(raw):
    """ISO date for a displayed date; blank only for the export's missing-value tokens."""
    raw = norm(raw)
    return "" if raw in MISSING_DATE else parse_frame_date(raw).isoformat()


def to_csv(columns, rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


def load_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def dated(prefix, raw):
    return {f"{prefix}_raw": norm(raw), f"{prefix}_date": iso(raw)}


def build_sample():
    """Sample register and award texts from the restricted exports (hashes checked first)."""
    digests = restricted_digests()
    for label in ("standalone export", "schemes export"):
        path = RAW[label][0]
        if hashlib.sha256(path.read_bytes()).hexdigest() != digests.get(str(path.relative_to(ROOT))):
            sys.exit(f"{path.relative_to(ROOT)} does not match SHA256SUMS.restricted.")
    sa = {r["Subsidy award number"].strip(): r for r in read_rows(RAW["standalone export"][0], ["Subsidy award number"])}
    sc = {r["Subsidy control number"].strip(): r for r in read_rows(RAW["schemes export"][0], ["Subsidy control number"])}
    standalone, texts, schemes = [], [], []
    for k, rid in enumerate(map(str, EXPECTED_STANDALONE), start=1):
        r, role = sa[rid], "Main" if k <= 20 else "Pilot"
        description = norm(r["Subsidy award description"])
        reupload = re.search(r"[^.]*originally published on .+? as Award Number (\d+)[^.]*\.", description)
        standalone.append({
            "k": k, "role": role, "record_id": rid, "recipient": norm(r["Recipient name"]),
            "authority": norm(r["Public authority name"]), "id_type": norm(r["ID type"]), "id_number": norm(r["ID number"]),
            "amount_gbp": norm(r["Subsidy element full amount/£"]),
            **dated("awarded", r["Awarded date"]), **dated("published", r["Published date"]),
            **dated("created", r["Created date"]), **dated("last_modified", r["Last modified date"]),
            "status": norm(r["Subsidy award status"]), "title": norm(r["Standalone award title"]),
            "reupload_prior_id": reupload.group(1) if reupload else "",
            "reupload_statement": reupload.group(0).strip() if reupload else ""})
        texts.append({"k": k, "role": role, "record_id": rid, "title": norm(r["Standalone award title"]),
                      "description": description})
    for k, scn in enumerate(EXPECTED_SCHEMES, start=1):
        r = sc[scn]
        schemes.append({
            "k": k, "role": "Main" if k <= 10 else "Pilot", "sc_number": scn,
            "scheme_name": norm(r["Subsidy scheme name"]), "authority": norm(r["Public authority"]),
            "status": norm(r["Subsidy status"]), **dated("confirmation", r["Confirmation date"]),
            **dated("start", r["Start date"]), **dated("end", r["End date"]), "budget_gbp": norm(r["Budget/£"]),
            **dated("published", r["Published date"]), **dated("created", r["Created date"]),
            **dated("last_modified", r["Last modified date"])})
    return standalone, schemes, texts


def check_sample_against_frames(standalone, schemes):
    """Public check: the committed sample register agrees with the draw and the frames."""
    problems = []
    if [r["record_id"] for r in standalone] != [str(i) for i in EXPECTED_STANDALONE]:
        problems.append("standalone records are not the drawn records in draw order")
    if [r["sc_number"] for r in schemes] != EXPECTED_SCHEMES:
        problems.append("scheme records are not the drawn records in draw order")
    frame = {r["record_id"]: r for r in read_rows(FRAMES["standalone"][0], ["record_id"])}
    for r in standalone:
        f = frame[r["record_id"]]
        if (r["awarded_raw"], r["published_raw"], r["status"]) != (f["awarded_date"], f["published_date"], f["status"]):
            problems.append(f"{r['record_id']} disagrees with the standalone frame")
    frame = {r["sc_number"]: r for r in read_rows(FRAMES["schemes"][0], ["sc_number"])}
    for r in schemes:
        f = frame[r["sc_number"]]
        if (r["confirmation_raw"], r["start_raw"], r["published_raw"], r["status"]) != (
                f["confirmation_date"], f["start_date"], f["published_date"], f["status"]):
            problems.append(f"{r['sc_number']} disagrees with the schemes frame")
    return problems


def build_secondary_draws(secondary):
    """drawSecondarySet in scripts/browser/draw_in_browser.js: 1 + floor(rnd() * 69725) from
    mulberry32(20260925), repeats skipped, until 35 awards were kept."""
    kept = [r["record_id"] for r in secondary]
    rnd, draws = mulberry32(SEED), []
    while kept[-1] not in draws and len(draws) < 400:
        i = str(1 + int(rnd() * 69725))
        if i not in draws:
            draws.append(i)
    if [i for i in draws if i in kept] != kept or len(draws) != 63 or not set(AWAITING) <= set(draws):
        sys.exit("Replaying the secondary draw does not reproduce the kept and Awaiting Approval IDs.")
    seq = {r["record_id"]: r["seq"] for r in secondary}
    return [{"draw": n, "award_id": i,
             "outcome": "kept" if i in seq else "awaiting approval" if i in AWAITING else UNKNOWN_REJECT,
             "secondary_seq": seq.get(i, "")} for n, i in enumerate(draws, start=1)]


def build_query_register(standalone, schemes, texts):
    q2 = json.loads((QUERIES / "q2_registry.json").read_text(encoding="utf-8"))
    q5 = {r["record_id"]: r for r in json.loads((QUERIES / "q5_decisions.json").read_text(encoding="utf-8"))["records"]}
    s3 = {r["record_id"]: r for r in json.loads((QUERIES / "s3_queries.json").read_text(encoding="utf-8"))["records"]}
    authorities = {(r["recorded_label"], r["query"]): r for r in load_csv(QUERIES / "authority_names.csv")}
    routes = {r["query"]: r for r in load_csv(QUERIES / "routes.csv")}
    text = {t["record_id"]: t for t in texts}
    registry = {r["record_id"]: r for r in q2["records"]}
    problems, rows = [], []

    companies = {r["record_id"] for r in standalone if r["id_type"] == "Company Registration Number"}
    listed_na = set(q2["main_non_company_records_not_applicable"] + q2["pilot_non_company_records_not_applicable"])
    if set(registry) != companies or listed_na != {r["record_id"] for r in standalone} - companies:
        problems.append("q2_registry.json does not cover exactly the company-number records")

    def row(rec, stratum, query, order, literal, applicability, reason, source_field, excerpt, reference,
            drafted, approval, warning="", note=""):
        route = routes[query]
        rows.append({"record_id": rec.get("record_id") or rec["sc_number"], "role": rec["role"], "stratum": stratum,
                     "k": rec["k"], "query": query, "query_order": order, "literal_query": literal,
                     "route": route["route"], "input_field": route["input_field"], "applicability": applicability,
                     "applicability_reason": reason, "route_support": route["support"], "source_field": source_field,
                     "source_excerpt": excerpt, "source_reference": reference, "drafting_date": drafted,
                     "approval_status": approval, "identity_warning": warning, "note": note})

    for rec in standalone:
        rid, name = rec["record_id"], rec["recipient"]
        row(rec, "Standalone", "Q1", 1, name, "Applicable", "", "Recipient name", name,
            "data/sample/standalone_records.csv", "2026-09-25", "adopted")
        if rid in registry:
            reg = registry[rid]
            if (reg["recorded_company_number"], reg["recorded_recipient"]) != (rec["id_number"], name):
                problems.append(f"{rid}: q2_registry.json does not match the recorded number or name")
            applicable = reg["proposed_applicability"].startswith("applicable")
            if applicable == same_query(name, reg["companies_house_name"]):
                problems.append(f"{rid}: Q2 applicability disagrees with the name comparison rule")
            reason = {"not_applicable_case_only": "Companies House name differs only in case",
                      "not_applicable_identical": "Companies House name is identical"}.get(reg["proposed_applicability"], "")
            row(rec, "Standalone", "Q2", 2, reg["proposed_query"], "Applicable" if applicable else "NA", reason,
                "Companies House register, by the recorded company number", reg["companies_house_name"],
                reg["source_url"], reg["checked_date"], "adopted", reg.get("identity_warning", ""), reg.get("note", ""))
        else:
            row(rec, "Standalone", "Q2", 2, "", "NA", f"No company number recorded (ID type: {rec['id_type']})",
                "ID type", rec["id_type"], "data/sample/standalone_records.csv", "2026-09-27", "adopted")
        short = shorten_award_name(name)
        row(rec, "Standalone", "Q3", 3, short, "NA" if same_query(name, short) else "Applicable",
            "The Q3 rule leaves the recorded name unchanged" if same_query(name, short) else "",
            "Recipient name, shortened by the Q3 rule", name, "scripts/analysis_helpers.py", "2026-09-25", "adopted")
        auth = authorities.get((rec["authority"], "Q4"))
        if not auth:
            problems.append(f"{rid}: no Q4 name for {rec['authority']!r}")
        else:
            note = "; ".join(x for x in (auth["basis"], f"current name: {auth['current_name']}" if auth["current_name"] else "",
                                         auth["note"]) if x)
            row(rec, "Standalone", "Q4", 4, auth["proposed_name"], "Applicable", "", "Authority's own or GOV.UK name",
                auth["source_quote"], auth["source_url"], auth["checked_date"], auth["approval_status"], note=note)
        d = q5[rid]
        field = d["source_field"]
        source = text[rid]["title" if field == "title" else "description"]
        if not is_verbatim_phrase(source, d["source_excerpt"]):
            problems.append(f"{rid}: the Q5 excerpt is not verbatim from the award {field}")
        if d["approval_status"] == "retired":
            row(rec, "Standalone", "Q5", 5, "", "NA", "Retired before the freeze", f"Award {field}", d["source_excerpt"],
                "data/sample/award_texts.csv", "2026-09-27", "retired", note=d["drafting_note"])
        elif d["proposed_applicability"] == "applicable":
            if not is_verbatim_phrase(d["source_excerpt"], d["proposed_query"]):
                problems.append(f"{rid}: the Q5 phrase is not in its excerpt")
            row(rec, "Standalone", "Q5", 5, d["proposed_query"], "Applicable", "", f"Award {field}", d["source_excerpt"],
                "data/sample/award_texts.csv", "2026-09-27", d["approval_status"], note=d["drafting_note"])
        else:
            row(rec, "Standalone", "Q5", 5, "", "NA", "Source insufficient: no activity-specific content in the title or description",
                f"Award {field}", d["source_excerpt"], "data/sample/award_texts.csv", "2026-09-27", d["approval_status"],
                note=d["drafting_note"])

    for rec in schemes:
        scn, name = rec["sc_number"], rec["scheme_name"]
        row(rec, "Schemes", "S1", 1, name, "Applicable", "", "Scheme name", name,
            "data/sample/scheme_records.csv", "2026-09-25", "adopted")
        short = shorten_scheme_name(name)
        row(rec, "Schemes", "S2", 2, short, "NA" if same_query(name, short) else "Applicable",
            "The S2 rule leaves the recorded name unchanged" if same_query(name, short) else "",
            "Scheme name, shortened by the S2 rule", name, "scripts/analysis_helpers.py", "2026-09-25", "adopted")
        s = s3[scn]
        if s["recorded_scheme_name"] != name or not is_contiguous_name_query(name, s["proposed_query"]):
            problems.append(f"{scn}: the S3 literal is not a contiguous part of the recorded name")
        row(rec, "Schemes", "S3", 3, s["proposed_query"], "Applicable", "", "Scheme name, contiguous part", name,
            "data/queries/s3_queries.json", "2026-09-27", "adopted", note=s["rationale"])
        auth = authorities.get((rec["authority"], "S4"))
        if not auth:
            problems.append(f"{scn}: no S4 label for {rec['authority']!r}")
        else:
            note = "; ".join(x for x in (auth["basis"], auth["note"]) if x)
            row(rec, "Schemes", "S4", 4, auth["proposed_name"], "Applicable", "", "Authority's own or GOV.UK name",
                auth["source_quote"], auth["source_url"], auth["checked_date"], auth["approval_status"], note=note)
    return rows, problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true", help="rebuild the files instead of checking them")
    args = ap.parse_args(argv)
    if args.write and FREEZE_MANIFEST.exists():
        sys.exit(f"{FREEZE_MANIFEST.relative_to(ROOT)} exists: the registers are frozen inputs.")

    outputs, problems = {}, []
    raw_present = all(RAW[k][0].exists() for k in ("standalone export", "schemes export"))
    if raw_present:
        standalone, schemes, texts = build_sample()
        outputs[SAMPLE / "standalone_records.csv"] = to_csv(STANDALONE_COLUMNS, standalone)
        outputs[SAMPLE / "scheme_records.csv"] = to_csv(SCHEME_COLUMNS, schemes)
        outputs[SAMPLE / "award_texts.csv"] = to_csv(TEXT_COLUMNS, texts)
    else:
        standalone, schemes = load_csv(SAMPLE / "standalone_records.csv"), load_csv(SAMPLE / "scheme_records.csv")
        texts = load_csv(SAMPLE / "award_texts.csv")
        problems += check_sample_against_frames(standalone, schemes)
        print("data/raw/ not present: sample register checked against the public frames, not rebuilt")
    outputs[SAMPLE / "secondary_draws.csv"] = to_csv(DRAW_COLUMNS, build_secondary_draws(load_csv(SAMPLE / "secondary_records.csv")))
    register, register_problems = build_query_register(standalone, schemes, texts)
    problems += register_problems
    outputs[QUERIES / "query_register.csv"] = to_csv(REGISTER_COLUMNS, register)

    for problem in problems:
        print("PROBLEM:", problem)
    for path, data in outputs.items():
        rel = path.relative_to(ROOT)
        if args.write:
            path.write_bytes(data)
            print(f"wrote {rel}")
        else:
            same = path.exists() and path.read_bytes() == data
            problems += [] if same else [f"{rel} differs from a fresh build"]
            print(f"{rel}: {'matches a fresh build' if same else 'DIFFERS from a fresh build'}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
