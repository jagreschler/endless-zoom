from endless_zoom.queries.zoom_frame import ZoomFrame


class NestedImage:
    def call(self, images, placements, start, pixel_width, pixel_height):
        image_count = len(images)
        image = images[start]
        next_index = (start + 1) % image_count
        place = placements[next_index]
        inner_width = pixel_width * place["scale"]
        inner_height = pixel_height * place["scale"]
        if inner_width < 1 or inner_height < 1:
            return image
        inner = self.call(
            images=images,
            placements=placements,
            start=next_index,
            pixel_width=inner_width,
            pixel_height=inner_height,
        )
        zoom_frame = ZoomFrame()
        frame = zoom_frame.call(
            outer=image,
            inner=inner,
            scale=place["scale"],
            center_x=place["center_x"],
            center_y=place["center_y"],
            t=0,
        )
        return frame
