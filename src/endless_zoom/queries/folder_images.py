from pathlib import Path

from endless_zoom.errors.zoom_error import ZoomError

SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


class FolderImages:
    def call(self, folder, reverse):
        root = Path(folder)
        if root.is_dir() is False:
            raise ZoomError("could not read the folder")
        names = []
        for path in root.iterdir():
            if path.is_file() is False:
                continue
            if path.suffix.casefold() not in SUFFIXES:
                continue
            names.append(path.name)
        return sorted(names, reverse=reverse)
