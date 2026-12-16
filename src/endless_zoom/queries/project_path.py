from pathlib import Path


class ProjectPath:
    def call(self, folder, name):
        path = Path(name)
        if path.is_absolute():
            return path
        return Path(folder) / path
