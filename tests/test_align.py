import json

import cv2
import numpy as np
import pytest
from PIL import Image

from endless_zoom.entry_points.cli import main
from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.pair_placement import PairPlacement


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


def save_rgb(path, array):
    Image.fromarray(array, mode="RGB").save(path)


def test_a_cropped_inner_image_aligns_within_a_small_tolerance():
    outer = texture(4)
    inner = crop_resize(outer, 0.45, 0.55, 0.42)
    noise = np.random.default_rng(5).integers(-6, 7, size=inner.shape, dtype=np.int16)
    inner = np.clip(inner.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    pair_placement = PairPlacement()
    placement = pair_placement.call(
        outer=Image.fromarray(outer, mode="RGB"),
        inner=Image.fromarray(inner, mode="RGB"),
        outer_name="outer.png",
        inner_name="inner.png",
    )
    assert placement["scale"] == pytest.approx(0.45, abs=0.03)
    assert placement["center_x"] == pytest.approx(0.55, abs=0.03)
    assert placement["center_y"] == pytest.approx(0.42, abs=0.03)


def test_a_rotated_inner_image_is_rejected():
    outer = texture(6)
    inner = crop_resize(outer, 0.5, 0.5, 0.5)
    matrix = cv2.getRotationMatrix2D((200, 200), 12, 1.0)
    rotated = cv2.warpAffine(inner, matrix, (400, 400))
    pair_placement = PairPlacement()
    with pytest.raises(ZoomError) as caught:
        pair_placement.call(
            outer=Image.fromarray(outer, mode="RGB"),
            inner=Image.fromarray(rotated, mode="RGB"),
            outer_name="outer.png",
            inner_name="turned.png",
        )
    message = caught.value.message
    assert "turned.png" in message
    assert "outer.png" in message


def test_an_unrelated_pair_is_rejected(tmp_path, capsys):
    save_rgb(tmp_path / "one.png", texture(1))
    save_rgb(tmp_path / "two.png", texture(2))
    project = tmp_path / "chain.json"
    project.write_text(
        json.dumps(
            {
                "title": "keep",
                "images": [
                    {"path": "one.png", "scale": 0.4, "center_x": 0.5, "center_y": 0.5, "note": "a"},
                    {"path": "two.png", "scale": 0.4, "center_x": 0.5, "center_y": 0.5, "note": "b"},
                ],
            }
        )
    )
    with pytest.raises(SystemExit) as caught:
        main(["align", str(project)])
    assert caught.value.code == 1
    message = capsys.readouterr().err
    assert "one.png" in message
    assert "two.png" in message


def test_images_must_share_one_size(tmp_path, capsys):
    save_rgb(tmp_path / "wide.png", texture(1)[:400, :400])
    small = texture(1)[:200, :200]
    save_rgb(tmp_path / "small.png", small)
    project = tmp_path / "chain.json"
    project.write_text(
        json.dumps(
            {
                "images": [
                    {"path": "wide.png", "scale": 0.4, "center_x": 0.5, "center_y": 0.5},
                    {"path": "small.png", "scale": 0.4, "center_x": 0.5, "center_y": 0.5},
                ]
            }
        )
    )
    with pytest.raises(SystemExit) as caught:
        main(["align", str(project)])
    assert caught.value.code == 1
    assert "every image must match the first image's size" in capsys.readouterr().err


def test_aligning_again_writes_the_same_project(tmp_path):
    outer = texture(9)
    inner = crop_resize(outer, 0.5, 0.5, 0.5)
    side = 120
    small = cv2.resize(outer, (side, side), interpolation=cv2.INTER_AREA)
    inner[40:40 + side, 40:40 + side] = small
    save_rgb(tmp_path / "inner.png", inner)
    save_rgb(tmp_path / "outer.png", outer)
    project = tmp_path / "chain.json"
    project.write_text(
        json.dumps(
            {
                "title": "keep",
                "images": [
                    {"path": "inner.png", "scale": 0.2, "center_x": 0.5, "center_y": 0.5, "note": "loop"},
                    {"path": "outer.png", "scale": 0.2, "center_x": 0.5, "center_y": 0.5, "note": "forward"},
                ],
            }
        )
        + "\n"
    )
    main(["align", str(project)])
    first = project.read_text()
    data = json.loads(first)
    assert data["title"] == "keep"
    assert data["images"][0]["path"] == "inner.png"
    assert data["images"][0]["note"] == "loop"
    assert data["images"][1]["note"] == "forward"
    assert data["images"][0]["scale"] == pytest.approx(0.5, abs=0.03)
    assert data["images"][0]["center_x"] == pytest.approx(0.5, abs=0.03)
    assert data["images"][1]["scale"] == pytest.approx(0.3, abs=0.03)
    main(["align", str(project)])
    assert project.read_text() == first
