import json
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import reels_director as reels
import studio_core as core


class ReelsPlannerTests(unittest.TestCase):
    def test_six_recipes_have_distinct_ids_and_fallbacks(self):
        rows = reels.recipes()
        self.assertEqual(len(rows), 6)
        self.assertEqual(len({r["id"] for r in rows}), 6)
        for r in rows:
            self.assertTrue(r["needs"] and r["fallback"] and r["avoid"])
            self.assertEqual(len(r["build"]), 3)
            for route in r["routes"]:
                self.assertIn(route, core.routes())

    def test_plan_contiguous_and_no_delivery_claim(self):
        for duration in (10, 15, 20.25, 90):
            for r in reels.recipes():
                with self.subTest(duration=duration, recipe=r["id"]):
                    p = reels.plan("Show the actual result", duration, recipe=r["id"], language="en")
                    self.assertEqual(p["primary"]["id"], r["id"])
                    self.assertNotEqual(p["primary"]["id"], p["alternative"]["id"])
                    self.assertEqual(len(p["hook_angles"]), 3)
                    self.assertEqual(p["beats"][0]["start_frame"], 0)
                    self.assertLessEqual(p["beats"][0]["end_sec"], 2)
                    self.assertEqual(p["beats"][-1]["end_frame_exclusive"], p["total_frames"])
                    for i, beat in enumerate(p["beats"]):
                        self.assertLess(beat["start_frame"], beat["end_frame_exclusive"])
                        if i:
                            self.assertEqual(p["beats"][i-1]["end_frame_exclusive"], beat["start_frame"])
                    self.assertFalse(p["rendered"] or p["approved"] or p["published"])
                    self.assertEqual([b["start_frame"] for b in p["beats"]], [b["start_frame"] for b in p["alternative_beats"]])
                    self.assertEqual(len(p["alternative_beats"]), 4)

    def test_topic_and_invalid_inputs(self):
        self.assertEqual(reels.plan("Tutorial: automatyzacja workflow Codex")["primary"]["id"], "workflow-reveal")
        for value in (0, 9.9, 91, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                reels.plan("test", value)
        with self.assertRaises(ValueError):
            reels.plan("test", recipe="unknown")

    def test_safe_insets_at_job_resolution(self):
        p = reels.plan("demo", width=720, height=1280, safe_insets=(.1,.15,.2,.05))
        self.assertEqual(p["safe_area"]["pixel_rect"], {"x":36,"y":128,"width":576,"height":896})
        for bad in ((.5,.1,.4,.1), (float("nan"),0,0,0), (False,0,0,0), (0,0,0)):
            with self.subTest(insets=bad), self.assertRaises(ValueError):
                reels.plan("test", safe_insets=bad)

    def test_cli_and_standard_film_route(self):
        r = subprocess.run([sys.executable, "-S", str(ROOT / "studio.py"), "reels", "plan",
                            "demo produktu", "--recipe", "spatial-product"], capture_output=True,
                           encoding="utf-8", check=True, cwd=ROOT)
        self.assertEqual(json.loads(r.stdout)["primary"]["id"], "spatial-product")
        r = subprocess.run([sys.executable, "-S", str(ROOT / "studio.py"), "plan",
                            "20 s rolka na Instagram"], capture_output=True,
                           encoding="utf-8", check=True, cwd=ROOT)
        p = json.loads(r.stdout)
        self.assertEqual(p["route"], "shorts")
        self.assertIn("reels", p["next_commands"][0])


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.media = self.folder / "reference.mp4"
        # Synthetic bytes test identity and confinement, not video decoding.
        self.media.write_bytes(b"synthetic identity fixture")
        core.write(self.folder / "assets.json", {"items": [{"id": "a-test", "path": "reference.mp4",
                   "sha256": core.sha(self.media), "rights": "owned synthetic test", "source": "test fixture"}]})
        self.data = {"schema_version": 1, "reference_asset_id": "a-test",
                     "reference_sha256": core.sha(self.media), "authorized_for_analysis": True,
                     "observations": [{"aspect": "typography", "kind": "observed", "note": "large headline",
                                       "evidence": "manual inspection at 0:01"}],
                     "keep": ["type hierarchy"], "change": ["use original brand"]}

    def test_idempotent_versioned_reference_and_stale_media(self):
        core.write(self.folder / "input.json", self.data)
        first = reels.save_reference(self.folder, "input.json")
        self.assertEqual(first, reels.save_reference(self.folder, "input.json"))
        self.assertFalse(first["style"]["analysis_verified"])
        self.assertFalse(first["style"]["rights_verified"])
        self.data["change"] = ["use different brand colors"]
        core.write(self.folder / "input.json", self.data)
        second = reels.save_reference(self.folder, "input.json")
        self.assertNotEqual(first["profile"], second["profile"])
        self.assertTrue((self.folder / first["profile"]).is_file())
        self.media.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            reels.validate_reference(self.folder, self.data)

    def test_reject_unauthorized_wrong_hash_and_bad_observation(self):
        for change in ({"authorized_for_analysis": False}, {"reference_sha256": "0"*64},
                       {"observations": [{"aspect": "bad", "kind": "observed"}]},
                       {"reference_asset_id": "../outside"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                reels.validate_reference(self.folder, dict(self.data, **change))
        with self.assertRaises(ValueError):
            reels.save_reference(self.folder, "../outside.json")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class InspectionTests(unittest.TestCase):
    def test_real_synthetic_cut_evidence_and_integrity(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            media = folder / "reference.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin",
                "-f", "lavfi", "-i", "color=black:s=160x240:r=12:d=1",
                "-f", "lavfi", "-i", "color=white:s=160x240:r=12:d=1",
                "-f", "lavfi", "-i", "color=red:s=160x240:r=12:d=1",
                "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]",
                "-map", "[v]", "-c:v", "libx264", "-threads", "1", str(media)],
                check=True, capture_output=True)
            asset = {"id":"a-test", "path":media.name, "sha256":core.sha(media),
                "rights":"original synthetic", "source":"fixture"}
            core.write(folder / "assets.json", {"items":[asset]})
            with self.assertRaises(ValueError):
                reels.inspect_reference(folder, asset["id"])
            for opts in ({"samples": 13}, {"max_seconds": float("nan")}, {"threshold": .99}):
                with self.subTest(opts=opts), self.assertRaises(ValueError):
                    reels.inspect_reference(folder, asset["id"], authorized_for_analysis=True, **opts)
            result = reels.inspect_reference(folder, asset["id"], authorized_for_analysis=True, samples=6)
            report = result["inspection"]
            self.assertEqual(len(report["samples"]), 6)
            self.assertTrue(any(abs(t - 1) < .15 for t in report["candidate_cuts_sec"]))
            self.assertTrue(any(abs(t - 2) < .15 for t in report["candidate_cuts_sec"]))
            self.assertTrue((folder / result["gallery"]).is_file())
            self.assertFalse(report["semantic_analysis"] or report["beat_analysis"] or report["rights_verified"])
            evidence = {"path": result["report"], "sha256": result["report_sha256"]}
            data = {"schema_version":1, "reference_asset_id":asset["id"], "reference_sha256":asset["sha256"],
                    "authorized_for_analysis": True, "observations":[{"aspect":"rhythm","kind":"observed",
                    "note":"synthetic cuts", "evidence":"contact sheet"}],"keep":["timing"],"change":["palette"],
                    "inspection_report": evidence}
            self.assertEqual(reels.validate_reference(folder, data)["inspection_report"], evidence)
            with self.assertRaises(ValueError):
                reels.validate_reference(folder, dict(data, inspection_report=dict(evidence, sha256="0"*64)))
            frame = folder / report["samples"][0]["path"]
            self.assertEqual(core.sha(frame), report["samples"][0]["sha256"])
            frame.write_bytes(b"modified")
            with self.assertRaises(ValueError):
                reels.validate_reference(folder, data)


if __name__ == "__main__":
    unittest.main()
