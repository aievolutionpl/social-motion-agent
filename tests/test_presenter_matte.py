from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_core as core
import walk_talk
from presenter_matte import matte


class MatteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = core.create_job("Matte", walk_talk.NAME, "9:16", 1, "pl", Path(tmp.name))
        walk_talk.prepare(self.folder)
        self.base = self.fixture("base", "testsrc2=s=96x160:r=30:d=1")

    def fixture(self, name, lavfi, vf="null"):
        source = self.folder / (name + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i", lavfi,
                        "-vf", vf, "-c:v", "libx264", "-threads", "1", "-fps_mode", "passthrough",
                        str(source)], check=True)
        return core.register_asset(self.folder, source, "synthetic", "fixture", "test")["id"]

    def test_mask_decodes_with_moving_alpha_and_bound_provenance(self):
        mask = self.fixture("mask", "color=black:s=96x160:r=30:d=1",
                            "geq=lum='if(lt(X,20+N*2),235,16)':cb=128:cr=128")
        spec = self.folder / "source/walk-talk.json"
        original = spec.read_bytes()
        result = matte(self.folder, self.base, mask=mask)
        self.assertEqual(result["frames_with_alpha_contrast"], 30)
        self.assertFalse(result["reviewed"])
        self.assertEqual(spec.read_bytes(), original)
        items = core.read(self.folder / "assets.json")["items"]
        self.assertEqual(items[-1]["matte"]["base_sha256"], items[0]["sha256"])
        self.assertEqual(items[-1]["matte"]["mask_sha256"], items[1]["sha256"])
        asset = walk_talk.media(self.folder, result["foreground_asset"], "foreground", 1, 30)
        self.assertFalse(asset["has_audio"])
        pixels = subprocess.check_output(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", str(asset["path"]),
                                          "-vf", "alphaextract", "-f", "rawvideo", "-pix_fmt", "gray", "-"])
        self.assertLess(pixels[48], 10)
        self.assertGreater(pixels[-48], 245)
        self.assertFalse(list((self.folder / "previews").iterdir()))
        if (core.ROOT / "node_modules/gsap/dist/gsap.min.js").is_file():
            data = core.read(spec)
            data.update(background_asset=mask, foreground_asset=result["foreground_asset"])
            core.write(spec, data)
            with self.assertRaisesRegex(ValueError, "different background"):
                walk_talk.compose(self.folder)
            data.update(background_asset=self.base,
                        accents=[{"start": 0, "end": 1, "text": "Ruch", "behind_subject": True}])
            core.write(spec, data)
            self.assertFalse(walk_talk.compose(self.folder)["reviewed"])

    def test_opaque_different_geometry_or_bad_timing_cannot_register(self):
        for name, video, vf in [
                ("opaque", "color=white:s=96x160:r=30:d=1", "null"),
                ("wrong", "color=black:s=80x160:r=30:d=1", "null"),
                ("short", "color=black:s=96x160:r=30:d=0.4", "null"),
                ("wrongfps", "color=black:s=96x160:r=25:d=1", "null"),
                ("vfr", "testsrc2=s=96x160:r=30:d=1", "select='not(eq(n,12))'"),
                ("copy", "testsrc2=s=96x160:r=30:d=1", "null")]:
            with self.subTest(name=name):
                mask = self.fixture(name, video, vf)
                before = core.fingerprint(self.folder)
                with self.assertRaises(ValueError):
                    matte(self.folder, self.base, mask=mask)
                self.assertEqual(core.fingerprint(self.folder), before)
                self.assertFalse(list((self.folder / "previews").iterdir()))

    def test_missing_mask_changed_base_and_bad_model(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            matte(self.folder, self.base)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            matte(self.folder, self.base, model=self.folder / "job.json")
        item = core.read(self.folder / "assets.json")["items"][0]
        (self.folder / item["path"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Changed registered asset"):
            matte(self.folder, self.base, mask="missing")
