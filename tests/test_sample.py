import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import draw_sample as ds
import make_minimal_frames as mmf

RAW_PRESENT = all(path.exists() for path, _ in ds.RAW.values())


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, capture_output=True, text=True)


class DrawTests(unittest.TestCase):
    def test_frames_match_their_hashes(self):
        for name, (path, digest) in ds.FRAMES.items():
            with self.subTest(frame=name):
                self.assertEqual(ds.sha256(path), digest)

    def test_frames_validate(self):
        for name in ds.FRAMES:
            with self.subTest(frame=name):
                rows, _, problems = ds.load_frame(name)
                self.assertEqual(problems, [])
                self.assertEqual(len(rows), ds.FRAME_ROWS[name])
                ids = [r[ds.ID_COLUMN[name]] for r in rows]
                self.assertEqual(len(ids), len(set(ids)))

    def test_standalone_draw(self):
        rows, dates, _ = ds.load_frame("standalone")
        ids = ds.eligible_standalone(rows, dates)
        self.assertEqual((len(ids), sum(ids)), (2285, 74699373))
        self.assertEqual(ds.shuffle(ids, ds.SEED)[:23], ds.EXPECTED_STANDALONE)

    def test_scheme_draw(self):
        rows, dates, _ = ds.load_frame("schemes")
        elig = ds.eligible_schemes(rows, dates)
        self.assertEqual((len(elig), sum(int(r["sc_number"][2:]) for r in elig)), (717, 8050377))
        self.assertEqual(ds.shuffle([r["sc_number"] for r in elig], ds.SEED)[:12], ds.EXPECTED_SCHEMES)

    def test_scheme_status_is_reported_not_used(self):
        rows, dates, _ = ds.load_frame("schemes")
        elig = ds.eligible_schemes(rows, dates)
        self.assertEqual(Counter(r["status"] for r in elig), {"Active": 641, "Inactive": 76})
        drawn = {r["sc_number"]: r["status"] for r in rows if r["sc_number"] in ds.EXPECTED_SCHEMES}
        self.assertEqual(set(drawn.values()), {"Active"})

    def test_unreadable_date_stops_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "frame.csv"
            path.write_text("record_id,awarded_date,published_date,status\n1,31 Febuary 2024,01 March 2024,Published\n")
            with self.assertRaisesRegex(ValueError, "line 2"):
                ds.load_frame("standalone", path)

    def test_malformed_and_duplicate_ids_are_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "frame.csv"
            path.write_text("sc_number,confirmation_date,start_date,published_date,status\n"
                            "SC1103O,,01 May 2023,01 May 2023,Active\nSC1,,01 May 2023,01 May 2023,Active\n"
                            "SC1,,01 May 2023,01 May 2023,Pending\n")
            problems = " ".join(ds.load_frame("schemes", path)[2])
            for expected in ("malformed", "duplicate", "unexpected status", "rows, expected"):
                self.assertIn(expected, problems)

    def test_script_reproduces(self):
        out = run("scripts/draw_sample.py")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("REPRODUCED", out.stdout)

    def test_scripts_run_in_isolated_mode(self):
        for script in ("scripts/draw_sample.py", "scripts/build_registers.py"):
            with self.subTest(script=script):
                out = run("-I", script)
                self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        for script in ("scripts/make_minimal_frames.py", "scripts/build_coding_sheet.py", "scripts/export_outcomes.py"):
            with self.subTest(script=script):
                out = run("-I", script, "--help")
                self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    @unittest.skipUnless(RAW_PRESENT, "restricted sources not present")
    def test_make_minimal_frames_runs_in_isolated_mode(self):
        out = run("-I", "scripts/make_minimal_frames.py")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    @unittest.skipUnless(RAW_PRESENT, "restricted sources not present")
    def test_frames_derive_from_exports_in_every_field(self):
        for name, label in (("standalone", "standalone export"), ("schemes", "schemes export")):
            rows, _, _ = ds.load_frame(name)
            self.assertTrue(ds.check_derivation(name, rows, ds.RAW[label][0]))
        self.assertTrue(ds.check_list_pages(ds.RAW["standalone list pages"][0], ds.RAW["standalone export"][0]))

    @unittest.skipUnless(RAW_PRESENT, "restricted sources not present")
    def test_frames_rebuild_byte_for_byte(self):
        out = run("scripts/make_minimal_frames.py")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_frame_builder_never_writes_to_data_frames(self):
        out = run("scripts/make_minimal_frames.py", "--standalone-export", "a.csv", "--schemes-export", "b.csv",
                  "--capture-date", "20270101", "--out", "data/frames")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("historical inputs", out.stdout + out.stderr)

    def test_missing_confirmation_date_rule(self):
        self.assertEqual(mmf.frame_value("confirmation_date", "NA"), "")
        self.assertEqual(mmf.frame_value("start_date", "NA"), "NA")


if __name__ == "__main__":
    unittest.main()
