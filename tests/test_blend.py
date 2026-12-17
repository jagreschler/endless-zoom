import json
import subprocess

import pytest
from PIL import Image

from endless_zoom.entry_points.cli import main
from endless_zoom.queries.blend_step import BlendStep
from endless_zoom.queries.fade_weight import FadeWeight


def write_image(path, size, color):
    image = Image.new("RGB", size, color)
    image.save(path)


def write_project(folder, names):
    images = []
    for name in names:
        images.append({"path": name})
    project = folder / "project.json"
    project.write_text(json.dumps({"images": images}))
    return project


def blend(folder, project, output, seconds="1", fps="4", extra=None):
    argv = ["blend", str(project), "--output", str(output)]
    if seconds is not None:
        argv.extend(["--seconds-per-photo", seconds])
    if fps is not None:
        argv.extend(["--fps", fps])
    if extra is not None:
        argv.extend(extra)
    main(argv)


def probe(path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_read_frames,width,height",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def frame_image(video, index):
    result = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-vframes",
            str(index + 1),
            "pipe:1",
        ],
        check=True,
        capture_output=True,
    )
    payload = result.stdout
    probe_info = probe(video)
    stream = probe_info["streams"][0]
    width = stream["width"]
    height = stream["height"]
    frame_bytes = width * height * 3
    start = index * frame_bytes
    return Image.frombytes("RGB", (width, height), payload[start : start + frame_bytes])


def test_frame_count_is_photos_times_seconds_times_fps(tmp_path):
    write_image(tmp_path / "a.png", (32, 32), (200, 10, 10))
    write_image(tmp_path / "b.png", (32, 32), (10, 10, 200))
    project = write_project(tmp_path, ["a.png", "b.png"])
    output = tmp_path / "blend.mp4"
    seconds = 0.5
    fps = 8
    blend(tmp_path, project, output, seconds=str(seconds), fps=str(fps))
    stream = probe(output)["streams"][0]
    photo_count = 2
    assert int(stream["nb_read_frames"]) == photo_count * seconds * fps


def test_first_and_last_frames_match(tmp_path):
    write_image(tmp_path / "a.png", (32, 32), (200, 10, 10))
    write_image(tmp_path / "b.png", (32, 32), (10, 180, 40))
    write_image(tmp_path / "c.png", (32, 32), (10, 10, 200))
    project = write_project(tmp_path, ["a.png", "b.png", "c.png"])
    output = tmp_path / "blend.mp4"
    blend(tmp_path, project, output, seconds="1", fps="4")
    stream = probe(output)["streams"][0]
    last_index = int(stream["nb_read_frames"]) - 1
    first = frame_image(output, 0)
    last = frame_image(output, last_index)
    assert last.tobytes() == first.tobytes()


def test_a_photo_of_a_different_size_still_renders(tmp_path):
    write_image(tmp_path / "a.png", (32, 24), (180, 40, 40))
    write_image(tmp_path / "b.png", (50, 18), (40, 40, 180))
    project = write_project(tmp_path, ["a.png", "b.png"])
    output = tmp_path / "blend.mp4"
    blend(tmp_path, project, output, seconds="0.5", fps="4")
    stream = probe(output)["streams"][0]
    assert stream["width"] == 32
    assert stream["height"] == 24
    assert int(stream["nb_read_frames"]) == 2 * 0.5 * 4


def test_a_missing_photo_raises_a_clear_error(tmp_path, capsys):
    write_image(tmp_path / "a.png", (32, 32), (200, 10, 10))
    project = write_project(tmp_path, ["a.png", "gone.png"])
    with pytest.raises(SystemExit) as caught:
        blend(tmp_path, project, tmp_path / "blend.mp4")
    assert caught.value.code == 1
    message = capsys.readouterr().err
    assert "could not open" in message
    assert "gone.png" in message


def test_fewer_than_two_photos_raises(tmp_path, capsys):
    write_image(tmp_path / "a.png", (32, 32), (200, 10, 10))
    project = write_project(tmp_path, ["a.png"])
    with pytest.raises(SystemExit) as caught:
        blend(tmp_path, project, tmp_path / "blend.mp4")
    assert caught.value.code == 1
    assert "at least 2" in capsys.readouterr().err


def test_seconds_and_fps_default_when_left_out(tmp_path):
    write_image(tmp_path / "a.png", (16, 16), (200, 10, 10))
    write_image(tmp_path / "b.png", (16, 16), (10, 10, 200))
    project = write_project(tmp_path, ["a.png", "b.png"])
    output = tmp_path / "blend.mp4"
    blend(tmp_path, project, output, seconds=None, fps=None)
    stream = probe(output)["streams"][0]
    assert int(stream["nb_read_frames"]) == 2 * 5 * 24


def test_the_next_photo_fades_in_during_the_later_part(tmp_path):
    write_image(tmp_path / "a.png", (32, 32), (200, 0, 0))
    write_image(tmp_path / "b.png", (32, 32), (0, 0, 200))
    project = write_project(tmp_path, ["a.png", "b.png"])
    output = tmp_path / "blend.mp4"
    seconds = 1
    fps = 8
    blend(tmp_path, project, output, seconds=str(seconds), fps=str(fps))
    photo_count = 2
    frame_count = photo_count * seconds * fps
    blend_step = BlendStep()
    fade_weight = FadeWeight()
    later_index = None
    early_index = None
    index = 0
    while index < frame_count:
        step = blend_step.call(
            photo_count=photo_count,
            frame_index=index,
            frame_count=frame_count,
        )
        if step["segment"] == 0 and step["t"] > 0 and fade_weight.call(t=step["t"]) == 0:
            early_index = index
        if step["segment"] == 0 and fade_weight.call(t=step["t"]) > 0:
            later_index = index
        index += 1
    assert early_index is not None
    assert later_index is not None
    early = frame_image(output, early_index).getpixel((8, 8))
    later = frame_image(output, later_index).getpixel((8, 8))
    assert early[2] < 20
    assert later[0] > 20
    assert later[2] > 20
