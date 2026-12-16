import subprocess
import sys
from pathlib import Path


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
                if rgb.size != (width, height):
                    message = "frame size does not match the outer image"
                    break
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
            if message != "":
                print(message, file=sys.stderr)
            elif error != "":
                print(error, file=sys.stderr)
            else:
                print("ffmpeg failed", file=sys.stderr)
            raise SystemExit(1)
