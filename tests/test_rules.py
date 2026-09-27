import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from analysis_helpers import (is_verbatim_phrase, observation_problems, observation_status,
                              shorten_scheme_name)

DONE = {"observed_at": "2026-10-01 10:02 BST", "evidence": ["run01_1_Q1_p01.pdf"], "page_size": 10,
        "ordering": "newest first"}


class StatusTests(unittest.TestCase):
    def test_outcomes_map_to_both_caps(self):
        cases = {"Found p1": ("Y", "Y"), "Found p2-5": ("N", "Y"), "Not found in cap": ("N", "N"),
                 "Technical error": ("ERROR", "ERROR"), "Ambiguous target": ("AMBIGUOUS", "AMBIGUOUS"), "": ("NOT_RUN", "NOT_RUN")}
        for outcome, (p1, cap) in cases.items():
            with self.subTest(outcome=outcome):
                self.assertEqual(observation_status("Applicable", "Supported", outcome, "page1"), p1)
                self.assertEqual(observation_status("Applicable", "Supported", outcome, "within5"), cap)

    def test_na_and_unsupported_are_set_before_the_run(self):
        self.assertEqual(observation_status("NA", "Supported", ""), "NA")
        self.assertEqual(observation_status("Applicable", "Unsupported", ""), "UNSUPPORTED")
        self.assertEqual(observation_status("Applicable", "Pending preflight", ""), "NOT_RUN")

    def test_outcome_on_na_or_unsupported_query_is_rejected(self):
        for applicability, support in (("NA", "Supported"), ("Applicable", "Unsupported"), ("Applicable", "Pending preflight")):
            with self.subTest(applicability=applicability, support=support):
                with self.assertRaises(ValueError):
                    observation_status(applicability, support, "Not found in cap")

    def test_technical_error_never_becomes_a_miss(self):
        self.assertNotEqual(observation_status("Applicable", "Supported", "Technical error"), "N")

    def test_unknown_values_rejected(self):
        with self.assertRaises(ValueError):
            observation_status("Applicable", "Supported", "found")
        with self.assertRaises(ValueError):
            observation_status("Maybe", "Supported", "")


class EvidenceTests(unittest.TestCase):
    def test_hit_needs_page_rank_time_and_evidence(self):
        self.assertEqual(observation_problems({**DONE, "outcome": "Found p1", "page_found": 1, "rank": 3}), [])
        self.assertTrue(observation_problems({**DONE, "outcome": "Found p1", "page_found": 2, "rank": 12}))
        self.assertTrue(observation_problems({**DONE, "outcome": "Found p2-5", "page_found": 1, "rank": 3}))
        self.assertTrue(observation_problems({"outcome": "Found p1", "page_found": 1, "rank": 3, "page_size": 10, "ordering": "x"}))

    def test_five_page_negative(self):
        pages = [f"run01_1_Q1_p0{i}.pdf" for i in range(1, 6)]
        base = {**DONE, "outcome": "Not found in cap", "page_size": 10}
        self.assertEqual(observation_problems({**base, "pages_inspected": 5, "total_results": 212, "evidence": pages}), [])
        self.assertTrue(observation_problems({**base, "pages_inspected": 3, "total_results": 212, "evidence": pages[:3]}))
        self.assertEqual(observation_problems({**base, "pages_inspected": 3, "total_results": 25, "evidence": pages[:3]}), [])
        self.assertTrue(observation_problems({**base, "pages_inspected": 5, "total_results": 212, "evidence": pages[:1]}))

    def test_negative_needs_page_size_and_ordering(self):
        self.assertTrue(observation_problems({"outcome": "Not found in cap", "observed_at": "t", "evidence": ["a"],
                                              "pages_inspected": 1, "total_results": 3}))

    def test_errors_need_only_time_and_evidence(self):
        self.assertEqual(observation_problems({"outcome": "Technical error", "observed_at": "t", "evidence": ["a"]}), [])

    def test_unrun_has_no_problems(self):
        self.assertEqual(observation_problems({"outcome": ""}), [])


class RuleTests(unittest.TestCase):
    def test_s2_rule(self):
        cases = {
            "Energy Bills Discount Scheme (EBDS) support for Energy and Trade Intensive Industries (ETIIs)":
                "Energy Bills Discount support for Energy and Trade Intensive Industries",
            "York & North Yorkshire Combined Authority Carbon Negative Challenge Fund Subsidy Scheme":
                "York & North Yorkshire Combined Authority Carbon Negative Challenge Fund",
            "City Living grant scheme": "City Living grant",
            "RSL Loans - For newbuilds or purchase Existing Dwellings 2024-25": "RSL Loans - For newbuilds or purchase Existing Dwellings",
            "Welsh Marine and Fisheries Scheme: General Funding Round": "Welsh Marine and Fisheries: General Funding Round",
            "Retail, Hospitality and Leisure Scheme 2023/2024": "Retail, Hospitality and Leisure",
            "Forest For the Nation": "Forest For the Nation",
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(shorten_scheme_name(name), expected)

    def test_q5_phrase_must_be_verbatim(self):
        text = "Repair and redecoration of the interior of Worksop Priory Gatehouse"
        self.assertTrue(is_verbatim_phrase(text, "Repair and redecoration"))
        self.assertFalse(is_verbatim_phrase(text, "repair redecoration"))


if __name__ == "__main__":
    unittest.main()
