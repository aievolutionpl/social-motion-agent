"""Integrity, CLI, real Chromium frames and HyperFrames regression for GSAP craft."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import gsap_craft
import studio_core as core
import motion_lint


class GSAPCraftTests(unittest.TestCase):
    def test_pinned_official_reference_integrity(self):
        report = gsap_craft.status()
        self.assertTrue(report["source_verified"], report["references"])
        self.assertEqual(len(report["references"]), 6)  # five skills and the MIT license
        self.assertEqual(len(report["recipes"]), 6)
        self.assertFalse(report["runtime_verified"])
        self.assertFalse(report["rendered"])

    def test_cli_and_static_contract(self):
        result = subprocess.run([sys.executable, "-S", str(ROOT / "studio.py"), "gsap", "list"],
                                cwd=ROOT, capture_output=True, encoding="utf-8", check=True)
        self.assertTrue(json.loads(result.stdout)["source_verified"])
        self.assertTrue(motion_lint.lint(gsap_craft.DEMO)["passed"])

    def make_job(self, keep_ci=False):
        if not shutil.which("node") or not all(gsap_craft.status()["local_runtime_files"].values()):
            self.skipTest("Install pinned npm dependencies to verify GSAP runtime")
        folder = gsap_craft.create_demo()
        if not (keep_ci and os.environ.get("CI")):
            self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        self.assertEqual(core.check_job(folder, "assets"), [])
        self.assertEqual(core.read(folder / "job.json")["format"], "9:16")
        return folder

    def test_real_browser_pixels_and_nonmonotonic_seek(self):
        folder = self.make_job()
        if subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT, capture_output=True).returncode:
            self.skipTest("Playwright is not installed")
        result = subprocess.run(["node", str(ROOT / "tests/gsap_craft_pixels.cjs"),
                                 str(folder / "source/index.html")],
                                cwd=ROOT, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + "\n" + result.stderr)

    def test_render_actual_hyperframes_mp4(self):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe") or not (ROOT / "node_modules/hyperframes/bin/hyperframes.mjs").is_file():
            self.skipTest("HyperFrames and FFmpeg are required for an actual MP4")
        folder = self.make_job(keep_ci=True)
        from hyperframes_adapter import render
        result = render(folder, "gsap-craft", "draft")
        self.assertTrue(result["probe_passed"], result)
        self.assertFalse(result["reviewed"])
        technical = core.read(folder / "technical.json")
        self.assertEqual((technical["width"], technical["height"]), (1080, 1920))
        self.assertAlmostEqual(technical["duration_sec"], 8, delta=.15)
        self.assertEqual(technical["fps"], 30)
        self.assertTrue((folder / result["render"]).is_file())


if __name__ == "__main__":
    unittest.main()
