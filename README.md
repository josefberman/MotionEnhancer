# MotionEnhancer

A Streamlit web app that enhances subtle motions in a video while preserving large movements. Built to be clear, explainable, and production-friendly for academic and industry audiences.

- Subtle motion amplification gated by optical flow
- Preserves major movements (no artificial wobbling of large motions)
- Parameterized UI for repeatable experiments
- CPU-friendly and works cross‑platform

## Demo

After setup, run the app and upload any video. You can tune amplification and thresholds in the sidebar and download the enhanced output.

## Sample Dataset and Before/After

This repository includes a tiny synthetic sample so reviewers can try the method quickly:

- Input video: `data/sample_input.mp4`
- Enhanced output: `data/sample_output_enhanced.mp4`
- Side-by-side thumbnail: `assets/before_after.png`

If the videos are missing, regenerate them:

```
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1  # Windows
pip install -r requirements.txt
python scripts/generate_sample.py
python scripts/make_before_after.py
```

![Before/After](assets/before_after.png)

## Project Structure

```
MotionEnhancer/
├─ app.py                    # Streamlit UI
├─ motion_enhancer/
│  ├─ __init__.py
│  ├─ processor.py          # Core motion enhancement logic
│  └─ video_io.py           # I/O utilities (FFmpeg via imageio)
├─ requirements.txt
├─ README.md
├─ LICENSE
└─ .gitignore
```

## Quickstart (Windows, macOS, Linux)

1) Create and activate a virtual environment

- Windows PowerShell

```
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

- macOS/Linux

```
python3 -m venv .venv
source .venv/bin/activate
```

2) Install dependencies

```
pip install -U pip
pip install -r requirements.txt
```

3) Run the app

```
streamlit run app.py
```

Then open the local URL that Streamlit prints (usually `http://localhost:8501`).

## How It Works

We amplify small, frame-to-frame appearance changes while preserving large motions:

- We compute dense optical flow between consecutive frames.
- We create a gating mask: pixels with flow magnitude below a threshold are "subtle"; above threshold are "major".
- We compute a luminance residual between consecutive frames and amplify it only where the subtle-mask is true.
- We clamp and blend to avoid artifacts and preserve realism.

This approach is inspired by Eulerian video magnification ideas but simplified for robustness and speed. It avoids over-amplifying areas with significant motion to prevent ghosting and wobble.

### Method Note (short)

We take a simple, pragmatic approach:

- Use dense Farnebäck optical flow to estimate per-pixel motion magnitude.
- Compute luminance residuals between consecutive frames in CIELAB space (L channel).
- Amplify these residuals only where flow magnitude is below a threshold (subtle motion), with Gaussian smoothing for spatial coherence.
- Clamp and reconstruct the frame to avoid artifacts, leaving larger motions intact.

This trades the full Laplacian pyramid band-pass filtering of classical Eulerian magnification for a flow-gated residual boost that’s robust and fast on commodity CPUs.

References:

- Wu, Hao-Yu, Rubinstein, Shih, Guttag, Durand. “Eulerian Video Magnification for Revealing Subtle Changes.” ACM TOG (SIGGRAPH), 2012.
- Farnebäck, Gunnar. “Two-Frame Motion Estimation Based on Polynomial Expansion.” SCIA, 2003.
- Burt, Peter J., and Adelson, Edward H. “The Laplacian Pyramid as a Compact Image Code.” IEEE Trans. Communications, 1983. (Background on pyramids; not directly implemented here.)

## Suggested Parameters

- Amplification: 2–10 (start at 4)
- Subtle motion threshold (px/frame): 0.5–2.0
- Noise floor: 0.01–0.05
- Downscale for processing: 1.0 (native) or 0.5 for speed

## Notes

- Output currently omits audio for simplicity. You can extend `video_io.py` to mux original audio with FFmpeg if desired.
- FFmpeg binaries are handled by `imageio-ffmpeg`; no separate installation is usually required.

## License

MIT — see `LICENSE`.

## Citation

If this project helps your research or portfolio, consider referencing it as "MotionEnhancer (2025)" with a link to your repository.
# MotionEnhancer
Enhancing minor motions in videos
