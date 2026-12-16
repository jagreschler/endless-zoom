import json

from PIL import Image

from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.pair_placement import PairPlacement
from endless_zoom.queries.project_images import ProjectImages


class AlignProject:
    def call(self, project_path):
        project_images = ProjectImages()
        loaded = project_images.call(path=project_path)
        entries = loaded["entries"]
        opened = []
        for item in entries:
            try:
                with Image.open(item["path"]) as handle:
                    opened.append(handle.convert("RGB"))
            except OSError:
                raise ZoomError("could not open the images") from None
        width, height = opened[0].size
        for image in opened:
            if image.size != (width, height):
                raise ZoomError("every image must match the first image's size")
        pair_placement = PairPlacement()
        count = len(entries)
        for index in range(count):
            outer_index = (index - 1) % count
            placement = pair_placement.call(
                outer=opened[outer_index],
                inner=opened[index],
                outer_name=entries[outer_index]["record"]["path"],
                inner_name=entries[index]["record"]["path"],
            )
            record = entries[index]["record"]
            record["scale"] = round(placement["scale"], 6)
            record["center_x"] = round(placement["center_x"], 6)
            record["center_y"] = round(placement["center_y"], 6)
        loaded["file_path"].write_text(json.dumps(loaded["data"], indent=2) + "\n")
