from PIL import Image

from endless_zoom.queries.zoom_frame import ZoomFrame


def solid(size, color):
    return Image.new("RGB", size, color)


def frame_at(outer, inner, t, scale=0.5, center_x=0.5, center_y=0.5):
    zoom_frame = ZoomFrame()
    return zoom_frame.call(
        outer=outer,
        inner=inner,
        scale=scale,
        center_x=center_x,
        center_y=center_y,
        t=t,
    )


def test_first_frame_matches_the_outer_image_outside_the_inner_picture():
    outer = solid((100, 100), (240, 20, 20))
    inner = solid((10, 10), (20, 20, 240))
    frame = frame_at(outer, inner, t=0)
    assert frame.getpixel((0, 0)) == (240, 20, 20)
    assert frame.getpixel((99, 99)) == (240, 20, 20)


def test_first_frame_pastes_the_inner_image_at_its_placement():
    outer = solid((80, 80), (10, 10, 10))
    inner = Image.new("RGB", (8, 8))
    x = 0
    while x < 8:
        y = 0
        while y < 8:
            inner.putpixel((x, y), (x * 30, y * 30, 80))
            y += 1
        x += 1
    frame = frame_at(outer, inner, t=0)
    placed = inner.resize((40, 40), Image.Resampling.LANCZOS)
    region = frame.crop((20, 20, 60, 60))
    assert region.tobytes() == placed.tobytes()


def test_last_frame_matches_the_inner_image():
    outer = solid((40, 40), (240, 20, 20))
    inner = Image.new("RGB", (4, 4))
    inner.putpixel((0, 0), (255, 0, 0))
    inner.putpixel((3, 0), (0, 255, 0))
    inner.putpixel((0, 3), (0, 0, 255))
    inner.putpixel((3, 3), (255, 255, 0))
    frame = frame_at(outer, inner, t=1)
    expected = inner.resize((40, 40), Image.Resampling.LANCZOS)
    assert frame.tobytes() == expected.tobytes()
