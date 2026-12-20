import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import frame_cadence as cadence


class FrameCadenceTests(unittest.TestCase):
    def measure(self, rate, filters='null', suffix='.mp4'):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ('encoded sample' + suffix)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'lavfi', '-i',
                            f'testsrc2=size=320x180:rate={rate}:duration=1', '-vf', filters,
                            '-fps_mode', 'vfr', '-c:v', 'libx264', '-threads', '1', str(path)], check=True)
            return cadence.inspect_cadence(path)

    def test_24_in_60_preserves_source_pts_and_localizes_repeats_between_holds(self):
        report = self.measure(24, 'fps=60,tpad=start=30:stop=30,setpts=PTS+2/TB')
        self.assertEqual(report['start_pts_sec'], 2)
        self.assertTrue(report['constant_frame_rate'])
        self.assertEqual((report['fps'], report['frame_count']), (60, 120))
        event, = report['review_ranges']
        self.assertEqual((event['start_frame'], event['end_frame']), (30, 90))
        self.assertEqual((event['start_sec'], event['end_sec']), (.5, 1.5))
        self.assertEqual(event['repeat_count'], 36)
        self.assertEqual(event['estimated_motion_fps'], 24)
        self.assertEqual(sorted(event['sample_run_lengths'][:2]), [2, 3])

    def test_smooth_fractional_rate_with_rounded_timestamps(self):
        report = self.measure('60000/1001', suffix='.mkv')
        self.assertTrue(report['constant_frame_rate'])
        # Matroska writes the default frame duration rounded to nanoseconds.
        self.assertAlmostEqual(report['fps'], 60000 / 1001, delta=.001)
        self.assertEqual(report['review_ranges'], [])

    def test_vfr_does_not_imply_constant_timing_or_cadence(self):
        report = self.measure(60, "select='not(mod(n,2))+not(mod(n,3))'")
        self.assertFalse(report['constant_frame_rate'])
        self.assertEqual(report['frame_count'], 40)
        self.assertEqual(report['review_ranges'], [])
        self.assertIn('skipped', ' '.join(report['limitations']))

    def test_too_short_for_frame_comparison(self):
        with self.assertRaisesRegex(ValueError, 'at least two'):
            self.measure(1)
