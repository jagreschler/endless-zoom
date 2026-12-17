from endless_zoom.queries.ease import Ease


class ViewGeometry:
    def call(self, outer_width, outer_height, scale, center_x, center_y, t):
        ease = Ease()
        progress = ease.call(t=t)
        inner_width = scale * outer_width
        inner_height = scale * outer_height
        inner_center_x = center_x * outer_width
        inner_center_y = center_y * outer_height
        inner_left = inner_center_x - inner_width / 2
        inner_top = inner_center_y - inner_height / 2
        inner_right = inner_left + inner_width
        inner_bottom = inner_top + inner_height

        shown = scale ** progress
        blend = (1 - shown) / (1 - scale)

        crop_left = inner_left * blend
        crop_top = inner_top * blend
        crop_right = outer_width + (inner_right - outer_width) * blend
        crop_bottom = outer_height + (inner_bottom - outer_height) * blend

        crop_width = crop_right - crop_left
        crop_height = crop_bottom - crop_top
        scale_x = outer_width / crop_width
        scale_y = outer_height / crop_height
        dest_left = (inner_left - crop_left) * scale_x
        dest_top = (inner_top - crop_top) * scale_y
        dest_right = dest_left + inner_width * scale_x
        dest_bottom = dest_top + inner_height * scale_y

        return {
            "crop": (crop_left, crop_top, crop_right, crop_bottom),
            "dest": (dest_left, dest_top, dest_right, dest_bottom),
        }
