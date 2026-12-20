from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio_core as core
from editor_otio import export_otio


class OtioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = core.create_job("OTIO próba", "shorts", "9:16", 1, "pl", Path(temp.name))
        # Two seconds of sound must not mask a one-second video.
        self.video = self.asset("clip.mp4", "testsrc2=size=80x80:rate=30:duration=1",
                                "-f", "lavfi", "-i", "sine=duration=2", "-c:v", "libx264")
        self.clip = {"asset_id": self.video, "duration_sec": 1, "fit": "contain"}
        self.plan = self.folder / "timeline.json"

    def asset(self, name, source, *args):
        target = self.folder / "source" / name
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", source, *args,
                        "-threads", "1", str(target)], check=True)
        return core.register_asset(self.folder, target, "synthetic", "fixture", "testing")["id"]

    def test_video_camera_voice_looped_music_and_still(self):
        still = self.asset("still.png", "color=s=80x80", "-frames:v", "1")
        sound = self.asset("tone.wav", "sine=duration=0.35:sample_rate=48000")
        core.write(self.plan, {"clips": [
            dict(self.clip, duration_sec=.2, keep_audio=False),
            dict(self.clip, in_sec=.3, duration_sec=.5),
            {"asset_id": still, "fit": "cover", "duration_sec": .3}],
            "audio": {"voice": sound, "music": sound, "music_gain": .23}})
        fingerprint = core.fingerprint(self.folder)
        result = export_otio(self.folder)
        path = self.folder / result["path"]
        data = core.read(path)
        self.assertEqual(data["OTIO_SCHEMA"], "Timeline.1")
        self.assertEqual(data["metadata"]["social_motion_agent"]["music_gain"], .23)
        self.assertEqual(result["tracks"], ["Picture", "Camera", "Voice", "Music"])
        self.assertEqual(result["sha256"], core.sha(path))
        self.assertNotIn(str(self.folder), path.read_text(encoding="utf-8"))
        tracks = data["tracks"]["children"]
        picture, camera, voice, music = [track["children"] for track in tracks]
        self.assertEqual(picture[1]["source_range"]["start_time"]["value"], 9)
        self.assertEqual(picture[2]["metadata"]["social_motion_agent"]["fit"], "cover")
        self.assertEqual([i["OTIO_SCHEMA"] for i in camera], ["Gap.1", "Clip.2", "Gap.1"])
        self.assertEqual(camera[1]["source_range"], picture[1]["source_range"])
        self.assertEqual(voice[-1]["OTIO_SCHEMA"], "Gap.1")
        self.assertEqual([c["source_range"]["duration"]["value"] for c in music], [10.5, 10.5, 9])
        for track in tracks:
            self.assertEqual(sum(c["source_range"]["duration"]["value"] for c in track["children"]), 30)
            for clip in track["children"]:
                if clip["OTIO_SCHEMA"] == "Clip.2":
                    ref = clip["media_references"][clip["active_media_reference_key"]]
                    media = path.parent / unquote(ref["target_url"])
                    self.assertEqual(media.resolve().parent, self.folder / "assets")
                    self.assertEqual(core.sha(media), clip["metadata"]["social_motion_agent"]["sha256"])
        self.assertNotEqual(result["path"], export_otio(self.folder)["path"])
        self.assertEqual(result["sha256"], core.sha(path))
        self.assertEqual(core.fingerprint(self.folder), fingerprint)
        self.assertIsNone(core.read(self.folder / "job.json")["render"])

    def test_round_cumulative_boundaries(self):
        # Exactly one third of a second. Truncated decimal durations would leave an extra sliver.
        sound = self.asset("third.wav", "sine=sample_rate=48000,atrim=end_sample=16000")
        core.write(self.plan, {"clips": [dict(self.clip, duration_sec=.25, keep_audio=False)] * 4,
                               "audio": {"music": sound}})
        result = export_otio(self.folder)
        self.assertEqual(result["tracks"], ["Picture", "Music"])
        self.assertEqual(result["duration_frames"], 30)
        picture, music = core.read(self.folder / result["path"])["tracks"]["children"]
        self.assertEqual(sum(c["source_range"]["duration"]["value"] for c in picture["children"]), 30)
        self.assertEqual([c["source_range"]["duration"]["value"] for c in music["children"]], [10, 10, 10])

    def test_reject_invalid_or_unverified_media(self):
        for clip in [dict(self.clip, in_sec=.5), dict(self.clip, duration_sec=.2),
                     dict(self.clip, asset_id="unknown"), dict(self.clip, in_sec=float("nan"))]:
            core.write(self.plan, {"clips": [clip]})
            with self.subTest(clip=clip), self.assertRaises(ValueError):
                export_otio(self.folder)
        core.write(self.plan, {"clips": [self.clip]})
        manifest = core.read(self.folder / "assets.json")
        (self.folder / manifest["items"][0]["path"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            export_otio(self.folder)
        manifest["items"][0]["path"] = "../outside.mp4"
        core.write(self.folder / "assets.json", manifest)
        with self.assertRaises(ValueError):
            export_otio(self.folder)
        self.assertFalse(list(self.folder.rglob("*.otio")))
