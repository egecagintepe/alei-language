"""Source-only Alei training export must be deterministic and provenance-safe."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/export_alei_dataset.py"


class DatasetExportTests(unittest.TestCase):
    def run_export(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              cwd=ROOT, capture_output=True, text=True, check=False)

    def test_stdout_records_are_attested_and_not_a_blind_benchmark(self):
        result = self.run_export()
        self.assertEqual(result.returncode, 0, result.stderr)
        records = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(len(records), 101)
        self.assertEqual(len({r["id"] for r in records}), 101)
        self.assertTrue(all(r["data_partition"] == "open_development" for r in records))
        self.assertTrue(all(r["language_version"] == "1.0" for r in records))
        self.assertTrue(all(r["blind_evaluation_eligible"] is False for r in records))
        self.assertTrue(all(r["independently_verified"] is False for r in records))
        self.assertTrue(all(r["review_provenance"] == "assistant_annotation_only" for r in records))
        self.assertEqual(records[0]["input"], "Alei!")
        self.assertEqual(records[0]["target_translation_tr"], "Merhaba!")

    def test_byte_identical_export_and_check(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "alei.jsonl"
            first = self.run_export("--output", dest)
            self.assertEqual(first.returncode, 0, first.stderr)
            a = dest.read_bytes()
            self.assertTrue(a.endswith(b"\n"))
            self.assertEqual(self.run_export("--output", dest, "--check").returncode, 0)
            self.assertEqual(self.run_export("--output", dest).returncode, 0)
            self.assertEqual(dest.read_bytes(), a)
            dest.write_bytes(a + b"\n")
            self.assertNotEqual(self.run_export("--output", dest, "--check").returncode, 0)

    def test_check_requires_output(self):
        result = self.run_export("--check")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
