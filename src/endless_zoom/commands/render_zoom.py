from PIL import Image

from endless_zoom.queries.encoder_choice import EncoderChoice
from endless_zoom.queries.frame_count import FrameCount
from endless_zoom.queries.placement_issue import PlacementIssue
from endless_zoom.queries.zoom_frame import ZoomFrame
from endless_zoom.errors.zoom_error import ZoomError


class RenderZoom:
    def call(self, outer_path, inner_path, scale, center_x, center_y, duration, fps, output_path):
        placement_issue = PlacementIssue()
        problem = placement_issue.call(scale=scale, center_x=center_x, center_y=center_y)
        if problem is not None:
            raise ZoomError(problem)

        frame_count = FrameCount()
        count = frame_count.call(duration=duration, fps=fps)
        if count is None:
            raise ZoomError("duration times fps must be a whole number of at least 2")

        try:
            with Image.open(outer_path) as opened_outer:
                outer = opened_outer.convert("RGB")
            with Image.open(inner_path) as opened_inner:
                inner = opened_inner.convert("RGB")
        except OSError:
            raise ZoomError("could not open the images")

        width, height = outer.size
        if width % 2 != 0 or height % 2 != 0:
            raise ZoomError("image width and height must be even")

        zoom_frame = ZoomFrame()

        def frames():
            for index in range(count):
                t = index / (count - 1)
                frame = zoom_frame.call(
                    outer=outer,
                    inner=inner,
                    scale=scale,
                    center_x=center_x,
                    center_y=center_y,
                    t=t,
                )
                yield frame

        encoder_choice = EncoderChoice()
        encoder = encoder_choice.call()
        encoder.call(
            frames=frames(),
            output_path=output_path,
            fps=fps,
            width=width,
            height=height,
        )
