import json
import tempfile
import unittest
from pathlib import Path
from scripts.hourly_acceptance import inspect

class AcceptanceTests(unittest.TestCase):
    def test_missing_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            result=inspect(d)
            self.assertFalse(result["scientific_ready"])
            self.assertFalse(result["checks"]["core_manifest"]["present"])
    def test_diagnostics_never_release(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"features").mkdir()
            (root/"synthetic").mkdir()
            for path,data in {
                "core_manifest.json":{"rows":298032},
                "features/manifest.json":{"scenarios":[{"assumed_delay_hours":delay,"splits":{f"h{h:02d}":{} for h in range(1,13)}} for delay in (1,2,6)]},
                "synthetic/results.json":{"status":"SYNTHETIC_ONLY_NOT_RESEARCH_EVIDENCE"},
                "source_probe.json":{"availability_verified":True}
            }.items():
                (root/path).write_text(json.dumps(data))
            result=inspect(root)
            self.assertTrue(result["checks"]["features"]["expected_horizons"])
            self.assertFalse(result["production_ready"])
            self.assertEqual(result["status"],"NOT_RELEASED")
