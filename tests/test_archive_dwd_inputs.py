from pathlib import Path
import hashlib
import importlib.util
import pytest

spec = importlib.util.spec_from_file_location("archive_dwd_inputs", Path(__file__).resolve().parents[1] / "scripts" / "archive_dwd_inputs.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
EXPECTED, check_exact_archive, sha256_bytes = module.EXPECTED, module.check_exact_archive, module.sha256_bytes


def test_expected_archive_identity_is_explicit():
    assert set(EXPECTED) == {"01262", "03379", "05404"}
    assert all(filename.endswith("hist.zip") and len(digest) == 64 for filename, digest in EXPECTED.values())


def test_exact_archive_rejects_revised_data():
    with pytest.raises(ValueError, match="NOT the original input"):
        check_exact_archive("03379", b"revised DWD data")
    with pytest.raises(ValueError, match="Unknown station"):
        check_exact_archive("99999", b"irrelevant")
    assert sha256_bytes(b"abc") == hashlib.sha256(b"abc").hexdigest()