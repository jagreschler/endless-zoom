from endless_zoom.queries.chain_step import ChainStep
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
        zoom_frame = ZoomFrame()
        if inner_index == 0:
            following_place = placements[2 % image_count]
            following = zoom_frame.call(
                outer=images[1],
                inner=images[2 % image_count],
                scale=following_place["scale"],
                center_x=following_place["center_x"],
                center_y=following_place["center_y"],
                t=0,
            )
            first_place = placements[1]
            nested = zoom_frame.call(
                outer=images[0],
                inner=following,
                scale=first_place["scale"],
                center_x=first_place["center_x"],
                center_y=first_place["center_y"],
                t=0,
            )
        else:
            grandchild_index = (inner_index + 1) % image_count
            grandchild_place = placements[grandchild_index]
            nested = zoom_frame.call(
                outer=images[inner_index],
                inner=images[grandchild_index],
                scale=grandchild_place["scale"],
                center_x=grandchild_place["center_x"],
                center_y=grandchild_place["center_y"],
                t=0,
            )
        frame = zoom_frame.call(
            outer=images[segment],
            inner=nested,
            scale=inner_place["scale"],
            center_x=inner_place["center_x"],
            center_y=inner_place["center_y"],
            t=step["t"],
        )
        return frame
