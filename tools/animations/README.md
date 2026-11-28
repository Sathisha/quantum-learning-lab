# Animations

Manim scenes for the videos in `quantum-foundations/videos/`. Every state on screen is computed from its amplitudes (`common.py`): Bloch vectors via x = 2 Re(ᾱβ), y = 2 Im(ᾱβ), z = |α|² − |β|², gate turns via the eigen-decomposition (axis = eigenvector, angle = arg λ₂/λ₁), and each scene asserts that the picture matches U|ψ⟩.

| Scene | Video | Shown on |
| --- | --- | --- |
| `s1_bases.py BasesAreDiameters` | bases-are-diameters.mp4 | 11, 13 |
| `s2_gates.py GatesAreRotations` | gates-are-rotations.mp4 | 12, 13 |
| `s3_measure.py Measurement` | measurement.mp4 | 10, 13 |
| `s4_entangle.py Entanglement` | entanglement.mp4 | 15, 13 |

Render (needs `pip install manim` and Pango):

```bash
cd tools/animations
manim -qm --media_dir media_s1 s1_bases.py BasesAreDiameters
```

Use a separate `--media_dir` per scene when rendering in parallel. Copy the MP4 from `media_*/videos/.../720p30/` to `quantum-foundations/videos/`, and refresh the poster with `ffmpeg -ss 2 -i X.mp4 -frames:v 1 -vf scale=640:-1 X.jpg`.
