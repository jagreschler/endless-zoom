import base64
import json
import tempfile
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

from endless_zoom.commands.render_chain import RenderChain
from endless_zoom.errors.zoom_error import ZoomError

PORTAL_SCALE = 0.25


def even_side(size):
    return size - (size % 2)


def clamp_center(value, scale):
    half = scale / 2
    if value < half:
        return half
    if value > 1 - half:
        return 1 - half
    return value


def photo_scale(photo, fallback):
    value = photo.get("scale")
    if value is None:
        return fallback
    return value


class RenderUpload:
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
        fallback = payload.get("scale")
        if fallback is None:
            fallback = PORTAL_SCALE
        opened = []
        for photo in photos:
            try:
                raw = base64.b64decode(photo["data"])
                with Image.open(BytesIO(raw)) as source:
                    picture = source.convert("RGB")
            except (KeyError, TypeError, ValueError, OSError):
                raise ZoomError("could not read the photos") from None
            opened.append({"picture": picture, "record": photo})
        width = even_side(opened[0]["picture"].size[0])
        height = even_side(opened[0]["picture"].size[1])
        if width < 2 or height < 2:
            raise ZoomError("image width and height must be even")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            images = []
            index = 0
            for item in opened:
                index += 1
                name = f"photo{index}.png"
                fitted = ImageOps.fit(
                    item["picture"],
                    (width, height),
                    Image.Resampling.LANCZOS,
                )
                path = root / name
                fitted.save(path)
                record = item["record"]
                scale = photo_scale(record, fallback)
                center_x = record.get("center_x")
                if center_x is None:
                    center_x = 0.5
                center_y = record.get("center_y")
                if center_y is None:
                    center_y = 0.5
                images.append(
                    {
                        "path": name,
                        "scale": scale,
                        "center_x": clamp_center(center_x, scale),
                        "center_y": clamp_center(center_y, scale),
                    }
                )
            project = root / "project.json"
            project.write_text(json.dumps({"images": images}))
            output = root / "endless-zoom.mp4"
            render_chain = RenderChain()
            render_chain.call(
                project_path=str(project),
                duration=seconds * len(opened),
                fps=fps,
                output_path=str(output),
            )
            return output.read_bytes()
