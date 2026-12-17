# Decisions

## The zoom shrinks by a constant ratio

Frame time `t` runs from 0 on the first frame to 1 on the last frame.

That time is eased with `3t^2 - 2t^3` before it drives the crop. The zoom starts slow, speeds up, and slows down again.

The eased time is still 0 at the start of a hop and 1 at the end, so the pictures still meet.

The visible window's width is the outer width times `scale` to the power of that eased time.

## The window starts on the whole outer picture

At `t = 0` the crop is the full outer picture, even when the inner picture is off center.

At `t = 1` the crop is the inner picture's rectangle.

Between those times, each edge uses the same blend as the exponential size change, so the window slides onto that rectangle.

The crop stays in fractional pixels. Pillow scales from that box directly. Rounding the box to whole pixels makes the view step backward when the window is small.

## The inner picture is pasted on every frame

The outer picture is the background of each frame.

The real inner picture is pasted at the size and place it has in that view.

On the first frame, that place is the scale and center you passed.

On the last frame, the paste covers the frame, so the frame matches the inner picture fitted to the outer picture's size.

## Scale uses both width and height

`--scale` is one fraction for both axes.

The inner picture is stretched to a rectangle that has the outer picture's shape.

The view keeps that shape for the whole zoom.

## The video frame is the outer picture's size

Width and height have to be even so yuv420p can store the frame.

Each frame is drawn and written to ffmpeg before the next frame is drawn.

ffmpeg encodes them as H.264 yuv420p.

## The frame count is duration times fps

That product has to land on a whole number of at least 2.

Frame `i` uses `t = i / (frame count - 1)`.

## A missing ffmpeg is a stand-in encoder

`EncoderChoice` returns `EncodeMp4` or `MissingEncoder`.

`RenderZoom` always calls `encoder.call`.

`MissingEncoder` raises `ZoomError` with `ffmpeg is not installed`.

Commands and queries raise `ZoomError` and do not exit. The CLI prints the message and exits 1. File: `src/endless_zoom/errors/zoom_error.py`.

## The release tag matches the version in the file

Merging a pull request into main runs the release workflow.

The tag is `v0.<PR number>.0`.

When the merge commit already has that version in `pyproject.toml`, the tag points at the merge commit.

When it does not, the workflow commits only the version change and the tag points at that commit.

The tagged tree's version and the tag are the same number.

Release notes are the pull request section "What this does and why", plus the pull request link.

This project does not use a `develop` branch. Feature branches start from `main`.

## A chain is one circle of hops

The pictures are listed from the outermost to the innermost.

Each picture says where it sits inside the previous picture.

The first picture says where it sits inside the last picture.

That last hop is what lets the video loop.

Frame `i` of a chain uses progress `i / frame count` around the circle.

The frame after the last frame is the first frame, and the step across that join matches the step between other frames.

The two-image command still uses `i / (frame count - 1)` and ends on the inner picture.

Each hop zooms from the current picture into the next picture with the rest of the chain already drawn inside it.

That nest keeps going, wrapping around the list, until the next picture would be smaller than one pixel.

The hop back to the first picture uses that same nest. There is no separate rule for the join.

Frames are still drawn one at a time.

The nested picture for each hop is drawn once, before those frames, because it does not change during a hop.

## Align writes the placement

`endless-zoom align` looks at each picture and the picture it sits inside.

It matches ORB features with a Hamming distance and a ratio test, then fits a scale, a turn, and a shift with RANSAC.

A turn of more than 3 degrees, or fewer than 20 inliers, is an error that names both pictures.

Every picture must be the same size. The command writes `scale`, `center_x`, and `center_y` back into the project file and leaves every other key alone.

Running it again writes the same file.

## A soft edge while the next picture is still small

The pasted picture fades in across a thin band at its edge, so a redrawn center does not meet the outer picture on a hard cut.

The band is at most 12 percent of the pasted picture, and it is never wider than the outer picture still showing around it.

When the paste fills the frame, that band is gone, so the end of a hop is the same picture the next hop starts on.

## Ordinary photos blend instead of nesting

`endless-zoom blend` is for photos that are not pictures inside other pictures.

The video frame is the first photo's size, the same rule as the other commands. You choose the frame by choosing that photo. A fixed size such as 1920x1080 would ignore the pictures you have.

Each other photo is scaled until it covers that frame, and the extra width or height is cut off. Bars around a photo would zoom with it.

The crop starts on that full cover and tightens until the window is 70 percent as wide, centered on the photo's spot. The same ease slows the start and the end of that move.

The next photo fades in with `cv2.addWeighted` over the second half of the hop, from fully hidden to fully shown.

The slideshow uses the same step as the chain. Frame `i` is `i / frame count` around the photos, so the frame after the last frame is the first frame and no frame is repeated. The last frame is still the last photo fading toward the first.

A missing center is the middle of the photo, 0.5 and 0.5.

## The page is the standard library server

`endless-zoom gui` uses Python's `http.server`.

A toolkit such as Gradio or Streamlit would add a large install, and `pipx install` should stay fast.

The server listens on `127.0.0.1` only. Port `0` asks the computer for a free port.

The page renders with `RenderChain`, the same continuous zoom as `endless-zoom loop`. There is no fade between photos.

Every photo is cover-cropped to the first photo's even size, so mixed photos still share one frame.

The next photo is 25 percent of that frame. A click near the edge is pulled inward so the next photo still fits.

Each photo's filename is shown under the picture, so the order is easy to read.

The page opens with four numbered steps. Each card shows its place in line. Arrows and dragging change that order. Up and Down were easy to mix up.

## A folder becomes a project file

`endless-zoom init` lists the pictures in one folder.

Names sort as plain text. That is simpler than a natural sort.

Pad the numbers in the filenames (`frame001`, `frame002`) so plain text order is the picture order.

`--reverse` flips that order only for pictures that are not already in the file.

An existing project keeps its order and its keys. A picture that is no longer in the folder is removed. New pictures are added at the end.

Running it again writes the same file.
