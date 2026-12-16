from PIL import Image

from endless_zoom.queries.chain_frame import ChainFrame
from endless_zoom.queries.encoder_choice import EncoderChoice
from endless_zoom.queries.frame_count import FrameCount
from endless_zoom.queries.nested_image import NestedImage
from endless_zoom.queries.placement_issue import PlacementIssue
from endless_zoom.queries.project_file import ProjectFile
from endless_zoom.errors.zoom_error import ZoomError


class RenderChain:
    def call(self, project_path, duration, fps, output_path):
        project_file = ProjectFile()
        entries = project_file.call(path=project_path)
        frame_count = FrameCount()
        count = frame_count.call(duration=duration, fps=fps)
        if count is None:
            raise ZoomError("duration times fps must be a whole number of at least 2")

        images = []
        placement_issue = PlacementIssue()
        for entry in entries:
            problem = placement_issue.call(
                scale=entry["scale"],
                center_x=entry["center_x"],
                center_y=entry["center_y"],
            )
            if problem is not None:
                raise ZoomError(problem)
            try:
                with Image.open(entry["path"]) as opened:
                    image = opened.convert("RGB")
            except OSError:
                raise ZoomError("could not open the images")
            images.append(image)

        width, height = images[0].size
        if width % 2 != 0 or height % 2 != 0:
            raise ZoomError("image width and height must be even")
        for image in images:
            if image.size != (width, height):
                raise ZoomError("every image must match the first image's size")

        nested_image = NestedImage()
        nested_images = []
        for start in range(len(images)):
            nested = nested_image.call(
                images=images,
                placements=entries,
                start=start,
                pixel_width=width,
                pixel_height=height,
            )
            nested_images.append(nested)

        chain_frame = ChainFrame()

        def frames():
            for index in range(count):
                frame = chain_frame.call(
                    images=images,
                    placements=entries,
                    nested_images=nested_images,
                    frame_index=index,
                    frame_count=count,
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
