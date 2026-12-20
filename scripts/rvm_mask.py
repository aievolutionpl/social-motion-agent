"""Local, optional Robust Video Matting inference. No weights or automatic downloads."""
import hashlib
import math
from pathlib import Path
import subprocess

# https://github.com/PeterL1n/RobustVideoMatting/releases/tag/v1.0.0
MODEL_SHA256 = "88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828"


def _predictor(model, width, height):
    # Pass the same verified bytes to ONNX Runtime, never a path to re-open.
    with model.open("rb") as stream:
        weights = stream.read(15_000_000)
    if hashlib.sha256(weights).hexdigest() != MODEL_SHA256:
        raise ValueError("RVM SHA-256 mismatch. Supply the official v1.0.0 rvm_mobilenetv3_fp32.onnx.")
    try:
        import numpy as np
        import onnxruntime as ort
    except ImportError as exc:
        raise ValueError("Install with python -m pip install -r requirements-rvm.txt "
                         "and run studio.py without -S in that environment.") from exc

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    try:
        session = ort.InferenceSession(weights, sess_options=options, providers=["CPUExecutionProvider"])
    except Exception as exc:
        raise ValueError(f"Cannot initialize local RVM model: {exc}") from exc
    inputs = {f"r{i}i": np.zeros((1, 1, 1, 1), np.float32) for i in range(1, 5)}
    inputs["downsample_ratio"] = np.array([min(1, 512 / max(width, height))], np.float32)

    def predict(rgb):
        image = np.frombuffer(rgb, dtype=np.uint8).reshape(height, width, 3)
        inputs["src"] = image.transpose(2, 0, 1)[None].astype(np.float32) / 255
        try:
            alpha, *states = session.run(["pha", "r1o", "r2o", "r3o", "r4o"], inputs)
        except Exception as exc:
            raise ValueError(f"Local RVM inference failed: {exc}") from exc
        if alpha.shape != (1, 1, height, width) or not np.isfinite(alpha).all():
            raise ValueError("RVM returned an invalid alpha frame")
        for i, state in enumerate(states, 1):
            inputs[f"r{i}i"] = state
        return np.rint(np.clip(alpha, 0, 1) * 255).astype(np.uint8).tobytes()

    return predict


def generate_mask(source: Path, model: Path, output: Path, width: int, height: int,
                  fps: float, frames: int) -> None:
    """Stream prevalidated CFR footage in display order into a new FFV1 alpha mask."""
    if output.exists() or output.is_symlink():
        raise ValueError("RVM output already exists")
    if (any(type(v) is not int or v <= 0 for v in (width, height, frames))
            or isinstance(fps, bool) or not math.isfinite(fps) or fps <= 0):
        raise ValueError("RVM needs positive dimensions, frame rate and frame count")
    predict = _predictor(model, width, height)
    ffmpeg = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    decode = ffmpeg + ["-i", str(source), "-map", "0:v:0", "-frames:v", str(frames),
                       "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
    encode = ffmpeg + ["-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{width}x{height}",
                       "-framerate", str(fps), "-i", "pipe:0", "-c:v", "ffv1", str(output)]
    try:
        with subprocess.Popen(decode, stdout=subprocess.PIPE) as reader, \
                subprocess.Popen(encode, stdin=subprocess.PIPE) as writer:
            for index in range(frames):
                rgb = reader.stdout.read(width * height * 3)
                if len(rgb) != width * height * 3:
                    raise ValueError(f"Incomplete RVM input at frame {index}")
                writer.stdin.write(predict(rgb))
            writer.stdin.close()
            if reader.wait(timeout=60) or writer.wait(timeout=60):
                raise ValueError("FFmpeg failed while preparing the RVM mask")
    except BaseException:
        output.unlink(missing_ok=True)
        raise
