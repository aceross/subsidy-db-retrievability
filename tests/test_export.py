import csv
import hashlib
import random
import shutil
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

import build_coding_sheet as bcs
import export_outcomes as eo
from sheet_fixtures import OBS, OC, cell, data_rows, fill, runnable


class ExportTests(unittest.TestCase):
    """Runs against a copy of the query data with routes resolved and drafts approved, as after a freeze."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        tmp = Path(self.tmp.name)
        queries = tmp / "queries"
        shutil.copytree(ROOT / "data" / "queries", queries)
        path = queries / "query_register.csv"
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            r["route_support"] = "Unsupported" if r["query"] == "Q4" else "Supported"
            r["approval_status"] = "approved" if r["approval_status"] == "draft" else r["approval_status"]
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        self.saved = (bcs.QUERIES, eo.REGISTER, eo.FREEZE_MANIFEST)
        bcs.QUERIES, eo.REGISTER, eo.FREEZE_MANIFEST = queries, path, tmp / "FREEZE_MANIFEST.sha256"
        eo.FREEZE_MANIFEST.write_text(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  data/queries/query_register.csv\n")
        self.path, self.evidence = tmp / "sheet.xlsx", tmp / "pdfs"
        self.wb = bcs.build()
        self.ws = self.wb[OBS]

    def tearDown(self):
        bcs.QUERIES, eo.REGISTER, eo.FREEZE_MANIFEST = self.saved
        self.tmp.cleanup()

    def export(self, final=False, evidence_dir=None):
        self.wb.save(self.path)
        return eo.export(self.path, final, evidence_dir)

    def fill_all(self, choose):
        for r in data_rows(self.ws):
            if runnable(self.ws, r):
                fill(self.ws, r, choose(r))

    def test_blank_sheet_is_a_valid_draft(self):
        problems, _, summary, _ = self.export()
        self.assertEqual(problems, [])
        self.assertEqual(summary["found_by_any"]["Standalone"]["page1"]["counts"], {"INCOMPLETE": 20})

    def test_final_export_refuses_an_unrun_main_query(self):
        self.fill_all(lambda r: "Found p1")
        main = next(r for r in data_rows(self.ws) if cell(self.ws, "Role", r) == "Main" and runnable(self.ws, r))
        fill(self.ws, main, "")
        problems, *_ = self.export(final=True)
        self.assertTrue(any("not run" in p for p in problems), problems)

    def test_complete_final_export(self):
        rng = random.Random(7)
        self.fill_all(lambda r: rng.choice(["Found p1", "Found p2-5", "Not found in cap", "Technical error"]))
        problems, obs, summary, _ = self.export(final=True)
        self.assertEqual(problems, [])
        q4 = summary["queries"]["Standalone"]["Q4"]["page1"]
        self.assertEqual((q4["sampled"], q4["unsupported"], q4["observed"]), (20, 20, 0))
        self.assertIsNone(q4["conditional_rate"])
        self.assertIsNone(q4["wilson"])
        pair = next(p for p in summary["paired"] if p["alternative"] == "Q2" and p["cap"] == "page1")
        self.assertEqual(pair["identity_conflicts_reported_separately"], ["12691"])
        self.assertEqual(pair["applicable_in_both"], 3)
        self.assertEqual(len(pair["not_applicable_ids"]), 17)
        self.assertEqual(pair["n"] + len(pair["excluded_ids"]), 2)
        standalone_ids = {k[0] for k, o in obs.items() if o["stratum"] == "Standalone"}
        self.assertFalse(standalone_ids & {k[0] for k, o in obs.items() if o["stratum"] == "Schemes"})

    def test_pilot_rows_never_enter_main_figures(self):
        self.fill_all(lambda r: "Found p1" if cell(self.ws, "Role", r) == "Pilot" else "Not found in cap")
        _, _, summary, _ = self.export(final=True)
        for stratum, queries in summary["queries"].items():
            for q, s in queries.items():
                self.assertEqual(s["page1"]["hits"], 0, (stratum, q))

    def test_query_text_must_match_the_register(self):
        self.ws[f"{OC['Query text']}{data_rows(self.ws)[0]}"] = "Central Research Laboratory"
        problems, *_ = self.export()
        self.assertTrue(any("differs from the register" in p for p in problems), problems)

    def test_observation_without_evidence_is_rejected(self):
        r = data_rows(self.ws)[0]
        fill(self.ws, r, "Found p1")
        self.ws[f"{OC['Evidence reference(s)']}{r}"] = None
        problems, *_ = self.export()
        self.assertTrue(any("no evidence reference" in p for p in problems), problems)

    def test_evidence_files_are_hashed_and_checked(self):
        r = data_rows(self.ws)[0]
        fill(self.ws, r, "Found p1")
        self.evidence.mkdir()
        (self.evidence / "run01_12691_Q1_p01.pdf").write_bytes(b"%PDF-1.4 test")
        problems, _, _, manifest = self.export(evidence_dir=self.evidence)
        self.assertEqual(problems, [])
        self.assertEqual(manifest[0]["sha256"], hashlib.sha256(b"%PDF-1.4 test").hexdigest())
        self.ws[f"{OC['Evidence reference(s)']}{r}"] = "run01_12691_Q2_p01.pdf"
        problems, *_ = self.export(evidence_dir=self.evidence)
        self.assertTrue(any("named for another" in p for p in problems), problems)
        self.assertTrue(any("not found" in p for p in problems), problems)

    def test_date_differences_show_negatives_and_exclusions(self):
        _, _, summary, _ = self.export()
        groups = summary["date_differences"]
        self.assertEqual(groups[0]["negative_ids"], ["13891"])
        self.assertEqual(groups[1]["excluded_ids"], ["13891", "22661"])
        self.assertEqual((groups[0]["median"], groups[0]["minimum"], groups[0]["maximum"]), (41.0, -209, 129))

    def test_rows_outside_the_register_are_rejected(self):
        self.ws[f"{OC['Record ID']}{data_rows(self.ws)[0]}"] = "99998"
        problems, *_ = self.export()
        self.assertTrue(any("not in the query register" in p for p in problems), problems)
        self.assertTrue(any("12691 Q1: no Observations row" in p for p in problems), problems)


if __name__ == "__main__":
    unittest.main()
