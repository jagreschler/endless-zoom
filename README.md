# endless-zoom

This tool builds a video that zooms through a chain of pictures and loops back to the start.

It can also zoom from one picture into one smaller picture.

It can also blend ordinary photos into a calm looping slideshow.

It can also open a local page where you drop photos and render that zoom.

## Setup

Install Python 3.12.

Install ffmpeg.

Run `pip install -e ".[test]"`.

Run `pytest` to check the rules.

## Init command

`endless-zoom init FOLDER` writes a project file that lists the pictures in that folder.

`FOLDER` is the folder of pictures.

`--project` sets the project file to write. When you leave it out, the file is `project.json` inside the folder.

`--reverse` lists new pictures from last to first.

Name files with zero-padded numbers (frame001, frame002) so they sort in order.

The command keeps pictures you already listed, in that order, and adds new ones at the end.

A picture that is no longer in the folder is removed.

Running the command again leaves the file as it is.

The folder needs at least 2 pictures.

## Loop command

`endless-zoom loop PROJECT` reads a chain of pictures and writes one looping zoom MP4.

`PROJECT` is the path of the project file.

`--duration` sets how many seconds one trip around the chain lasts.

`--fps` sets how many frames play each second.

`--output` sets the path of the MP4 to write.

## Project file

The project file is JSON.

`images` lists the pictures from the outermost to the innermost.

`path` is the picture file, relative to the project file.

`scale` sets how big this picture is inside the previous picture.

`center_x` sets this picture's center across the previous picture, from 0 to 1.

`center_y` sets this picture's center down the previous picture, from 0 to 1.

The first picture's `scale`, `center_x`, and `center_y` say where it sits inside the last picture, so the zoom can return to the start.

The loop command needs every picture to match the first picture's even width and height.

## Project example

`endless-zoom loop chain.json --duration 6 --fps 30 --output loop.mp4`

```json
{
  "images": [
    {"path": "outer.png", "scale": 0.4, "center_x": 0.5, "center_y": 0.5},
    {"path": "middle.png", "scale": 0.4, "center_x": 0.5, "center_y": 0.5},
    {"path": "inner.png", "scale": 0.45, "center_x": 0.52, "center_y": 0.5}
  ]
}
```

## Blend command

`endless-zoom blend PROJECT` reads ordinary photos and writes a looping slideshow MP4.

`PROJECT` is the path of the project file.

`--seconds-per-photo` sets how many seconds each photo stays on screen, and it defaults to 5.

`--fps` sets how many frames play each second, and it defaults to 24.

`--output` sets the path of the MP4 to write.

`center_x` and `center_y` set the spot the zoom settles on, from 0 to 1, and a missing spot is the middle of the photo.

Photos can be different sizes. The video uses the first photo's size, and each other photo is cropped to fill that frame.

The zoom eases in and out of each photo.

The project needs at least 2 photos.

## Gui command

`endless-zoom gui` opens a page on this computer where you aim an endless zoom through your photos.

`--port` sets the port the page listens on, and it defaults to 0 so the computer picks a free port.

`--no-browser` prints the page address and leaves the browser closed.

The page listens on 127.0.0.1 only.

Click a photo to aim the zoom. The dashed box is where the next photo appears.

Each photo's filename is shown under its picture so you can see the order.

The page numbers each photo and lets you drag a card, or use the arrows, to set the order.

## Align command

`endless-zoom align PROJECT` finds where each picture sits inside the previous one and writes that into the project file.

`PROJECT` is the path of the project file.

The first picture is matched inside the last picture, so the loop has a placement too.

A match that is turned, or that does not share enough detail, prints an error naming both pictures and exits 1.

Running the command again leaves the file as it is.

## Zoom command

`endless-zoom zoom OUTER INNER` reads an outer image and an inner image and writes a zoom MP4.

`OUTER` is the path of the picture the zoom starts on.

`INNER` is the path of the picture the zoom ends on.

`--scale` sets the inner picture's width and height as a fraction of the outer picture.

`--center-x` sets the inner picture's center across the outer picture, from 0 to 1.

`--center-y` sets the inner picture's center down the outer picture, from 0 to 1.

`--duration` sets how many seconds the zoom lasts.

`--fps` sets how many frames play each second.

`--output` sets the path of the MP4 to write.

## Example

`endless-zoom zoom outer.png inner.png --scale 0.4 --center-x 0.5 --center-y 0.5 --duration 4 --fps 30 --output zoom.mp4`

## Rules

The inner picture has to sit fully inside the outer picture.

`--scale` is greater than 0 and less than 1.

The outer picture's width and height have to be even numbers.

`duration` times `fps` has to be a whole number of at least 2.

The video is H.264, pixel format yuv420p.

The zoom eases in and out, so each hop starts and ends slower than its middle.

If ffmpeg is missing, the command prints `ffmpeg is not installed` and exits 1.

## Glossary

`fps` means frames per second.

`MP4` is the video file.

`yuv420p` is the pixel format ffmpeg writes for a normal H.264 video.
