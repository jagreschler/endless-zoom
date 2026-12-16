import pytest

from endless_zoom.queries.view_geometry import ViewGeometry


def geometry_at(t, center_x=0.5, center_y=0.5):
    view_geometry = ViewGeometry()
    return view_geometry.call(
        outer_width=1000,
        outer_height=800,
        scale=0.25,
        center_x=center_x,
        center_y=center_y,
        t=t,
    )


def test_first_crop_is_the_whole_outer_image():
    geometry = geometry_at(t=0, center_x=0.4, center_y=0.6)
    assert geometry["crop"] == pytest.approx((0, 0, 1000, 800))


def test_last_crop_is_the_inner_rectangle():
    geometry = geometry_at(t=1)
    assert geometry["crop"] == pytest.approx((375, 300, 625, 500))


def test_middle_crop_follows_an_exponential_zoom():
    geometry = geometry_at(t=0.5)
    assert geometry["crop"] == pytest.approx((250, 200, 750, 600))


def test_middle_crop_is_not_a_linear_zoom():
    geometry = geometry_at(t=0.5)
    width = geometry["crop"][2] - geometry["crop"][0]
    assert width == pytest.approx(500)
    assert width != pytest.approx(625)


def test_crop_moves_toward_an_off_center_inner_image():
    geometry = geometry_at(t=0.5, center_x=0.4, center_y=0.6)
    assert geometry["crop"] == pytest.approx((550 / 3, 760 / 3, 2050 / 3, 1960 / 3))


def test_last_paste_covers_the_frame():
    geometry = geometry_at(t=1, center_x=0.4, center_y=0.6)
    assert geometry["dest"] == pytest.approx((0, 0, 1000, 800))
