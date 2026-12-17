from pathlib import Path

from PIL import Image

from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.blend_frame import BlendFrame
from endless_zoom.queries.blend_photos import BlendPhotos
from endless_zoom.queries.blend_step import BlendStep
from endless_zoom.queries.encoder_choice import EncoderChoice
from endless_zoom.queries.frame_count import FrameCount


class RenderBlend:
    def call(self, project_path, seconds_per_photo, fps, output_path):
        blend_photos = BlendPhotos()
        records = blend_photos.call(path=project_path)
        frame_count = FrameCount()
        per_photo = frame_count.call(duration=seconds_per_photo, fps=fps)
        if per_photo is None:
            raise ZoomError("seconds per photo times fps must be a whole number of at least 2")
        count = per_photo * len(records)

        opened = []
        for record in records:
            photo_path = Path(record["path"])
            try:
                with Image.open(photo_path) as image_file:
                    image = image_file.convert("RGB")
            except OSError:
                raise ZoomError(f"could not open {photo_path.name}") from None
            opened.append(
                {
                    "image": image,
                    "center_x": record["center_x"],
                    "center_y": record["center_y"],
                }
            )

        width, height = opened[0]["image"].size
        if width % 2 != 0 or height % 2 != 0:
            raise ZoomError("image width and height must be even")

        blend_step = BlendStep()
        blend_frame = BlendFrame()

        def frames():
            for index in range(count):
                step = blend_step.call(
                    photo_count=len(opened),
                    frame_index=index,
                    frame_count=count,
                )
                frame = blend_frame.call(
                    photos=opened,
                    segment=step["segment"],
                    t=step["t"],
                    frame_width=width,
                    frame_height=height,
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
