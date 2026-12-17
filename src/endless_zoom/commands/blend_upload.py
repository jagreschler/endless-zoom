import base64
import json
import tempfile
from pathlib import Path

from endless_zoom.commands.render_blend import RenderBlend
from endless_zoom.errors.zoom_error import ZoomError


def center(photo, key):
    value = photo.get(key)
    if value is None:
        return 0.5
    return value


class BlendUpload:
    def call(self, body):
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            raise ZoomError("could not read the photos") from None
        photos = payload.get("photos") if isinstance(payload, dict) else None
        if isinstance(photos, list) is False or len(photos) < 2:
            raise ZoomError("the page needs at least 2 photos")
        seconds = payload.get("seconds_per_photo")
        if seconds is None:
            seconds = 5
        fps = payload.get("fps")
        if fps is None:
            fps = 24
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            images = []
            index = 0
            for photo in photos:
                index += 1
                name = f"photo{index}.png"
                try:
                    raw = base64.b64decode(photo["data"])
                except (KeyError, TypeError, ValueError):
                    raise ZoomError("could not read the photos") from None
                path = root / name
                path.write_bytes(raw)
                images.append(
                    {
                        "path": name,
                        "center_x": center(photo, "center_x"),
                        "center_y": center(photo, "center_y"),
                    }
                )
            project = root / "project.json"
            project.write_text(json.dumps({"images": images}))
            output = root / "blend.mp4"
            render_blend = RenderBlend()
            render_blend.call(
                project_path=str(project),
                seconds_per_photo=seconds,
                fps=fps,
                output_path=str(output),
            )
            return output.read_bytes()
