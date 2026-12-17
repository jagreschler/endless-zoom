from endless_zoom.queries.cover_window import CoverWindow
from endless_zoom.queries.ease import Ease
from endless_zoom.queries.view_geometry import ViewGeometry


def crop_width(t):
    view_geometry = ViewGeometry()
    geometry = view_geometry.call(
        outer_width=1000,
        outer_height=800,
        scale=0.25,
        center_x=0.35,
        center_y=0.7,
        t=t,
    )
    crop = geometry["crop"]
    return crop[2] - crop[0]


def cover_width(t):
    cover_window = CoverWindow()
    box = cover_window.call(
        image_width=1000,
        image_height=800,
        frame_width=1000,
        frame_height=800,
        center_x=0.3,
        center_y=0.7,
        t=t,
    )
    return box[2] - box[0]


def moves_less_at_the_ends(width_at):
    opening = width_at(0) - width_at(0.1)
    middle = width_at(0.45) - width_at(0.55)
    closing = width_at(0.9) - width_at(1)
    assert opening > 0
    assert middle > 0
    assert closing > 0
    assert opening < middle
    assert closing < middle


def test_ease_stays_on_the_hop_ends():
    ease = Ease()
    assert ease.call(t=0) == 0
    assert ease.call(t=1) == 1


def test_the_nested_zoom_moves_less_at_the_start_and_end():
    moves_less_at_the_ends(crop_width)


def test_the_photo_zoom_moves_less_at_the_start_and_end():
    moves_less_at_the_ends(cover_width)
