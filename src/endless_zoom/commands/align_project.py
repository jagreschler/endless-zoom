import json
from pathlib import Path

from PIL import Image

from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.pair_placement import PairPlacement


class AlignProject:
    def call(self, project_path):
        file_path = Path(project_path)
        try:
            data = json.loads(file_path.read_text())
        except (OSError, json.JSONDecodeError):
            raise ZoomError("could not read the project file")
        images = data.get("images") if isinstance(data, dict) else None
        if isinstance(images, list) is False or len(images) < 2:
            raise ZoomError("the project needs at least 2 images")
        root = file_path.parent
        opened = []
        for image in images:
            try:
                relative = image["path"]
            except (KeyError, TypeError):
                raise ZoomError("each image needs a path")
            try:
                with Image.open(root / relative) as handle:
                    opened.append(handle.convert("RGB"))
            except OSError:
                raise ZoomError("could not open the images")
        pair_placement = PairPlacement()
        count = len(images)
        for index in range(count):
            outer_index = (index - 1) % count
            placement = pair_placement.call(
                outer=opened[outer_index],
                inner=opened[index],
                outer_name=images[outer_index]["path"],
                inner_name=images[index]["path"],
            )
            images[index]["scale"] = round(placement["scale"], 6)
            images[index]["center_x"] = round(placement["center_x"], 6)
            images[index]["center_y"] = round(placement["center_y"], 6)
        file_path.write_text(json.dumps(data, indent=2) + "\n")
