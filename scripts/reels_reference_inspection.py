"""Bounded, local visual evidence for Reels reference adaptation; no semantic inference."""
import html
import math
import re
from pathlib import Path

import studio_core as core
from editor_workspace import GALLERY_STYLE, probe, run, version_dir


def _finite(value, label, minimum, maximum):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not minimum <= value <= maximum):
        raise ValueError("Invalid " + label)
    return float(value)


def inspect(folder, asset, *, samples=6, max_seconds=120, threshold=.35):
    """Inspect already authorized, registered media; caller verifies declared rights."""
    if type(samples) is not int or not 3 <= samples <= 12:
        raise ValueError("Choose 3–12 sample frames")
    max_seconds = _finite(max_seconds, "scan duration (1–300 seconds)", 1, 300)
    threshold = _finite(threshold, "scene threshold (.10–.90)", .10, .90)
    source = core.local(folder, asset["path"])
    if core.sha(source) != asset["sha256"]:
        raise ValueError("Registered reference changed")
    info = probe(source)
    video = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if not video:
        raise ValueError("Reference needs a video stream, not attached cover art")
    duration = core.video_duration(video)
    duration_basis = "video stream"
    if not duration:
        try:
            duration = float(info.get("format", {}).get("duration", 0))
        except (TypeError, ValueError):
            duration = 0
        duration_basis = "container fallback; may include audio-only tail"
    if not math.isfinite(duration) or duration <= .05:
        raise ValueError("Cannot determine reference duration")
    scan_sec = min(duration, max_seconds)
    # Use input duration to bound decoding. FFmpeg scene scores are candidates,
    # not a claim of actual edit boundaries (flashes and fast motion may score).
    cuts = run(["ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-t", str(scan_sec),
                "-i", str(source), "-map", f"0:{video['index']}", "-an",
                "-vf", f"select='gt(scene,{threshold})',showinfo",
                "-f", "null", "-"]).stderr
    detected = sorted(set(float(t) for t in re.findall(r"pts_time:([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)", cuts)
                          if 0 < float(t) < scan_sec))
    cut_count = len(detected)
    detected = detected[:100]
    boundaries = [0.0, *detected] + ([scan_sec] if cut_count == len(detected) else [])
    intervals = [{"start_sec": a, "end_sec": b, "duration_sec": round(b-a, 6)}
                 for a, b in zip(boundaries, boundaries[1:])]
    # Sample the centre of intervals if they fit, otherwise sample uniformly.
    # A sample is an actual decoded frame at the requested seek position; its
    # exact decoded PTS is not claimed. The cut timestamps come from showinfo.
    times = ([(item["start_sec"] + item["end_sec"]) / 2 for item in intervals]
             if 2 <= len(intervals) <= samples and cut_count == len(detected) else [])
    for t in (scan_sec * (i + .5) / samples for i in range(samples)):
        if len(times) >= samples:
            break
        if all(abs(t - known) > 1e-6 for known in times):
            times.append(t)
    # Ensure an exact requested count even when interval and uniform midpoints coincide.
    if len(times) < samples:
        for i in range(samples * 2):
            t = scan_sec * (i + .5) / (samples * 2)
            if all(abs(t - known) > 1e-6 for known in times):
                times.append(t)
            if len(times) == samples:
                break
    times.sort()
    dest = version_dir(folder, "reels-reference")
    frames = []
    try:
        for i, t in enumerate(times):
            path = dest / f"frame-{i+1:02d}.jpg"
            seek = t
            for attempt in range(2):
                run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{seek:.6f}", "-i", str(source),
                     "-map", f"0:{video['index']}", "-frames:v", "1", "-vf", "scale=480:-2",
                     "-threads", "1", "-n", str(path)])
                if path.is_file() and path.stat().st_size:
                    break
                # Container duration can exceed the last decodable video frame.
                # Retry from the start and disclose the actual requested fallback seek.
                path.unlink(missing_ok=True)
                seek = 0.0
            else:
                raise ValueError("No decoded frame at requested reference position")
            frames.append({"requested_sec": round(t, 6), "seek_sec": round(seek, 6),
                           "path": path.relative_to(folder).as_posix(), "sha256": core.sha(path)})
        if core.sha(source) != asset["sha256"]:
            raise ValueError("Reference changed during inspection; discard the evidence")
    except Exception:
        # Do not publish an incomplete report; partial local samples are not evidence.
        import shutil
        shutil.rmtree(dest)
        raise
    report = {
        "schema_version": 1, "kind": "reels_reference_inspection",
        "reference_asset_id": asset["id"], "reference_sha256": asset["sha256"],
        "authorized_for_analysis": True, "rights_verified": False,
        "source": asset["source"], "declared_rights": asset["rights"],
        "duration_sec": duration, "duration_basis": duration_basis, "scan_sec": scan_sec,
        "partial_scan": scan_sec < duration, "width": video.get("width"), "height": video.get("height"),
        "avg_frame_rate": video.get("avg_frame_rate"), "has_audio": any(
            s.get("codec_type") == "audio" for s in info.get("streams", [])),
        "scene_threshold": threshold, "candidate_cut_count": cut_count,
        "candidate_cuts_sec": detected, "candidate_cuts_truncated": cut_count > len(detected),
        "candidate_intervals": intervals,
        "samples": frames, "sample_timing": "requested seek time; exact frame PTS not asserted",
        "semantic_analysis": False, "beat_analysis": False, "rendered": False, "approved": False,
        "limitations": ["FFmpeg scene-score candidates may be flashes or fast motion, not edits.",
                        "Inspect frames and listen to source before interpreting style.",
                        "No automatic speaker, caption, typography, audio-onset or engagement analysis."],
    }
    report_path = dest / "inspection.json"
    core.write(report_path, report)
    cards = []
    for frame in frames:
        name = Path(frame["path"]).name
        cards.append(f'<section><figure><img width="480" alt="Reference frame" src="{name}">'
                     f'<figcaption>Seek {frame["seek_sec"]:.3f} s (target {frame["requested_sec"]:.3f} s)</figcaption></figure></section>')
    summary = html.escape(
        f'{scan_sec:.2f} s inspected; {cut_count} candidate cuts; audio present: {report["has_audio"]}.'
        + (" Partial scan." if report["partial_scan"] else ""))
    (dest / "index.html").write_text(
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Reels reference evidence</title>' + GALLERY_STYLE +
        '<h1>Reference contact sheet</h1><p>' + summary +
        ' Candidate cuts and requested seeks only; inspect the source to infer style.</p><main>' +
        ''.join(cards) + '</main><p>Not an exported or approved reel.</p>', encoding="utf-8")
    return {"report": report_path.relative_to(folder).as_posix(), "report_sha256": core.sha(report_path),
            "gallery": (dest / "index.html").relative_to(folder).as_posix(),
            "inspection": report, "rendered": False, "approved": False}


def bind_report(folder, ref, asset):
    """Validate a job-local report and its sampled files, without certifying human observations."""
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        raise ValueError("inspection_report requires path and sha256")
    value = ref.get("path")
    if not isinstance(value, str) or not re.fullmatch(r"previews/reels-reference-[0-9a-f]{10}/inspection\.json", value):
        raise ValueError("Expected a job-local Reels inspection report")
    path = core.local(folder, value)
    if core.sha(path) != ref.get("sha256"):
        raise ValueError("Inspection report SHA-256 missing or stale")
    report = core.read(path)
    if (not isinstance(report, dict) or type(report.get("schema_version")) is not int or report.get("schema_version") != 1 or report.get("kind") != "reels_reference_inspection"
            or report.get("reference_asset_id") != asset["id"]
            or report.get("reference_sha256") != asset["sha256"]
            or report.get("authorized_for_analysis") is not True
            or report.get("source") != asset["source"] or report.get("declared_rights") != asset["rights"]):
        raise ValueError("Inspection report does not match the reference")
    samples = report.get("samples")
    if not isinstance(samples, list) or not 1 <= len(samples) <= 12:
        raise ValueError("Invalid sampled reference frames")
    for sample in samples:
        if not isinstance(sample, dict) or not isinstance(sample.get("path"), str):
            raise ValueError("Invalid sampled reference frame")
        frame = Path(sample["path"])
        if frame.parent != Path(value).parent or not re.fullmatch(r"frame-\d{2}\.jpg", frame.name):
            raise ValueError("Frame outside this inspection")
        if core.sha(core.local(folder, frame.as_posix())) != sample.get("sha256"):
            raise ValueError("Reference frame SHA-256 missing or stale")
    return {"path": value, "sha256": ref["sha256"]}
