from endless_zoom.queries.ease import Ease

ZOOM_END = 0.7


class CoverWindow:
    def call(self, image_width, image_height, frame_width, frame_height, center_x, center_y, t):
        frame_aspect = frame_width / frame_height
        image_aspect = image_width / image_height
        if image_aspect > frame_aspect:
            full_height = float(image_height)
            full_width = image_height * frame_aspect
        else:
            full_width = float(image_width)
            full_height = image_width / frame_aspect
        ease = Ease()
        progress = ease.call(t=t)
        share = 1 - progress * (1 - ZOOM_END)
        window_width = full_width * share
        window_height = full_height * share
        center_px = (0.5 + (center_x - 0.5) * progress) * image_width
        center_py = (0.5 + (center_y - 0.5) * progress) * image_height
        left = center_px - window_width / 2
        top = center_py - window_height / 2
        max_left = image_width - window_width
        max_top = image_height - window_height
        left = min(max(left, 0), max_left)
        top = min(max(top, 0), max_top)
        return (left, top, left + window_width, top + window_height)
