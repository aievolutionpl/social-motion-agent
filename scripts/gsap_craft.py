"""Curated official GSAP guidance and an original seekable vertical film."""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

import studio_core as core

REFERENCE = core.ROOT / "skills/creative-director/references/gsap-official"
DEMO = core.ROOT / "examples/gsap-motion/index.html"
HELPER = core.ROOT / "templates/gsap-motion.js"
PLUGINS = ("gsap.min.js", "SplitText.min.js", "DrawSVGPlugin.min.js", "MorphSVGPlugin.min.js")
RECIPES = (
    {"id": "masked-type", "technique": "SplitText + explicit fromTo/stagger", "demo": True},
    {"id": "svg-draw", "technique": "DrawSVGPlugin + finite timeline", "demo": True},
    {"id": "shape-morph", "technique": "MorphSVGPlugin + labelled transition", "demo": True},
    {"id": "camera-focus", "technique": "Transform-only focus and scale", "demo": True},
    {"id": "match-cut", "technique": "Precomputed FLIP geometry or explicit transform states", "demo": False},
    {"id": "path-motion", "technique": "MotionPathPlugin + explicit seekable time", "demo": False},
)


def status():
    manifest = core.read(REFERENCE / "source.json")
    checks = []
    for entry in manifest["files"]:
        path = core.local(REFERENCE, entry["path"])
        raw = path.read_bytes()
        blob_sha = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
        checks.append({"path": entry["path"], "matches_upstream_blob": blob_sha == entry["git_blob_sha"]})
    runtime = core.ROOT / "node_modules/gsap/dist"
    plugins = {name: (runtime / name).is_file() for name in PLUGINS}
    return {"source": manifest["repository"], "commit": manifest["commit"], "license": manifest["license"],
            "references": checks, "source_verified": all(c["matches_upstream_blob"] for c in checks),
            "recipes": RECIPES, "local_runtime_files": plugins,
            "runtime_verified": False, "rendered": False}


def create_demo():
    from demo import create_demo as standard_demo

    runtime = core.ROOT / "node_modules/gsap/dist"
    missing = [name for name in PLUGINS if not (runtime / name).is_file()]
    if missing:
        raise ValueError("Install the existing pinned dependencies with npm ci; missing: " + ", ".join(missing))
    folder = standard_demo("9:16")
    job = core.read(folder / "job.json")
    job.update(title="GSAP Motion Craft demo", synthetic_demo=True)
    core.write(folder / "job.json", job)
    brief = core.read(folder / "brief.json")
    brief.update(goal="Demonstrate deterministic GSAP word reveal, SVG draw and morph",
                 direction="Original continuous typographic composition with one red-orange shape",
                 cta="Explore the motion craft toolkit")
    core.write(folder / "brief.json", brief)
    core.write(folder / "storyboard.json", {"scenes": [
        {"id": "motion-craft", "visual": "One continuous world: masked words, drawn path, morph and closing text",
         "duration_sec": 8, "asset_ids": []}
    ]})
    source = folder / "source"
    shutil.copyfile(DEMO, source / "index.html")
    shutil.copyfile(HELPER, source / "gsap-motion.js")
    for name in PLUGINS:
        shutil.copyfile(runtime / name, source / name)
    (source / "script.md").write_text("# Synthetic demo\n\nMotion has rhythm. Every move has a reason.\n",
                                     encoding="utf-8")
    (folder / "HANDOFF.md").write_text("# Handoff\n\nOriginal silent demo. No client footage or approval. "
                                      "Inspect frame sequence and actual rendered MP4 before delivery.\n", encoding="utf-8")
    return folder


def add_parsers(sub):
    p = sub.add_parser("gsap", help="Official GSAP skills and deterministic motion craft demo")
    actions = p.add_subparsers(dest="gsap_action", required=True)
    actions.add_parser("list", help="List recipes and check imported reference integrity")
    demo = actions.add_parser("demo", help="Create an original 8-second vertical demo job")
    demo.add_argument("--render", action="store_true", help="Render locally via existing HyperFrames adapter")


def run(args, emit):
    if args.gsap_action == "list":
        report = status()
        emit(report)
        return int(not report["source_verified"])
    folder = create_demo()
    result = {"job": str(folder), "source": str(folder / "source/index.html"), "synthetic_demo": True,
              "rendered": False, "reviewed": False, "published": False}
    if args.render:
        from hyperframes_adapter import render
        from film_variants import after_render
        result.update(after_render(folder, render(folder, "gsap-craft", "draft")))
        result["rendered"] = True
    emit(result)
    return int(args.render and not result["probe_passed"])
