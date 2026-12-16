import subprocess
from pathlib import Path

from endless_zoom.zoom_error import ZoomError


class EncodeMp4:
    def __init__(self, ffmpeg):
        self.ffmpeg = ffmpeg

    def call(self, frames, output_path, fps, width, height):
        path = Path(output_path)
        folder = path.parent
        folder.mkdir(parents=True, exist_ok=True)
        command = [
            self.ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(path),
        ]
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        message = ""
        try:
            for frame in frames:
                rgb = frame.convert("RGB")
                process.stdin.write(rgb.tobytes())
        except BrokenPipeError:
            message = "ffmpeg closed the pipe"
        finally:
            if process.stdin is not None and process.stdin.closed is False:
                process.stdin.close()
        error_bytes = process.stderr.read()
        error_text = error_bytes.decode()
        error = error_text.strip()
        code = process.wait()
        if message != "" or code != 0:
            raise ZoomError(message or error or "ffmpeg failed")
