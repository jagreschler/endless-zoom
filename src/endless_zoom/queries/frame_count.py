class FrameCount:
    def call(self, duration, fps):
        raw = duration * fps
        count = int(round(raw))
        if abs(raw - count) > 0.000001:
            return None
        if count < 2:
            return None
        return count
