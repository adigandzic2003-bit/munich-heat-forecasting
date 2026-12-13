import tempfile,unittest,json
from pathlib import Path
from scripts.aggregate_hourly_results import collect,EXPECTED,MODELS,sha
class AggregateTests(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual(len(EXPECTED),72)
    def test_missing_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"incomplete matrix"): collect(d,"hash")
    def test_complete_and_corrupt_matrix(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for delay,field,horizon in sorted(EXPECTED):
                p=root/f"{delay}-{field}-{horizon}";p.mkdir()
                (p/"model.joblib").write_bytes(b"fixture")
                (p/"predictions.parquet").write_bytes(b"fixture")
                metric={"n":20,"mae":1.,"rmse":2.,"bias":0.,"empirical_coverage":.9,"mean_interval_width":4.}
                pair={"delta_mae":0.,"ci95":[-1.,1.],"blocks":2}
                record={"delay":delay,"field":field,"horizon":horizon,"status":"RETROSPECTIVE_ASSUMED_DELAY_NOT_OPERATIONAL","manifest_sha256":"hash","model_sha256":sha(p/"model.joblib"),"predictions_sha256":sha(p/"predictions.parquet"),"test":{m:metric for m in MODELS},"sample_counts":{"test":20},"paired_ablations":{"physics_minus_plain":pair,"airport_minus_local":pair},"winner":"ridge","selected_variant":"plain"}
                (p/"result.json").write_text(json.dumps(record))
            a,b,c=collect(root,"hash")
            self.assertEqual((len(a),len(b),len(c)),(360,144,72))
            (p/"model.joblib").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError,"hash mismatch"): collect(root,"hash")
