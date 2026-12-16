from PIL import Image

from endless_zoom.queries.view_geometry import ViewGeometry

RESAMPLE = Image.Resampling.LANCZOS


def round_box(box):
    left = int(round(box[0]))
    top = int(round(box[1]))
    right = int(round(box[2]))
    bottom = int(round(box[3]))
    return (left, top, right, bottom)


class ZoomFrame:
    def call(self, outer, inner, scale, center_x, center_y, t):
        outer_rgb = outer.convert("RGB")
        inner_rgb = inner.convert("RGB")
        width, height = outer_rgb.size
        view_geometry = ViewGeometry()
        geometry = view_geometry.call(
            outer_width=width,
            outer_height=height,
            scale=scale,
            center_x=center_x,
            center_y=center_y,
            t=t,
        )
        crop = round_box(geometry["crop"])
        destination = round_box(geometry["dest"])
        cropped = outer_rgb.crop(crop)
        frame = cropped.resize((width, height), RESAMPLE)
        destination_width = destination[2] - destination[0]
        destination_height = destination[3] - destination[1]
        overlay = inner_rgb.resize((destination_width, destination_height), RESAMPLE)
        frame.paste(overlay, (destination[0], destination[1]))
        return frame
