# endless-zoom

This tool builds a short video that zooms from one picture into a smaller picture inside it.

## Setup

Install Python 3.12.

Install ffmpeg.

Run `pip install -e ".[test]"`.

Run `pytest` to check the rules.

## Command

`endless-zoom` reads an outer image and an inner image and writes a zoom MP4.

`OUTER` is the path of the picture the zoom starts on.

`INNER` is the path of the picture the zoom ends on.

`--scale` sets the inner picture's width and height as a fraction of the outer picture.

`--center-x` sets the inner picture's center across the outer picture, from 0 to 1.

`--center-y` sets the inner picture's center down the outer picture, from 0 to 1.

`--duration` sets how many seconds the zoom lasts.

`--fps` sets how many frames play each second.

`--output` sets the path of the MP4 to write.

## Example

`endless-zoom outer.png inner.png --scale 0.4 --center-x 0.5 --center-y 0.5 --duration 4 --fps 30 --output zoom.mp4`

## Rules

The inner picture has to sit fully inside the outer picture.

`--scale` is greater than 0 and less than 1.

The outer picture's width and height have to be even numbers.

`duration` times `fps` has to be a whole number of at least 2.

The video is H.264, pixel format yuv420p.

If ffmpeg is missing, the command prints `ffmpeg is not installed` and exits 1.

## Glossary

`fps` means frames per second.

`MP4` is the video file.

`yuv420p` is the pixel format ffmpeg writes for a normal H.264 video.
