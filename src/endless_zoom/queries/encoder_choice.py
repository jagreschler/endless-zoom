import shutil

from endless_zoom.commands.encode_mp4 import EncodeMp4
from endless_zoom.commands.missing_encoder import MissingEncoder


class EncoderChoice:
    def call(self):
        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg is None:
            return MissingEncoder()
        return EncodeMp4(ffmpeg)
