import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import unittest
from datetime import date
from analysis_helpers import (found_by_any, query_summary, paired_counts,
    wilson_interval, same_query, shorten_award_name, parse_frame_date,
    is_contiguous_name_query)

class AuditTests(unittest.TestCase):
    def test_single_miss_is_not_finished_battery(self):
        self.assertEqual(found_by_any(["N", "", "NA"]), "INCOMPLETE")
    def test_success_also_waits_for_final_battery_completion(self):
        self.assertEqual(found_by_any(["Y", None]), "INCOMPLETE")
    def test_completed_success(self):
        self.assertEqual(found_by_any(["N", "Y", "NA"]), "Y")
    def test_completed_failure(self):
        self.assertEqual(found_by_any(["N", "N", "NA"]), "N")
    def test_all_na(self):
        self.assertEqual(found_by_any(["NA", "NA"]), "NA")
    def test_error_is_not_miss(self):
        self.assertEqual(found_by_any(["ERROR", "N"]), "UNRESOLVED")
    def test_ambiguity_is_not_miss(self):
        self.assertEqual(found_by_any(["AMBIGUOUS", "NA"]), "UNRESOLVED")
    def test_unsupported_operational_task(self):
        self.assertEqual(found_by_any(["UNSUPPORTED", "NA"]), "N")
    def test_incomplete_summary_rejected(self):
        with self.assertRaises(ValueError): query_summary(["Y", "NOT_RUN"])
    def test_denominators_separate(self):
        out = query_summary(["Y", "N", "NA", "UNSUPPORTED", "ERROR"])
        self.assertEqual((out["sampled"], out["applicable"], out["supported"], out["observed"]), (5,4,3,2))
        self.assertEqual(out["conditional_rate"], 0.5)
        self.assertEqual(out["support_coverage"], 0.75)
    def test_zero_denominator(self):
        self.assertIsNone(query_summary(["NA", "UNSUPPORTED"])["conditional_rate"])
        self.assertIsNone(wilson_interval(0, 0))
    def test_wilson_all_twenty(self):
        lo, hi = wilson_interval(20, 20)
        self.assertAlmostEqual(lo, 0.8388748419471806)
        self.assertAlmostEqual(hi, 1.0)
    def test_wilson_all_ten(self):
        lo, hi = wilson_interval(10, 10)
        self.assertAlmostEqual(lo, 0.7224672001371107)
        self.assertAlmostEqual(hi, 1.0)
    def test_wilson_invalid(self):
        with self.assertRaises(ValueError): wilson_interval(2, 1)
        with self.assertRaises(TypeError): wilson_interval(True, 1)
    def test_pair_common_eligible_only(self):
        out = paired_counts({"a":"Y", "b":"Y", "c":"N", "d":"N", "e":"Y"},
                            {"a":"Y", "b":"N", "c":"Y", "d":"N", "e":"NA"})
        self.assertEqual(out["n"], 4)
        self.assertEqual(out["difference"], 0)
        self.assertEqual(out["excluded_ids"], ["e"])
        self.assertTrue(all(out[k] == 1 for k in ["both","exact_only","alternative_only","neither"]))
    def test_pair_missing_keys_rejected(self):
        with self.assertRaises(ValueError): paired_counts({"a":"Y"}, {})
    def test_pair_unrun_rejected(self):
        with self.assertRaises(ValueError): paired_counts({"a":"Y"}, {"a":"NOT_RUN"})
    def test_case_only_is_equivalent(self):
        self.assertTrue(same_query("Post Office Limited", "POST OFFICE  LIMITED"))
    def test_and_not_equated_to_ampersand(self):
        self.assertFalse(same_query("Gairloch and Loch Ewe", "GAIRLOCH & LOCH EWE"))
    def test_q3_retains_internal_brackets(self):
        self.assertEqual(shorten_award_name("H.G. Sites (DSA4) Limited"), "H.G. Sites (DSA4)")
    def test_q3_prefix_suffix(self):
        self.assertEqual(shorten_award_name("10077190-QUEST MEAT LTD"), "QUEST MEAT")
    def test_q3_ampersand(self):
        self.assertEqual(shorten_award_name("Example & Sons Limited (UK)"), "Example and Sons")
    def test_iso_and_original_dates(self):
        self.assertEqual(parse_frame_date("04 January 2023 00:00:00"), date(2023,1,4))
        self.assertEqual(parse_frame_date("2023-01-04"), date(2023,1,4))
    def test_invalid_dates_raise(self):
        for value in ["", "NaN", "31 February 2024", "01 January 2024 25:00:00", "01 Jnaury 2024"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError): parse_frame_date(value)
    def test_partial_name_not_bag_of_words(self):
        self.assertTrue(is_contiguous_name_query("Forest For the Nation", "Forest"))
        self.assertFalse(is_contiguous_name_query("Forest For the Nation", "forest nation"))
    def test_unknown_status_rejected(self):
        with self.assertRaises(ValueError): found_by_any(["maybe"])

if __name__ == "__main__": unittest.main()
