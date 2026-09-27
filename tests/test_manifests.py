import csv
import hashlib
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import draw_sample as ds


def manifest(name):
    return {path: digest for digest, path in (line.split("  ", 1) for line in (ROOT / name).read_text().splitlines() if line)}


def tracked():
    """Files that are, or would be, committed: tracked plus untracked files git does not ignore."""
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return {f for f in out.split() if (ROOT / f).is_file()}


class ManifestTests(unittest.TestCase):
    def test_public_manifest_verifies_in_a_clean_clone(self):
        public, files = manifest("SHA256SUMS"), tracked()
        self.assertTrue(public)
        for path, digest in public.items():
            with self.subTest(path=path):
                self.assertFalse(path.startswith("data/raw/"))
                self.assertIn(path, files)
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)

    def test_restricted_manifest_lists_only_untracked_raw_sources(self):
        restricted, files = manifest("SHA256SUMS.restricted"), tracked()
        self.assertEqual(len(restricted), 3)
        for path in restricted:
            self.assertTrue(path.startswith("data/raw/"))
            self.assertNotIn(path, files)
        self.assertFalse([f for f in files if f.startswith("data/raw/")])

    def test_script_hashes_agree_with_the_manifests(self):
        both = {**manifest("SHA256SUMS"), **manifest("SHA256SUMS.restricted")}
        for path, digest in list(ds.FRAMES.values()) + list(ds.RAW.values()):
            self.assertEqual(both[str(path.relative_to(ROOT))], digest)

    @unittest.skipUnless(all(p.exists() for p, _ in ds.RAW.values()), "restricted sources not present")
    def test_restricted_sources_match_when_present(self):
        for path, digest in manifest("SHA256SUMS.restricted").items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)


class PrivacyTests(unittest.TestCase):
    PATTERNS = {
        "email address": r"[\w.+-]+@[\w-]+\.[\w.-]+",
        "access token": r"gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}",
        "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    }

    def test_public_files_hold_no_contact_details_or_secrets(self):
        for path in sorted(tracked()):
            if Path(path).suffix in (".xlsx", ".pdf", ".png"):
                continue
            text = (ROOT / path).read_text(encoding="utf-8", errors="replace")
            for label, pattern in self.PATTERNS.items():
                with self.subTest(path=path, check=label):
                    self.assertIsNone(re.search(pattern, text))

    def test_withheld_recipient_stays_withheld(self):
        with open(ROOT / "data/sample/secondary_records.csv", encoding="utf-8", newline="") as f:
            row = next(r for r in csv.DictReader(f) if r["record_id"] == "52158")
        self.assertEqual(row["recipient"], "[farm partnership, not named]")


if __name__ == "__main__":
    unittest.main()
