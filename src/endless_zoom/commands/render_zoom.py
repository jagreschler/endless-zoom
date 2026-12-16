import sys

from PIL import Image

from endless_zoom.queries.encoder_choice import EncoderChoice
from endless_zoom.queries.frame_count import FrameCount
from endless_zoom.queries.placement_issue import PlacementIssue
from endless_zoom.queries.zoom_frame import ZoomFrame


class RenderZoom:
    def call(self, outer_path, inner_path, scale, center_x, center_y, duration, fps, output_path):
        placement_issue = PlacementIssue()
        problem = placement_issue.call(scale=scale, center_x=center_x, center_y=center_y)
        if problem is not None:
            print(problem, file=sys.stderr)
            raise SystemExit(1)

        frame_count = FrameCount()
        count = frame_count.call(duration=duration, fps=fps)
        if count is None:
            print("duration times fps must be a whole number of at least 2", file=sys.stderr)
            raise SystemExit(1)

        try:
            with Image.open(outer_path) as opened_outer:
                outer = opened_outer.convert("RGB")
            with Image.open(inner_path) as opened_inner:
                inner = opened_inner.convert("RGB")
        except OSError:
            print("could not open the images", file=sys.stderr)
            raise SystemExit(1)

        width, height = outer.size
        if width % 2 != 0 or height % 2 != 0:
            print("image width and height must be even", file=sys.stderr)
            raise SystemExit(1)

        frames = []
        index = 0
        zoom_frame = ZoomFrame()
        while index < count:
            t = index / (count - 1)
            frame = zoom_frame.call(
                outer=outer,
                inner=inner,
                scale=scale,
                center_x=center_x,
                center_y=center_y,
                t=t,
            )
            frames.append(frame)
            index += 1

        encoder_choice = EncoderChoice()
        encoder = encoder_choice.call()
        encoder.call(
            frames=frames,
            output_path=output_path,
            fps=fps,
            width=width,
            height=height,
        )
