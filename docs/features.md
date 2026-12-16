# Features

Zoom from an outer image into an inner image and write an MP4. Code: `src/endless_zoom/commands/render_zoom.py`. Test: `tests/test_render_zoom.py`.

Exponential crop from the whole outer image to the inner rectangle. Code: `src/endless_zoom/queries/view_geometry.py`. Test: `tests/test_view_geometry.py`.

Build one frame by scaling a fractional crop of the outer image and pasting the inner image. Code: `src/endless_zoom/queries/zoom_frame.py`. Test: `tests/test_zoom_frame.py`.

Keep the crop center moving one way from frame to frame. Code: `src/endless_zoom/queries/view_geometry.py`. Test: `tests/test_view_geometry.py`.

Pipe frames to ffmpeg as H.264 yuv420p. Code: `src/endless_zoom/commands/encode_mp4.py`. Test: `tests/test_render_zoom.py`.

Exit when ffmpeg is missing. Code: `src/endless_zoom/commands/missing_encoder.py`, `src/endless_zoom/errors/zoom_error.py`, `src/endless_zoom/entry_points/cli.py`. Test: `tests/test_render_zoom.py`.

Read the command line and call the render command. Code: `src/endless_zoom/entry_points/cli.py`. Test: `tests/test_render_zoom.py`.

On merge to main, set version `0.<PR number>.0` and publish tag `v0.<PR number>.0`. Code: `.github/workflows/release.yml`, `.github/scripts/release.py`. Test: `tests/test_release.py`.
