import contextlib
import csv
import io
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

try:
    import openpyxl  # noqa: F401
except ImportError:  # pragma: no cover
    raise unittest.SkipTest("openpyxl is not installed")

import analysis_helpers as ah
import build_coding_sheet as bcs
from xlsx_formulas import Evaluator

from sheet_fixtures import FIRST, OBS, OC, data_rows, fill, set_support


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        bcs.main(argv)


class BuilderGuardTests(unittest.TestCase):
    def test_refuses_frozen_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            for path in (Path(tmp) / "frozen" / "sheet.xlsx", Path(tmp) / "sheet_frozen.xlsx"):
                with self.subTest(path=path.name), self.assertRaises(SystemExit):
                    quiet_main(["--out", str(path)])
                self.assertFalse(path.exists())

    def test_overwrites_only_a_blank_sheet_and_only_with_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sheet.xlsx"
            quiet_main(["--out", str(path)])
            with self.assertRaises(SystemExit):
                quiet_main(["--out", str(path)])
            quiet_main(["--out", str(path), "--force"])
            wb = openpyxl.load_workbook(path)
            wb[OBS][f"{OC['Outcome']}{FIRST}"] = "Found p1"
            wb.save(path)
            with self.assertRaisesRegex(SystemExit, "recorded values"):
                quiet_main(["--out", str(path), "--force"])


class StructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wb = bcs.build()

    def test_observations_follow_the_register(self):
        with open(ROOT / "data/queries/query_register.csv", encoding="utf-8", newline="") as f:
            register = list(csv.DictReader(f))
        ws = self.wb[OBS]
        rows = [(ws[f"{OC['Record ID']}{r}"].value, ws[f"{OC['Query']}{r}"].value, ws[f"{OC['Query text']}{r}"].value or "",
                 ws[f"{OC['Role']}{r}"].value, ws[f"{OC['Stratum']}{r}"].value) for r in data_rows(ws)]
        self.assertEqual(rows, [(g["record_id"], g["query"], g["literal_query"], g["role"], g["stratum"]) for g in register])
        roles = {ws[f"{OC['Role']}{r}"].value for r in range(bcs.HEADER_ROW + 1, FIRST)}
        self.assertEqual(roles, {"Example"})

    def test_no_legal_deadline_or_breach_fields(self):
        for ws in self.wb.worksheets:
            for row in ws.iter_rows(max_row=5):
                for c in row:
                    if isinstance(c.value, str) and not c.value.startswith("="):
                        with self.subTest(sheet=ws.title, cell=c.coordinate):
                            self.assertNotRegex(c.value.casefold(), r"deadline|\blate\b|lateness|breach")

    def test_last_modified_dates_are_kept(self):
        for sheet, col in (("Standalone", "L"), ("Schemes", "M")):
            ws = self.wb[sheet]
            self.assertEqual(ws[f"{col}{bcs.HEADER_ROW}"].value, "Last modified")
            self.assertTrue(all(ws[f"{col}{r}"].value for r in range(bcs.HEADER_ROW + 1, ws.max_row + 1)))


class FormulaTests(unittest.TestCase):
    def test_blank_sheet_gives_no_rates_and_no_negatives(self):
        wb = bcs.build()
        ev = Evaluator(wb)
        s = bcs.HEADER_ROW + 1
        self.assertEqual({ev.value("Standalone", f"Z{r}") for r in range(s, s + 23)}, {"INCOMPLETE"})
        self.assertEqual(ev.value("Summary", "M6"), "")
        self.assertEqual(ev.value("Summary", "U6"), "Incomplete: 20 not run")

    def test_one_miss_leaves_the_record_incomplete(self):
        wb = bcs.build()
        ws = wb[OBS]
        set_support(ws, unsupported=())
        fill(ws, FIRST, "Not found in cap")  # 12691 Q1
        ev = Evaluator(wb)
        self.assertEqual(ev.value(OBS, f"{OC['Status, page 1']}{FIRST}"), "N")
        self.assertEqual(ev.value("Standalone", f"Z{bcs.HEADER_ROW + 1}"), "INCOMPLETE")

    def test_row_checks(self):
        wb = bcs.build()
        ws = wb[OBS]
        set_support(ws, unsupported=())
        cases = []
        r = FIRST
        fill(ws, r, "Found p1")
        ws[f"{OC['Page found']}{r}"] = 2
        cases.append((r, "Page must be 1"))
        r += 1
        fill(ws, r, "Not found in cap")
        ws[f"{OC['Pages inspected']}{r}"] = 3
        cases.append((r, "Under 5 pages: results must have ended"))
        r += 1
        fill(ws, r, "Not found in cap")
        ws[f"{OC['Pages inspected']}{r}"], ws[f"{OC['Total results']}{r}"] = 3, 25
        cases.append((r, "OK"))
        r += 1
        fill(ws, r, "Found p1")
        ws[f"{OC['Evidence reference(s)']}{r}"] = None
        cases.append((r, "Add time and evidence"))
        na = next(r for r in data_rows(ws) if ws[f"{OC['Applicability']}{r}"].value == "NA")
        fill(ws, na, "Found p1")
        ev = Evaluator(wb)
        for row, message in cases:
            self.assertEqual(ev.value(OBS, f"{OC['Row check']}{row}"), message)
        self.assertEqual(ev.value(OBS, f"{OC['Status, page 1']}{na}"), "CHECK")

    def test_formulas_agree_with_the_python_helpers(self):
        wb = bcs.build()
        ws = wb[OBS]
        set_support(ws)
        rng = random.Random(20260927)
        choices = list(ah.OUTCOMES) + ["", "Found p1", "Not found in cap"]
        recorded = {}
        for r in data_rows(ws):
            applicable = ws[f"{OC['Applicability']}{r}"].value == "Applicable"
            supported = ws[f"{OC['Route support']}{r}"].value == "Supported"
            fill(ws, r, rng.choice(choices) if applicable and supported else "", rng)
            recorded[r] = (ws[f"{OC['Applicability']}{r}"].value, ws[f"{OC['Route support']}{r}"].value,
                           ws[f"{OC['Outcome']}{r}"].value or "")
        ev = Evaluator(wb)
        by_record = {}
        for r, (applicability, support, outcome) in recorded.items():
            key = (ws[f"{OC['Record ID']}{r}"].value, ws[f"{OC['Query']}{r}"].value)
            p1 = ah.observation_status(applicability, support, outcome, "page1")
            cap = ah.observation_status(applicability, support, outcome, "within5")
            self.assertEqual((ev.value(OBS, f"{OC['Status, page 1']}{r}"), ev.value(OBS, f"{OC['Status, within 5 pages']}{r}")), (p1, cap))
            by_record[key] = (p1, cap, ws[f"{OC['Role']}{r}"].value, ws[f"{OC['Stratum']}{r}"].value)

        for sheet, queries, found_col in (("Standalone", bcs.QUERY_SETS["Standalone"], 26),
                                          ("Schemes", bcs.QUERY_SETS["Schemes"], 23)):
            rs = wb[sheet]
            for r in range(bcs.HEADER_ROW + 1, rs.max_row + 1):
                rid = rs[f"C{r}"].value
                for i, cap in enumerate(("page1", "within5")):
                    statuses = [by_record[(rid, q)][i] for q in queries]
                    expected = ah.found_by_any(statuses)
                    self.assertEqual(ev.value(sheet, f"{bcs.L(found_col + i)}{r}"), expected, (sheet, rid, cap))
                    first = next((q for q, s in zip(queries, statuses) if s == "Y"), "") if expected == "Y" else ""
                    self.assertEqual(ev.value(sheet, f"{bcs.L(found_col + 2 + i)}{r}"), first)

        row = 6
        for stratum, queries in bcs.QUERY_SETS.items():
            for q in queries:
                p1 = [v[0] for k, v in by_record.items() if k[1] == q and v[2] == "Main" and v[3] == stratum]
                cap = [v[1] for k, v in by_record.items() if k[1] == q and v[2] == "Main" and v[3] == stratum]
                s, c = ah.query_summary(p1, final=False), ah.query_summary(cap, final=False)
                got = {col: ev.value("Summary", f"{col}{row}") for col in "CDEFGHIKLMNOPQT"}
                with self.subTest(stratum=stratum, query=q):
                    self.assertEqual((got["C"], got["E"], got["F"], got["G"]), (s["sampled"], s["applicable"], s["unsupported"], s["not_run"]))
                    self.assertEqual(got["H"] + got["I"], s["unresolved"])
                    self.assertEqual((got["K"], got["L"], got["P"]), (s["observed"], s["hits"], c["hits"]))
                    if s["conditional_rate"] is None:
                        self.assertEqual((got["M"], got["N"], got["O"]), ("", "", ""))
                    else:
                        self.assertAlmostEqual(got["M"], s["conditional_rate"])
                        self.assertAlmostEqual(got["N"], s["wilson"][0])
                        self.assertAlmostEqual(got["O"], s["wilson"][1])
                        self.assertAlmostEqual(got["Q"], c["conditional_rate"])
                    if s["support_coverage"] is None:
                        self.assertEqual(got["T"], "")
                    else:
                        self.assertAlmostEqual(got["T"], s["support_coverage"])
                row += 1

    def test_pilot_rows_never_enter_main_counts(self):
        wb = bcs.build()
        ws = wb[OBS]
        set_support(ws, unsupported=())
        for r in data_rows(ws):
            if ws[f"{OC['Role']}{r}"].value == "Pilot" and ws[f"{OC['Applicability']}{r}"].value == "Applicable":
                fill(ws, r, "Found p1")
        ev = Evaluator(wb)
        self.assertEqual([ev.value("Summary", f"K{r}") for r in range(6, 15)], [0] * 9)


if __name__ == "__main__":
    unittest.main()
