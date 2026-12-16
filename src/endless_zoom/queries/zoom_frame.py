from PIL import Image

from endless_zoom.queries.feather_mask import FeatherMask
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
        width, height = outer.size
        view_geometry = ViewGeometry()
        geometry = view_geometry.call(
            outer_width=width,
            outer_height=height,
            scale=scale,
            center_x=center_x,
            center_y=center_y,
            t=t,
        )
        crop = geometry["crop"]
        destination = round_box(geometry["dest"])
        frame = outer.resize((width, height), RESAMPLE, box=crop)
        destination_width = destination[2] - destination[0]
        destination_height = destination[3] - destination[1]
        overlay = inner.resize((destination_width, destination_height), RESAMPLE)
        margin = min(
            destination[0],
            destination[1],
            width - destination[2],
            height - destination[3],
        )
        feather = min(0.12 * min(destination_width, destination_height), margin)
        feather_mask = FeatherMask()
        mask = feather_mask.call(
            width=destination_width,
            height=destination_height,
            feather=feather,
        )
        if mask is None:
            frame.paste(overlay, (destination[0], destination[1]))
        else:
            frame.paste(overlay, (destination[0], destination[1]), mask)
        return frame
