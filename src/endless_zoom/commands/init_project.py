import json
import os
from pathlib import Path

from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.folder_images import FolderImages


class InitProject:
    def call(self, folder, project_path, reverse):
        folder_images = FolderImages()
        names = folder_images.call(folder=folder, reverse=reverse)
        project = Path(project_path)
        data = {"images": []}
        if project.is_file():
            try:
                data = json.loads(project.read_text())
            except (OSError, json.JSONDecodeError):
                raise ZoomError("could not read the project file") from None
            if isinstance(data, dict) is False:
                raise ZoomError("could not read the project file")
            if isinstance(data.get("images"), list) is False:
                data["images"] = []
        folder_root = Path(folder).resolve()
        project_root = project.parent.resolve()
        kept = []
        seen = set()
        for entry in data["images"]:
            try:
                relative = entry["path"]
            except (KeyError, TypeError):
                raise ZoomError("each image needs a path") from None
            full = (project_root / relative).resolve()
            if full.is_file() is False:
                continue
            kept.append(entry)
            seen.add(full)
        for name in names:
            full = (folder_root / name).resolve()
            if full in seen:
                continue
            relative = Path(os.path.relpath(full, project_root)).as_posix()
            kept.append({"path": relative})
            seen.add(full)
        if len(kept) < 2:
            raise ZoomError("the folder needs at least 2 images")
        data["images"] = kept
        project.write_text(json.dumps(data, indent=2) + "\n")
