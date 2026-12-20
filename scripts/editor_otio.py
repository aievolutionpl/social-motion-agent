"""Export a registered assembly as editable OTIO JSON, without changing the job."""
from fractions import Fraction
from functools import cache
import os
from pathlib import Path
from urllib.parse import quote
import uuid

import studio_core as core
from editor_workspace import number, probe


def _time(value, fps):
    return {"OTIO_SCHEMA": "RationalTime.1", "value": float(value), "rate": fps}


def _range(start, length, fps):
    return {"OTIO_SCHEMA": "TimeRange.1", "start_time": _time(start, fps), "duration": _time(length, fps)}


def _clip(asset, start, length, available, fps, **metadata):
    ref = {"OTIO_SCHEMA": "ExternalReference.1", "target_url": asset["url"],
           "available_range": _range(0, available, fps) if available is not None else None}
    return {"OTIO_SCHEMA": "Clip.2", "name": asset["id"], "source_range": _range(start, length, fps),
            "media_references": {"DEFAULT_MEDIA": ref}, "active_media_reference_key": "DEFAULT_MEDIA",
            "metadata": {"social_motion_agent": {"sha256": asset["sha256"], **metadata}}}


def _track(name, children):
    return {"OTIO_SCHEMA": "Track.1", "name": name, "kind": "Video" if name == "Picture" else "Audio",
            "children": children}


def _duration(asset, kind, fps):
    stream = asset.get(kind)
    # Use the selected stream, never a container potentially padded by a longer audio track.
    # The decimal duration reported by ffprobe can lose microseconds on every music loop.
    if stream and stream.get("duration_ts") is not None and stream.get("time_base"):
        seconds = int(stream["duration_ts"]) * Fraction(stream["time_base"])
        if seconds > 0:
            return seconds * fps
    seconds = core.video_duration(stream) if stream else 0
    if not seconds:
        raise ValueError(f"Missing {kind} stream or unverifiable duration: {asset['id']}")
    return Fraction(str(seconds)) * fps


def _audio(asset, start, length, fps, *, loop=False):
    """Retain sub-frame audio durations so rounding each music repeat cannot accumulate drift."""
    items = []
    if asset:
        available = _duration(asset, "audio", fps)
        if loop and length > 10000 * available:
            raise ValueError("Music would require more than 10000 repeats")
        while length and start < available:
            take = min(length, available - start)
            items.append(_clip(asset, start, take, available, fps))
            length -= take
            if not loop:
                break
    if length:
        items.append({"OTIO_SCHEMA": "Gap.1", "source_range": _range(0, length, fps)})
    return items


def export_otio(folder: Path) -> dict:
    folder = folder.resolve()
    job, timeline, manifest = (core.read(core.local(folder, name)) for name in
                               ("job.json", "timeline.json", "assets.json"))
    clips = timeline.get("clips") if isinstance(timeline, dict) else None
    fps = job["fps"]
    if type(fps) is not int or fps <= 0 or not isinstance(clips, list) or not clips:
        raise ValueError("OTIO requires positive integer job fps and a non-empty assembly timeline")
    audio = timeline.get("audio", {})
    if not isinstance(audio, dict) or not all(isinstance(c, dict) for c in clips):
        raise ValueError("Audio and each clip must be JSON objects")
    gain = number(audio.get("music_gain", .12))
    if not 0 <= gain <= 1:
        raise ValueError("music_gain outside 0..1")
    assets = {a["id"]: a for a in manifest["items"]}
    target = core.local(folder, f"notes/assembly-{uuid.uuid4().hex[:12]}.otio", exists=False)

    @cache
    def media(key):
        if key not in assets:
            raise ValueError(f"Unknown asset: {key}")
        item = assets[key]
        path = core.local(folder, item["path"])
        if core.sha(path) != item["sha256"]:
            raise ValueError(f"Asset changed since registration: {key}")
        streams = probe(path)["streams"]
        relative = Path(os.path.relpath(path, target.parent)).as_posix()
        return {"id": key, "sha256": item["sha256"], "url": quote(relative),
                "still": path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp"),
                "video": next((s for s in streams if s["codec_type"] == "video"
                               and not s.get("disposition", {}).get("attached_pic")), None),
                "audio": next((s for s in streams if s["codec_type"] == "audio"), None)}

    picture, camera = [], []
    elapsed = Fraction(0)
    for clip in clips:
        asset = media(clip["asset_id"])
        start, duration = number(clip.get("in_sec", 0)), number(clip["duration_sec"])
        if not asset["video"] or clip.get("fit") not in ("cover", "contain") or start < 0 or duration <= 0:
            raise ValueError("Invalid picture source, fit or time range")
        # Quantize boundaries so four quarter-second clips at 30 fps add up to 30 frames.
        before = round(elapsed * fps)
        elapsed += Fraction(str(duration))
        length = round(elapsed * fps) - before
        offset = 0 if asset["still"] else round(Fraction(str(start)) * fps)
        if length <= 0:
            raise ValueError("A clip collapses to zero frames at the job frame rate")
        available = None if asset["still"] else _duration(asset, "video", fps)
        if available is not None and offset + length > available + Fraction(fps, 1000000):
            raise ValueError(f"Clip exceeds video stream: {asset['id']}")
        picture.append(_clip(asset, offset, length, available, fps, fit=clip["fit"]))
        keep = clip.get("keep_audio", True)
        if not isinstance(keep, bool):
            raise ValueError("keep_audio must be a boolean")
        source = asset if keep and asset["audio"] and not asset["still"] else None
        camera.extend(_audio(source, offset, length, fps))

    total = round(elapsed * fps)
    if abs(elapsed - Fraction(str(number(job["duration_sec"])))) * fps > 1:
        raise ValueError("Clip durations must match job.duration_sec")
    tracks = [_track("Picture", picture)]
    if any(item["OTIO_SCHEMA"] == "Clip.2" for item in camera):
        tracks.append(_track("Camera", camera))
    for role in ("voice", "music"):
        if audio.get(role):
            items = _audio(media(audio[role]), 0, total, fps, loop=role == "music")
            tracks.append(_track(role.title(), items))

    warnings = [
        "Assembly cuts only. Check frame rounding, still holds and media relinking. Preserve notes/ and assets/ together.",
        "Fit and music gain are metadata. Rebuild framing, effects, animation, ducking and loudness in the editor.",
    ]
    metadata = {"width": job["width"], "height": job["height"], "music_gain": gain, "warnings": warnings}
    document = {"OTIO_SCHEMA": "Timeline.1", "name": job["title"], "global_start_time": _time(0, fps),
                "metadata": {"social_motion_agent": metadata},
                "tracks": {"OTIO_SCHEMA": "Stack.1", "name": "tracks", "children": tracks}}
    core.write(target, document)
    return {"path": target.relative_to(folder).as_posix(), "sha256": core.sha(target), "fps": fps,
            "duration_frames": total, "tracks": [t["name"] for t in tracks], "warnings": warnings}
