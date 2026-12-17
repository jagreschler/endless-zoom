# Features

Zoom from an outer image into an inner image and write an MP4. Code: `src/endless_zoom/commands/render_zoom.py`. Test: `tests/test_render_zoom.py`.

Exponential crop from the whole outer image to the inner rectangle. Code: `src/endless_zoom/queries/view_geometry.py`. Test: `tests/test_view_geometry.py`.

Ease the zoom so a hop starts and ends slower than its middle. Code: `src/endless_zoom/queries/ease.py`, `src/endless_zoom/queries/view_geometry.py`, `src/endless_zoom/queries/cover_window.py`. Test: `tests/test_ease.py`.

Build one frame by scaling a fractional crop of the outer image and pasting the inner image with a soft edge. Code: `src/endless_zoom/queries/zoom_frame.py`, `src/endless_zoom/queries/feather_mask.py`. Test: `tests/test_zoom_frame.py`, `tests/test_chain.py`.

Keep the crop center moving one way from frame to frame. Code: `src/endless_zoom/queries/view_geometry.py`. Test: `tests/test_view_geometry.py`.

Pipe frames to ffmpeg as H.264 yuv420p. Code: `src/endless_zoom/commands/encode_mp4.py`. Test: `tests/test_render_zoom.py`.

Exit when ffmpeg is missing. Code: `src/endless_zoom/commands/missing_encoder.py`, `src/endless_zoom/errors/zoom_error.py`, `src/endless_zoom/entry_points/cli.py`. Test: `tests/test_render_zoom.py`.

Zoom through a chain and loop back to the first picture. Code: `src/endless_zoom/commands/render_chain.py`, `src/endless_zoom/queries/chain_frame.py`, `src/endless_zoom/queries/chain_step.py`, `src/endless_zoom/queries/nested_image.py`, `src/endless_zoom/queries/project_file.py`. Test: `tests/test_chain.py`.

Read the command line and call the render, blend, gui, align, or init command. Code: `src/endless_zoom/entry_points/cli.py`. Test: `tests/test_render_zoom.py`, `tests/test_chain.py`, `tests/test_blend.py`, `tests/test_gui.py`, `tests/test_align.py`, `tests/test_init.py`.

Open a local page that renders a continuous zoom from dropped photos. Code: `src/endless_zoom/commands/serve_gui.py`, `src/endless_zoom/entry_points/gui_handler.py`, `src/endless_zoom/commands/render_upload.py`, `src/endless_zoom/commands/render_chain.py`, `src/endless_zoom/queries/gui_page.py`, `src/endless_zoom/queries/gui_style.py`, `src/endless_zoom/queries/gui_script.py`, `src/endless_zoom/queries/gui_render.py`. Test: `tests/test_gui.py`.

Blend ordinary photos into a looping slideshow. Code: `src/endless_zoom/commands/render_blend.py`, `src/endless_zoom/queries/blend_photos.py`, `src/endless_zoom/queries/chain_step.py`, `src/endless_zoom/queries/blend_frame.py`, `src/endless_zoom/queries/cover_window.py`, `src/endless_zoom/queries/fade_weight.py`. Test: `tests/test_blend.py`.

Build a project file from the pictures in a folder. Code: `src/endless_zoom/commands/init_project.py`, `src/endless_zoom/queries/folder_images.py`, `src/endless_zoom/queries/existing_project.py`, `src/endless_zoom/queries/project_path.py`. Test: `tests/test_init.py`.

Read a project file's picture list and resolve each path. Code: `src/endless_zoom/queries/project_images.py`. Test: `tests/test_chain.py`, `tests/test_align.py`.

Write each picture's scale and center into the project file from feature matches. Code: `src/endless_zoom/commands/align_project.py`, `src/endless_zoom/queries/pair_placement.py`. Test: `tests/test_align.py`.

On merge to main, set version `0.<PR number>.0` and publish tag `v0.<PR number>.0`. Code: `.github/workflows/release.yml`, `.github/scripts/release.py`. Test: `tests/test_release.py`.
