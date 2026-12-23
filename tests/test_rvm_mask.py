import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import rvm_mask as rvm


class RvmMaskTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.source, self.model, self.output = root / "test.mkv", root / "model.onnx", root / "mask.mkv"
        self.model.write_bytes(b"invalid weights")

    def video(self):
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=96x128:r=30",
                        "-frames:v", "3", "-c:v", "ffv1", str(self.source)], check=True)

    def run_mask(self, frames=3):
        rvm.generate_mask(self.source, self.model, self.output, 96, 128, 30, frames)

    def read_mask(self):
        return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(self.output),
                                        "-pix_fmt", "gray", "-f", "rawvideo", "pipe:1"])

    def test_rejects_unverified_weights_before_decode(self):
        with patch.object(rvm.subprocess, "Popen") as start, self.assertRaisesRegex(ValueError, "SHA-256"):
            self.run_mask()
        start.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_missing_optional_dependencies_explain_setup(self):
        digest = hashlib.sha256(self.model.read_bytes()).hexdigest()
        with patch.object(rvm, "MODEL_SHA256", digest), patch.dict(sys.modules, {"numpy": None}), \
                self.assertRaisesRegex(ValueError, "requirements-rvm.txt.*without -S"):
            self.run_mask()

    def test_pipes_preserve_frame_order_and_stop_at_requested_count(self):
        self.video()
        planes = [bytes([value]) * (96 * 128) for value in (0, 201)]
        with patch.object(rvm, "_predictor") as create:
            create.return_value.side_effect = planes
            self.run_mask(2)
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.run_mask()
        self.assertEqual(self.read_mask(), b"".join(planes))

    def test_short_input_leaves_no_mask(self):
        self.video()
        with patch.object(rvm, "_predictor", return_value=lambda rgb: rgb[::3]), \
                self.assertRaisesRegex(ValueError, "frame 3"):
            self.run_mask(4)
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(os.environ.get("SMA_RVM_MODEL") and not sys.flags.no_site,
                         "Optional RVM test requires SMA_RVM_MODEL and site packages")
    def test_official_cpu_model_smoke(self):
        self.video()
        self.model = Path(os.environ["SMA_RVM_MODEL"])
        self.run_mask()
        self.assertEqual(len(self.read_mask()), 96 * 128 * 3)
