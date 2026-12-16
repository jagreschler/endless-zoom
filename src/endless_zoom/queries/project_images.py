import json
from pathlib import Path

from endless_zoom.errors.zoom_error import ZoomError


class ProjectImages:
    def call(self, path):
        file_path = Path(path)
        try:
            data = json.loads(file_path.read_text())
        except (OSError, json.JSONDecodeError):
            raise ZoomError("could not read the project file") from None
        images = data.get("images") if isinstance(data, dict) else None
        if isinstance(images, list) is False or len(images) < 2:
            raise ZoomError("the project needs at least 2 images")
        root = file_path.parent
        entries = []
        for image in images:
            try:
                relative = image["path"]
            except (KeyError, TypeError):
                raise ZoomError("each image needs a path") from None
            entries.append(
                {
                    "record": image,
                    "path": str(root / relative),
                }
            )
        return {"data": data, "file_path": file_path, "entries": entries}
