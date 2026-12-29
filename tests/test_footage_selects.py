import tempfile
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import footage_selects as selects
import film_variants
import studio_core as core


def phrase(start, end, quote):
    return {"in_sec": start, "out_sec": end, "quote": quote}


class SelectTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.media = self.folder / "synthetic.mp4"
        self.media.write_bytes(b"identity fixture")
        self.asset = {"id": "a-test", "path": self.media.name, "sha256": core.sha(self.media)}
        core.write(self.folder / "assets.json", {"items": [self.asset]})

    def write(self, ranges, duration=30):
        core.write(self.folder / "notes/transcripts/a-test.json", {
            "asset_id": self.asset["id"], "sha256": self.asset["sha256"],
            "duration_sec": duration, "ranges": ranges})

    def test_complete_thought_original_boundaries_and_pauses(self):
        ranges = [phrase(1, 2, "Ten model"), phrase(2.2, 3, "oszczędza czas."),
                  phrase(3.1, 4, "Następna myśl"), phrase(5, 6, "Dalsza treść.")]
        result = selects.thought_ranges(ranges)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["source_ranges"], ranges[:2])
        self.assertEqual(result[0]["quote"], "Ten model oszczędza czas.")
        self.assertEqual((result[0]["in_sec"], result[0]["out_sec"]), (1, 3))
        self.assertFalse(result[1]["thought_complete"])
        self.assertEqual(len(selects.thought_ranges([phrase(0, 14, "long"), phrase(14, 16, "end.")])), 2)

    def test_duplicate_and_contrast_numeric_and_negated_claims(self):
        a = phrase(0, 2, "Model wykonuje szybkie testy projektu za 20 zł.")
        duplicate = phrase(3, 5, "Model wykonuje szybkie testy projektu za 20 zł.")
        numeric = phrase(6, 8, "Model wykonuje szybkie testy projektu za 30 zł.")
        negated = phrase(9, 11, "Model nie wykonuje szybkich testów projektu za 20 zł.")
        self.assertTrue(selects._duplicate(a, duplicate))
        self.assertFalse(selects._duplicate(a, numeric))
        self.assertFalse(selects._duplicate(a, negated))
        self.write([a, duplicate, numeric, negated])
        out = selects.shortlist(self.folder, "model")
        self.assertEqual(len(out["candidates"]), 3)
        self.assertEqual(out["suppressed_duplicates"], 1)
        self.assertTrue(all(x["thought_complete"] for x in out["candidates"]))
        self.assertIn("heuristic", out["scoring"])

    def test_rank_complete_context(self):
        self.write([phrase(0, 1, "Ale model"), phrase(3, 4, "Model daje gotowy wynik.")])
        out = selects.shortlist(self.folder, "model")
        best = out["candidates"][0]
        self.assertEqual(best["in_sec"], 3)
        self.assertEqual(best["clip"]["duration_sec"], 1)
        self.assertTrue(best["clip"]["keep_audio"])

    def test_reject_fabricated_invalid_or_stale_ranges(self):
        for ranges in [[phrase(0, float("nan"), "test.")], [phrase(1, 31, "test.")],
                       [phrase(2, 3, "test."), phrase(1, 2, "test.")], [phrase(True, 2, "test.")]]:
            self.write(ranges)
            with self.subTest(ranges=ranges), self.assertRaises(ValueError):
                selects.shortlist(self.folder)
        self.write([phrase(1, 2, "test.")])
        self.media.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            selects.shortlist(self.folder)

    def test_opening_does_not_quote_unplayed_tail(self):
        self.write([phrase(0, 2, "The model"), phrase(2.1, 5, "solves a difficult problem.")])
        with patch.object(film_variants, "probe", return_value={
            "streams": [{"codec_type": "video", "duration": "10"}], "format": {"duration": "10"}}):
            cut = film_variants.opening_sources(self.folder, "model")[0]
        self.assertEqual(cut["duration"], 3)
        self.assertEqual(cut["quote"], "The model")
        self.assertIn("skrócony", cut["reason"])
