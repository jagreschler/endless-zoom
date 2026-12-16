import json
from pathlib import Path

from endless_zoom.errors.zoom_error import ZoomError


class ExistingProject:
    def call(self, path):
        project = Path(path)
        if project.is_file() is False:
            return {"images": []}
        try:
            data = json.loads(project.read_text())
        except (OSError, json.JSONDecodeError):
            raise ZoomError("could not read the project file") from None
        if isinstance(data, dict) is False:
            raise ZoomError("could not read the project file")
        if isinstance(data.get("images"), list) is False:
            data["images"] = []
        return data
