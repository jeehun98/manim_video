Manim Community 0.21.0 / Python 3.12 / Windows
Dependencies: manim, Pillow, numpy, pycairo, PyAV, FFmpeg with h264_nvenc and ffprobe.
Fonts: Malgun Gothic Bold, Cambria, Segoe UI.
Run build.ps1 in PowerShell. mux.ps1 uses the original MP3 under Desktop/manim_video/exports.
Manim Camera, vector paths and ValueTracker with custom Cairo drawing and orthographic projection.
Frames are sampled at their centers, 30 fps. Section cuts follow SRT cues 1, 32, 63, 94.
Preview e.g. python render.py 32 63 50 51 52
