from endless_zoom.zoom_error import ZoomError


class MissingEncoder:
    def call(self, frames, output_path, fps, width, height):
        raise ZoomError("ffmpeg is not installed")
