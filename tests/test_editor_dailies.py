import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_core as core
from editor_dailies import dailies


class DailiesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.job = core.create_job("Frame review", "editing", "9:16", 2, "pl", Path(tmp.name))
        self.video = "renders/first cut.mkv"
        self.path = self.job / self.video
        self.source = "notes/hits.json"

    def movie(self, *, audio="sine=d=0.05,adelay=1200:all=1,apad=whole_dur=2", filters="null", audio_filter="anull"):
        args = ["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i",
                "color=black:s=96x160:r=30:d=1[a];color=white:s=96x160:r=30:d=1[b];[a][b]concat=n=2:v=1:a=0"]
        if audio:
            args += ["-f", "lavfi", "-i", audio, "-af", audio_filter, "-c:a", "pcm_s16le"]
        subprocess.run(args + ["-vf", filters, "-fps_mode", "passthrough", "-c:v", "libx264",
                               "-threads", "1", str(self.path)], check=True)

    def test_measured_cut_and_late_attack_without_approval(self):
        self.movie()
        before = core.fingerprint(self.job)
        report = dailies(self.job, self.video)
        self.assertEqual(report["cadence"]["cut_candidates"], [30])
        self.assertEqual(report["sync"]["audio_attack_frames"], [36])
        hit, = report["sync"]["comparisons"]
        self.assertEqual((hit["status"], hit["delta_frames"]), ("review_offset", 6))
        self.assertFalse(report["creative_approval"])
        self.assertEqual(core.read(self.job / report["report"]), report)
        self.assertEqual(report["sha256"], core.sha(self.path))
        page = (self.job / report["review_page"]).read_text(encoding="utf-8")
        self.assertIn(json.dumps("dźwięk +6 kl.")[1:-1], page)
        self.assertIn("first%20cut.mkv", page)
        self.assertEqual(core.fingerprint(self.job), before)
        self.assertFalse(core.read(self.job / "preview.json")["reviewed"])

    def test_manual_hits_exact_threshold_escaping_and_render_binding(self):
        self.movie()
        marks = {"render_sha256": core.sha(self.path),
                 "hits": [{"frame": n, "label": "</script><x>"} for n in (39, 34, 1)]}
        core.write(self.job / self.source, marks)
        report = dailies(self.job, self.video, self.source)
        self.assertEqual([(h["status"], h["delta_frames"]) for h in report["sync"]["comparisons"]],
                         [("no_nearby_attack", None), ("within_two_frames", 2), ("review_offset", -3)])
        self.assertNotIn("</script><x>", (self.job / report["review_page"]).read_text(encoding="utf-8"))
        for bad in ({"render_sha256": "other"}, {"hits": [{"frame": True, "label": "x"}]},
                    {"hits": [{"frame": 60, "label": "out"}]}):
            core.write(self.job / self.source, dict(marks, **bad))
            with self.assertRaises(ValueError):
                dailies(self.job, self.video, self.source)
        with self.assertRaises(ValueError):
            dailies(self.job, "../bad.mp4")

    def test_audio_timestamp_offset_and_silence(self):
        self.movie(audio="sine=sample_rate=48000:d=0.1", audio_filter="asetpts=PTS+1/TB")
        report = dailies(self.job, self.video)
        self.assertEqual(report["sync"]["audio_attack_frames"], [30])
        self.assertEqual(report["sync"]["comparisons"][0]["delta_frames"], 0)
        self.video = "renders/silent.mkv"
        self.path = self.job / self.video
        self.movie(audio="anullsrc=d=2")
        report = dailies(self.job, self.video)
        self.assertEqual(report["sync"]["audio_attack_frames"], [])
        self.assertEqual(report["sync"]["comparisons"][0]["status"], "no_nearby_attack")

    def test_delayed_video_seeks_use_player_time(self):
        self.movie(filters="setpts=PTS+1/TB", audio="anullsrc=d=3")
        report = dailies(self.job, self.video)
        self.assertEqual(report["cadence"]["start_pts_sec"], 1)
        self.assertEqual(report["sync"]["comparisons"][0]["at_sec"], 1)
        page = (self.job / report["review_page"]).read_text(encoding="utf-8")
        self.assertIn('"at": 2.0', page)

    def test_attack_in_last_half_frame_is_kept_but_audio_tail_is_excluded(self):
        self.movie(audio="sine=d=0.02,adelay=1990:all=1")
        self.assertEqual(dailies(self.job, self.video)["sync"]["audio_attack_frames"], [59])
        self.video = "renders/tail.mkv"
        self.path = self.job / self.video
        self.movie(audio="sine=d=0.02,adelay=2010:all=1")
        self.assertEqual(dailies(self.job, self.video)["sync"]["audio_attack_frames"], [])

    def test_no_audio_and_variable_frame_rate(self):
        self.movie(audio=None)
        sync = dailies(self.job, self.video)["sync"]
        self.assertEqual(sync["status"], "no_audio")
        self.assertFalse(sync["comparisons"])
        self.video = "renders/variable.mkv"
        self.path = self.job / self.video
        self.movie(filters="select='not(eq(n,20))'")
        sync = dailies(self.job, self.video)["sync"]
        self.assertEqual(sync["status"], "unverified_frame_timing")
        self.assertEqual(sync["comparisons"], [])
