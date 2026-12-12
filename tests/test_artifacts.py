"""Check that committed evidence is intact and agrees with executed source."""

import gzip
import hashlib
import json
from pathlib import Path
import unittest

import numpy as np
from ab_testing_lab.experiment import evaluate

ROOT = Path(__file__).resolve().parents[1]


class ArtifactTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads((ROOT / "docs/results.json").read_text())
        cls.archive = (ROOT / "docs/worlds.json.gz").read_bytes()
        cls.worlds = json.loads(gzip.decompress(cls.archive))

    def test_archive_integrity_and_counts(self):
        self.assertEqual(
            hashlib.sha256(self.archive).hexdigest(),
            self.summary["worlds_archive_sha256"],
        )
        self.assertEqual(len(self.worlds), self.summary["world_count"])
        for scenario in self.summary["summary"]:
            self.assertEqual(
                sum(w["scenario"] == scenario for w in self.worlds),
                self.summary["worlds_per_scenario"],
            )

    def test_recorded_worlds_reproduce(self):
        def compare(actual, expected):
            if isinstance(expected, dict):
                self.assertEqual(set(actual), set(expected))
                for key in expected:
                    compare(actual[key], expected[key])
            elif isinstance(expected, (int, float, list)) and not isinstance(
                expected, bool
            ):
                np.testing.assert_allclose(actual, expected, rtol=1e-7, atol=1e-9)
            else:
                self.assertEqual(actual, expected)

        for saved in (self.worlds[0], self.worlds[-1]):
            compare(evaluate(saved["seed"], saved["scenario"]), saved)

    def test_report_and_example_exist(self):
        self.assertIn("synthetic", (ROOT / "docs/RESULTS.md").read_text().lower())
        self.assertGreater((ROOT / "docs/summary.png").stat().st_size, 1000)
        self.assertGreater(
            (ROOT / "docs/example_observations.csv").stat().st_size, 1000
        )
