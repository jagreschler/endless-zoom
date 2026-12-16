from endless_zoom.queries.chain_step import ChainStep
from endless_zoom.queries.nested_image import NestedImage
from endless_zoom.queries.zoom_frame import ZoomFrame


class ChainFrame:
    def call(self, images, placements, frame_index, frame_count):
        chain_step = ChainStep()
        step = chain_step.call(
            image_count=len(images),
            frame_index=frame_index,
            frame_count=frame_count,
        )
        segment = step["segment"]
        image_count = len(images)
        inner_index = (segment + 1) % image_count
        inner_place = placements[inner_index]
        width, height = images[segment].size
        nested_image = NestedImage()
        nested = nested_image.call(
            images=images,
            placements=placements,
            start=inner_index,
            pixel_width=width,
            pixel_height=height,
        )
        zoom_frame = ZoomFrame()
        frame = zoom_frame.call(
            outer=images[segment],
            inner=nested,
            scale=inner_place["scale"],
            center_x=inner_place["center_x"],
            center_y=inner_place["center_y"],
            t=step["t"],
        )
        return frame
