import json
from pathlib import Path

from endless_zoom.errors.zoom_error import ZoomError


class ProjectFile:
    def call(self, path):
        file_path = Path(path)
        try:
            text = file_path.read_text()
            data = json.loads(text)
        except (OSError, json.JSONDecodeError):
            raise ZoomError("could not read the project file")
        images = data.get("images") if isinstance(data, dict) else None
        if isinstance(images, list) is False or len(images) < 2:
            raise ZoomError("the project needs at least 2 images")
        root = file_path.parent
        entries = []
        for image in images:
            try:
                relative = image["path"]
                scale = image["scale"]
                center_x = image["center_x"]
                center_y = image["center_y"]
            except (KeyError, TypeError):
                raise ZoomError("each image needs path, scale, center_x, and center_y")
            entries.append(
                {
                    "path": str(root / relative),
                    "scale": scale,
                    "center_x": center_x,
                    "center_y": center_y,
                }
            )
        return entries
