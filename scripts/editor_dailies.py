"""Frame-specific review of a rendered file. Reports are advisory, never approval."""
from bisect import bisect_left
import math
import re
from statistics import median
import uuid

import editor_workspace as editor
from frame_cadence import inspect_cadence
import studio_core as core


def _onsets(path, timing):
    """Measure abrupt level rises on the first encoded mix, preserving stream offsets."""
    filters = ("aresample=16000:async=1,asetnsamples=n=80:p=0,"
               "astats=metadata=1:reset=1:measure_perchannel=none:measure_overall=RMS_level,"
               "ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=-")
    lines = editor.run(["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-copyts", "-i", str(path),
                        "-map", "0:a:0", "-af", filters, "-f", "null", "-"]).stdout.splitlines()
    if not lines or len(lines) % 2:
        raise ValueError("Missing or incomplete audio measurements")
    frames, recent = [], []
    last = -1
    for i in range(0, len(lines), 2):
        stamp = re.search(r"\bpts:\s*(-?\d+)\s", lines[i])
        if not stamp or not lines[i+1].startswith("lavfi.astats.Overall.RMS_level="):
            raise ValueError("Missing audio timestamp or RMS level")
        t = int(stamp[1]) / 16000 - timing["start_pts_sec"]
        level = float(lines[i+1].split("=", 1)[1])
        if math.isnan(level) or level == math.inf:
            raise ValueError("Invalid audio level")
        # 5 ms bins, 40 ms local baseline, 80 ms refractory interval per attack.
        if (-.005 < t < timing["frame_count"] / timing["fps"] and level >= -36
                and level - median(recent or [-math.inf]) >= 9 and t - last >= .08):
            last = t
            frame = max(0, math.floor(t * timing["fps"] + .5))
            frames.append(min(frame, timing["frame_count"] - 1))
        recent = recent[-7:] + [level]
    return sorted(set(frames))


def _markers(folder, source, identity, timing):
    if not source:
        return [{"frame": n, "label": "Możliwe cięcie"} for n in timing["cut_candidates"]]
    data = core.read(core.local(folder, source))
    if not isinstance(data, dict) or data.get("render_sha256") != identity:
        raise ValueError("Visual markers must match render_sha256")
    hits = data.get("hits")
    if not isinstance(hits, list) or not 1 <= len(hits) <= 2000:
        raise ValueError("Provide 1–2000 visual hits")
    valid = []
    for hit in hits:
        if (not isinstance(hit, dict) or type(hit.get("frame")) is not int
                or not 0 <= hit["frame"] < timing["frame_count"]
                or not isinstance(hit.get("label"), str) or not 1 <= len(hit["label"].strip()) <= 120):
            raise ValueError("Each hit needs an in-range zero-based frame and a short label")
        valid.append({"frame": hit["frame"], "label": hit["label"].strip()})
    return sorted(valid, key=lambda h: h["frame"])


def _compare(hit, onsets, fps):
    frame = hit["frame"]
    index = bisect_left(onsets, frame)
    neighbors = onsets[max(0, index-1):index+1]
    closest = min(neighbors, key=lambda n: abs(n - frame), default=None)
    delta = None if closest is None else closest - frame
    if delta is None or abs(delta) > fps / 2:
        closest, delta, status = None, None, "no_nearby_attack"
    else:
        status = "review_offset" if abs(delta) > 2 else "within_two_frames"
    return dict(hit, at_sec=round(frame / fps, 6), audio_frame=closest, delta_frames=delta, status=status)


def dailies(folder, render, source=None):
    path = core.local(folder, render)
    identity = core.sha(path)
    timing = inspect_cadence(path)
    hits = _markers(folder, source, identity, timing)
    media = editor.probe(path)
    audio = any(s["codec_type"] == "audio" for s in media["streams"])
    onsets, comparisons = [], []
    if not timing["constant_frame_rate"]:
        status = "unverified_frame_timing"
    elif not audio:
        status = "no_audio"
    else:
        onsets = _onsets(path, timing)
        comparisons = [_compare(hit, onsets, timing["fps"]) for hit in hits]
        status = "measured" if hits else "no_visual_hits"
    if core.sha(path) != identity:
        raise ValueError("Render changed during analysis")
    sync = {"status": status, "visual_source": "markers" if source else "scdet",
            "audio_attack_frames": onsets, "comparisons": comparisons,
            "note": "Level rises can be speech or noise. Cuts and attacks are candidates, not a beat grid. "
                    "Positive delta means audio later. Check the mix by ear."}
    cues = [{"at": item["start_sec"], "text": f'Powtórzenia klatek {item["start_frame"]}–{item["end_frame"]-1}'}
            for item in timing["review_ranges"]]
    for item in comparisons:
        if item["status"] != "within_two_frames":
            delta = item["delta_frames"]
            reason = "brak akcentu w pobliżu" if delta is None else f"dźwięk {delta:+d} kl."
            cues.append({"at": item["at_sec"], "text": f'{item["label"]} · {reason}'})
    # Chromium keeps positive MP4 presentation offsets. Frame indices start at first picture.
    for cue in cues:
        cue["at"] += max(0, timing["start_pts_sec"])
    review = editor.review(folder, path.relative_to(folder).as_posix(),
                           cues=sorted(cues, key=lambda c: c["at"]))
    if review["sha256"] != identity:
        raise ValueError("Render changed before review")
    name = f"notes/dailies-{identity[:12]}-{uuid.uuid4().hex[:8]}.json"
    report = {"render": render, "sha256": identity, "cadence": timing, "sync": sync,
              "report": name, "review_page": review["page"], "creative_approval": False}
    return editor.save(folder, name, report)
