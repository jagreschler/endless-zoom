from endless_zoom.queries.project_images import ProjectImages


def center(record, key):
    value = record.get(key)
    if value is None:
        return 0.5
    return value


class BlendPhotos:
    def call(self, path):
        project_images = ProjectImages()
        loaded = project_images.call(path=path)
        photos = []
        for item in loaded["entries"]:
            record = item["record"]
            photos.append(
                {
                    "path": item["path"],
                    "center_x": center(record, "center_x"),
                    "center_y": center(record, "center_y"),
                }
            )
        return photos
