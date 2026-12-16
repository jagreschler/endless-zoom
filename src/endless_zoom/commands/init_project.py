import json
import os
from pathlib import Path

from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.existing_project import ExistingProject
from endless_zoom.queries.folder_images import FolderImages
from endless_zoom.queries.project_path import ProjectPath


class InitProject:
    def call(self, folder, project_path, reverse):
        project_path_query = ProjectPath()
        project = project_path_query.call(folder=folder, name=project_path)
        folder_images = FolderImages()
        names = folder_images.call(folder=folder, reverse=reverse)
        existing_project = ExistingProject()
        data = existing_project.call(path=project)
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
