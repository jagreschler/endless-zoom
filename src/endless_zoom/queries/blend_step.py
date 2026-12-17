class BlendStep:
    def call(self, photo_count, frame_index, frame_count):
        position = (frame_index / (frame_count - 1)) * photo_count
        if position >= photo_count:
            return {"segment": 0, "t": 0.0}
        segment = int(position)
        t = position - segment
        return {"segment": segment, "t": t}
