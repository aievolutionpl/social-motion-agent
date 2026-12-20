"""Turn a registered luma mask or local RVM inference into a Walk & Talk foreground."""
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import studio_core as core
import walk_talk
from editor_workspace import run


def _video(folder, asset_id, job):
    duration = job["duration_sec"]
    asset = walk_talk.media(folder, asset_id, "picture", duration, job["fps"])
    stream = asset["stream"]
    if asset["image"] or stream.get("disposition", {}).get("attached_pic"):
        raise ValueError("Matting requires moving video inputs")
    if (stream["width"] % 2 or stream["height"] % 2 or
            stream.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A") or
            any(side.get("rotation") for side in stream.get("side_data_list", []))):
        raise ValueError("Normalize rotation, square pixels and even dimensions before matting")
    # Validate actual presentation times. Average FPS alone can hide a skipped/late mask frame.
    try:
        rate = Fraction(stream["avg_frame_rate"])
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("Missing video frame rate") from exc
    if not 1 <= rate <= 240:
        raise ValueError("Invalid video frame rate")
    frames = math.ceil(duration * float(rate) - 1e-6)
    data = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                          "-read_intervals", f"%+{duration + 0.5}", "-show_frames", "-show_entries",
                          "frame=best_effort_timestamp_time", "-of", "json", str(asset["path"])]).stdout)
    times = [float(f["best_effort_timestamp_time"]) for f in data["frames"][:frames]]
    if len(times) != frames or any(not math.isfinite(t) or abs(t - i / rate) > .002
                                   for i, t in enumerate(times)):
        raise ValueError("Need full-length constant-rate video starting at zero. Normalize the base and mask together.")
    return asset, (stream["width"], stream["height"], rate, frames)


def _check_alpha(path, frames):
    # Native VP9 decoding can discard alpha. Measure the actual plane via libvpx.
    result = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-c:v", "libvpx-vp9",
                             "-i", str(path), "-vf", "alphaextract,scale=32:32:flags=area,format=gray",
                             "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                            capture_output=True, timeout=600)
    if result.returncode or len(result.stdout) != frames * 1024:
        raise ValueError("Inconsistent alpha stream. Check FFmpeg libvpx-vp9 support and frame timing.")
    mixed = 0
    for offset in range(0, len(result.stdout), 1024):
        pixels = result.stdout[offset:offset+1024]
        if min(pixels) < 64 and max(pixels) > 191:
            mixed += 1
    if not mixed:
        raise ValueError("No usable foreground/background contrast in decoded alpha. Check the mask or subject.")
    return mixed


def matte(folder: Path, base: str, *, mask=None, model=None):
    if bool(mask) == bool(model):
        raise ValueError("Supply exactly one registered --mask ID or local --model file")
    job = walk_talk.job(folder)
    source, geometry = _video(folder, base, job)
    width, height, rate, frames = geometry
    inputs = [source]
    details = {"base_id": base, "base_sha256": source["sha256"]}
    core.local(folder, "assets", exists=False)
    core.local(folder, "assets.json")
    with TemporaryDirectory(dir=core.local(folder, "previews", exists=False)) as temp:
        if mask:
            alpha, mask_geometry = _video(folder, mask, job)
            if alpha["sha256"] == source["sha256"] or geometry != mask_geometry:
                raise ValueError("Use a separate luma mask with matching dimensions, frame rate and length")
            inputs.append(alpha)
            mask_path = alpha["path"]
            details.update(mask_id=mask, mask_sha256=alpha["sha256"])
        else:
            import rvm_mask
            mask_path = Path(temp) / "mask.mkv"
            rvm_mask.generate_mask(source["path"], Path(model), mask_path, width, height, float(rate), frames)
            details.update(model="RVM MobileNetV3 FP32", model_sha256=rvm_mask.MODEL_SHA256)
        target = Path(temp) / "foreground.webm"
        # Align by validated frame index to avoid WebM millisecond rounding at 24/30/60 fps.
        clock = f"settb=expr={rate.denominator}/{rate.numerator},setpts=N"
        graph = (f"[0:v:0]{clock},format=yuv420p[base];[1:v:0]{clock},format=gray[matte];"
                 "[base][matte]alphamerge=shortest=1,format=yuva420p[out]")
        run(["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-n", "-i", str(source["path"]),
             "-i", str(mask_path), "-filter_complex", graph, "-map", "[out]", "-an", "-frames:v", str(frames),
             "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-cpu-used", "4",
             "-threads", "4", "-row-mt", "1", "-auto-alt-ref", "0", str(target)])
        mixed = _check_alpha(target, frames)
        if any(core.sha(item["path"]) != item["sha256"] for item in inputs):
            raise ValueError("Registered inputs changed during matting")
        parents = ", ".join(item["id"] for item in inputs)
        generated = core.register_asset(
            folder, target, f"Local FFmpeg matte from {parents}" + (" with RVM" if model else ""),
            f"Subject to the original terms of {parents}" + (" and RVM model terms" if model else ""),
            "Silent foreground for behind-subject text", matte=details)
    return {"foreground_asset": generated["id"], "background_asset": base, "path": generated["path"],
            "sha256": generated["sha256"], "frames": frames, "frames_with_alpha_contrast": mixed,
            "reviewed": False, "next": "Inspect edges in motion. Set both IDs in source/walk-talk.json before compose."}
