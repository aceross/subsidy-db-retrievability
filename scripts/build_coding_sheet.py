"""Build the blank coding sheet for the subsidy database retrievability study.

The sheet is generated from the registers: record data from data/sample/ and queries
from data/queries/query_register.csv. Observations are kept in long form, one row
per record-query pair, with applicability, route support and the observed outcome
held apart. Formulas derive statuses, completion and summaries the same way as
scripts/analysis_helpers.py; final figures come from scripts/export_outcomes.py.

The output path must be given. The builder refuses paths that look frozen or are
listed in the freeze manifest, will not overwrite an existing sheet without --force,
and even with --force only overwrites a sheet in which nothing has been recorded.

    python3 scripts/build_coding_sheet.py --out coding/subsidy_retrievability_coding_sheet.xlsx
"""
import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample"
QUERIES = ROOT / "data" / "queries"
FREEZE_MANIFEST = ROOT / "freeze" / "FREEZE_MANIFEST.sha256"
SITE = "https://searchforuksubsidies.beis.gov.uk"
PROTOCOL = "protocol.md in the repository"
Z95 = 1.959963984540054

ARIAL = "Arial"
F_BASE = Font(name=ARIAL, size=10)
F_BOLD = Font(name=ARIAL, size=10, bold=True)
F_TITLE = Font(name=ARIAL, size=13, bold=True)
F_DRAFT = Font(name=ARIAL, size=10, color="0000FF")
F_EX = Font(name=ARIAL, size=10, italic=True, color="7F7F7F")
F_HEAD = Font(name=ARIAL, size=10, bold=True, color="FFFFFF")
F_NOTE = Font(name=ARIAL, size=9, italic=True)
FILL_HEAD = PatternFill("solid", fgColor="1F3864")
FILL_REC = PatternFill("solid", fgColor="F2F2F2")
FILL_IN = PatternFill("solid", fgColor="FFFF00")
FILL_EX = PatternFill("solid", fgColor="EDEDED")
FILL_OFF = PatternFill("solid", fgColor="D9D9D9")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
DATE_FMT = "dd mmm yyyy"

OUTCOME_LIST = '"Found p1,Found p2-5,Not found in cap,Technical error,Ambiguous target"'
FINDING_LIST = '"Visible control,Observed,Public export,Documented,Not observed,Not tested"'
OBS = "Observations"
QUERY_SETS = {"Standalone": ["Q1", "Q2", "Q3", "Q4", "Q5"], "Schemes": ["S1", "S2", "S3", "S4"]}
HEADER_ROW = 4

# Observations columns
OBS_COLS = ["Record ID", "k", "Query", "Query text", "Role", "Stratum", "Order", "Route", "Input field",
            "Applicability", "Applicability reason", "Route support", "Approval", "Identity warning",
            "Outcome", "Page found", "Global rank", "Total results", "Pages inspected", "Page size",
            "Ordering", "Observed at (date, time, timezone)", "Evidence reference(s)",
            "Annotations (optional, non-exclusive)", "Status, page 1", "Status, within 5 pages", "Row check", "Key"]
OC = {name: L(i) for i, name in enumerate(OBS_COLS, start=1)}
INPUT_FIRST, INPUT_LAST = 15, 24  # Outcome .. Annotations


def load_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def nested_if(branches, default):
    """=IF(c1,v1,IF(c2,v2,...,default)) without hand-counted brackets."""
    expr = default
    for cond, value in reversed(branches):
        expr = f"IF({cond},{value},{expr})"
    return "=" + expr


def iso_date(value):
    return date.fromisoformat(value) if value else None


def head(ws, row, labels, first_col=1):
    for i, label in enumerate(labels, start=first_col):
        c = ws.cell(row=row, column=i, value=label)
        c.font, c.fill, c.border, c.alignment = F_HEAD, FILL_HEAD, BOX, WRAP
    ws.row_dimensions[row].height = 42


def put(ws, row, col, value, font=F_BASE, fill=None, fmt=None, wrap=True):
    c = ws.cell(row=row, column=col, value=value)
    c.font, c.border = font, BOX
    if wrap:
        c.alignment = WRAP
    if fill:
        c.fill = fill
    if fmt:
        c.number_format = fmt
    return c


def widths(ws, spec):
    for col, w in spec.items():
        ws.column_dimensions[col].width = w


def title(ws, text, note):
    ws["A1"], ws["A2"] = text, note
    ws["A1"].font, ws["A2"].font = F_TITLE, F_BASE


def status_formula(r, within):
    o = f"{OC['Outcome']}{r}"
    found = f'OR({o}="Found p1",{o}="Found p2-5")' if within else f'{o}="Found p1"'
    miss = f'{o}="Not found in cap"' if within else f'OR({o}="Found p2-5",{o}="Not found in cap")'
    j, l = f"{OC['Applicability']}{r}", f"{OC['Route support']}{r}"
    return nested_if([
        (f'{j}="NA"', f'IF({o}="","NA","CHECK")'),
        (f'{l}<>"Supported"', f'IF({o}="",IF({l}="Unsupported","UNSUPPORTED","NOT_RUN"),"CHECK")'),
        (f'{o}=""', '"NOT_RUN"'), (found, '"Y"'), (miss, '"N"'),
        (f'{o}="Technical error"', '"ERROR"'), (f'{o}="Ambiguous target"', '"AMBIGUOUS"'),
    ], '"CHECK"')


def row_check_formula(r):
    c = {k: f"{v}{r}" for k, v in OC.items()}
    y, o, p, q, rr, s, t = (c["Status, page 1"], c["Outcome"], c["Page found"], c["Global rank"],
                            c["Total results"], c["Pages inspected"], c["Page size"])
    return nested_if([
        (f'OR({y}="NA",{y}="UNSUPPORTED",{y}="NOT_RUN")', '""'),
        (f'{y}="CHECK"', '"Outcome conflicts with applicability or support"'),
        (f'OR({c["Observed at (date, time, timezone)"]}="",{c["Evidence reference(s)"]}="")', '"Add time and evidence"'),
        (f'OR({o}="Technical error",{o}="Ambiguous target")', '"OK"'),
        (f'OR({t}="",{c["Ordering"]}="")', '"Add page size and ordering"'),
        (f'AND({o}="Found p1",{p}<>1)', '"Page must be 1"'),
        (f'AND({o}="Found p2-5",OR({p}="",{p}<2,{p}>5))', '"Page must be 2 to 5"'),
        (f'AND(LEFT({o},5)="Found",{q}="")', '"Add the global rank"'),
        (f'AND({o}="Not found in cap",OR({s}="",{s}<1,{s}>5))', '"Add pages inspected (1 to 5)"'),
        (f'AND({o}="Not found in cap",{s}<5,OR({rr}="",{rr}>{s}*{t}))', '"Under 5 pages: results must have ended"'),
    ], '"OK"')


def any_formula(cells):
    def n(value):
        return "+".join(f'({c}="{value}")' for c in cells)
    return nested_if([
        (f"{n('CHECK')}+{n('MISSING')}>0", '"CHECK"'), (f"{n('NOT_RUN')}>0", '"INCOMPLETE"'),
        (f"{n('Y')}>0", '"Y"'), (f"{n('ERROR')}+{n('AMBIGUOUS')}>0", '"UNRESOLVED"'),
        (f"{n('N')}+{n('UNSUPPORTED')}>0", '"N"')], '"NA"')


def first_formula(found_cell, cells, queries):
    return nested_if([(f'{found_cell}<>"Y"', '""')] + [(f'{c}="Y"', f'"{q}"') for c, q in zip(cells, queries)], '""')


def wilson(rate, n, sign):
    z = "$B$3"
    bound = f"({rate}+{z}^2/(2*{n}){sign}{z}*SQRT({rate}*(1-{rate})/{n}+{z}^2/(4*{n}^2)))/(1+{z}^2/{n})"
    return f'=IF({n}>0,{"MAX(0," if sign == "-" else "MIN(1,"}{bound}),"")'


def build():
    standalone = load_csv(SAMPLE / "standalone_records.csv")
    schemes = load_csv(SAMPLE / "scheme_records.csv")
    secondary = load_csv(SAMPLE / "secondary_records.csv")
    draws = load_csv(SAMPLE / "secondary_draws.csv")
    register = load_csv(QUERIES / "query_register.csv")
    q5 = json.loads((QUERIES / "q5_decisions.json").read_text(encoding="utf-8"))["records"]
    wb = Workbook()

    # ---------------- Read me ----------------
    ws = wb.active
    ws.title = "Read me"
    lines = [
        ("Subsidy database retrievability: coding sheet", None, F_TITLE),
        ("Built from the registers in data/sample/ and data/queries/. The protocol governs every rule used here.", None, F_BASE),
        ("Protocol", PROTOCOL, F_BASE),
        ("Service used", SITE, F_BASE),
        ("", None, F_BASE),
        ("How to use this sheet", None, F_BOLD),
        ("1. The queries come from data/queries/query_register.csv. Do not edit them here: change the register and rebuild the sheet while it is blank.", None, F_BASE),
        ("2. Route preflight: with pilot records only, complete docs/route_specification.md, set route support in data/queries/routes.csv and rebuild.", None, F_BASE),
        ("3. Run the pilots (Role = Pilot) on the Observations tab. Amend rules only before the freeze; if you do, build a new sheet at a new path for the main run.", None, F_BASE),
        ("4. Freeze as set out under Freezing the protocol in the README, then run the main records in draw order (k), queries in their stated order.", None, F_BASE),
        ("5. For each query choose an Outcome and fill the other yellow cells. Leave Outcome blank until the query is run. Row check must read OK.", None, F_BASE),
        ("6. Record anomalies (D1 to D7) on the Anomalies tab with evidence and certainty, whatever the search outcome.", None, F_BASE),
        ("7. The Summary tab counts Role = Main only. Final figures come from scripts/export_outcomes.py, which refuses a final summary while any main query is unrun.", None, F_BASE),
        ("", None, F_BASE),
        ("Colour key", None, F_BOLD),
        ("Grey fill", "From the registers or the database record. Do not edit.", F_BASE),
        ("Blue text", "Query still a draft in the register: approve or retire it before the freeze.", F_BASE),
        ("Yellow fill", "You fill this in.", F_BASE),
        ("Darker grey fill", "Not to be filled: the query is not applicable, or not supported by the route.", F_BASE),
        ("Italic grey row", "Worked example showing the expected format. Not data; excluded from every count.", F_BASE),
        ("", None, F_BASE),
        ("Record IDs are linkable to public records even without names. One recipient in the secondary set is a family farm partnership; its name is withheld and must not appear in the post.", None, F_BASE),
    ]
    for i, (a, b, font) in enumerate(lines, start=1):
        put(ws, i, 1, a, font=font).border = Border()
        if b:
            c = put(ws, i, 2, b)
            c.border = Border()
            if b.startswith("http"):
                c.hyperlink = b
                c.font = Font(name=ARIAL, size=10, color="0563C1", underline="single")
    ws["A16"].fill, ws["A17"].font, ws["A18"].fill, ws["A19"].fill = FILL_REC, F_DRAFT, FILL_IN, FILL_OFF
    ws["A20"].font, ws["A20"].fill = F_EX, FILL_EX
    widths(ws, {"A": 100, "B": 90})

    # ---------------- Observations ----------------
    wo = wb.create_sheet(OBS)
    title(wo, "Observations: one row per record and query (Task A)",
          "Standalone awards go through /awards (\"Keyword or SC number\" and \"Public Authority\"); schemes through /schemes. Rows 5-7 are worked examples.")
    head(wo, HEADER_ROW, OBS_COLS)
    examples = [
        {"record_id": "99999", "k": "ex", "query": "Q1", "literal_query": "Example Widgets Ltd", "role": "Example",
         "stratum": "Standalone", "query_order": "1", "route": "Search for subsidy awards (/awards)", "input_field": "Keyword or SC number (#keyword-input)",
         "applicability": "Applicable", "applicability_reason": "", "route_support": "Supported", "approval_status": "approved",
         "identity_warning": "", "inputs": ["Found p1", 1, 3, 14, 1, 10, "Published date, newest first",
                                            "2026-10-01 10:02 UTC", "run01_99999_Q1_p01.pdf", ""]},
        {"record_id": "99999", "k": "ex", "query": "Q2", "literal_query": "EXAMPLE WIDGETS LIMITED", "role": "Example",
         "stratum": "Standalone", "query_order": "2", "route": "Search for subsidy awards (/awards)", "input_field": "Keyword or SC number (#keyword-input)",
         "applicability": "Applicable", "applicability_reason": "", "route_support": "Supported", "approval_status": "approved",
         "identity_warning": "", "inputs": ["Not found in cap", None, None, 212, 5, 10, "Published date, newest first",
                                            "2026-10-01 10:05 UTC",
                                            "; ".join(f"run01_99999_Q2_p0{p}.pdf" for p in range(1, 6)), "F1"]},
        {"record_id": "99999", "k": "ex", "query": "Q5", "literal_query": "widget factory", "role": "Example",
         "stratum": "Standalone", "query_order": "5", "route": "Search for subsidy awards (/awards)",
         "input_field": "a free-text field that searches award titles or descriptions", "applicability": "Applicable",
         "applicability_reason": "", "route_support": "Unsupported", "approval_status": "approved", "identity_warning": "",
         "inputs": [None] * 10},
    ]
    first_example = HEADER_ROW + 1
    first_data = first_example + len(examples)
    for i, rec in enumerate(examples + register):
        r = first_example + i
        example = rec["role"] == "Example"
        values = [rec["record_id"], rec["k"] if example else int(rec["k"]), rec["query"], rec["literal_query"],
                  rec["role"], rec["stratum"], int(rec["query_order"]), rec["route"], rec["input_field"],
                  rec["applicability"], rec["applicability_reason"], rec["route_support"], rec["approval_status"],
                  rec["identity_warning"]]
        for col, v in enumerate(values, start=1):
            c = put(wo, r, col, v, fill=FILL_REC)
            if col == 1:
                c.number_format = "@"
        if rec["approval_status"] == "draft":
            wo.cell(row=r, column=4).font = F_DRAFT
        off = rec["applicability"] == "NA" or rec["route_support"] == "Unsupported"
        for col in range(INPUT_FIRST, INPUT_LAST + 1):
            value = rec["inputs"][col - INPUT_FIRST] if example else None
            put(wo, r, col, value, fill=FILL_OFF if off else FILL_IN)
        put(wo, r, 25, status_formula(r, within=False))
        put(wo, r, 26, status_formula(r, within=True))
        put(wo, r, 27, row_check_formula(r))
        put(wo, r, 28, f'={OC["Record ID"]}{r}&"|"&{OC["Query"]}{r}', font=F_NOTE)
        if example:
            for col in range(1, len(OBS_COLS) + 1):
                wo.cell(row=r, column=col).font = F_EX
                if col < 25:
                    wo.cell(row=r, column=col).fill = FILL_EX
    last_obs = first_example + len(examples) + len(register) - 1
    rng = lambda col: f"{OC[col]}{first_data}:{OC[col]}{last_obs}"
    dvs = [DataValidation(type="list", formula1=OUTCOME_LIST, allow_blank=True),
           DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True),
           DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0", allow_blank=True)]
    dvs[0].add(rng("Outcome"))
    dvs[1].add(rng("Page found"))
    dvs[1].add(rng("Pages inspected"))
    for col in ("Global rank", "Total results", "Page size"):
        dvs[2].add(rng(col))
    for dv in dvs:
        wo.add_data_validation(dv)
    widths(wo, {"A": 10, "B": 5, "C": 6, "D": 34, "E": 8, "F": 11, "G": 6, "H": 18, "I": 22, "J": 11, "K": 26,
                "L": 13, "M": 10, "N": 30, "O": 16, "P": 7, "Q": 7, "R": 8, "S": 8, "T": 7, "U": 18, "V": 18,
                "W": 30, "X": 22, "Y": 13, "Z": 13, "AA": 30, "AB": 12})
    wo.freeze_panes = f"E{first_example}"

    # ---------------- Record sheets ----------------
    def record_sheet(name, heading, note, fixed, rows, queries, lag_label):
        ws = wb.create_sheet(name)
        title(ws, heading, note)
        status_cols = [f"{q} {cap}" for q in queries for cap in ("p1", "≤5pp")]
        tail = ["Found by any query, page 1", "Found by any query, within 5 pages",
                "First query found, page 1 (order-dependent)", "First query found, within 5 pages",
                "Anomalies recorded", lag_label, "Notes"]
        labels = [label for label, _, _ in fixed] + status_cols + tail
        head(ws, HEADER_ROW, labels)
        n_fixed = len(fixed)
        idc = L(3)
        for i, rec in enumerate(rows):
            r = HEADER_ROW + 1 + i
            for col, (_, key, kind) in enumerate(fixed, start=1):
                if kind == "formula":
                    put(ws, r, col, key.format(r=r), fmt="0")
                    continue
                value = key(rec) if callable(key) else rec[key]
                if kind == "date":
                    put(ws, r, col, iso_date(value), fill=FILL_REC, fmt=DATE_FMT)
                elif kind == "int":
                    put(ws, r, col, int(value), fill=FILL_REC)
                else:
                    c = put(ws, r, col, value, fill=FILL_REC)
                    if kind == "id":
                        c.number_format = "@"
            p1_cells, cap_cells = [], []
            for j, q in enumerate(queries):
                for k, cap in enumerate(("Status, page 1", "Status, within 5 pages")):
                    col = n_fixed + 1 + 2 * j + k
                    put(ws, r, col, f'=IFERROR(INDEX({OBS}!${OC[cap]}:${OC[cap]},MATCH(${idc}{r}&"|{q}",{OBS}!${OC["Key"]}:${OC["Key"]},0)),"MISSING")')
                    (p1_cells if k == 0 else cap_cells).append(f"{L(col)}{r}")
            c0 = n_fixed + 2 * len(queries) + 1
            put(ws, r, c0, any_formula(p1_cells))
            put(ws, r, c0 + 1, any_formula(cap_cells))
            put(ws, r, c0 + 2, first_formula(f"{L(c0)}{r}", p1_cells, queries))
            put(ws, r, c0 + 3, first_formula(f"{L(c0 + 1)}{r}", cap_cells, queries))
            put(ws, r, c0 + 4, f"=COUNTIF(Anomalies!$A:$A,${idc}{r})")
            lag = [label for label, _, _ in fixed].index(lag_label.replace(" for the summary", "")) + 1
            put(ws, r, c0 + 5, f'=IF($A{r}="Main",{L(lag)}{r},"")', fmt="0")
            put(ws, r, c0 + 6, None, fill=FILL_IN)
        ws.freeze_panes = f"E{HEADER_ROW + 1}"
        return ws, n_fixed, c0

    lag_sa = "Published minus awarded (days)"
    ws, n_fixed, c0 = record_sheet(
        "Standalone", "Standalone awards: records", "Main sample k1 to k20; pilots k21 to k23. Statuses come from the Observations tab.",
        [("Role", "role", "text"), ("k", "k", "int"), ("Record ID", "record_id", "id"),
         ("Recipient (as recorded)", "recipient", "text"), ("Authority (as recorded)", "authority", "text"),
         ("ID type", "id_type", "text"), ("ID number", "id_number", "text"),
         ("Amount (£)", lambda r: "£" + r["amount_gbp"] if r["amount_gbp"] else "", "text"),
         ("Date awarded", "awarded_date", "date"), ("Date published", "published_date", "date"),
         ("Date created", "created_date", "date"), ("Last modified", "last_modified_date", "date"),
         (lag_sa, "=IF(AND(ISNUMBER(I{r}),ISNUMBER(J{r})),J{r}-I{r},\"\")", "formula"),
         ("Title", lambda r: r["title"] or "(title blank)", "text"),
         ("Reported re-upload (prior ID: statement)",
          lambda r: f"{r['reupload_prior_id']}: {r['reupload_statement']}" if r["reupload_prior_id"] else "", "text")],
        standalone, QUERY_SETS["Standalone"], lag_sa + " for the summary")
    sens = c0 + 7
    put(ws, HEADER_ROW, sens, "Lag for the sensitivity row (main, no D6 flag, no re-upload)", font=F_HEAD, fill=FILL_HEAD)
    for i in range(len(standalone)):
        r = HEADER_ROW + 1 + i
        put(ws, r, sens, f'=IF(AND($A{r}="Main",COUNTIFS(Anomalies!$A:$A,$C{r},Anomalies!$D:$D,"D6")=0,$O{r}=""),M{r},"")', fmt="0")
    widths(ws, {"A": 7, "B": 4, "C": 9, "D": 28, "E": 26, "F": 15, "G": 11, "H": 12, "I": 11, "J": 11, "K": 11,
                "L": 11, "M": 10, "N": 30, "O": 30, **{L(c): 8 for c in range(n_fixed + 1, c0)},
                L(c0): 12, L(c0 + 1): 12, L(c0 + 2): 10, L(c0 + 3): 10, L(c0 + 4): 9, L(c0 + 5): 10,
                L(c0 + 6): 30, L(sens): 12})
    STAND = {"found_p1": L(c0), "found_cap": L(c0 + 1), "lag": L(c0 + 5), "sens": L(sens), "notes": L(c0 + 6)}

    lag_sc = "Published minus confirmed (days)"
    ws, n_fixed, c0 = record_sheet(
        "Schemes", "Schemes: records", "Main sample k1 to k10; pilots k11 and k12. Statuses come from the Observations tab.",
        [("Role", "role", "text"), ("k", "k", "int"), ("SC number", "sc_number", "id"),
         ("Scheme name (as recorded)", "scheme_name", "text"), ("Authority (as recorded)", "authority", "text"),
         ("Status", "status", "text"), ("Confirmation date", "confirmation_date", "date"),
         ("Start date", "start_date", "date"), ("End date", "end_date", "date"),
         ("Budget (£)", lambda r: "£" + r["budget_gbp"] if r["budget_gbp"] else "", "text"),
         ("Date published", "published_date", "date"), ("Date created", "created_date", "date"),
         ("Last modified", "last_modified_date", "date"),
         (lag_sc, "=IF(AND(ISNUMBER(G{r}),ISNUMBER(K{r})),K{r}-G{r},\"\")", "formula")],
        schemes, QUERY_SETS["Schemes"], lag_sc + " for the summary")
    widths(ws, {"A": 7, "B": 4, "C": 9, "D": 34, "E": 26, "F": 8, "G": 11, "H": 11, "I": 11, "J": 13, "K": 11,
                "L": 11, "M": 11, "N": 11, **{L(c): 8 for c in range(n_fixed + 1, c0)},
                L(c0): 12, L(c0 + 1): 12, L(c0 + 2): 10, L(c0 + 3): 10, L(c0 + 4): 9, L(c0 + 5): 10, L(c0 + 6): 30})
    SCH = {"found_p1": L(c0), "found_cap": L(c0 + 1), "lag": L(c0 + 5), "notes": L(c0 + 6)}

    # ---------------- Anomalies ----------------
    wa = wb.create_sheet("Anomalies")
    title(wa, "Record anomalies (D1 to D7)",
          "Descriptive flags, not legal defects. Record evidence and certainty for each; add rows as needed. Seeded rows come from the registers.")
    head(wa, HEADER_ROW, ["Record ID", "Stratum", "Role", "Code", "Flag", "Evidence", "Certainty", "Noted on", "Notes"])
    seeds = [(r["record_id"], "Standalone", r["role"], "D6",
              f"Awarded {r['awarded_raw']}; published {r['published_raw']} (export of 25 Sep 2026)",
              "Recorded values; explanation unverified")
             for r in standalone if r["awarded_date"] > r["published_date"]]
    seeds += [(d["record_id"], "Standalone", d["role"], "D7",
               "Title and description give only fund or legal-basis text (data/sample/award_texts.csv)",
               "Probable; confirm when approving Q5") for d in q5 if d.get("record_anomaly") == "D7"]
    blank_rows = 25
    for i in range(len(seeds) + blank_rows):
        r = HEADER_ROW + 1 + i
        seed = seeds[i] if i < len(seeds) else (None,) * 6
        for col, v in zip((1, 2, 3, 4, 6, 7), seed):
            c = put(wa, r, col, v, fill=FILL_REC if i < len(seeds) else FILL_IN)
            if col == 1:
                c.number_format = "@"
        put(wa, r, 5, f'=IF(D{r}="","",IFERROR(VLOOKUP(D{r},Codes!$A:$C,3,FALSE),"Unknown code"))')
        put(wa, r, 8, date(2026, 9, 27) if i < len(seeds) else None, fill=FILL_REC if i < len(seeds) else FILL_IN, fmt=DATE_FMT)
        put(wa, r, 9, None, fill=FILL_IN)
    last_anom = HEADER_ROW + len(seeds) + blank_rows
    dv = DataValidation(type="list", formula1='"D1,D2,D3,D4,D5,D6,D7"', allow_blank=True)
    dv.add(f"D{HEADER_ROW + 1}:D{last_anom}")
    dv2 = DataValidation(type="list", formula1='"Recorded values,Probable,Unverified"', allow_blank=True)
    dv2.add(f"G{HEADER_ROW + 1}:G{last_anom}")
    wa.add_data_validation(dv)
    wa.add_data_validation(dv2)
    widths(wa, {"A": 10, "B": 11, "C": 7, "D": 6, "E": 40, "F": 50, "G": 22, "H": 12, "I": 30})

    # ---------------- Task B audit ----------------
    wt = wb.create_sheet("Task B audit")
    title(wt, "Task B: monitoring facilities and date interpretability",
          "Grey: reconnaissance, 25 Sep 2026 (\"seen\" = observed then). Yellow: the final run's finding, with evidence, per interface.")
    interfaces = ["Standalone awards", "Schemes", "Awards under schemes", "MFA/SPEIA (new search)"]
    labels = ["Feature"]
    for name in interfaces:
        labels += [f"{name}: reconnaissance", f"{name}: final run", f"{name}: evidence"]
    head(wt, HEADER_ROW, labels + ["Checked on", "Notes"])
    audit = [
        ("Publication date in list view", "No, award date only (seen)", "Yes (seen)", None, "Yes (seen)"),
        ("Publication date on the record", "Yes (seen)", "Yes, with confirmation date (seen)", "Yes (seen)", "Yes (seen)"),
        ("Sort by publication date", "No control; newest entry first, unlabelled (seen)", "No control; newest first (seen)", None, "Yes (seen)"),
        ("Default ordering (observed)", None, None, None, None),
        ("Filter by publication date", "No (seen)", "No; start and end dates only (seen)", None, "No; confirmation date only (seen)"),
        ("Filter by sector or region", "Sector only (seen)", "Neither (seen)", None, "Neither (seen)"),
        ("Name or keyword search", None, "Scheme-name box (seen)", None, "Keyword box (seen)"),
        ("Alerts, feed or documented API", "None seen", "None seen", None, "None seen"),
        ("Export", "CSV works: 2,464 rows, 30 fields including published and created dates (25 Sep)",
         "CSV works: 1,559 rows, 21 fields including confirmation, published and created dates (25 Sep)", None, "Excel/CSV buttons (seen)"),
        ("Records shown with status other than Published", "4 \"Awaiting Approval\" in the list (seen)", None, None, None),
        ("Documentation of search behaviour", None, None, None, None),
    ]
    dv = DataValidation(type="list", formula1=FINDING_LIST, allow_blank=True)
    for i, row in enumerate(audit):
        r = HEADER_ROW + 1 + i
        put(wt, r, 1, row[0], font=F_BOLD)
        for j, recon in enumerate(row[1:]):
            col = 2 + 3 * j
            put(wt, r, col, recon, fill=FILL_REC)
            put(wt, r, col + 1, None, fill=FILL_IN)
            put(wt, r, col + 2, None, fill=FILL_IN)
            dv.add(f"{L(col + 1)}{r}")
        put(wt, r, 14, None, fill=FILL_IN, fmt=DATE_FMT)
        put(wt, r, 15, None, fill=FILL_IN)
    wt.add_data_validation(dv)
    r = HEADER_ROW + len(audit) + 2
    put(wt, r, 1, "Export demonstration (one per main stratum): a researcher's workaround, not a measure of user burden.", font=F_BOLD).border = Border()
    demo_head = r + 1
    head(wt, demo_head, ["Stratum", "Download control used (label)", "File name", "Publication-date column",
                         "Dates parsed (Y/N)", "Sorted by publication date (Y/N)", "Manual steps",
                         "Elapsed time (minutes)", "Evidence", "Notes"])
    for i, name in enumerate(["Standalone awards", "Schemes"]):
        put(wt, demo_head + 1 + i, 1, name, font=F_BOLD)
        for col in range(2, 11):
            put(wt, demo_head + 1 + i, col, None, fill=FILL_IN)
    widths(wt, {"A": 30, **{L(c): 20 for c in range(2, 14)}, "N": 12, "O": 30})

    # ---------------- Secondary awards ----------------
    ws2 = wb.create_sheet("Secondary awards")
    title(ws2, "Secondary set: 35 awards drawn from the award ID space (publication lag only)",
          "Not used for retrieval rates. Transcribed from award pages on 25 Sep 2026. Tax measures have a 12-month upload allowance; others generally 3 months from confirmation, which these records do not show.")
    head(ws2, HEADER_ROW, ["Seq", "Record ID", "Standalone", "SC number", "Scheme", "Authority", "Recipient", "ID type",
                           "ID number", "Amount (£)", "Form", "Tax measure", "Date awarded", "Date published",
                           "Date created", "Published minus awarded (days)", "Created differs from published",
                           "Lag, tax only", "Lag, non-tax only"])
    for i, rec in enumerate(secondary):
        r = HEADER_ROW + 1 + i
        values = [int(rec["seq"]), rec["record_id"], rec["standalone"], rec["sc_number"], rec["scheme"], rec["authority"],
                  rec["recipient"], rec["id_type"], rec["id_number"], "£" + rec["amount_gbp"] if rec["amount_gbp"] else "",
                  rec["form"]]
        for col, v in enumerate(values, start=1):
            c = put(ws2, r, col, v, fill=FILL_REC)
            if col == 2:
                c.number_format = "@"
        put(ws2, r, 12, f'=IF(ISNUMBER(SEARCH("Tax",K{r})),"Y","N")')
        for col, key in zip((13, 14, 15), ("awarded_date", "published_date", "created_date")):
            put(ws2, r, col, iso_date(rec[key]), fill=FILL_REC, fmt=DATE_FMT)
        put(ws2, r, 16, f"=N{r}-M{r}", fmt="0")
        put(ws2, r, 17, f'=IF(O{r}<>N{r},"Y","N")')
        put(ws2, r, 18, f'=IF(L{r}="Y",P{r},"")', fmt="0")
        put(ws2, r, 19, f'=IF(L{r}="N",P{r},"")', fmt="0")
    widths(ws2, {"A": 5, "B": 9, "C": 9, "D": 9, "E": 32, "F": 24, "G": 30, "H": 16, "I": 11, "J": 12, "K": 24,
                 "L": 8, "M": 12, "N": 12, "O": 12, "P": 11, "Q": 11, "R": 9, "S": 9})
    ws2.freeze_panes = f"E{HEADER_ROW + 1}"

    # ---------------- Secondary draws ----------------
    wd = wb.create_sheet("Secondary draws")
    title(wd, "Secondary draw: all 63 IDs in draw order",
          "Regenerated from the seed (1 + floor(rnd() x 69,725), repeats skipped) and checked against the kept and Awaiting Approval IDs. Which of the other 24 were empty and which pre-dated 4 Jan 2023 was not recorded.")
    head(wd, HEADER_ROW, ["Draw", "Award ID", "Outcome", "Secondary seq"])
    for i, d in enumerate(draws):
        r = HEADER_ROW + 1 + i
        for col, v in enumerate([int(d["draw"]), d["award_id"], d["outcome"], int(d["secondary_seq"]) if d["secondary_seq"] else None], start=1):
            c = put(wd, r, col, v, fill=FILL_REC)
            if col == 2:
                c.number_format = "@"
    widths(wd, {"A": 6, "B": 9, "C": 52, "D": 12})

    # ---------------- Summary ----------------
    wsum = wb.create_sheet("Summary")
    title(wsum, "Summary (Role = Main only)",
          "Working view while coding. Final figures, paired comparisons and exact exclusions come from scripts/export_outcomes.py.")
    wsum["A3"], wsum["B3"] = "z", Z95
    wsum["A3"].font, wsum["B3"].font = F_BOLD, Font(name=ARIAL, size=10, color="0000FF")
    wsum["C3"] = "Standard normal quantile for a 95% Wilson interval."
    head(wsum, 5, ["Stratum", "Query", "Sampled", "Not applicable", "Applicable", "Unsupported", "Not run", "Technical error",
                   "Ambiguous target", "Check", "Valid responses (Y or N)", "Page-1 hits", "Page-1 rate", "Wilson low",
                   "Wilson high", "Hits within 5 pages", "Within-5 rate", "Wilson low", "Wilson high", "Support coverage", "Status"])
    r = 6
    for stratum, queries in QUERY_SETS.items():
        for q in queries:
            base = f'{OBS}!$E:$E,"Main",{OBS}!$F:$F,"{stratum}",{OBS}!$C:$C,"{q}"'
            p1, cap = f"{OBS}!${OC['Status, page 1']}:${OC['Status, page 1']}", f"{OBS}!${OC['Status, within 5 pages']}:${OC['Status, within 5 pages']}"
            count = lambda col, v: f'COUNTIFS({base},{col},"{v}")'
            cells = [stratum, q, f"=COUNTIFS({base})", f"={count(p1, 'NA')}", f"=C{r}-D{r}", f"={count(p1, 'UNSUPPORTED')}",
                     f"={count(p1, 'NOT_RUN')}", f"={count(p1, 'ERROR')}", f"={count(p1, 'AMBIGUOUS')}", f"={count(p1, 'CHECK')}",
                     f"={count(p1, 'Y')}+{count(p1, 'N')}", f"={count(p1, 'Y')}", f'=IF(K{r}>0,L{r}/K{r},"")',
                     wilson(f"M{r}", f"K{r}", "-"), wilson(f"M{r}", f"K{r}", "+"), f"={count(cap, 'Y')}",
                     f'=IF(K{r}>0,P{r}/K{r},"")', wilson(f"Q{r}", f"K{r}", "-"), wilson(f"Q{r}", f"K{r}", "+"),
                     f'=IF(AND(E{r}>0,G{r}=0),(K{r}+H{r}+I{r})/E{r},"")',
                     f'=IF(J{r}>0,"Check rows",IF(G{r}>0,"Incomplete: "&G{r}&" not run","Complete"))']
            for col, v in enumerate(cells, start=1):
                put(wsum, r, col, v, fmt="0.0%" if col in (13, 14, 15, 17, 18, 19, 20) else None)
            r += 1
    r += 1
    put(wsum, r, 1, "Found by any query: operational measure (an unsupported query counts as unsuccessful); not a retrieval rate.", font=F_BOLD).border = Border()
    r += 1
    head(wsum, r, ["Stratum", "Cap", "Records", "Y", "N", "Unresolved", "Not applicable", "Incomplete", "Check",
                   "Rate (Y / (Y + N))", "Wilson low", "Wilson high", "Status"])
    r += 1
    for sheet, cols in (("Standalone", STAND), ("Schemes", SCH)):
        for cap, key in (("Page 1", "found_p1"), ("Within 5 pages", "found_cap")):
            role, found = f"{sheet}!$A:$A", f"{sheet}!${cols[key]}:${cols[key]}"
            count = lambda v: f'COUNTIFS({role},"Main",{found},"{v}")'
            cells = [sheet, cap, f'=COUNTIF({role},"Main")', f"={count('Y')}", f"={count('N')}", f"={count('UNRESOLVED')}",
                     f"={count('NA')}", f"={count('INCOMPLETE')}", f"={count('CHECK')}", f'=IF(D{r}+E{r}>0,D{r}/(D{r}+E{r}),"")',
                     wilson(f"J{r}", f"(D{r}+E{r})", "-"), wilson(f"J{r}", f"(D{r}+E{r})", "+"),
                     f'=IF(I{r}>0,"Check rows",IF(H{r}>0,"Incomplete","Complete"))']
            for col, v in enumerate(cells, start=1):
                put(wsum, r, col, v, fmt="0.0%" if col in (10, 11, 12) else None)
            r += 1
    r += 1
    put(wsum, r, 1, "Date differences (days): descriptive only", font=F_BOLD).border = Border()
    r += 1
    head(wsum, r, ["Set", "Records", "Negative", "Median", "Minimum", "Maximum", "Main records excluded"])
    r += 1
    lag_rows = [
        ("Standalone main sample (published minus awarded)", f"Standalone!${STAND['lag']}:${STAND['lag']}", None),
        ("Standalone main sample, excluding D6 flags and reported re-uploads", f"Standalone!${STAND['sens']}:${STAND['sens']}",
         f"=COUNTIF(Standalone!$A:$A,\"Main\")-COUNT(Standalone!${STAND['sens']}:${STAND['sens']})"),
        ("Schemes main sample (published minus confirmed)", f"Schemes!${SCH['lag']}:${SCH['lag']}", None),
        ("Secondary set, non-tax (published minus awarded)", "'Secondary awards'!$S:$S", None),
        ("Secondary set, tax measures (published minus awarded)", "'Secondary awards'!$R:$R", None),
    ]
    for label, rng_, excluded in lag_rows:
        cells = [label, f"=COUNT({rng_})", f'=COUNTIF({rng_},"<0")', f'=IF(COUNT({rng_})>0,MEDIAN({rng_}),"")',
                 f'=IF(COUNT({rng_})>0,MIN({rng_}),"")', f'=IF(COUNT({rng_})>0,MAX({rng_}),"")', excluded]
        for col, v in enumerate(cells, start=1):
            put(wsum, r, col, v, fmt="0" if 2 <= col <= 7 else None)
        r += 1
    put(wsum, r, 1, "Secondary awards with created date different from published date")
    put(wsum, r, 2, "=COUNTIF('Secondary awards'!$Q:$Q,\"Y\")")
    r += 1
    wsum.cell(row=r, column=1, value="No record is called late and no legal deadline is inferred: award pages do not show the confirmation date the upload duty runs from, and 'published' is only the displayed publication date.").font = F_NOTE
    widths(wsum, {"A": 52, "B": 14, **{L(c): 11 for c in range(3, 22)}})

    # ---------------- Draw log ----------------
    wl = wb.create_sheet("Draw log")
    title(wl, "Draw log", "")
    log = [
        ("Date of draw", "25 Sep 2026"),
        ("Generator", "mulberry32, seed 20260925. First five values 0.475283432751894, 0.34156298893503845, 0.7733166066464037, 0.9350769815500826, 0.8965572987217456 (identical in browser JavaScript and Python)."),
        ("Shuffle", "Fisher–Yates from the last element down: for i = n−1 … 1, j = floor(rnd() × (i+1)), swap. Eligible lists sorted by record ID ascending before shuffling."),
        ("Standalone frame", "Standalone awards list, read at 100 rows a page: 2,464 rows; 2,460 Published, 4 Awaiting Approval; 175 awarded before 4 Jan 2023. Eligible: 2,285 (eligible IDs run from 6,344 to 69,725; their sum is 74,699,373)."),
        ("Standalone draw", "Main (first 20 of shuffle): 12691, 14833, 52594, 12223, 13891, 69531, 22661, 10682, 68966, 12682, 50466, 13529, 69613, 42722, 41038, 12319, 52123, 16989, 40920, 25832. Pilots (next 3): 14391, 25887, 17855."),
        ("Schemes frame", "Schemes list, 16 pages, 1,559 rows. Eligible if start date and publication date on or after 4 Jan 2023: 717 (sum of SC numbers 8,050,377). Status takes only the values Active (1,366) and Inactive (193); among the eligible, 641 and 76; all 12 drawn are Active. Status records whether a scheme is live, not publication, so no status rule applies."),
        ("Schemes rule change", "A first pass using publication date only admitted a scheme started in 2020. Start-date condition added before any search; draw rerun."),
        ("Schemes draw", "Main (first 10): SC11030, SC10910, SC11221, SC10936, SC11375, SC11239, SC11205, SC10998, SC11263, SC11529. Pilots (next 2): SC11100, SC10824."),
        ("Secondary set", "Uniform draws from award IDs 1 to 69,725 (IDs above 69,725 returned no record on 25 Sep 2026). 63 IDs drawn: 11 returned no record fields (parsed as empty; HTTP status and page template were not checked), 4 Awaiting Approval (68766, 68769, 39897, 52059), 13 awarded before 4 Jan 2023. 35 kept. All 63 are on the Secondary draws tab."),
        ("Frames saved to repo", "data/raw/ (restricted): standaloneawards_export_20260925.csv (official export, 2,464 rows, 30 fields); subsidyschemes_export_20260925.csv (official export, 1,559 rows, 21 fields); standalone_frame_20260925.csv (list pages as read in the browser), identical to the export on record number, recipient, award date, status and order. Hashes in SHA256SUMS.restricted. data/frames/: minimal frames without names, hashes in SHA256SUMS. scripts/draw_sample.py reproduces all 35 sampled records in order from the minimal frames. Capture times were not recorded."),
        ("Freeze manifest SHA-256 (enter after the freeze commit)", None),
        ("Freeze commit", None),
        ("Public archive of the freeze (location and timestamp)", None),
        ("Run start (date, time, timezone)", None),
        ("Run end (date, time, timezone)", None),
        ("Interface changes seen during the run", None),
        ("Changes after the pilot", None),
    ]
    for i, (a, b) in enumerate(log, start=3):
        put(wl, i, 1, a, font=F_BOLD)
        put(wl, i, 2, b, fill=FILL_IN if b is None else FILL_REC)
    widths(wl, {"A": 36, "B": 110})

    # ---------------- Codes ----------------
    wc = wb.create_sheet("Codes")
    title(wc, "Codes", "")
    head(wc, 3, ["Code", "Kind", "Meaning"])
    codes = [
        ("Found p1", "Outcome", "The exact target record ID appeared on the first results page."),
        ("Found p2-5", "Outcome", "The target appeared on results pages 2 to 5."),
        ("Not found in cap", "Outcome", "Not retrieved within the tested cap: five pages, or all results if they ended earlier. Not proof of absence."),
        ("Technical error", "Outcome", "The request failed. Retry once after 60 seconds and keep both observations."),
        ("Ambiguous target", "Outcome", "The target could not be identified with certainty in the results."),
        ("(blank)", "Outcome", "Not run."),
        ("Y / N", "Status", "Retrieved or not retrieved at that cap, among valid responses."),
        ("NA", "Status", "Not applicable: the query is redundant or lacks its prespecified source. Set in the register."),
        ("UNSUPPORTED", "Status", "The route has no field that supports this query. Set in data/queries/routes.csv at preflight."),
        ("NOT_RUN", "Status", "No outcome yet, or route support still pending. Never a miss."),
        ("ERROR / AMBIGUOUS", "Status", "Recorded but not a valid response; kept out of rate denominators and reported."),
        ("CHECK", "Status", "An outcome conflicts with applicability or route support."),
        ("INCOMPLETE", "Found by any query", "Some prescribed query is not yet run; no any-query result exists yet."),
        ("UNRESOLVED", "Found by any query", "No hit, and at least one query ended in an error or ambiguity."),
        ("F1", "Annotation", "Name variation (legal versus trading name, suffix, prefix number)."),
        ("F2", "Annotation", "Partial string not matched; only an exact match works."),
        ("F4", "Annotation", "A record anomaly may explain the miss (give the D code)."),
        ("F6", "Annotation", "Reachable only through another list."),
        ("F8", "Annotation", "Other; describe it."),
        ("F3, F5, F7", "Retired", "Now outcomes: Unsupported route, Found p2-5, Ambiguous target."),
        ("D1", "Record anomaly", "Misspelt name"),
        ("D2", "Record anomaly", "Placeholder identifier (for example 00000000)"),
        ("D3", "Record anomaly", "Extra text in the name field (project number, address)"),
        ("D4", "Record anomaly", "Inconsistent ID-type label"),
        ("D5", "Record anomaly", "Authority filed under a variant name"),
        ("D6", "Record anomaly", "Recorded award date later than displayed publication date: explanation unverified"),
        ("D7", "Record anomaly", "No activity-specific content recoverable under the query rule"),
    ]
    for i, row in enumerate(codes, start=4):
        for j, v in enumerate(row, start=1):
            put(wc, i, j, v)
    widths(wc, {"A": 18, "B": 18, "C": 90})

    for s in wb.worksheets:
        s.sheet_view.zoomScale = 100
    return wb


def is_frozen_path(path):
    parts = [p.casefold() for p in path.parts]
    if "frozen" in parts or "frozen" in path.name.casefold():
        return True
    if FREEZE_MANIFEST.exists():
        listed = {line.split("  ", 1)[1].strip() for line in FREEZE_MANIFEST.read_text().splitlines() if "  " in line}
        try:
            return str(path.relative_to(ROOT)) in listed
        except ValueError:
            return False
    return False


def recorded_cells(path):
    """Cells with recorded values: any yellow input cell that is not empty."""
    wb = load_workbook(path)
    found = []
    for ws in wb.worksheets:
        if ws.title == "Read me":
            continue
        for row in ws.iter_rows():
            for c in row:
                if c.value not in (None, "") and c.fill is not None and c.fill.fill_type == "solid" \
                        and str(c.fill.fgColor.rgb)[-6:].upper() == "FFFF00":
                    found.append(f"{ws.title}!{c.coordinate}")
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True, help="path of the workbook to write")
    ap.add_argument("--force", action="store_true", help="overwrite an existing sheet in which nothing is recorded")
    args = ap.parse_args(argv)
    out = args.out.resolve()
    if is_frozen_path(out):
        sys.exit(f"{out} is a frozen workbook; the builder never writes to it.")
    if out.exists():
        if not args.force:
            sys.exit(f"{out} already exists; not overwriting. Use --force to rebuild a sheet in which nothing has been recorded.")
        recorded = recorded_cells(out)
        if recorded:
            sys.exit(f"{out} has recorded values ({', '.join(recorded[:5])}{', ...' if len(recorded) > 5 else ''}); not overwriting.")
    wb = build()
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
