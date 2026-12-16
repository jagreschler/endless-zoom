import numpy as np
from PIL import Image


class FeatherMask:
    def call(self, width, height, feather):
        if feather < 1:
            return Image.new("L", (width, height), 255)
        vertical = np.arange(height)
        horizontal = np.arange(width)
        from_edge_y = np.minimum(vertical, vertical[::-1]) + 0.5
        from_edge_x = np.minimum(horizontal, horizontal[::-1]) + 0.5
        distance = np.minimum(from_edge_y[:, None], from_edge_x[None, :])
        alpha = np.clip(distance / feather, 0, 1)
        return Image.fromarray((alpha * 255).astype(np.uint8), mode="L")
