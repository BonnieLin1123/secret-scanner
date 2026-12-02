import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "secrets_scan.py")
FIXTURES = os.path.join(ROOT, "tests", "fixtures")


class SecretsScanTests(unittest.TestCase):
    def run_scanner(self, folder):
        return subprocess.run(
            [sys.executable, SCRIPT, folder],
            capture_output=True,
            text=True,
        )

    def test_finds_secrets_in_fixtures(self):
        result = self.run_scanner(FIXTURES)
        # Exit code 1 means "found something" — that's expected here.
        self.assertEqual(result.returncode, 1)
        self.assertIn("api_key", result.stdout)
        self.assertIn("password", result.stdout)
        self.assertIn("secret", result.stdout)
        self.assertIn("private_key_header", result.stdout)

    def test_masks_values_not_full_secret(self):
        result = self.run_scanner(FIXTURES)
        # The full fake key should never appear unmasked in the output.
        self.assertNotIn("AKIAFAKEFAKEFAKEFAKE", result.stdout)
        self.assertIn("****", result.stdout)

    def test_clean_folder_reports_nothing(self):
        # Use a real system temp directory (outside the repo) so this test
        # cleans up after itself without touching tests/fixtures/.
        with tempfile.TemporaryDirectory() as clean_dir:
            with open(os.path.join(clean_dir, "clean.py"), "w") as f:
                f.write("def add(a, b):\n    return a + b\n")
            result = self.run_scanner(clean_dir)
            self.assertEqual(result.returncode, 0)
            self.assertIn("No possible secrets found.", result.stdout)

    def test_missing_folder_errors_cleanly(self):
        result = self.run_scanner(os.path.join(FIXTURES, "does_not_exist"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Error", result.stderr)


if __name__ == "__main__":
    unittest.main()
