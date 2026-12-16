from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.project_images import ProjectImages


class ProjectFile:
    def call(self, path):
        project_images = ProjectImages()
        loaded = project_images.call(path=path)
        entries = []
        for item in loaded["entries"]:
            image = item["record"]
            try:
                scale = image["scale"]
                center_x = image["center_x"]
                center_y = image["center_y"]
            except (KeyError, TypeError):
                raise ZoomError("each image needs path, scale, center_x, and center_y") from None
            entries.append(
                {
                    "path": item["path"],
                    "scale": scale,
                    "center_x": center_x,
                    "center_y": center_y,
                }
            )
        return entries
