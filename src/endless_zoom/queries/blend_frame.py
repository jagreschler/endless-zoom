import cv2
import numpy as np
from PIL import Image

from endless_zoom.queries.cover_window import CoverWindow
from endless_zoom.queries.fade_weight import FadeWeight

RESAMPLE = Image.Resampling.LANCZOS


def fitted(photo, t, frame_width, frame_height):
    image = photo["image"]
    image_width, image_height = image.size
    cover_window = CoverWindow()
    box = cover_window.call(
        image_width=image_width,
        image_height=image_height,
        frame_width=frame_width,
        frame_height=frame_height,
        center_x=photo["center_x"],
        center_y=photo["center_y"],
        t=t,
    )
    return image.resize((frame_width, frame_height), RESAMPLE, box=box)


class BlendFrame:
    def call(self, photos, segment, t, frame_width, frame_height):
        current = photos[segment]
        next_index = (segment + 1) % len(photos)
        incoming = photos[next_index]
        base = fitted(
            photo=current,
            t=t,
            frame_width=frame_width,
            frame_height=frame_height,
        )
        overlay = fitted(
            photo=incoming,
            t=0,
            frame_width=frame_width,
            frame_height=frame_height,
        )
        fade_weight = FadeWeight()
        weight = fade_weight.call(t=t)
        blended = cv2.addWeighted(
            np.asarray(base),
            1 - weight,
            np.asarray(overlay),
            weight,
            0,
        )
        return Image.fromarray(blended)
