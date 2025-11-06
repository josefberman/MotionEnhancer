from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional, Tuple
import math

import imageio


def get_video_meta(input_path: str | Path) -> Dict[str, Any]:
    reader = imageio.get_reader(str(input_path), format="ffmpeg")
    try:
        meta = reader.get_meta_data()
        nframes_raw = meta.get("nframes", None)
        nframes: Optional[int]
        if isinstance(nframes_raw, int) and nframes_raw > 0:
            nframes = int(nframes_raw)
        elif isinstance(nframes_raw, float) and math.isfinite(nframes_raw) and nframes_raw > 0:
            nframes = int(nframes_raw)
        else:
            nframes = None

        return {
            "fps": float(meta.get("fps", 30.0)),
            "size": tuple(meta.get("size", (0, 0))),
            "duration": float(meta.get("duration", 0.0)),
            "nframes": nframes,
        }
    finally:
        reader.close()


def open_reader(input_path: str | Path):
    return imageio.get_reader(str(input_path), format="ffmpeg")


def open_writer(
    output_path: str | Path,
    fps: float,
    codec: str = "libx264",
    crf: int = 18,
    pix_fmt: str = "yuv420p",
):
    ffmpeg_params = [
        "-crf",
        str(crf),
        "-pix_fmt",
        pix_fmt,
    ]
    return imageio.get_writer(
        str(output_path),
        fps=fps,
        codec=codec,
        format="ffmpeg",
        ffmpeg_params=ffmpeg_params,
    )

