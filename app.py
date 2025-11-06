from __future__ import annotations

import os
import tempfile
from pathlib import Path

import streamlit as st

from motion_enhancer import enhance_subtle_motion
from motion_enhancer.video_io import get_video_meta


st.set_page_config(
    page_title="MotionEnhancer",
    page_icon="🎥",
    layout="wide",
)

st.title("MotionEnhancer 🎥")
st.write(
    "Enhance subtle motions in videos while preserving larger movements. "
    "Upload a video, tune parameters, and download the enhanced result."
)

with st.sidebar:
    st.header("Parameters")
    amplification = st.slider("Amplification", min_value=1.0, max_value=20.0, value=4.0, step=0.5)
    subtle_threshold = st.slider(
        "Subtle motion threshold (px/frame)", min_value=0.1, max_value=5.0, value=1.0, step=0.1
    )
    noise_floor = st.slider("Noise floor (luminance)", min_value=0.0, max_value=0.10, value=0.02, step=0.005)
    gaussian_kernel = st.slider("Gate smoothing kernel (px)", min_value=1, max_value=15, value=5, step=2)
    downscale = st.slider("Downscale for processing", min_value=0.25, max_value=1.0, value=1.0, step=0.05)

    st.divider()
    fps_mode = st.selectbox("Output FPS", ["Same as input", "Custom"], index=0)
    custom_fps = st.slider("Custom FPS", min_value=5, max_value=120, value=30, step=1)
    speed_factor = st.slider("Output speed factor", min_value=0.10, max_value=2.00, value=0.25, step=0.05)
    crf = st.slider("H.264 CRF (quality)", min_value=16, max_value=28, value=18, step=1)

uploaded = st.file_uploader("Upload a video", type=["mp4", "mov", "avi", "mkv"])

col1, col2 = st.columns(2)
input_info_placeholder = col1.empty()
output_info_placeholder = col2.empty()

if uploaded is not None:
    suffix = Path(uploaded.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_in:
        tmp_in.write(uploaded.getbuffer())
        input_path = Path(tmp_in.name)

    meta = get_video_meta(input_path)
    input_info_placeholder.info(
        f"Input: {uploaded.name} — {meta.get('size')} @ {meta.get('fps')} fps"
    )

    if st.button("Process Video", type="primary"):
        progress = st.progress(0)
        status = st.empty()

        def on_progress(done: int, total: int | None):
            if total and total > 0:
                pct = max(0, min(100, int(100 * done / total)))
            else:
                # best effort if frame count unknown
                pct = min(100, int(done % 100))
            progress.progress(pct)
            status.write(f"Processed {done} frames…")

        outputs_dir = Path("outputs")
        outputs_dir.mkdir(parents=True, exist_ok=True)
        out_name = Path(uploaded.name).stem + "_enhanced.mp4"
        output_path = outputs_dir / out_name

        try:
            base_fps = float(meta.get("fps")) if fps_mode == "Same as input" else float(custom_fps)
            target_fps = max(1.0, base_fps * float(speed_factor))
            summary = enhance_subtle_motion(
                input_path=input_path,
                output_path=output_path,
                amplification=amplification,
                subtle_motion_threshold=subtle_threshold,
                noise_floor=noise_floor,
                gaussian_kernel_size=gaussian_kernel,
                downscale=downscale,
                target_fps=target_fps,
                codec="libx264",
                crf=int(crf),
                progress_callback=on_progress,
            )

            output_info_placeholder.success(
                f"Output: {out_name} — {int(summary['frames'])} frames @ {summary['fps']} fps"
            )

            st.video(str(output_path))
            with open(output_path, "rb") as f:
                st.download_button(
                    label="Download Enhanced Video",
                    data=f.read(),
                    file_name=out_name,
                    mime="video/mp4",
                )
        except Exception as e:
            st.error(f"Processing failed: {e}")
        finally:
            progress.empty()
            status.empty()

