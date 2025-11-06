from __future__ import annotations

from pathlib import Path
import sys

import cv2
import imageio
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motion_enhancer import enhance_subtle_motion
from motion_enhancer.video_io import get_video_meta


def first_frame(path: Path) -> np.ndarray:
    reader = imageio.get_reader(str(path), format="ffmpeg")
    try:
        frame = reader.get_next_data()  # RGB
        return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    finally:
        reader.close()


def main():
    data_dir = Path("data")
    assets_dir = Path("assets")
    assets_dir.mkdir(parents=True, exist_ok=True)

    inp = data_dir / "sample_input.mp4"
    outp = data_dir / "sample_output_enhanced.mp4"

    # Generate enhanced video (slowed to 0.25x)
    meta = get_video_meta(inp)
    base_fps = float(meta.get("fps", 24.0))
    enhance_subtle_motion(
        input_path=inp,
        output_path=outp,
        amplification=6.0,
        subtle_motion_threshold=1.0,
        noise_floor=0.015,
        gaussian_kernel_size=5,
        downscale=1.0,
        target_fps=base_fps * 0.25,
    )

    # Create side-by-side PNG thumbnail
    a = first_frame(inp)
    b = first_frame(outp)

    h = max(a.shape[0], b.shape[0])
    if a.shape[0] != h:
        scale = h / a.shape[0]
        a = cv2.resize(a, (int(a.shape[1] * scale), h), interpolation=cv2.INTER_CUBIC)
    if b.shape[0] != h:
        scale = h / b.shape[0]
        b = cv2.resize(b, (int(b.shape[1] * scale), h), interpolation=cv2.INTER_CUBIC)

    sep = 6
    canvas = np.full((h, a.shape[1] + sep + b.shape[1], 3), 30, dtype=np.uint8)
    canvas[:, : a.shape[1]] = a
    canvas[:, a.shape[1] + sep :] = b

    # Labels
    cv2.putText(canvas, "Before", (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(canvas, "After", (a.shape[1] + sep + 10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)

    thumb = assets_dir / "before_after.png"
    cv2.imwrite(str(thumb), canvas)
    print(f"Wrote {outp}\nWrote {thumb}")


if __name__ == "__main__":
    main()


