"""Review candidates for repeated frames in an encoded video. No retiming."""

import math
import re
from fractions import Fraction
from itertools import groupby, pairwise
from pathlib import Path

from editor_workspace import probe, run


def _samples(path):
    # YDIF is the mean absolute luma change from the preceding decoded frame.
    # Keep original timestamps and sample before output frame-rate conversion.
    filters = ('settb=AVTB,scale=160:90:flags=area,format=yuv420p,scdet=threshold=12,'
               'metadata=mode=print:key=lavfi.scd.time:direct=1:file=-,signalstats,'
               'metadata=mode=print:key=lavfi.signalstats.YDIF:direct=1:file=-')
    lines = run(['ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-copyts', '-i', str(path),
                 '-map', '0:V:0', '-vf', filters, '-f', 'null', '-']).stdout.splitlines()
    if len(lines) < 4 or len(lines) % 2:
        raise ValueError('Cadence requires at least two complete decoded frames')
    stamps, changes, cuts = [], [], []
    for i in range(0, len(lines), 2):
        header = re.match(r'frame:\s*(\d+)\s+pts:\s*(-?\d+)\s', lines[i])
        if header and lines[i+1].startswith('lavfi.scd.time='):
            cuts.append(int(header[1]))
            continue
        if not header or int(header[1]) != len(stamps) or not lines[i+1].startswith('lavfi.signalstats.YDIF='):
            raise ValueError('Incomplete frame measurements or missing timestamp')
        stamp = int(header[2])
        delta = float(lines[i+1].split('=', 1)[1])
        if (stamps and stamp <= stamps[-1]) or not 0 <= delta <= 255:
            raise ValueError('Invalid video timestamp order or luma measurement')
        stamps.append(stamp)
        changes.append(delta)
    if len(stamps) < 2:
        raise ValueError('Cadence requires at least two complete decoded frames')
    return stamps, changes, cuts


def _timing(stream, stamps):
    # Some muxers omit the last packet duration, which skews avg_frame_rate.
    # Test the entire presentation grid, allowing one source tick for rounding.
    tick = float(Fraction(stream['time_base'])) * 1_000_000 + 2
    for field in ('r_frame_rate', 'avg_frame_rate'):
        try:
            fps = float(Fraction(stream.get(field, '0/1')))
        except (ValueError, ZeroDivisionError):
            continue
        if not math.isfinite(fps) or fps <= 0:
            continue
        tolerance = min(tick, 200_000 / fps)  # A coarse clock cannot excuse a missed frame.
        if all(abs(t - stamps[0] - i * 1_000_000 / fps) <= tolerance for i, t in enumerate(stamps)):
            return fps, True
    return (len(stamps) - 1) * 1_000_000 / (stamps[-1] - stamps[0]), False


def _ranges(changes, fps):
    # Re-encoding adds small differences even for repeated pictures. Require
    # contrast with a nearby change and cap the tolerance at half a luma unit.
    edges = [0]
    for i in range(1, len(changes)):
        peak = max(changes[max(0, i-3):i+4])
        if changes[i] > max(.03, min(.5, peak / 5)):
            edges.append(i)
    edges.append(len(changes))

    # Look for sustained 2–4 frame runs such as 3,2,3,2 in 24→60 footage.
    # A long static hold or an isolated repeated frame breaks the sequence.
    for repeated, spans in groupby(pairwise(edges), key=lambda pair: 2 <= pair[1] - pair[0] <= 4):
        if not repeated:
            continue
        runs = list(spans)
        if len(runs) < 6:
            continue
        start, end = runs[0][0], runs[-1][1]
        yield {'start_frame': start, 'end_frame': end,
               'start_sec': round(start / fps, 6), 'end_sec': round(end / fps, 6),
               'repeat_count': end - start - len(runs),
               'sample_run_lengths': [b - a for a, b in runs[:12]],
               'estimated_motion_fps': round(fps * len(runs) / (end - start), 3)}


def inspect_cadence(path):
    """Return zero-based, end-exclusive intervals relative to the first picture."""
    path = Path(path).resolve(strict=True)
    video = next((s for s in probe(path)['streams'] if s['codec_type'] == 'video'
                  and not s.get('disposition', {}).get('attached_pic')), None)
    if not video:
        raise ValueError('Cadence requires a video stream')
    stamps, changes, cuts = _samples(path)
    fps, constant = _timing(video, stamps)
    limitations = [
        'Downscaled luma can miss small, chroma-only or masked changes. Only runs of 2–4 frames repeated at least six times are flagged.',
        'Intentional stepped animation can match. Estimated motion rate does not establish source FPS.'
    ]
    if not constant:
        limitations.append('Variable or unverified frame timing. FPS is an average and cadence checks were skipped.')
    return {'fps': fps, 'frame_count': len(stamps), 'start_pts_sec': stamps[0] / 1_000_000,
            'constant_frame_rate': constant, 'review_ranges': list(_ranges(changes, fps)) if constant else [],
            'cut_candidates': cuts, 'limitations': limitations}
