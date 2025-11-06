from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, Optional

import cv2
import numpy as np

from .video_io import open_reader, open_writer, get_video_meta


def _ensure_odd(value: int) -> int:
    return value if value % 2 == 1 else value + 1


def enhance_subtle_motion(
    input_path: str | Path,
    output_path: str | Path,
    amplification: float = 4.0,
    subtle_motion_threshold: float = 1.0,
    noise_floor: float = 0.02,
    gaussian_kernel_size: int = 5,
    downscale: float = 1.0,
    target_fps: Optional[float] = None,
    codec: str = "libx264",
    crf: int = 18,
    max_frames: Optional[int] = None,
    progress_callback: Optional[Callable[[int, Optional[int]], None]] = None,
) -> Dict[str, float]:
    """
    Enhance subtle motions while preserving larger movements.

    - Computes optical flow to detect motion magnitude per pixel
    - Amplifies luminance residual only where flow magnitude is below the threshold
    - Clamps and blends to avoid artifacts
    """

    input_path = Path(input_path)
    output_path = Path(output_path)

    meta = get_video_meta(input_path)
    input_fps = float(meta.get("fps", 30.0))
    fps = float(target_fps) if target_fps and target_fps > 0 else input_fps
    total_frames = meta.get("nframes") or None

    ks = _ensure_odd(max(1, int(gaussian_kernel_size)))
    scale = max(0.25, min(1.0, float(downscale)))

    reader = open_reader(input_path)
    writer = open_writer(output_path, fps=fps, codec=codec, crf=crf)

    prev_gray: Optional[np.ndarray] = None
    prev_lab_L: Optional[np.ndarray] = None

    frames_written = 0
    try:
        for idx, frame_rgb in enumerate(reader):
            if max_frames is not None and idx >= max_frames:
                break

            # imageio provides RGB; OpenCV uses BGR
            frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)

            original_h, original_w = frame_bgr.shape[:2]
            if scale < 1.0:
                proc_bgr = cv2.resize(
                    frame_bgr,
                    (int(original_w * scale), int(original_h * scale)),
                    interpolation=cv2.INTER_AREA,
                )
            else:
                proc_bgr = frame_bgr

            gray = cv2.cvtColor(proc_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0

            lab = cv2.cvtColor(proc_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
            L, A, B = cv2.split(lab)

            if prev_gray is None:
                # First frame: write as-is
                out_bgr = proc_bgr
                if scale < 1.0:
                    out_bgr = cv2.resize(out_bgr, (original_w, original_h), interpolation=cv2.INTER_CUBIC)
                writer.append_data(cv2.cvtColor(out_bgr, cv2.COLOR_BGR2RGB))
                prev_gray = gray
                prev_lab_L = L.copy()
                frames_written += 1
                if progress_callback:
                    progress_callback(frames_written, total_frames)
                continue

            # Optical flow magnitude (px/frame)
            flow = cv2.calcOpticalFlowFarneback(
                prev_gray,
                gray,
                None,
                pyr_scale=0.5,
                levels=3,
                winsize=15,
                iterations=3,
                poly_n=5,
                poly_sigma=1.2,
                flags=0,
            )
            mag = np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2)

            # Luminance residual
            # Normalize to [0,1] for stability, then scale back to [0,255]
            delta_L = (L - prev_lab_L) / 255.0

            # Gating mask: subtle but non-trivial changes
            subtle_mask = (mag < float(subtle_motion_threshold)).astype(np.float32)
            non_noise_mask = (np.abs(delta_L) > float(noise_floor)).astype(np.float32)
            gate = subtle_mask * non_noise_mask
            if ks > 1:
                gate = cv2.GaussianBlur(gate, (ks, ks), 0)

            amplified_L = L + (amplification * delta_L * 255.0 * gate)
            amplified_L = np.clip(amplified_L, 0.0, 255.0)

            out_lab = cv2.merge((amplified_L, A, B)).astype(np.float32)
            out_bgr_proc = cv2.cvtColor(out_lab.astype(np.uint8), cv2.COLOR_LAB2BGR)

            if scale < 1.0:
                out_bgr = cv2.resize(out_bgr_proc, (original_w, original_h), interpolation=cv2.INTER_CUBIC)
            else:
                out_bgr = out_bgr_proc

            writer.append_data(cv2.cvtColor(out_bgr, cv2.COLOR_BGR2RGB))

            prev_gray = gray
            prev_lab_L = L
            frames_written += 1
            if progress_callback:
                progress_callback(frames_written, total_frames)

    finally:
        writer.close()
        reader.close()

    return {
        "frames": float(frames_written),
        "fps": float(fps),
        "seconds": float(frames_written) / float(fps) if fps > 0 else 0.0,
    }


