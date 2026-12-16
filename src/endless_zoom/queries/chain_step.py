class ChainStep:
    def call(self, image_count, frame_index, frame_count):
        position = (frame_index * image_count) / frame_count
        segment = int(position)
        if segment >= image_count:
            return {"segment": 0, "t": 0.0}
        t = position - segment
        return {"segment": segment, "t": t}
