import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ruch

AI_LOOK = """<script>
const tl = gsap.timeline({ paused: true });
tl.from('.a', { y: 24, opacity: 0, duration: 0.5, ease: 'power2.out' })
  .from('.b', { y: 24, opacity: 0, duration: 0.5, ease: 'power2.out' })
  .from('.c', { y: 24, opacity: 0, duration: 0.5, ease: 'power2.out' })
  .from('.d', { y: 24, opacity: 0, duration: 0.5, ease: 'power2.out', stagger: 0.08 });
window.__timelines = { main: tl };
</script><style>#stage { filter: blur(4px); }</style>"""


class RuchTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, "-S", str(ROOT / "studio.py"), "ruch", *args],
                              text=True, capture_output=True, cwd=ROOT)

    def test_curves_cover_profiles_and_master_rule(self):
        report = ruch.curves()
        self.assertTrue({"land", "heavy", "whip", "settle", "float", "pop", "exit", "bounce"} <= {c["id"] for c in report["curves"]})
        self.assertIn("chyba że to celowe", report["rule"])
        for curve in report["curves"]:
            low, high = curve["czas_s"]
            self.assertLess(low, high)

    def test_density_flags_seven_transitions_in_ten_seconds(self):
        crowded = ruch.density(10, events=9, transition_types=7, words=30)
        self.assertEqual(crowded["verdict"], "za gęsto")
        self.assertEqual(crowded["limits"]["max_transition_types"], 2)
        self.assertTrue(crowded["fixes"])
        calm = ruch.density(15, events=8, transition_types=3, words=18, emotion="spokój")
        self.assertEqual(calm["verdict"], "ok", calm)
        self.assertEqual(calm["emotion"], "spokoj")
        with self.assertRaises(ValueError):
            ruch.density(0, 1)
        with self.assertRaises(ValueError):
            ruch.density(10, 1, emotion="nuda")

    def test_lint_flags_ai_habits_and_passes_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.html"
            bad.write_text(AI_LOOK, encoding="utf-8")
            checks = {w["check"] for w in ruch.lint(bad)["warnings"]}
        self.assertEqual(checks, {"one-curve", "same-motion", "uniform-stagger", "frame-blur", "static-camera"})
        example = ruch.lint(ROOT / "examples/ruch/index.html")
        self.assertEqual(example["warnings"], [])
        self.assertGreaterEqual(example["metrics"]["distinct_curves"], 3)

    def test_cli(self):
        result = self.cli("density", "--duration", "6", "--events", "4", "--transitions", "2", "--words", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["verdict"], "ok")
        self.assertEqual(self.cli("curves").returncode, 0)
        self.assertNotEqual(self.cli("lint").returncode, 0)

    def test_skill_files_and_links_exist(self):
        skill = (ROOT / "skills/ruch/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: ruch\n"))
        for name in ("zasady", "przejscia", "gatunki-i-telefon", "dzwiek", "bledy"):
            self.assertIn(f"references/{name}.md", skill)
            self.assertTrue((ROOT / f"skills/ruch/references/{name}.md").is_file())
        errors = (ROOT / "skills/ruch/references/bledy.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^\d+\. \*\*", errors, re.MULTILINE)), 24)
        sfx = json.loads((ROOT / "SOUND EFFECTS/index.json").read_text(encoding="utf-8"))
        ids = {s["id"] for s in sfx["sounds"]}
        not_sounds = {"overlap", "duration", "probe"}
        for name in ("przejscia", "dzwiek"):
            text = (ROOT / f"skills/ruch/references/{name}.md").read_text(encoding="utf-8")
            for sound in set(re.findall(r"`([a-z0-9-]+)`", text)) - not_sounds:
                self.assertIn(sound, ids, f"{name}: nieznany dźwięk {sound}")

    def test_helpers_are_deterministic_and_physical(self):
        if not shutil.which("node"):
            self.skipTest("Node unavailable; helper test not run")
        script = r"""
const fs=require('fs'); const src=fs.readFileSync(process.argv[1],'utf8');
const h=new Function(src+';return {RUCH,leaderOffsets,overlap,speedAmount,cameraDrift,bounce,squashStretch,stepTime}')();
const off=h.leaderOffsets(1,6,{seed:3}); const gaps=off.slice(1).map((v,i)=>+(v-off[i]).toFixed(4));
const drift=[0,1,2,3,4].map(t=>h.cameraDrift(t,0,4,{s:1,x:0,y:0},{s:1.05,x:40,y:0}).x);
const air=h.bounce(1.1,0,{fall:.6}); const hit=h.bounce(0.6001,0,{fall:.6});
const ss=h.squashStretch(.3);
console.log(JSON.stringify({off,again:h.leaderOffsets(1,6,{seed:3}),gaps,drift,air,hit,vol:ss.sx*ss.sy,
  heavyDip:h.RUCH.heavy(.1),heavyEnd:h.RUCH.heavy(1),land:h.RUCH.land(1),
  fast:h.speedAmount(.5,0,1,h.RUCH.whip,{distance:600,peak:60}),slow:h.speedAmount(.5,0,4,h.RUCH.float,{distance:20,peak:60}),
  step:h.stepTime(.13,12), lag:h.overlap(.05,0,1,h.RUCH.land,{lagFrames:3})}));"""
        result = subprocess.run(["node", "-e", script, str(ROOT / "templates/motion-helpers.js")], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)
        self.assertEqual(out["off"], out["again"])
        self.assertGreater(len(set(out["gaps"])), 2, "odstępy muszą być nierówne")
        self.assertEqual(out["drift"], sorted(out["drift"]), "kamera nie może zawracać")
        self.assertEqual(out["air"]["squash"], 0, "brak ugięcia w locie")
        self.assertGreater(out["hit"]["squash"], 0.9)
        self.assertAlmostEqual(out["vol"], 1, places=6)
        self.assertLess(out["heavyDip"], 0)
        self.assertEqual((out["heavyEnd"], out["land"]), (1, 1))
        self.assertEqual(out["fast"], 1)
        self.assertEqual(out["slow"], 0)
        self.assertAlmostEqual(out["step"], 1 / 12)
        self.assertEqual(out["lag"], 0)


if __name__ == "__main__":
    unittest.main()
