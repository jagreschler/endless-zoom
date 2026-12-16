import json
import subprocess

import pytest
from PIL import Image

from endless_zoom.entry_points.cli import main


def write_image(path, size, color):
    image = Image.new("RGB", size, color)
    image.save(path)


def render(tmp_path, scale="0.5", center_x="0.5", center_y="0.5", duration="0.5", fps="8", size=(32, 32)):
    outer = tmp_path / "outer.png"
    inner = tmp_path / "inner.png"
    output = tmp_path / "zoom.mp4"
    write_image(outer, size, (200, 10, 10))
    write_image(inner, (16, 16), (10, 10, 200))
    main(
        [
            "zoom",
            str(outer),
            str(inner),
            "--scale",
            scale,
            "--center-x",
            center_x,
            "--center-y",
            center_y,
            "--duration",
            duration,
            "--fps",
            fps,
            "--output",
            str(output),
        ]
    )
    return output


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
            "stream=codec_name,pix_fmt,nb_read_frames,width,height",
            "-show_entries",
            "format=duration,size",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def test_mp4_has_the_expected_frame_count(tmp_path):
    output = render(tmp_path)
    info = probe(output)
    stream = info["streams"][0]
    assert stream["nb_read_frames"] == "4"
    assert abs(float(info["format"]["duration"]) - 0.5) < 0.05


def test_mp4_is_h264_yuv420p(tmp_path):
    output = render(tmp_path)
    stream = probe(output)["streams"][0]
    assert stream["codec_name"] == "h264"
    assert stream["pix_fmt"] == "yuv420p"
    assert stream["width"] == 32
    assert stream["height"] == 32


def test_rendering_again_overwrites_the_same_video(tmp_path):
    output = render(tmp_path)
    render(tmp_path)
    stream = probe(output)["streams"][0]
    assert stream["nb_read_frames"] == "4"
    assert output.stat().st_size > 0


def test_missing_ffmpeg_exits_1(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(
        "endless_zoom.queries.encoder_choice.shutil.which",
        lambda name: None,
    )
    with pytest.raises(SystemExit) as caught:
        render(tmp_path)
    assert caught.value.code == 1
    assert capsys.readouterr().err.strip() == "ffmpeg is not installed"


def test_scale_is_required(tmp_path):
    outer = tmp_path / "outer.png"
    inner = tmp_path / "inner.png"
    write_image(outer, (32, 32), (1, 2, 3))
    write_image(inner, (8, 8), (4, 5, 6))
    with pytest.raises(SystemExit) as caught:
        main(
            [
                "zoom",
                str(outer),
                str(inner),
                "--center-x",
                "0.5",
                "--center-y",
                "0.5",
                "--duration",
                "1",
                "--fps",
                "4",
                "--output",
                str(tmp_path / "zoom.mp4"),
            ]
        )
    assert caught.value.code != 0


def test_inner_image_must_sit_inside_the_outer_image(tmp_path, capsys):
    with pytest.raises(SystemExit) as caught:
        render(tmp_path, scale="0.5", center_x="0.1")
    assert caught.value.code == 1
    assert "center-x" in capsys.readouterr().err


def test_duration_times_fps_must_be_a_whole_number(tmp_path, capsys):
    with pytest.raises(SystemExit) as caught:
        render(tmp_path, duration="1.5", fps="3")
    assert caught.value.code == 1
    assert "whole number" in capsys.readouterr().err


def test_odd_frame_size_exits_1(tmp_path, capsys):
    with pytest.raises(SystemExit) as caught:
        render(tmp_path, size=(31, 30))
    assert caught.value.code == 1
    assert "even" in capsys.readouterr().err
