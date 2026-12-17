# Design patterns

## Command

A command is a verb class with one `call` method and keyword arguments.

`RenderZoom` writes a two-image MP4. File: `src/endless_zoom/commands/render_zoom.py`.

`RenderChain` writes a looping chain MP4. File: `src/endless_zoom/commands/render_chain.py`.

`RenderBlend` writes a looping slideshow of ordinary photos. File: `src/endless_zoom/commands/render_blend.py`.

`EncodeMp4` pipes frames to ffmpeg. File: `src/endless_zoom/commands/encode_mp4.py`.

`AlignProject` writes scale and center back into the project file. File: `src/endless_zoom/commands/align_project.py`.

`InitProject` writes a project file from a folder of pictures. File: `src/endless_zoom/commands/init_project.py`.

`ServeGui` listens on localhost and prints the page address. File: `src/endless_zoom/commands/serve_gui.py`.

`RenderUpload` fits the posted photos to one size and writes a chain MP4. File: `src/endless_zoom/commands/render_upload.py`.

## Query

A query answers a question and leaves the files alone.

`Ease` returns a smoothed hop time that is still 0 at the start and 1 at the end. File: `src/endless_zoom/queries/ease.py`.

`ViewGeometry` returns the crop and the paste rectangle. File: `src/endless_zoom/queries/view_geometry.py`.

`ZoomFrame` returns one picture. File: `src/endless_zoom/queries/zoom_frame.py`.

`FrameCount` returns how many frames to draw. File: `src/endless_zoom/queries/frame_count.py`.

`PlacementIssue` returns a problem sentence, or nothing when the placement fits. File: `src/endless_zoom/queries/placement_issue.py`.

`ChainStep` returns which hop a frame is on, and how far through that hop it is. `RenderChain` and `RenderBlend` both use it. File: `src/endless_zoom/queries/chain_step.py`.

`ChainFrame` returns one frame of the looping chain. File: `src/endless_zoom/queries/chain_frame.py`.

`NestedImage` returns a picture with the rest of the chain drawn inside it. File: `src/endless_zoom/queries/nested_image.py`.

`ProjectImages` returns the picture list and each resolved path. File: `src/endless_zoom/queries/project_images.py`.

`FolderImages` returns the picture names in one folder. File: `src/endless_zoom/queries/folder_images.py`.

`ExistingProject` returns the project data, or an empty image list when the file is missing. File: `src/endless_zoom/queries/existing_project.py`.

`ProjectPath` returns the project file path. A plain name sits inside the folder. File: `src/endless_zoom/queries/project_path.py`.

`ProjectFile` returns the pictures and placements from a project file. File: `src/endless_zoom/queries/project_file.py`.

`PairPlacement` returns the scale and center of one picture inside another. File: `src/endless_zoom/queries/pair_placement.py`.

`FeatherMask` returns the soft edge for a pasted picture, or a fully opaque mask when there is nothing to fade. File: `src/endless_zoom/queries/feather_mask.py`.

`BlendPhotos` returns each photo path and zoom spot. A missing spot is the middle. File: `src/endless_zoom/queries/blend_photos.py`.

`CoverWindow` returns the crop that fills the frame and tightens on the spot. File: `src/endless_zoom/queries/cover_window.py`.

`FadeWeight` returns how much of the next photo is showing. File: `src/endless_zoom/queries/fade_weight.py`.

`BlendFrame` returns one frame of the slideshow. File: `src/endless_zoom/queries/blend_frame.py`.

`GuiStyle` returns the page's CSS. File: `src/endless_zoom/queries/gui_style.py`.

`GuiPage` returns the browser page. File: `src/endless_zoom/queries/gui_page.py`.

`GuiScript` returns the page's script. File: `src/endless_zoom/queries/gui_script.py`.

`GuiRender` returns the part of that script that posts the photos and shows the video. File: `src/endless_zoom/queries/gui_render.py`.

## Null Object

`FeatherMask` returns a fully opaque mask when the fade width is under one pixel. `ZoomFrame` always pastes with that mask.

`ExistingProject` returns `{"images": []}` when the project file is missing. `InitProject` always merges into that data.

`MissingEncoder` has the same `call` as `EncodeMp4`.

`RenderZoom` does not check whether ffmpeg exists. It calls whichever object it was given.

Files: `src/endless_zoom/commands/missing_encoder.py`, `src/endless_zoom/commands/encode_mp4.py`.

## Factory

`EncoderChoice` is the only place that branches on a missing ffmpeg.

It returns `EncodeMp4` or `MissingEncoder`.

File: `src/endless_zoom/queries/encoder_choice.py`.

## Thin entry

The CLI reads arguments and calls `RenderZoom`, `RenderChain`, `RenderBlend`, `ServeGui`, `AlignProject`, or `InitProject`.

It catches `ZoomError`, prints the message, and exits 1.

`GuiHandler` reads the HTTP request and calls `GuiPage`, `GuiScript`, or `RenderUpload`.

Files: `src/endless_zoom/entry_points/cli.py`, `src/endless_zoom/entry_points/gui_handler.py`, `src/endless_zoom/errors/zoom_error.py`.

## Desired state

Rendering the same inputs to the same path overwrites that MP4.

Aligning the same project again writes the same JSON.

Initializing the same folder again writes the same project file.

The release workflow stops when tag `v0.<PR number>.0` is already on the remote.
