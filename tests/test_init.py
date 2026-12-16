import json

import cv2
import numpy as np
import pytest
from PIL import Image

from endless_zoom.entry_points.cli import main


def save_png(path, color=(10, 20, 30)):
    Image.new("RGB", (32, 32), color).save(path)


def names(project):
    data = json.loads(project.read_text())
    found = []
    for image in data["images"]:
        found.append(image["path"])
    return found


def test_a_new_project_lists_the_pictures_in_filename_order(tmp_path):
    save_png(tmp_path / "frame010.png")
    save_png(tmp_path / "frame002.png")
    save_png(tmp_path / "frame001.PNG")
    (tmp_path / "notes.txt").write_text("not a picture")
    nested = tmp_path / "nested"
    nested.mkdir()
    save_png(nested / "frame000.png")
    main(["init", str(tmp_path)])
    project = tmp_path / "project.json"
    assert names(project) == ["frame001.PNG", "frame002.png", "frame010.png"]
    assert "scale" not in json.loads(project.read_text())["images"][0]


def test_filenames_sort_as_plain_text(tmp_path):
    save_png(tmp_path / "frame10.png")
    save_png(tmp_path / "frame2.png")
    save_png(tmp_path / "frame1.png")
    main(["init", str(tmp_path)])
    assert names(tmp_path / "project.json") == ["frame1.png", "frame10.png", "frame2.png"]


def test_reverse_lists_new_pictures_from_last_to_first(tmp_path):
    save_png(tmp_path / "frame010.png")
    save_png(tmp_path / "frame002.png")
    save_png(tmp_path / "frame001.png")
    main(["init", str(tmp_path), "--reverse"])
    assert names(tmp_path / "project.json") == ["frame010.png", "frame002.png", "frame001.png"]


def test_running_init_again_writes_the_same_file(tmp_path):
    save_png(tmp_path / "b.png")
    save_png(tmp_path / "a.png")
    main(["init", str(tmp_path)])
    project = tmp_path / "project.json"
    first = project.read_text()
    main(["init", str(tmp_path)])
    assert project.read_text() == first


def test_an_existing_project_keeps_its_order_and_placements(tmp_path):
    save_png(tmp_path / "frame001.png")
    save_png(tmp_path / "frame002.png")
    save_png(tmp_path / "frame010.png")
    project = tmp_path / "project.json"
    project.write_text(
        json.dumps(
            {
                "title": "keep",
                "images": [
                    {
                        "path": "frame010.png",
                        "scale": 0.4,
                        "center_x": 0.2,
                        "center_y": 0.3,
                        "note": "edited",
                    },
                    {"path": "frame001.png", "scale": 0.5, "center_x": 0.6, "center_y": 0.7},
                    {"path": "gone.png", "scale": 0.4, "center_x": 0.5, "center_y": 0.5},
                ],
            }
        )
    )
    main(["init", str(tmp_path)])
    data = json.loads(project.read_text())
    assert data["title"] == "keep"
    assert data["images"][0]["note"] == "edited"
    assert data["images"][0]["scale"] == 0.4
    assert data["images"][0]["center_x"] == 0.2
    assert names(project) == ["frame010.png", "frame001.png", "frame002.png"]


def test_a_folder_needs_at_least_two_pictures(tmp_path, capsys):
    save_png(tmp_path / "only.png")
    with pytest.raises(SystemExit) as caught:
        main(["init", str(tmp_path)])
    assert caught.value.code == 1
    assert "at least 2" in capsys.readouterr().err
    assert (tmp_path / "project.json").exists() is False


def test_loop_asks_for_a_placement_until_align_fills_it(tmp_path, capsys):
    outer = texture(9)
    inner = crop_resize(outer, 0.5, 0.5, 0.5)
    side = 120
    small = cv2.resize(outer, (side, side), interpolation=cv2.INTER_AREA)
    inner[40:40 + side, 40:40 + side] = small
    Image.fromarray(inner, mode="RGB").save(tmp_path / "inner.png")
    Image.fromarray(outer, mode="RGB").save(tmp_path / "outer.png")
    project = tmp_path / "chain.json"
    main(["init", str(tmp_path), "--project", str(project)])
    with pytest.raises(SystemExit) as caught:
        main(
            [
                "loop",
                str(project),
                "--duration",
                "0.5",
                "--fps",
                "4",
                "--output",
                str(tmp_path / "loop.mp4"),
            ]
        )
    assert caught.value.code == 1
    assert "scale" in capsys.readouterr().err
    main(["align", str(project)])
    data = json.loads(project.read_text())
    assert data["images"][0]["path"] == "inner.png"
    assert data["images"][0]["scale"] == pytest.approx(0.5, abs=0.03)
    assert data["images"][0]["center_x"] == pytest.approx(0.5, abs=0.03)
    assert data["images"][1]["scale"] == pytest.approx(0.3, abs=0.03)


def texture(seed):
    random = np.random.default_rng(seed)
    image = np.zeros((400, 400, 3), dtype=np.uint8)
    index = 0
    while index < 80:
        x = int(random.integers(8, 392))
        y = int(random.integers(8, 392))
        radius = int(random.integers(6, 20))
        color = tuple(int(value) for value in random.integers(20, 255, size=3))
        cv2.circle(image, (x, y), radius, color, -1)
        index += 1
    return image


def crop_resize(image, scale, center_x, center_y):
    height, width = image.shape[:2]
    crop_width = scale * width
    crop_height = scale * height
    left = int(round(center_x * width - crop_width / 2))
    top = int(round(center_y * height - crop_height / 2))
    crop = image[top:top + int(round(crop_height)), left:left + int(round(crop_width))]
    return cv2.resize(crop, (width, height), interpolation=cv2.INTER_AREA)
