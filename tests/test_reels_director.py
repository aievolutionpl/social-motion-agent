import json
from pathlib import Path
import subprocess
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

    def test_topic_and_invalid_inputs(self):
        self.assertEqual(reels.plan("Tutorial: automatyzacja workflow Codex")["primary"]["id"], "workflow-reveal")
        for value in (0, 9.9, 91, float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                reels.plan("test", value)
        with self.assertRaises(ValueError):
            reels.plan("test", recipe="unknown")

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


if __name__ == "__main__":
    unittest.main()
