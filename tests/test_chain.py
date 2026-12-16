import json
import subprocess

import pytest
from PIL import Image

from endless_zoom.entry_points.cli import main
from endless_zoom.queries.chain_frame import ChainFrame
from endless_zoom.queries.chain_step import ChainStep
from endless_zoom.queries.nested_image import NestedImage
from endless_zoom.queries.zoom_frame import ZoomFrame


def picture(color):
    return Image.new("RGB", (32, 32), color)


def chain():
    images = [
        picture((220, 20, 20)),
        picture((20, 180, 40)),
        picture((20, 40, 200)),
    ]
    placements = [
        {"scale": 0.4, "center_x": 0.5, "center_y": 0.5},
        {"scale": 0.5, "center_x": 0.5, "center_y": 0.5},
        {"scale": 0.5, "center_x": 0.62, "center_y": 0.5},
    ]
    return images, placements


def progress(step):
    return step["segment"] + step["t"]


def prepared(images, placements):
    nested_image = NestedImage()
    width, height = images[0].size
    nested_images = []
    start = 0
    while start < len(images):
        nested = nested_image.call(
            images=images,
            placements=placements,
            start=start,
            pixel_width=width,
            pixel_height=height,
        )
        nested_images.append(nested)
        start += 1
    return nested_images


def mean_channel_gap(left, right):
    left_bytes = left.tobytes()
    right_bytes = right.tobytes()
    total = 0
    index = 0
    while index < len(left_bytes):
        total += abs(left_bytes[index] - right_bytes[index])
        index += 1
    return total / len(left_bytes)


def test_last_frame_flows_into_the_first_frame():
    chain_step = ChainStep()
    frame_count = 12
    first = chain_step.call(image_count=3, frame_index=0, frame_count=frame_count)
    second = chain_step.call(image_count=3, frame_index=1, frame_count=frame_count)
    last = chain_step.call(image_count=3, frame_index=frame_count - 1, frame_count=frame_count)
    wrapped = chain_step.call(image_count=3, frame_index=frame_count, frame_count=frame_count)
    forward = progress(second) - progress(first)
    wrap_gap = 3 - progress(last)
    assert wrapped["segment"] == first["segment"]
    assert wrapped["t"] == pytest.approx(first["t"])
    assert wrap_gap == pytest.approx(forward)


def test_the_frame_after_the_last_matches_the_first_frame():
    images, placements = chain()
    nested_images = prepared(images, placements)
    chain_frame = ChainFrame()
    first = chain_frame.call(
        images=images,
        placements=placements,
        nested_images=nested_images,
        frame_index=0,
        frame_count=9,
    )
    wrapped = chain_frame.call(
        images=images,
        placements=placements,
        nested_images=nested_images,
        frame_index=9,
        frame_count=9,
    )
    assert wrapped.tobytes() == first.tobytes()


def test_first_frame_is_the_zoom_from_the_outermost_picture():
    images, placements = chain()
    nested_images = prepared(images, placements)
    chain_frame = ChainFrame()
    frame = chain_frame.call(
        images=images,
        placements=placements,
        nested_images=nested_images,
        frame_index=0,
        frame_count=9,
    )
    expected = nested_images[0]
    assert mean_channel_gap(frame, expected) < 1


def test_every_segment_lands_on_the_next_segment():
    images, placements = chain()
    nested_images = prepared(images, placements)
    chain_frame = ChainFrame()
    image_count = len(images)
    frame_count = 300
    segment = 0
    while segment < image_count:
        next_start = (segment + 1) * frame_count // image_count
        before = chain_frame.call(
            images=images,
            placements=placements,
            nested_images=nested_images,
            frame_index=next_start - 1,
            frame_count=frame_count,
        )
        after = chain_frame.call(
            images=images,
            placements=placements,
            nested_images=nested_images,
            frame_index=next_start,
            frame_count=frame_count,
        )
        assert mean_channel_gap(before, after) < 1
        segment += 1


def test_the_loop_hop_zooms_into_the_first_frame():
    images, placements = chain()
    nested_images = prepared(images, placements)
    chain_frame = ChainFrame()
    first = chain_frame.call(
        images=images,
        placements=placements,
        nested_images=nested_images,
        frame_index=0,
        frame_count=9,
    )
    frame = chain_frame.call(
        images=images,
        placements=placements,
        nested_images=nested_images,
        frame_index=6,
        frame_count=9,
    )
    zoom_frame = ZoomFrame()
    expected = zoom_frame.call(
        outer=images[2],
        inner=first,
        scale=placements[0]["scale"],
        center_x=placements[0]["center_x"],
        center_y=placements[0]["center_y"],
        t=0,
    )
    assert mean_channel_gap(frame, expected) < 1


def write_project(directory):
    colors = [(220, 20, 20), (20, 180, 40), (20, 40, 200)]
    entries = []
    index = 0
    while index < len(colors):
        name = f"picture-{index}.png"
        image = Image.new("RGB", (32, 32), colors[index])
        image.save(directory / name)
        entries.append(
            {
                "path": name,
                "scale": 0.5,
                "center_x": 0.5,
                "center_y": 0.5,
            }
        )
        index += 1
    project = directory / "chain.json"
    project.write_text(json.dumps({"images": entries}))
    return project


def test_project_mp4_has_the_expected_frame_count(tmp_path):
    project = write_project(tmp_path)
    output = tmp_path / "loop.mp4"
    main(
        [
            "loop",
            str(project),
            "--duration",
            "0.5",
            "--fps",
            "8",
            "--output",
            str(output),
        ]
    )
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_read_frames,codec_name,pix_fmt",
            "-of",
            "json",
            str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    stream = json.loads(result.stdout)["streams"][0]
    assert stream["nb_read_frames"] == "4"
    assert stream["codec_name"] == "h264"
    assert stream["pix_fmt"] == "yuv420p"


def test_a_project_needs_at_least_two_images(tmp_path, capsys):
    project = tmp_path / "chain.json"
    project.write_text(json.dumps({"images": [{"path": "a.png", "scale": 0.5, "center_x": 0.5, "center_y": 0.5}]}))
    with pytest.raises(SystemExit) as caught:
        main(
            [
                "loop",
                str(project),
                "--duration",
                "1",
                "--fps",
                "4",
                "--output",
                str(tmp_path / "loop.mp4"),
            ]
        )
    assert caught.value.code == 1
    assert "at least 2" in capsys.readouterr().err
