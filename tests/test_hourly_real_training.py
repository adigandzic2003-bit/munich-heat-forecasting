import tempfile,json,unittest
from pathlib import Path
from scripts.hourly_real_training import require_release,digest

class RealTrainingGateTests(unittest.TestCase):
    def test_denied_and_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/"manifest.json").write_text("{}")
            p=root/"approval.json"
            p.write_text(json.dumps({"status":"PENDING"}))
            with self.assertRaises(ValueError): require_release(root,p)
            p.write_text(json.dumps({"status":"REVIEWED_RETROSPECTIVE_CORE_APPROVED","feature_manifest_sha256":"wrong","operational_ready":False}))
            with self.assertRaises(ValueError): require_release(root,p)
            p.write_text(json.dumps({"status":"REVIEWED_RETROSPECTIVE_CORE_APPROVED","feature_manifest_sha256":digest(root/"manifest.json"),"operational_ready":False}))
            require_release(root,p)
