from __future__ import annotations

import math
from pathlib import Path

import cv2
import imageio
import numpy as np


def main():
    out_dir = Path("data")
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = out_dir / "sample_input.mp4"

    width, height = 320, 240
    fps = 24
    seconds = 3
    nframes = fps * seconds

    writer = imageio.get_writer(
        str(output_path),
        fps=fps,
        codec="libx264",
        format="ffmpeg",
        ffmpeg_params=["-crf", "23", "-pix_fmt", "yuv420p"],
    )

    bg = np.full((height, width, 3), 120, dtype=np.uint8)

    for i in range(nframes):
        t = i / fps
        frame = bg.copy()

        # Subtle: center disk with slight luminance pulsation
        cx, cy, r = width // 2, height // 2, 30
        amp = 12  # small change
        delta = int(amp * math.sin(2 * math.pi * 2.0 * t))  # 2 Hz pulse
        intensity = int(np.clip(150 + delta, 0, 255))
        cv2.circle(frame, (cx, cy), r, (intensity, intensity, intensity), thickness=-1, lineType=cv2.LINE_AA)

        # Major motion: sliding rectangle left->right
        rect_w, rect_h = 60, 30
        x = int((i * 3) % (width + rect_w)) - rect_w
        y = height // 3
        cv2.rectangle(
            frame,
            (x, y),
            (x + rect_w, y + rect_h),
            (200, 180, 100),
            thickness=-1,
            lineType=cv2.LINE_AA,
        )

        writer.append_data(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    writer.close()
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()


