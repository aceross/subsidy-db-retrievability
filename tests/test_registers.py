import csv
import json
import re
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import analysis_helpers as ah
import build_registers as br
import draw_sample as ds


def load(rel):
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


REGISTER = load("data/queries/query_register.csv")
STANDALONE = load("data/sample/standalone_records.csv")
SCHEMES = load("data/sample/scheme_records.csv")
TEXTS = {t["record_id"]: t for t in load("data/sample/award_texts.csv")}
BY_KEY = {(r["record_id"], r["query"]): r for r in REGISTER}


class RegisterTests(unittest.TestCase):
    def test_registers_match_a_fresh_build(self):
        out = subprocess.run([sys.executable, "scripts/build_registers.py"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_every_record_query_pair_exactly_once(self):
        expected = {(str(i), q) for i in ds.EXPECTED_STANDALONE for q in ("Q1", "Q2", "Q3", "Q4", "Q5")}
        expected |= {(s, q) for s in ds.EXPECTED_SCHEMES for q in ("S1", "S2", "S3", "S4")}
        counts = Counter((r["record_id"], r["query"]) for r in REGISTER)
        self.assertEqual(set(counts), expected)
        self.assertEqual(set(counts.values()), {1})

    def test_values_are_from_the_allowed_sets(self):
        for r in REGISTER:
            with self.subTest(record=r["record_id"], query=r["query"]):
                self.assertIn(r["applicability"], ah.APPLICABILITY)
                self.assertIn(r["route_support"], ah.SUPPORT)
                self.assertIn(r["approval_status"], {"adopted", "draft", "approved", "retired"})
                self.assertIn((r["role"], r["stratum"]), {("Main", "Standalone"), ("Pilot", "Standalone"),
                                                          ("Main", "Schemes"), ("Pilot", "Schemes")})
                if r["applicability"] == "NA":
                    self.assertTrue(r["applicability_reason"])

    def test_ids_are_strings_in_the_expected_formats(self):
        for r in REGISTER:
            pattern = r"\d+" if r["stratum"] == "Standalone" else r"SC\d+"
            self.assertRegex(r["record_id"], f"^{pattern}$")

    def test_q3_and_s2_follow_the_coded_rules(self):
        for r in REGISTER:
            if r["query"] in ("Q3", "S2"):
                exact = BY_KEY[(r["record_id"], "Q1" if r["query"] == "Q3" else "S1")]["literal_query"]
                rule = ah.shorten_award_name if r["query"] == "Q3" else ah.shorten_scheme_name
                with self.subTest(record=r["record_id"]):
                    self.assertEqual(r["literal_query"], rule(exact))
                    self.assertEqual(r["applicability"] == "NA", ah.same_query(exact, r["literal_query"]))

    def test_q2_uses_the_checked_register_names(self):
        registry = {r["record_id"]: r for r in json.loads((ROOT / "data/queries/q2_registry.json").read_text())["records"]}
        for rec in STANDALONE:
            row = BY_KEY[(rec["record_id"], "Q2")]
            if rec["id_type"] == "Company Registration Number":
                self.assertEqual(row["literal_query"], registry[rec["record_id"]]["companies_house_name"])
            else:
                self.assertEqual(row["applicability"], "NA")
        warned = [r["record_id"] for r in REGISTER if r["identity_warning"]]
        self.assertEqual(warned, ["12691"])

    def test_s3_literals_are_contiguous_parts_of_the_name(self):
        for r in REGISTER:
            if r["query"] == "S3":
                self.assertTrue(ah.is_contiguous_name_query(BY_KEY[(r["record_id"], "S1")]["literal_query"], r["literal_query"]))

    def test_q5_phrases_are_verbatim_in_saved_sources(self):
        for r in REGISTER:
            if r["query"] == "Q5":
                field = "title" if r["source_field"] == "Award title" else "description"
                with self.subTest(record=r["record_id"]):
                    self.assertTrue(ah.is_verbatim_phrase(TEXTS[r["record_id"]][field], r["source_excerpt"]))
                    if r["applicability"] == "Applicable":
                        self.assertTrue(ah.is_verbatim_phrase(r["source_excerpt"], r["literal_query"]))

    def test_every_q4_and_s4_name_has_a_source(self):
        for r in REGISTER:
            if r["query"] in ("Q4", "S4"):
                self.assertRegex(r["source_reference"], r"^https://")
                self.assertTrue(r["literal_query"])

    def test_sample_register_agrees_with_the_frames(self):
        self.assertEqual(br.check_sample_against_frames(STANDALONE, SCHEMES), [])

    def test_dates_keep_raw_and_iso_forms_and_last_modified(self):
        for rec in STANDALONE + SCHEMES:
            for prefix in ("published", "created", "last_modified"):
                self.assertRegex(rec[f"{prefix}_date"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertEqual(ah.parse_frame_date(rec[f"{prefix}_raw"]).isoformat(), rec[f"{prefix}_date"])

    def test_negative_date_difference_stays_visible(self):
        record = next(r for r in STANDALONE if r["record_id"] == "13891")
        self.assertGreater(record["awarded_date"], record["published_date"])

    def test_secondary_draw_log(self):
        draws = load("data/sample/secondary_draws.csv")
        self.assertEqual(len(draws), 63)
        self.assertEqual(Counter(d["outcome"] for d in draws),
                         {"kept": 35, "awaiting approval": 4, br.UNKNOWN_REJECT: 24})
        kept = [d["award_id"] for d in draws if d["outcome"] == "kept"]
        self.assertEqual(kept, [r["record_id"] for r in load("data/sample/secondary_records.csv")])


if __name__ == "__main__":
    unittest.main()
