import sys


class MissingEncoder:
    def call(self, frames, output_path, fps, width, height):
        print("ffmpeg is not installed", file=sys.stderr)
        raise SystemExit(1)
