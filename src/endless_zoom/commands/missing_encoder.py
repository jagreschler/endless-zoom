from endless_zoom.errors.zoom_error import ZoomError


class MissingEncoder:
    def call(self, frames, output_path, fps, width, height):
        raise ZoomError("ffmpeg is not installed")
